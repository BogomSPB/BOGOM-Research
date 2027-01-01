"""Reconstruct the synthetic echo experiment with NumPy and compare stored rows.

Use the supplied keys as inputs. No archived code or private files are needed.
"""
import csv
import json
import os
from pathlib import Path
for variable in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "OPENBLAS_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np

ROOT = Path(__file__).resolve().parent
SIGMA = .008
I = np.eye(30, dtype=int).reshape(30, 6, 5)
DIRECT = I[0]
PROBES = np.concatenate((np.zeros((1, 6, 5), int), I, -I))
METHODS = ("legacy", "singles", "random", "library", "synthesis")
MODELS = (("linear", .003), ("cubic", .003), ("wide", .003),
          ("local", .01), ("wide", .07))


def require(ok, *message):
    if not ok:
        raise ValueError(message)


def encode(x):
    return "".join("0+-"[int(i)] for i in x.flat)


def rng(tag, *values):
    entropy = [130317, tag]
    for v in values:
        v = int(v)
        words = max(1, (abs(v).bit_length()+31)//32)
        entropy.extend((int(v < 0), words))
        entropy.extend((abs(v) >> (32*k)) & 0xFFFFFFFF for k in range(words))
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(entropy)))


def receiver(seed, body):
    gen = rng(3, seed, body)
    d = np.r_[5, np.roll(rng(4, seed).permutation([1, 2, 3, 4]), body)]
    h = gen.uniform(.85, 1.15, 5)*np.r_[1, gen.choice([-1, 1], 4)]
    return d, h, gen.uniform(.70, .84), gen.uniform(-.42, .42)


def scene(row, matched):
    # The control with unrelated labels reuses the entire echo observation stream.
    seed, body = row["seed"], row["body"]
    d, h, rho, bias = receiver(seed, body)
    require(np.array_equal(d, row["delays"]) and np.array_equal(h, row["gain"])
            and (rho, bias) == (row["rho"], row["offset"]), "receiver", seed, body)
    gen = np.random.default_rng([870, seed, 2])
    sets = [gen.permutation(np.arange(a, b)) for a,b in ((0, 64), (100, 132), (200, 328))]
    ids = np.concatenate(sets)
    values = np.array([rng(1, seed, i//2).random(3) for i in ids])
    s, half, swap = values.T
    q = s if matched else half/2 + .5*((swap >= .5) != (ids % 2 == 1))
    A = .50 + .35*s
    reflect = (.50 + .35*q)/A - 1
    order = np.arange(3)
    response = A[None, :] * (rho*reflect[None, :])**order[:, None]
    lag = 5 - np.arange(6)[:, None] - d
    weights = ((lag[:, :, None] == 2*order) * h[None, :, None]).reshape(30, 3)

    def read(programs, which, stream):
        u = np.asarray(programs)
        require(u.ndim == 3 and u.shape[1:] == (6, 5) and
                np.isin(u, [-1, 0, 1]).all() and np.max(np.count_nonzero(u, axis=2)) <= 2
                and np.max(np.count_nonzero(u, axis=(1, 2))) <= 8, "switch constraints")
        coeffs = u.astype(float).reshape(-1, 30) @ weights
        # The layout is programs x objects before the transpose.
        block = response[:, which].copy()
        y = bias + 2.4*(coeffs @ block)
        y += rng(5, seed, body, stream).normal(0, SIGMA, y.shape)
        return y.T

    return read, ids, q


def bank(random, count):
    patterns = np.zeros((count, 6, 5), dtype=int)
    for x in patterns:
        n = int(random.choice([2, 3, 4, 5, 6, 7, 8, 8, 8]))
        while True:
            slots = random.choice(30, n, replace=False)
            if np.bincount(slots // 5).max() <= 2:
                break
        x.flat[slots] = random.choice([-1, 1], n)
    return patterns


def indicator(patterns):
    flat = np.asarray(patterns).reshape(-1, 30)
    return np.concatenate((flat > 0, flat < 0), axis=1).astype(float)


def norm(train, x):
    return (x - train.mean(0))/np.maximum(.022, train.std(0))


def kernel(u, v, kind):
    similarity = (u @ v.T)/u.shape[1]
    if kind == "linear":
        return 1 + similarity
    if kind == "cubic":
        return (1 + similarity*.42)**3
    dist = np.maximum(0, (u*u).mean(1)[:, None] + (v*v).mean(1)[None, :]
                      - 2*similarity)
    if kind == "local":
        return np.exp(-dist/.18) + .05
    return np.exp(-dist/1.5) + .1


def fit(train, target, external=False):
    # Fixed normalisation for the diagonal deletion formula.
    z = norm(train, train)
    y = target if external else target - target.mean(0)
    candidates = []
    for kind, penalty in MODELS:
        inv = np.linalg.inv(kernel(z, z, kind) + penalty*np.eye(len(z)))
        diag = np.diag(inv)
        if external:
            prediction = np.clip(y - (inv @ y)/diag, 0, 1)
            err = np.abs(prediction-y)
            loss = err.mean() + .12*np.sqrt(np.mean(err**2)) + .003*z.shape[1]
        else:
            err = (inv @ y)/diag[:, None]
            noise = np.sum((inv/diag[:, None])**2)*target.shape[1]*SIGMA**2
            loss = np.sqrt(max(0, (err**2).sum()-noise)/max((y**2).sum(), 1.e-6))
        candidates.append((float(loss), kind, penalty, err))
    return min(candidates, key=lambda x: x[0])


def predict(train, target, test, model, external=False):
    _, kind, penalty, _ = model
    z = norm(train, train)
    k = kernel(z, z, kind) + penalty*np.eye(len(z))
    mu = 0 if external else target.mean(0)
    estimate = mu + kernel(norm(train, test), z, kind) @ np.linalg.solve(k, target-mu)
    return np.clip(estimate, 0, 1) if external else estimate


def pattern(direction):
    both = direction.reshape(2, 6, 5)
    best = both.max(axis=0)
    sign = np.where(both[0] >= both[1], 1, -1)
    available = [(float(best[t, i]), t, int(i)) for t in range(6)
                 for i in np.argsort(-best[t])[:2] if best[t, i] > 0]
    x = np.zeros((6, 5), dtype=int)
    for _, t, i in sorted(available, reverse=True)[:8]:
        x[t, i] = sign[t, i]
    return x


def design(method, initial, panel, measure):
    # No external targets, receiver constants or object identifiers enter here.
    random = np.random.default_rng(945)
    library = bank(random, 2048) if method == "library" else None
    programs = [DIRECT]
    z = initial.mean(1, keepdims=True)
    for j in range(4):
        model = fit(z, panel)
        if j == 3 or model[0] < .066 or method == "legacy":
            return np.array(programs), z, model
        err = model[3][:, 1:] - model[3][:, [0]]
        if method == "random":
            x = bank(random, 1)[0]
        elif method == "singles":
            x = PROBES[1 + np.argmax((err**2).sum(axis=0))]
        else:
            if method == "library":
                candidates = library
            else:
                axes = np.linalg.eigh(err.T @ err)[1][:, -4:]
                candidates = np.array([pattern(g) for g in np.c_[axes, -axes].T])
            energy = ((indicator(candidates) @ err.T)**2).sum(1)
            x = candidates[np.argmax(energy)]
        programs.append(x)
        z = np.column_stack((z, measure(x, j)))


def withheld(seed, body, designs):
    random = np.random.default_rng([8713, seed, 2, body])
    exclude = {encode(x) for seq, _, _ in designs.values() for x in seq}
    target = []
    while len(target) < 32:
        x = bank(random, 1)[0]
        if encode(x) not in exclude:
            target.append(x)
            exclude.add(encode(x))
    return np.array(target)


def response(panel, patterns):
    return panel[:, [0]] + (panel[:, 1:] - panel[:, [0]]) @ indicator(patterns).T


def action_test(designs, read, panel, seed, body):
    patterns = withheld(seed, body, designs)
    baseline = response(panel, patterns).mean(0)
    predictions = {}
    observed = {}
    for method, (seq, train, model) in designs.items():
        z = read(seq, slice(64, None), 801)
        observed[method] = z
        estimates = predict(train, panel, z[32:], model)
        predictions[method] = response(estimates, patterns)
    targets = read(patterns, slice(96, None), 834)
    scale = np.linalg.norm(targets - baseline)
    scores = {name: np.linalg.norm(targets-pred)/scale for name,pred in predictions.items()}
    return observed, scores


def audit(design_data, test, labels):
    train = design_data[1]
    model = fit(train, labels[:64], external=True)
    estimates = predict(train, labels[:64], test, model, external=True)
    audit_errors = abs(estimates[:32] - labels[64:96])
    passed = audit_errors.mean() <= .065 and (audit_errors > .15).sum() <= 2
    return bool(passed), np.mean(abs(estimates[32:] - labels[96:]))


def check_trim(entry, design_data, initial, panel):
    seq = design_data[0]
    require(len(seq) == 2 and encode(seq[1]) == entry["raw"], "raw program", entry["seed"])
    u = np.log(60/.01)
    n = len(panel)
    threshold = 2*SIGMA**2*(n+2*np.sqrt(n*u)+2*u)
    keep = ((panel[:, 1:] - panel[:, [0]])**2).sum(0) > threshold
    active = np.where(seq[1].ravel() < 0, keep[30:], keep[:30])
    reduced = seq[1].ravel()*active
    design_matrix = np.column_stack((np.ones(n), initial.mean(1)))
    residual = panel[:, 1:] - design_matrix @ np.linalg.lstsq(
        design_matrix, panel[:, 1:], rcond=None)[0]
    simple = PROBES[1 + np.argmax(residual.var(0))]
    require(encode(reduced) == entry["reduced"] and encode(simple) == entry["single"],
            "trim or simple control", entry["seed"])


def run():
    data = [json.loads(s) for s in (ROOT / "receivers.jsonl").read_text().splitlines()]
    with (ROOT / "scores.csv").open(newline="", encoding="utf-8") as f:
        scores = {(int(r["seed"]), int(r["body"]), r["mode"], r["method"]):r
                  for r in csv.DictReader(f)}
    require(len(data) == 88 and len(scores) == 168, "incomplete inputs")
    errors = []
    actual = {}
    for entry in data:
        seed, body = entry["seed"], entry["body"]
        followup = entry["phase"] == "followup"
        for matched in ((False,) if followup else (False, True)):
            read, ids, labels = scene(entry, matched)
            train = slice(64)
            initial = read(np.stack([DIRECT]*4), train, 764)
            panel = read(PROBES, train, 765)
            methods = ("synthesis",) if followup else METHODS
            designs = {m: design(m, initial, panel,
                                  lambda x, j: read([x], train, 770+j)[:, 0]) for m in methods}
            if not matched:
                check_trim(entry, designs["synthesis"], initial, panel)
            if followup:
                continue
            observed, actions = action_test(designs, read, panel, seed, body)
            for mode in (("matched",) if matched else ("echo", "unrelated")):
                y = labels if mode != "unrelated" else np.array([rng(2, seed, i).random() for i in ids])
                for method in (methods if mode == "echo" else ("synthesis",)):
                    key = (seed, body, mode, method)
                    ref = scores[key]
                    seq = designs[method][0]
                    require("/".join(encode(x) for x in seq) == ref["programs"], "switches", key)
                    passed, mae = audit(designs[method], observed[method], y)
                    require(int(passed) == int(ref["gate"]), "audit", key)
                    discrepancy = max(abs(mae-float(ref["mae"])), abs(actions[method]-float(ref["nrmse"])))
                    require(discrepancy < 1.e-8, "score", key, discrepancy)
                    errors.append(discrepancy)
                    actual[key] = (actions[method], mae)
    require(set(actual) == set(scores), "incomplete replay")
    print("Programs and trims verified on 88 receivers.")
    print("Scores and audit decisions verified:", len(actual))
    print("Max. absolute score discrepancy:", f"{max(errors):.3g}")
    # Recreate the paired bootstrap. Both bodies of each seed remain together.
    seeds = [r["seed"] for r in data if r["phase"] == "main" and r["body"] == 0]
    x = np.array([[np.mean([actual[s,b,"echo",m][0] for b in (0, 1)]) for s in seeds]
                  for m in METHODS])
    gen = np.random.default_rng(1285)
    # The acoustic family used the third block in the original random stream.
    draws = gen.integers(12, size=(3, 20_000, 12))[-1]
    means = x[:, draws].mean(2)
    bootstrap = means[:-1].min(0) - means[-1]
    gain = 1 - x[-1].mean()/x[:-1].mean(1).min()
    print(f"Mean NRMSE reduction vs best control: {gain:.4%}")
    print("Paired percentile interval for absolute reduction:", np.quantile(bootstrap, [.025, .975]))


if __name__ == "__main__":
    run()

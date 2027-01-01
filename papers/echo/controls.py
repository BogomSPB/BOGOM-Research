"""Synthetic extensions. Run with python3 -IB controls.py and NumPy."""
import csv
import itertools
import json
from fractions import Fraction as Q
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import replay as sim
import numpy as np
if not __debug__:
    raise RuntimeError("Run without -O")

CHOICES = np.array(list(itertools.product([-1, 0, 1], repeat=8)))
METHODS = ("singles", "library", "synthesis")
REPEATS = 8


def receivers(start, count):
    for seed in range(start, start + count):
        for body in (0, 1):
            d, g, rho, b = sim.receiver(seed, body)
            yield dict(seed=seed, body=body, delays=d.tolist(), gain=g.tolist(),
                       rho=rho, offset=b)


def slots(r):
    return [t*5 + r['delays'].index(5-2*k-t) for k in range(3) for t in range(5-2*k)]


def effect(r):
    # All gains have power-of-two denominators. Compare the three path sums
    # as integer numerators under one denominator, not as rounded readings.
    gain = [Q(v) for v in r['gain']]
    denom = max(v.denominator for v in gain)
    active = slots(r)
    g = [int(gain[i % 5] * denom) for i in active]

    def key(x):
        terms = [v * int(x.flat[i]) for i, v in zip(active, g)]
        return sum(terms[:5]), sum(terms[5:8]), terms[8]
    return key


def one_shot(r):
    # Only this control uses the disclosed receiver constants for selection.
    loc = slots(r)[:8]
    gain = np.array([r['gain'][k % 5] for k in loc])
    beta = r['rho'] * (CHOICES[:, 5:] @ gain[5:])
    alpha = CHOICES[:, :5] @ gain[:5] - beta
    eligible = np.flatnonzero(beta > 0)
    bound = (.5 * abs(alpha[eligible]) + 3 * sim.SIGMA / .84) / beta[eligible]
    i = eligible[np.argmin(bound)]
    x = np.zeros(30, int)
    x[loc] = CHOICES[i]
    read, _, q = sim.scene(r, False)
    y = read([x.reshape(6, 5)], slice(64, None), 801)[:, 0]
    P = ((y - r["offset"]) / 2.4 - .675 * alpha[i]) / beta[i]
    error = abs(np.clip((P - .50) / .35, 0, 1) - q[64:])
    ok = error[:32].mean() <= .065 and (error[:32] > .15).sum() <= 2
    return ok, error[32:].mean(), bound.min()


def features(z):
    a, b = z.T
    return np.column_stack((np.ones(len(z)), a, b, a*a, a*b, b*b))


def scoring(read, panel, actions):
    target = read(actions, slice(96, None), 834)
    additive = sim.response(panel, actions)
    scale = np.linalg.norm(target - additive.mean(0))
    coeff = actions.reshape(-1, 30).T
    odd = (panel[:, 1:31] - panel[:, 31:]) / 2
    symmetric = panel.mean() + odd @ coeff

    def score(train, seq, full=True):
        test = read(seq, slice(64, None), 801)[32:]

        def quadratic(y):
            return features(test) @ np.linalg.lstsq(features(train), y, rcond=None)[0]

        def loss(y):
            return np.linalg.norm(y - target) / scale

        both = loss(quadratic(symmetric))
        if not full:
            return both
        pred = sim.predict(train, panel, test, sim.fit(train, panel))
        original = sim.response(pred, actions)
        symmetry = panel.mean() + (pred[:, 1:31] - pred[:, 31:]) @ coeff / 2
        return [loss(original), loss(quadratic(additive)), loss(symmetry), both]
    return score


def setup(r):
    read, _, _ = sim.scene(r, False)
    init = read(np.stack([sim.DIRECT]*4), slice(64), 764)
    panel = read(sim.PROBES, slice(64), 765)

    def design(m):
        return sim.design(m, init, panel, lambda x, j: read([x], slice(64), 770+j)[:, 0])
    return read, init, panel, design


def ablation(r, reference):
    read, _, panel, design = setup(r)
    plans = {m: design(m) for m in sim.METHODS}
    actions = sim.withheld(r['seed'], r['body'], plans)
    key = effect(r)
    selected = {key(x) for seq, _, _ in plans.values() for x in seq}
    keys = list(map(key, actions))
    counts = [keys.count((0, 0, 0)), len(set(keys)), sum(k in selected for k in keys)]
    score = scoring(read, panel, actions)
    results = []
    for m in METHODS:
        seq, train, _ = plans[m]
        assert len(seq) == 2
        row = score(train, seq)
        if reference:
            stored = reference[r['seed'], r['body'], m]
            assert stored['programs'] == '/'.join(map(sim.encode, seq))
            assert abs(float(stored['nrmse']) - row[0]) < 1e-8
        results.append(row)
    return results, counts


def distinct_panel(r):
    # Equal two-shot budget. Use a fresh bank for every receiver and repeat.
    read, init, panel, design = setup(r)
    fixed = [design(m)[0][1] for m in ("singles", "synthesis")]
    residual = sim.fit(init.mean(1, keepdims=True), panel)[3]
    err = residual[:, 1:] - residual[:, [0]]
    candidates = []
    for j in range(REPEATS):
        bank = sim.bank(sim.rng(9401, r['seed'], r['body'], j), 2048)
        best = np.argmax(((sim.indicator(bank) @ err.T)**2).sum(1))
        candidates.extend([bank[0], bank[best]])
    probes = fixed + candidates
    # Scoring only. Never pass the retained actions or their keys to a selector.
    key = effect(r)
    excluded = set(map(key, list(sim.PROBES) + probes))
    assert (0, 0, 0) in excluded
    draws = sim.rng(9402, r['seed'], r['body'])
    actions = []
    while len(actions) < 32:
        x = sim.bank(draws, 1)[0]
        if key(x) not in excluded:
            actions.append(x)
            excluded.add(key(x))
    keys = set(map(key, actions))
    assert len(keys) == 32 and (0, 0, 0) not in keys
    assert keys.isdisjoint(map(key, list(sim.PROBES) + probes))
    score = scoring(read, panel, np.stack(actions))
    results = []
    for x in probes:
        train = np.column_stack((init.mean(1), read([x], slice(64), 770)[:, 0]))
        results.append(score(train, [sim.DIRECT, x], False))
    return results


def display(values):
    return " ".join(f"{v:.6f}" for v in values)


def main():
    with (ROOT / 'scores.csv').open(encoding='ascii', newline='') as f:
        ref = {(int(s['seed']), int(s['body']), s['method']): s
               for s in csv.DictReader(f) if s['mode'] == 'echo'}
    data = [json.loads(s) for s in (ROOT / 'receivers.jsonl').read_text().splitlines()]
    main_set, follow = [[r for r in data if r['phase'] == k] for k in ('main', 'followup')]
    fresh, distinct = list(receivers(71235001, 32)), list(receivers(81235001, 12))
    assert len({(r['seed'], r['body']) for r in data + fresh + distinct}) == 176
    print("known one shot | passed, mean MAE, max MAE, max conditional bound at 3 sigma")
    expected = {'main': .006957, 'followup': .007312, 'fresh': .006583}
    for title, group in [('main', main_set), ('followup', follow), ('fresh', fresh)]:
        passed, mae, bound = np.array([one_shot(r) for r in group]).T
        assert passed.all() and abs(mae.mean() - expected[title]) < 1.e-6
        print(title, f"{int(passed.sum())}/{len(group)}", display([mae.mean(), mae.max(), bound.max()]))
    # Separate exact counterexample to extrapolation beyond the listed receivers.
    toy = dict(delays=[5, 1, 2, 3, 4], gain=[117/128, 9/8, 1, 1, 1])
    c0, c1, c2 = effect(toy)(sim.I[0] + sim.I[11])
    assert c2 == 0 and c0 == Q(13, 16)*c1 != 0
    print("outside archive | exact one-shot example OK")
    random = {s['programs'].split('/')[1] for (_, _, m), s in ref.items() if m == 'random'}
    bank = sim.bank(np.random.default_rng(945), 2048)
    assert len(random) == 1 and len(set(map(sim.encode, bank))) == 2034
    print("fixed seed 945 | random second codes 1/24 | library distinct 2034/2048")
    print("mean NRMSE | original, quadratic, polarity, both")
    for label, group, scores in [('main', main_set, ref), ('fresh', fresh, None)]:
        rows, totals = zip(*(ablation(r, scores) for r in group))
        if scores:
            assert np.sum(totals, axis=0).tolist() == [124, 604, 30]
            print("768 actions | zero 124 | within-receiver distinct sum 604 | selected match 30")
        a = np.array(rows)
        target = ([[.079354, .064940, .046346, .044737],
                   [.076281, .062280, .042038, .041040],
                   [.075830, .061778, .042011, .039919]] if scores else
                  [[.077152, .065314, .046437, .045522],
                   [.074804, .063173, .042521, .042296],
                   [.074555, .062408, .042562, .041416]])
        assert np.max(abs(a.mean(0) - target)) < 1.e-6
        for name, row in zip(METHODS, a.mean(0)):
            print(label, name, display(row))
        for i, j in [(1, 0), (3, 0), (3, 3)]:
            gap = a[:, 0, i] - a[:, 2, j]
            print(f"singles[{i}] vs synthesis[{j}] | wins {(gap<0).sum()}/{len(gap)} "
                  f"| paired wins {(gap.reshape(-1,2).mean(1)<0).sum()}/{len(gap)//2}")
        if scores:
            assert (a[:, 0, 1] < a[:, 2, 0]).sum() == 20
        else:
            assert (a[:, 0, 3] < a[:, 2, 0]).all()
            assert (a[:, 0, 3] < a[:, 2, 3]).sum() == 7
    print("distinct nonzero effects | 24 receivers x 32 actions | 8 bank draws per receiver")
    values = np.array([distinct_panel(r) for r in distinct])
    summary = [*values[:, :2].mean(0), values[:, 2::2].mean(), values[:, 3::2].mean()]
    assert np.max(abs(np.array(summary) - [.041770, .039613, .299687, .038719])) < 1.e-6
    assert (values[:, 3::2].mean(1) < values[:, 1]).sum() == 10
    print("means | singles, synthesis", display(values[:, :2].mean(0)))
    for j, method in enumerate(['random', 'library']):
        v = values[:, 2+j::2]
        print(method, "means by repeat", display(v.mean(0)))
        print(method, "grand mean", display([v.mean()]), "receiver means below synthesis",
              int((v.mean(1) < values[:, 1]).sum()), "/ 24")
    print("OK")


if __name__ == "__main__":
    main()

"""Additional synthetic controls. Run with python3 -IB controls.py and NumPy."""
import os
from fractions import Fraction as Q
from pathlib import Path
import sys
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay
import verify


def response_controls(w):
    seed = 510000 + w
    x, z, read = replay.world(seed)
    y = read(np.zeros_like(x))

    def probe(d, start):
        h = np.zeros_like(y)
        h[start:start+len(d)] = d
        return read(h)[start:start+len(d)]

    state, _, f, (d, v) = replay.search(y, probe)
    test = np.random.default_rng([51199, seed, 111]).uniform(-.65, .65, (4, 80, 8))
    truth = np.stack([read(t)[16:] - y[16:] for t in test])
    fitted = np.stack([f(state + t[16:]) - f(state) for t in test])
    zero = np.stack([f(t[16:]) - f(np.zeros_like(state)) for t in test])
    # Eight independent input directions in the recorded first round.
    A = np.linalg.solve(d[:8], v[:8] - y[:8]).T
    # Alternative using known off-diagonal ratio. Two new dense probes on object 0.
    a = np.full((1, 8), .5)
    b = .1 * np.arange(1, 9)[None, :]
    gain = (probe(a, 0) - y[0]) / (.5 * 1.24)
    nxt = np.rint(((probe(b, 0) - y[0]) / gain - b) / .024).astype(int).ravel() - 1
    assert np.array_equal(nxt, np.argmax(A - np.diag(np.diag(A)), axis=1))
    A2 = gain.T * (np.eye(8) + .24 * np.eye(8)[nxt])
    forecasts = [fitted, zero, test[:, 16:] @ A.T, test[:, 16:] @ A2.T]
    errors = [np.max(abs(p - truth)) for p in forecasts]
    assert truth.size == 2048 and max(errors) < 1e-11
    return x, z, errors


def signs(ticks, plus):
    """Emit immutable predictions for one case, a growing prefix and the full batch."""
    batch = np.array(verify.infer(ticks, plus)[-1]).T[16:]
    single, prefix = [], []
    for j in range(16, 80):
        for selected, out in [(ticks[:16] + [ticks[j]], single), (ticks[:j+1], prefix)]:
            out.append([col[-1] for col in verify.infer(selected, plus)[-1]])
    predictions = np.stack([single, prefix, batch])
    for early, later in zip(predictions, predictions[1:]):
        assert np.all((early == 0) | (early == later))
    return predictions


def witnesses(ticks, plus):
    """After rounding, exhibit interior points of two intervals of feasible weights."""
    rho = Q(437, 1000)
    for t in (402, 403, 573, 574):
        weights = [Q(i, 1000) for i in [656, 376, 414, 701, 450, 702, t, 531]]
        X = {}
        for j, row in enumerate(ticks):
            r = [Q(i, verify.N) for i in row]
            for i, u in enumerate(weights):
                v = u * r[plus[i]] + (1 - u) * r[plus.index(i)]
                X[j, i] = (rho * v - r[i]) / (1 - rho)
        slack = min(min(abs(e) - Q('.06'), (Q('.78') if j < 16 else 1) - abs(e))
                    for (j, _), e in X.items())
        assert slack > Q('.0039269')
        print(f"world 5 | w[6] {t/1000:.3f} | x[49,6] {float(X[49,6]):+.9f} "
              f"| min slack {float(slack):.9f}")


def change_weight(x, z, plus, batch):
    """Stress test only. Use simulator truth to construct a different explanation."""
    C = np.linalg.lstsq(z, x, rcond=None)[0].T
    assert np.max(abs(z @ C.T - x)) < 1e-11
    lam = -C[0, 0] - 1
    j, i = 19, 3  # world 0, test object 3
    old_weight = C[i, plus[i]] / lam
    v = .28 * z[j, plus[i]] + .72 * z[j, plus.index(i)]
    changed = -(1 + lam) * z[j, i] + lam * v
    assert .06 < x[j, i] < 1 and -1 < changed < -.06 and batch[j-16, i] == 1
    print(f"world 0 | test 3 axis 3 | w {old_weight:.8f} -> 0.28 "
          f"| x {x[j,i]:+.8f} -> {changed:+.8f} | batch sign +1")


def adversary():
    # D = I, ordered ring, rho = 1/2. Same z in both worlds for all 80 objects.
    def states(weight):
        result = []
        for j in range(80):
            r = Q(300 + j, 1000)
            z = [r, 0, -r, 0] * 2
            x = [-2*z[i] + weight*z[(i+1) % 8] + (1-weight)*z[i-1] for i in range(8)]
            assert all(Q('.06') < abs(e) < Q('.78') for e in x)
            if j >= 16:
                result.extend(x)
        return result

    a, b = states(Q('.28')), states(Q('.72'))
    count = sum(u*v < 0 for u, v in zip(a, b, strict=True))
    assert count == 256 and len(a) == 512
    print(f"shared weights within each world | opposite test signs {count}/512")


def main():
    errors = []
    counts = np.zeros(3, dtype=int)
    max_rounding = 0.
    for w, block in enumerate(verify.rows("readings.csv", 80)):
        _, ticks, plus = verify.transform(block)
        pred = signs(ticks, plus)
        # Truth enters scoring and the separate counterexample only after inference.
        x, z, err = response_controls(w)
        max_rounding = max(max_rounding, np.max(abs(z - np.array(ticks) / verify.N)))
        assert (pred * x[16:] >= 0).all()
        counts += np.count_nonzero(pred, axis=(1, 2))
        errors.append(err)
        if w == 0:
            change_weight(x, z, plus, pred[-1])
        if w == 5:
            witnesses(ticks, plus)
    assert counts.tolist() == [16299, 16364, 16383]
    assert max_rounding < 1.e-8
    print("issued/16384 | 16+1, prefix, batch", *counts, "| errors 0")
    print("max |z-center| < 1e-8 on generator")
    print("max abs errors on 65536 components | original, zero, direct 8, direct 2")
    print(" ".join(f"{e:.3g}" for e in np.max(errors, axis=0)))
    adversary()
    print("OK")


if __name__ == "__main__":
    main()

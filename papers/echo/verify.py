"""Audit the exact acoustic certificates and summarise the supplied rows.
Only the Python standard library is needed. See README.md and the paper.
"""
import csv
from fractions import Fraction as Q
import itertools
import json
import math
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent
DIRECT = "+" + "0"*29
X = {"0": 0, "+": 1, "-": -1}
METHODS = ("legacy", "singles", "random", "library", "synthesis")
INTERVAL = (-Q(7, 17), Q(7, 10))


def check(ok, *why):
    if not ok:
        raise ValueError(why)


def program(s):
    check(len(s) == 30 and set(s) <= X.keys(), "invalid switch", s)
    v = [X[i] for i in s]
    check(sum(map(abs, v)) <= 8 and
          all(sum(map(abs, v[i:i+5])) <= 2 for i in range(0, 30, 5)), "budget", s)
    return v


def paths(receiver):
    # For each reflection order, give the switch positions arriving at t=5.
    return [[5*(5 - d - 2*m) + j for j, d in enumerate(receiver["delays"])
             if d + 2*m <= 5] for m in range(3)]


def coefficients(receiver, s):
    v = program(s)
    h = [Q(x) for x in receiver["gain"]]
    return tuple(sum((v[i]*h[i % 5] for i in block), Q(0)) for block in paths(receiver))


def certify(receiver):
    # Exact comparisons on stored binary64 numbers, with arithmetic over Q.
    d = receiver["delays"]
    check(d[0] == 5 and sorted(d) == [1, 2, 3, 4, 5], "delay assignment")
    h = [Q(x) for x in receiver["gain"]]
    rho = Q(receiver["rho"])
    check(len(h) == 5 and h[0] > 0 and all(h) and 0 < rho < 1, "receiver")
    slots = paths(receiver)
    check(list(map(len, slots)) == [5, 3, 1], "path counts")

    def options(block):
        values = {Q(0)}
        for i in block:
            values = {a + s*h[i % 5] for a in values for s in (-1, 0, 1)}
        return values

    # A superset of every allowed program, even ignoring simultaneous limits.
    # A single measurement determining P would need c2=0 and c0=rho*c1 != 0.
    c0_values = options(slots[0])
    check(not any(rho*x in c0_values for x in options(slots[1]) if x),
          "lower bound inconclusive", receiver["seed"])
    check(coefficients(receiver, DIRECT) == (h[0], 0, 0), "reference")
    raw = program(receiver["raw"])
    reduced = program(receiver["reduced"])
    live = set(itertools.chain(*slots))
    check(reduced == [x if i in live else 0 for i, x in enumerate(raw)], "trim")
    check(sum(map(abs, program(receiver["single"]))) == 1, "single")
    scores = {}
    for kind in ("raw", "reduced", "single"):
        c0, c1, c2 = coefficients(receiver, receiver[kind])
        # Exact endpoint test on the affine slope divided by rho.
        slopes = [c1 + 2*c2*rho*r for r in INTERVAL]
        check(slopes[0]*slopes[1] > 0, "monotonicity inconclusive", kind)
        low = min(map(abs, slopes))
        da = max(abs(c0 - rho*c1 + c2*rho*rho*(1-(1+r)**2)) for r in INTERVAL)
        scores[kind] = (low, (1+da/h[0])/(Q(12, 5)*Q(7, 20)*rho*low))
    check(scores["raw"] == scores["reduced"], "inconsistent trim")
    return scores


def demo(data):
    e = json.loads((ROOT / "example.json").read_text())
    row = data[e["seed"], e["body"]]
    for k in ("gain", "offset", "rho", "delays"):
        check(e[k] == row[k], "example", k)
    check(e["scale"] == 2.4 and 0.5 <= e["A"] <= 0.85, "example scale")
    for x, s in zip(e["programs"], (DIRECT, row["raw"]), strict=True):
        check([v for t in x for v in t] == program(s), "example switches")
    co = coefficients(row, row["raw"])
    check(all(abs(float(c)-d) < 1e-14 for c,d in zip(co, e["coefficients"], strict=True)),
          "example coefficients")
    A = e["A"]
    check(len(e["pair"]) == 2 and abs(abs(e["pair"][0]["q"]-e["pair"][1]["q"]) - 0.5) < 1e-14, "pair")
    for item in e["pair"]:
        p = item["P"]
        check(abs(0.5+0.35*item["q"]-p) < 1e-14, "q")
        for field, s in (("direct", DIRECT), ("composite", row["raw"])):
            z = row["rho"]*(p/A - 1)
            y = row["offset"] + 2.4*A*sum(float(c)*z**i
                                         for i,c in enumerate(coefficients(row, s)))
            check(abs(y-item[field]) < 1e-14, "example readout", field)
        print("example q={q:.6f}  direct={direct:.6f}  composite={composite:.6f}".format(**item))


def report(data):
    # The following aggregates check deposited scores, not the underlying simulation.
    with (ROOT / "scores.csv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    main = {k for k, r in data.items() if r["phase"] == "main"}
    groups = [("echo", m) for m in METHODS] + [("matched", "synthesis"),
                                               ("unrelated", "synthesis")]
    seen = set()
    for r in rows:
        key = (int(r["seed"]), int(r["body"]))
        group = (r["mode"], r["method"])
        check(key in main and group in groups and (key, group) not in seen, "scope")
        seen.add((key, group))
        shots = r["programs"].split("/")
        check(shots[0] == DIRECT and 1 <= int(r["reads"]) == len(shots) <= 4, "shots")
        check(sum(sum(map(abs, program(s))) for s in shots) == int(r["pulses"]), "pulses")
        if group[0] != "matched" and group[1] == "synthesis":
            check(shots == [DIRECT, data[key]["raw"]], "synthesis plan")
        check(r["gate"] in ("0", "1") and 0 <= float(r["mae"]) <= 1
              and 0 <= float(r["nrmse"]) < math.inf, "metrics")
    check(len(rows) == len(main)*len(groups), "missing scores")
    print("mode       method     shots pulses meanNRMSE medNRMSE meanMAE   passed")
    for mode, name in groups:
        batch = [r for r in rows if r["mode"] == mode and r["method"] == name]
        def avg(field):
            return mean(float(r[field]) for r in batch)
        err = median(float(r["nrmse"]) for r in batch)
        print(f"{mode:10} {name:10} {avg('reads'):5.2f} {avg('pulses'):6.2f} "
              f"{avg('nrmse'):9.5f} {err:8.5f} {avg('mae'):8.6f} "
              f"{sum(int(r['gate']) for r in batch):5d}")


def main():
    rows = [json.loads(s) for s in (ROOT / "receivers.jsonl").read_text().splitlines()]
    data = {(r["seed"], r["body"]): r for r in rows}
    check(len(data) == len(rows) == 88, "configurations")
    for phase, count in (("main", 24), ("followup", 64)):
        block = [r for r in rows if r["phase"] == phase]
        seeds = {r["seed"] for r in block}
        check(len(block) == count and len(seeds) == count//2 and
              all(data[s,b]["phase"] == phase for s in seeds for b in (0, 1)), "pairs")
        cert = [certify(r) for r in block]
        raw, short = [sum(sum(map(abs, program(r[k]))) for r in block)
                      for k in ("raw", "reduced")]
        slope = min(s["raw"][0] for s in cert)
        bound = max(s["raw"][1] for s in cert)
        print(f"{phase} | one-shot candidates 0 | pairs verified {len(cert)}/{count} "
              f"| extra pulses {raw} -> {short} | min scaled slope {float(slope):.8f}"
              f" | max sensitivity bound {float(bound):.8f}")
    demo(data)
    report(data)


if __name__ == "__main__":
    main()

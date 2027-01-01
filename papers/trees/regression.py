"""Regression cases for the certificate constructor and verifier, Python 3.10+."""
from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")
spec = spec_from_file_location("construct", Path(__file__).with_name("construct.py"))
trees = module_from_spec(spec)
spec.loader.exec_module(trees)


def chains():
    # Fixed problem size, no changes to the interpreter recursion setting.
    limit = sys.getrecursionlimit()
    n = 1001
    ops = [(0, {(): n-1}), (1, {(i,): max(i-1, 0) for i in range(n)})]
    for labels in (list(range(n)), [int(i == 1) for i in range(n)]):
        h = len(set(labels))
        c = trees.build(labels, ops)
        assert len(c['contexts']) == n-h+1
        assert trees.validate(labels, ops, c) == 1
        assert sys.getrecursionlimit() == limit
        print("unary", n, "labels", h, "contexts", len(c['contexts']),
              "cells", len(c['cells']), "pruned", len(c['pruned']))
        del c


def corruption():
    labels, ops = trees.extremal(5, 2, 2)
    valid = trees.build(labels, ops)
    assert trees.validate(labels, ops, valid) == 44
    assert valid["frame_maxima"] == [4, 8, 16]
    assert len(valid["cells"]) == 13 and len(valid["pruned"]) == 12
    assert len(valid["balanced"]) == 12

    def reject(c):
        try:
            trees.validate(labels, ops, c)
        except (AssertionError, ValueError):
            return
        raise AssertionError("corrupt certificate accepted")

    cases = [[], [4, 8], [4, 8, 16, 0], [1, 8, 16], [8, 4, 16],
             [4, 8, -1], [4.0, 8, 16], [True, 8, 16], [4, 8, 17]]
    for bad in cases:
        reject(dict(valid, frame_maxima=bad))
    c = deepcopy(valid)
    del c["frame_maxima"]
    reject(c)
    c = deepcopy(valid)
    c["weights"][4] = (16, 29)
    reject(c)
    c = deepcopy(valid)
    c["representatives"][4] = (1, (4, 4))
    reject(c)
    c = deepcopy(valid)
    c["contexts"][2] = c["contexts"][2][:1] + c["contexts"][3]
    reject(c)
    c = deepcopy(valid)
    c["contexts"][1] = ((2, (None, None)),)
    reject(c)
    c = deepcopy(valid)
    c["labels"][1] = (0,)*5
    reject(c)
    for key in ("cells", "balanced", "pruned"):
        reject(dict(valid, **{key: valid[key][:-1]}))
    print("rejected corrupt certificates", len(cases)+9)

    try:
        trees.build([float("nan"), 1], [(0, {(): 0}), (0, {(): 1})])
    except ValueError:
        print("nonreflexive label rejected")
    else:
        raise AssertionError("NaN accepted")


if __name__ == "__main__":
    corruption()
    chains()
    print("OK")

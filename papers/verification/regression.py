"""Small exact regression tests for the two solvers. Run with python3 -IB."""
import sys
from fractions import Fraction
from math import inf, lcm
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import incremental
import verify


def check(name, costs, edges, finite):
    scale = lcm(*(c.denominator for c in costs))
    prices = [int(c * scale) for c in costs]
    total = sum(prices)
    target = total if finite else inf
    n = len(prices)
    unread = [-1] * n
    # Four separate paths previously mixed infinity with large integers.
    base = verify.layers(edges, prices, 0)[0][0]
    assert verify.root(base, prices, 0, 0)[0] == inf
    tables = verify.layers(edges, prices, 2)
    assert verify.root(tables[0][1], prices, 0, 0)[0] == target
    worlds = verify.Worlds(edges, prices)
    fixed = worlds.static()
    updated = worlds.changing()
    for r in (1, 2):
        cost, first = fixed(r, worlds.full, worlds.all)
        assert cost == updated(r) == target
        if finite and r == 1:
            assert first == (worlds.full,)
    for method in ('filter', 'all', 'floyd'):
        solver = incremental.Solver(iter(costs), edges, 2, method)
        assert solver.n == n and solver.scale == scale
        assert solver.next(unread, 0) == ('inf', ())
        if finite:
            assert solver.next(unread, 1) == (sum(costs), tuple(range(n)))
        else:
            assert solver.next(unread, 1) == ('inf', ())
        # Compare all parity links using the respective doubled-vertex layouts.
        for r, (d, _) in enumerate(solver.tables):
            reference = tables[0][r]
            for i in range(n):
                for j in range(2*n):
                    v = d[i][j]
                    assert (inf if v == solver.big else v) == reference[i][2*(j % n) + j//n]
    print(name, '| scaled sum bits', total.bit_length(), '| one batch',
          'all vertices' if finite else 'impossible', '| OK')


def main():
    triangle = [(0, 1), (0, 2), (1, 2)]
    check('integer triangle', [2**1024, 1, 1], triangle, True)
    # Pairwise coprime exponents imply pairwise coprime denominators.
    check('rational triangle', [Fraction(1, 2**p - 1) for p in (521, 607, 1279)],
          triangle, True)
    check('bipartite path', [2**2048, 1, 1], [(0, 1), (1, 2)], False)
    solver = incremental.Solver(iter([1, 2, 3]), [], 1)
    assert solver.n == 3 and solver.next([-1]*3, 1) == ('inf', ())
    print('one-pass prices | n = 3 | OK')
    # The leaf is forced only for the specified 3-round comparison.
    leaf = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4), (0, 5)]
    worlds = verify.Worlds(leaf, [10]*5 + [1])
    solve = worlds.static()
    for r, cost in enumerate((50, 40, 31, 31), 1):
        value, batches = solve(r, worlds.full, worlds.all)
        assert value == cost
        assert all(b & 32 for b in batches) == (r == 3)
        if r == 3:
            assert batches == (36, 40)
    print('leaf mandatory at horizon 3 only among 1..4 | OK')


if __name__ == '__main__':
    main()

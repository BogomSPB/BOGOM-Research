"""BOGOM Research. Exact integer checks on the two-operation family."""
from functools import lru_cache
from heapq import heappop, heappush
from itertools import combinations, product
from math import inf


def optimum(n, d, leaves):
    """Minimum leaf count or longest path, all reachable pairs of states.

    Item (1, a, b) is a single tree evaluated by the two machines.
    Item (k, a, b) with 2 <= k < d is a forest of k children with
    componentwise minima a,b. The d-th child triggers g or f.
    """
    heap = [(1, 1, 0, 0)]
    costs = [{} for k in range(d)]
    frozen = [{} for k in range(d)]
    costs[1][0, 0] = 1

    def offer(c, k, a, b):
        if c < costs[k].get((a, b), inf):
            costs[k][a, b] = c
            heappush(heap, (c, k, a, b))

    def extend(c, k, a, b, x, y, w):
        cost = c + w if leaves else max(c, w)
        u, v = min(a, x), min(b, y)
        if k + 1 < d:
            offer(cost, k + 1, u, v)
        else:
            cost += int(not leaves)
            offer(cost, 1, min(n - 1, u + 1), min(n - 2, v + 1))
            offer(cost, 1, max(0, u - 1), max(0, v - 1))

    # Each composition is monotone and costs at least either input.
    # Combine two finalized items when the second becomes available.
    while heap:
        c, k, a, b = heappop(heap)
        if (a, b) in frozen[k]:
            continue
        frozen[k][a, b] = c
        for (x, y), w in frozen[1].items():
            extend(c, k, a, b, x, y, w)
        if k == 1:
            for j in range(2, d):
                for (x, y), w in frozen[j].items():
                    extend(c, j, a, b, x, y, w)
    return frozen[1]


def direct(n, d):
    """Slower cross-check. Try every ordered tuple of reachable pairs."""
    dist = {(0, 0): 1}
    while True:
        earlier = dist.copy()
        for children in product(earlier, repeat=d):
            c = sum(earlier[child] for child in children)
            x, y = map(min, zip(*children))
            for pair in ((min(x + 1, n - 1), min(y + 1, n - 2)),
                         (max(x - 1, 0), max(y - 1, 0))):
                dist[pair] = min(dist.get(pair, inf), c)
        if dist == earlier:
            return dist


def certificate(n, d, h):
    """Intern identical rooted terms, then read one test at a time."""
    words = []

    @lru_cache(maxsize=None)
    def term(op, children):
        i = len(words)
        if op == 'a':
            words.append((0, 0, 1, 1, {i}))
            return i
        aa, bb, counts, heights, sets = zip(*(words[v] for v in children))
        if op == 'g':
            a, b = min(n - 1, min(aa) + 1), min(n - 2, min(bb) + 1)
        else:
            a, b = max(0, min(aa) - 1), max(0, min(bb) - 1)
        words.append((a, b, sum(counts), max(heights) + 1, {i}.union(*sets)))
        return i

    reps = [term('a', ())]
    for _ in range(1, n):
        reps.append(term('g', (reps[-1],) * d))
    tests = {}
    for i, t in enumerate(reps):
        for j in range(h - 1, n):
            u = t
            for k in range(j, h - 1, -1):
                u = term('f', (u,) + (reps[k],) * (d - 1))
            a, b, leaves, height, terms = words[u]
            tests[i, j] = min(a, h - 1), min(b, h - 1), leaves, height, len(terms), u
    term.cache_clear()
    return tests


def reduced_table(tests):
    columns = range(1, 5)
    rows = range(5)
    chosen = [(1, 2), (1, 2), (2, 3), (2, 3, 4), (2, 3, 4)]
    values = {(i, j): tests[i, j] for i in rows for j in chosen[i]}
    for i, k in combinations(rows, 2):
        assert any(values[i, j][0] != values[k, j][0]
                   for j in set(chosen[i]).intersection(chosen[k]))
    assert len({v[-1] for v in values.values()}) == len(values) == 12
    assert max(v[2] for v in values.values()) == 44
    assert sum(v[2] for v in values.values()) == 198
    assert sum(v[2] for v in tests.values()) == 344
    fewest = min(sum(r) for r in product(range(5), repeat=5)
                 if sum(2 ** (4 - k) for k in r) <= 16)
    assert fewest == len(values)
    print("Five states | hole E2 E3 E4")
    for i in rows:
        print("t" + str(i), *(values.get((i, j), ('-',))[0] for j in columns))
    print("Cells 20 -> 12 | total leaves 344 -> 198 | largest 44")
    print("Minimum cells for common-column pairwise separation:", fewest)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so checks are enabled.")
    total = cells = rechecks = 0
    print("n d h | minimum leaves | minimum path | distinct subtrees in witness")
    for n in range(2, 17):
        for d in range(2, 7):
            size = optimum(n, d, True)
            depth = optimum(n, d, False)
            assert size.keys() == depth.keys()
            cross = n <= 8 and d <= 4
            if cross:
                assert size == direct(n, d)
            for h in range(2, n + 1):
                diff = [p for p in size if min(p[0], h - 1) != min(p[1], h - 1)]
                leaf = min(size[p] for p in diff)
                path = min(depth[p] for p in diff)
                assert leaf == (d + 1) * d ** (n - 1) - d ** h
                assert path == 2 * n - h
                tests = certificate(n, d, h)
                assert len(tests) == n * (n - h + 1)
                assert len({tuple(tests[i, j][0] for j in range(h - 1, n))
                            for i in range(n)}) == n
                assert [ij for ij, row in tests.items() if row[0] != row[1]] == [(n - 1, n - 1)]
                witness = tests[n - 1, n - 1][2:5]
                assert witness == (leaf, path, path)
                assert tuple(max(t[k] for t in tests.values()) for k in range(2, 5)) == witness
                if (n, d, h) in [(2, 2, 2), (4, 2, 2), (5, 2, 2), (5, 3, 3),
                                  (5, 3, 5), (10, 2, 2), (16, 6, 2)]:
                    print(n, d, h, "|", leaf, "|", path, "|", witness[2])
                if (n, d, h) == (5, 2, 2):
                    sample = tests
                total += 1
                cells += len(tests)
                rechecks += cross
    assert (total, cells, rechecks) == (600, 42500, 84)
    print("Parameter triples:", total, "| cells:", cells, "| also checked by tuple enumeration:", rechecks)
    reduced_table(sample)
    print("OK")


if __name__ == "__main__":
    main()

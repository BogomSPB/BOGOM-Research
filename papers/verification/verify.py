"""Exact checks for batched binary verification. Python 3.9+, standard library.

Table search and world enumeration have separate recurrences. Prices are
positive integers in a common unit. No data downloads or file access.
"""
from functools import lru_cache
from itertools import combinations
from math import inf
from random import Random


def require(condition, details):
    if not condition:
        raise AssertionError(details)


def charge(price, continuation):
    """Keep infinity out of arithmetic, even for arbitrarily large integer prices."""
    return inf if continuation == inf else price + continuation


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def fee(mask, prices):
    return sum(prices[i] for i in bits(mask))


def subsets(mask):
    original = mask
    while mask:
        yield mask
        mask = (mask - 1) & original  # nonempty subsets only


def lift(previous, threshold):
    """Vertex i, parity a is coded as 2*i+a. Endpoints are free."""
    n2 = len(previous[0])
    return [[0 if previous[u // 2][v ^ (u & 1)] <= threshold else inf
             for v in range(n2)] for u in range(n2)]


def layers(edges, prices, rounds):
    """D[r][i][2*j+p] is the minimum budget for the parity link (i,j,p)."""
    n = len(prices)
    require(n and all(type(c) is int and c > 0 for c in prices), prices)
    base = [[inf] * (2 * n) for _ in prices]
    for i in range(n):
        base[i][2 * i] = 0
    for i, j in edges:
        require(0 <= i < n and 0 <= j < n and i != j, (i, j))
        base[i][2 * j + 1] = base[j][2 * i + 1] = 0
    values, cutoffs = [base], [None]
    for _ in range(rounds):
        prev = values[-1]
        thresholds = sorted({v for row in prev for v in row if v != inf})
        best = [[inf] * (2 * n) for _ in prices]
        level = [[None] * (2 * n) for _ in prices]
        for h in thresholds:
            dist = lift(prev, h)
            for k, row in enumerate(dist):
                for out in dist:
                    if out[k] == inf:
                        continue
                    extra = out[k] + prices[k // 2]
                    for j, tail in enumerate(row):
                        if tail != inf and extra + tail < out[j]:
                            out[j] = extra + tail
            for i, row in enumerate(best):
                for j, d in enumerate(dist[2 * i]):
                    if d != inf and h + d < row[j]:
                        row[j], level[i][j] = h + d, h
        values.append(best)
        cutoffs.append(level)
    return values, cutoffs


def bit(y, i):
    return (y >> i) & 1


def root(d, prices, seen, y):
    """Find a minimizing root. Caller checks that the history is feasible."""
    choices = [(charge(price, d[i][2 * i + 1]), i, i, 1)
               for i, price in enumerate(prices)]
    for i in bits(seen):
        for j in bits(seen):
            p = 1 ^ bit(y, i) ^ bit(y, j)
            choices.append((d[i][2 * j + p], i, j, p))
    return min(choices)


def subdivision(prev, threshold, i, j, p, prices):
    """Recover one shortest lifted walk, deterministically, using Dijkstra."""
    matrix = lift(prev, threshold)
    start, end = 2 * i, 2 * j + p
    pending = set(range(len(matrix)))
    length, parent = [inf] * len(matrix), {}
    length[start] = 0
    while pending:
        u = min(pending, key=lambda a: (length[a], a))
        require(length[u] != inf, (i, j, p, threshold))
        if u == end:
            break
        pending.remove(u)
        cost = length[u] + (0 if u == start else prices[u // 2])
        for v in pending:
            if matrix[u][v] == 0 and cost < length[v]:
                length[v], parent[v] = cost, u
    path = [end]
    while path[-1] != start:
        path.append(parent[path[-1]])
    path.reverse()
    return tuple((a // 2, b // 2, (a ^ b) & 1) for a, b in zip(path, path[1:]))


def policy_builder(tables, prices):
    """Children are chosen by table entries alone, before seeing any replies."""
    values, levels = tables

    @lru_cache(None)
    def fixed(r, i, j, p):
        if r == 0:
            return (i, j, p), 0, ()
        h = levels[r][i][2 * j + p]
        links = subdivision(values[r - 1], h, i, j, p, prices)
        junctions = 0
        for a, b, _ in links:
            junctions |= (1 << a) | (1 << b)
        return (i, j, p), junctions, tuple(fixed(r - 1, *link) for link in links)

    return fixed


def play(node, seen, y, reports, prices, edges, rounds):
    """The strategy may inspect reports only at paid vertices."""
    paid = 0
    while True:
        (i, j, p), junctions, children = node
        if not children:
            require(p == 1 and ((i, j) in edges or (j, i) in edges), node)
            require(seen & (1 << i) and seen & (1 << j)
                    and bit(y, i) == bit(y, j), (seen, y, node))
            return paid, bit(y, i)
        batch = junctions & ~seen
        rounds -= int(bool(batch))
        require(rounds >= 0, (rounds, batch))
        paid += fee(batch, prices)
        y |= reports & batch
        seen |= batch
        for child in children:
            (a, b, q), _, _ = child
            if bit(y, a) ^ bit(y, b) != q:
                node = child
                break
        else:
            raise AssertionError("no violated child")


class Worlds:
    """Independent oracle. A bit in a set represents one full (truth, vector)."""

    def __init__(self, edges, prices):
        edges = tuple(edges)
        prices = tuple(prices)
        n = len(prices)
        self.full = (1 << n) - 1
        self.worlds = [(truth, y) for truth in (0, 1) for y in range(1 << n)
                       if all(bit(y, a) == truth or bit(y, b) == truth
                              for a, b in edges)]
        self.all = (1 << len(self.worlds)) - 1
        self.truth = [sum(1 << k for k, (t, _) in enumerate(self.worlds) if t == b)
                      for b in (0, 1)]
        self.fees, self.groups = {}, {}
        for batch in range(self.full + 1):
            self.fees[batch] = fee(batch, prices)
            by_reply = {}
            for k, (_, y) in enumerate(self.worlds):
                label = y & batch
                by_reply[label] = by_reply.get(label, 0) | (1 << k)
            self.groups[batch] = by_reply

    def decided(self, possible):
        return any(possible & mask == 0 for mask in self.truth)

    def static(self):
        @lru_cache(None)
        def solve(r, remaining, possible):
            if self.decided(possible):
                return 0, ()
            if r == 0 or not remaining:
                return inf, ()
            costs = {}
            for batch in subsets(remaining):
                worst = max(solve(r - 1, remaining ^ batch, possible & mask)[0]
                            for mask in self.groups[batch].values() if possible & mask)
                costs[batch] = charge(self.fees[batch], worst)
            best = min(costs.values())
            return best, tuple(sorted(b for b, v in costs.items() if v == best))
        return solve

    def changing(self):
        """One optional hidden update between rounds. Rereading is allowed."""
        @lru_cache(None)
        def solve(r, fresh, spent):
            if self.decided(fresh | spent):
                return 0
            if r == 0:
                return inf
            # A change preserves truth and can replace the whole report vector.
            after = spent
            for cls in self.truth:
                if fresh & cls:
                    after |= cls
            best = inf
            for batch in subsets(self.full):
                worst = max(solve(r - 1, fresh & group, after & group)
                            for group in self.groups[batch].values()
                            if (fresh | after) & group)
                best = min(best, charge(self.fees[batch], worst))
            return best

        # No update before round one.
        def first(r):
            if r == 0:
                return inf
            return min(charge(self.fees[b], max(solve(r - 1, group, 0)
                                                for group in self.groups[b].values()))
                       for b in subsets(self.full))
        return first


def unit_budget(r, length, n):
    if length == inf:
        return inf
    if not r:
        return 0 if length <= 1 else inf
    for b in range(2 * n + 1):
        q, s = divmod(b, r)
        if (q + 1) ** (r - s) * (q + 2) ** s >= length:
            return b
    raise AssertionError(length)


def parity_lengths(n, edges):
    """Unweighted graph walks, independent of the threshold recurrence."""
    neighbors = [[] for _ in range(n)]
    for i, j in edges:
        neighbors[i].append(j)
        neighbors[j].append(i)
    for start in range(n):
        d = [inf] * (2 * n)
        queue = [2 * start]
        d[queue[0]] = 0
        for u in queue:
            for j in neighbors[u // 2]:
                v = 2 * j + 1 - (u & 1)
                if d[v] == inf:
                    d[v] = d[u] + 1
                    queue.append(v)
        yield d


def check_graph(edges, prices, counts):
    n = len(prices)
    tables = layers(edges, prices, n)
    fixed = policy_builder(tables, prices)
    space = Worlds(edges, prices)
    solve = space.static()
    lengths = list(parity_lengths(n, edges))
    g = min(d[2 * i + 1] for i, d in enumerate(lengths))
    counts["instances"] += 1
    for seen, answers in space.groups.items():
        counts["inadmissible"] += (1 << len(tuple(bits(seen)))) - len(answers)
        for y, possible in answers.items():
            shortest = min((lengths[i][2 * j + (1 ^ bit(y, i) ^ bit(y, j))]
                            for i in bits(seen) for j in bits(seen)), default=inf)
            for r in range(n + 1):
                expected, first = solve(r, space.full ^ seen, possible)
                value, i, j, p = root(tables[0][r], prices, seen, y)
                require(value == expected, (edges, prices, r, seen, y, expected, value))
                counts["values"] += 1
                if max(prices) == 1:
                    formula = min(charge(1, unit_budget(r, g, n)), unit_budget(r, shortest, n))
                    require(formula == value, (edges, seen, y, r, formula, value))
                    counts["unit"] += 1
                if value == inf:
                    counts["infinite"] += 1
                elif value == 0:
                    counts["known"] += 1
                else:
                    counts["plans"] += 1
                    node = fixed(r, i, j, p)
                    # Only the first nonempty batch counts when a layer descends free.
                    current = node
                    while current[1] & ~seen == 0:
                        current = next(child for child in current[2]
                                       if bit(y, child[0][0]) ^ bit(y, child[0][1])
                                       != child[0][2])
                    require(current[1] & ~seen in first, (current, first, seen))
                    maximum = 0
                    for index in bits(possible):
                        truth, reports = space.worlds[index]
                        paid, result = play(node, seen, y, reports, prices, edges, r)
                        require(result == truth, (node, truth, reports))
                        maximum = max(maximum, paid)
                        counts["runs"] += 1
                    require(maximum == value, (maximum, value, node))
    fixed.cache_clear()
    solve.cache_clear()


def cycle(n):
    return tuple((i, (i + 1) % n) for i in range(n))


def more_graphs():
    """A fixed panel of 32 graphs with fees in multiples of 1/6."""
    rng = Random(284491)
    totals = [0, 0, 0]
    root_stats = [0, 0, 0]
    for n in (6, 7):
        used = set()
        for density in (0.18, 0.40, 0.64, 0.83):
            for _ in range(4):
                while True:
                    graph = tuple(edge for edge in combinations(range(n), 2)
                                  if rng.random() < density)
                    if graph not in used:
                        break
                used.add(graph)
                prices = tuple(6 * rng.randrange(1, 11) // rng.choice((1, 2, 3))
                               for _ in range(n))
                values, _ = layers(graph, prices, 3)
                space = Worlds(graph, prices)
                solve = space.static()
                for seen, answers in space.groups.items():
                    for y, possible in answers.items():
                        for r, d in enumerate(values):
                            direct, _ = solve(r, space.full ^ seen, possible)
                            quoted = root(d, prices, seen, y)[0]
                            require(quoted == direct, (graph, prices, seen, y, r))
                            totals[0] += 1
                            totals[1] += int(0 < direct < inf)
                            totals[2] += int(direct == inf)
                a, b, c = (solve(r, space.full, space.all)[0] for r in (1, 2, 3))
                if a < inf:
                    root_stats[0] += 1
                    root_stats[1] += int(b < a)
                    root_stats[2] += int(c < b)
                solve.cache_clear()
    print("extra 32 graphs | values, positive finite, infinite =", *totals)
    print("empty history | solvable, strict savings in rounds 2, 3 =", *root_stats)


def main():
    edges = cycle(5) + ((0, 5),)
    prices = (10, 10, 10, 10, 10, 1)
    space = Worlds(edges, prices)
    solve = space.static()
    update = space.changing()
    print("five-cycle + leaf | worlds =", len(space.worlds))
    for r, goals in enumerate(((50, 50), (40, 50), (31, 50)), 1):
        price, first = solve(r, space.full, space.all)
        changed = update(r)
        require((price, changed) == goals, (r, price, changed))
        if r == 3:
            require(first == (36, 40), first)
        print("rounds =", r, "| fixed =", price, "| at most one update =", changed)
    print("optimal first batches at r=3:", [tuple(bits(mask)) for mask in first])

    counts = dict(instances=0, inadmissible=0, values=0, known=0,
                  infinite=0, plans=0, runs=0, unit=0)
    graphs = 0
    for n in range(1, 5):
        pairs = tuple(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            graph = tuple(pairs[i] for i in bits(mask))
            graphs += 1
            check_graph(graph, (1,) * n, counts)
            check_graph(graph, tuple(2 * i + 3 for i in range(n)), counts)
    print("labelled graphs of orders 1..4 =", graphs)
    check_graph(edges, prices, counts)
    check_graph(cycle(6), (1, 4, 1, 2, 1, 2), counts)
    check_graph(cycle(5), (7, 2, 4, 8, 1), counts)
    for key, value in counts.items():
        print(key, "=", value)
    require(counts["values"] == counts["known"] + counts["infinite"] + counts["plans"],
            counts)

    # Additional comparisons for the closed expression on an odd cycle with a leaf.
    cases = 0
    for g in (3, 5, 7, 9, 11):
        graph = cycle(g) + ((0, g),)
        for p, a in ((1, 1), (10, 1), (3, 2), (2, 3), (2, 9)):
            prices = (p,) * g + (a,)
            table, _ = layers(graph, prices, g + 1)
            for r in range(1, g + 2):
                t = 1 + unit_budget(r, g, g + 1)
                u = min(t, unit_budget(r, g + 2, g + 1))
                want = min(p * t, a + p * u)
                require(root(table[r], prices, 0, 0)[0] == want, (g, p, a, r))
                cases += 1
    print("odd-cycle + leaf formula checks =", cases)
    more_graphs()
    print("OK")


if __name__ == "__main__":
    main()

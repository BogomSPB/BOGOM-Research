"""One hidden change on the unit-price 25-cycle, three batches.

The policy uses only observed bits. The feasibility check tries every splitting
time, including no change. Enumeration counts distinct strings of replies.
Run with CPython 3.10+ and the standard library, without -O.
"""
from collections import Counter
from itertools import product

if not __debug__:
    raise RuntimeError("Run without -O")

N = 25
FIRST = tuple(range(0, N, 5))
EXTRA = {'00000': (10, 15, 20), '00001': (10, 15, 20),
         '00011': (10, 16, 20), '00101': (9, 15, 21)}
EXPECTED = {12: 3072, 15: 360, 16: 3124, 17: 2688}


def static(rounds, truth):
    """Complete each unread vertex with the truth, checking repeated reports."""
    bits = {}
    for packet in rounds:
        for i, b in packet.items():
            if bits.setdefault(i, b) != b:
                return False
    return all(b == truth or bits.get((i + 1) % N, truth) == truth
               for i, b in bits.items())


def truths(*rounds):
    return {t for t in (0, 1)
            if any(static(rounds[:s], t) and static(rounds[s:], t)
                   for s in range(1, len(rounds) + 1))}


def second(x):
    for offset in FIRST:
        row = ''.join(str(x[(i + offset) % N] ^ x[offset]) for i in FIRST)
        if row in EXTRA:
            return tuple((i + offset) % N for i in (1, 2, 3, 4) + EXTRA[row])
    raise AssertionError('missing orbit')


def third(x, y):
    """Cheapest conflicting arc, breaking ties by original starting label."""
    shared = [t for t in (0, 1) if static([x, y], t)]
    assert len(shared) <= 1
    repeat = 1 - shared[0] if shared else None
    tests = []
    order = sorted(y)
    for i, j in zip(order, order[1:] + [order[0] + N]):
        if (y[i] ^ y[j % N]) == (j - i) % 2:
            continue
        tests.append(tuple(z % N for z in range(i, j + 1)
                           if i < z < j or y[z % N] == repeat))
    return min(tests, key=len)


def readings(packet):
    assert len(set(packet)) == len(packet) and set(packet) <= set(range(N))
    for seq in product((0, 1), repeat=len(packet)):
        yield dict(zip(packet, seq))


def check():
    # If cost <= 16, every remaining gap must fit the last batch. See proof.
    capacity = max(j + (j - (N + m - 1)//m + 2)*(16 - m - j)
                   for m in range(1, 17)
                   for j in range((N + m - 1)//m - 1, 17 - m))
    assert capacity == 23 < N
    print('budget 16 | maximum capacity', capacity, '| required', N)
    count, impossible = Counter(), Counter()
    for x in readings(FIRST):
        assert truths(x) == {0, 1}
        b = second(x)
        assert len(b) == 7
        for y in readings(b):
            v = truths(x, y)
            if len(v) < 2:
                if v:
                    count[12] += 1
                else:
                    impossible[2] += 1
                continue
            c = third(x, y)
            assert 1 <= len(c) <= 5
            for z in readings(c):
                v = truths(x, y, z)
                assert len(v) <= 1, (x, y, z)
                if v:
                    count[12 + len(c)] += 1
                else:
                    impossible[3] += 1
    assert count == EXPECTED and impossible == {2: 512, 3: 4228}
    print('terminal transcripts by cost', dict(sorted(count.items())))
    print('impossible by round', dict(sorted(impossible.items())))
    print('ambiguous leaves 0 | minimax 17 | OK')


if __name__ == '__main__':
    check()

"""Full-vector check for cycle25.py, independent of the partial-history test.

Use the proposed batches, cross-check feasible truths at every prefix and
count all observed leaves. Run from the kit with python3 -IB vectors25.py.
"""
from collections import Counter
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Run without -O")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cycle25 as plan


def vector_masks():
    # Independent sets are error locations. Bit i equals the report if t = 0.
    vectors = [0]
    for k in range(25):
        forbidden = (1 << (k-1) if k else 0) | (1 if k == 24 else 0)
        vectors += [v | (1 << k) for v in vectors if not v & forbidden]
    assert len(vectors) == 167761
    print('vectors per truth', len(vectors))
    # Bitsets over the vector index, one column per vertex.
    columns = []
    for k in range(25):
        bits = bytearray((len(vectors)+7)//8)
        for i, y in enumerate(vectors):
            if y >> k & 1:
                bits[i//8] |= 1 << (i % 8)
        columns.append(int.from_bytes(bits, 'little'))
    return (1 << len(vectors)) - 1, columns


def answers(batch, universe, columns):
    assert set(batch) <= set(range(25)) and len(set(batch)) == len(batch)

    def visit(i, zero, one, pairs):
        if i == len(batch):
            yield dict(pairs), (zero, one)
            return
        k = batch[i]
        p, q = columns[k], universe ^ columns[k]
        # At truth 1, the reports complement those at truth 0.
        yield from visit(i+1, zero & q, one & p, pairs + [(k, 0)])
        yield from visit(i+1, zero & p, one & q, pairs + [(k, 1)])

    yield from visit(0, universe, universe, [])


def possible(post):
    return {i for i in (0, 1) if post[i]}


def check():
    universe, columns = vector_masks()
    terminal, prefix = Counter(), Counter()
    assert plan.FIRST == (0, 5, 10, 15, 20)
    for x, X in answers(plan.FIRST, universe, columns):
        assert all(X) and plan.truths(x) == possible(X)
        b = plan.second(x)
        assert len(b) == 7
        for y, Y in answers(b, universe, columns):
            # A change before batch two permits all matching second vectors.
            post = possible(Y)
            assert plan.truths(x, y) == post
            if len(post) < 2:
                if post:
                    terminal[12] += 1
                continue
            # A later change remains available only if a common vector exists.
            static = tuple(a & b for a, b in zip(X, Y))
            future = tuple(universe if a else b for a, b in zip(static, Y))
            c = plan.third(x, y)
            assert 1 <= len(c) <= 5
            prefix[len(possible(static)), len(c)] += 1
            for z, Z in answers(c, universe, columns):
                post = possible(tuple(a & b for a, b in zip(future, Z)))
                assert post == plan.truths(x, y, z)
                assert len(post) < 2
                if post:
                    terminal[12 + len(c)] += 1
    assert terminal == {12: 3072, 15: 360, 16: 3124, 17: 2688}
    print('live prefixes by (static truths, third batch size)', dict(sorted(prefix.items())))
    print('terminal transcripts by cost', dict(sorted(terminal.items())))
    print('all feasible truth sets agree | worst bill', max(terminal), '| OK')


if __name__ == '__main__':
    check()

"""Two optima for the fixed 20 terms. Inputs are explicit smaller machines.
Each rival has constant 0, unary diagonal gdiag (off diagonal g=0), ordered
binary operation f and output vector out. No assumption of symmetry.
"""
from pathlib import Path
from collections import Counter
import json

if not __debug__:
    raise RuntimeError('Enable assertions')


def row(i):
    if i == 0:
        return 'a'
    return ('g', row(i-1), row(i-1))


def context(x, c):
    if c == 1:
        return x
    return context(('f', x, row(c)), c-1)


def leaves(x):
    return 1 if x == 'a' else leaves(x[1])+leaves(x[2])


def path(x):
    return 1 if x == 'a' else 1+max(path(x[1]),path(x[2]))


def sub(x):
    return {x} if x == 'a' else {x}|sub(x[1])|sub(x[2])


def evaltree(x, a=None):
    if x == 'a':
        return 0
    s, l, r = x
    l, r = evaltree(l, a), evaltree(r, a)
    if a is None:
        return min(4,min(l,r)+1) if s == 'g' else max(0,min(l,r)-1)
    if s == 'f':
        return a['f'][l][r]
    return a['gdiag'][l] if l == r else 0


def subsets():
    rivals = json.loads(Path(__file__).with_name('rivals.json').read_text(encoding='utf-8'))
    for a in rivals:
        assert len(a['out']) == len(a['gdiag']) == len(a['f']) == 4
        assert all(len(r) == 4 for r in a['f'])
        assert all(type(x) is int and x in range(4) for x in a['gdiag']+sum(a['f'],[]))
        assert all(type(x) is int and x in (0,1) for x in a['out'])
    terms = [context(row(i), c) for c in range(1,5) for i in range(5)]
    print('terms, maxima l,p,u',len(set(terms)),max(map(leaves,terms)),max(map(path,terms)),max(len(sub(x)) for x in terms))
    assert len(set(terms)) == 20 and sum(map(leaves, terms)) == 344
    assert all(leaves(x)<=44 and path(x)<=len(sub(x))<=8 for x in terms)
    assert (leaves(terms[-1]), path(terms[-1]), len(sub(terms[-1]))) == (44,8,8)
    labels = [int(evaltree(x)>=1) for x in terms]
    print('labels',labels)
    assert labels == [int(i>=c) for c in range(1,5) for i in range(5)]
    diff = [sum((a['out'][evaltree(x,a)]!=labels[i])<<i for i,x in enumerate(terms)) for a in rivals]
    print('distinct differences',len(set(diff)))
    assert len(set(diff)) == len(diff) == 24 and 0 not in diff
    # Every smaller rival on the list needs a mismatch. A proper hitting
    # subset exists iff deleting a single selected bit can preserve coverage.
    hit = bytearray(1<<20)
    minimal = []
    for z in range(1<<20):
        if all(z & d for d in diff):
            hit[z] = 1
            if all(not hit[z^(1<<j)] for j in range(20) if z>>j&1):
                minimal.append(z)
    print('subsets, covering, minimal',len(hit),sum(hit),len(minimal),sorted(Counter(map(int.bit_count,minimal)).items()))
    assert sum(hit)==100040 and len(minimal)==30
    assert Counter(map(int.bit_count, minimal)) == {5:1, 6:11, 7:11, 8:2, 9:4, 10:1}
    def cost(z):
        return sum(leaves(x) for i,x in enumerate(terms) if z>>i&1)
    for f,expected in [(int.bit_count,(5,171)),(cost,(6,143))]:
        opt = min(map(f,minimal))
        z, = [z for z in minimal if f(z)==opt]
        cells = [(i%5,i//5+1) for i in range(20) if z>>i&1]
        print('unique',f.__name__,len(cells),cost(z),cells)
        assert (len(cells),cost(z))==expected
        # Shared columns separating row 4 suffice by diagonal propagation.
        assert all(any((i,c) in cells and (4,c) in cells and i<c for c in range(1,5)) for i in range(4))


if __name__ == '__main__':
    subsets()
    print('OK')

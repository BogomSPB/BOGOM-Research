"""Simultaneous product of all competing deterministic automata in the bound.

One reachable tuple encodes the target followed by every rival. We record
exactly which rivals each word excludes. No categorization of words is
used. Unary trees and words with reset letters have the same answer tuples.
"""
from collections import Counter
from itertools import combinations, product
from math import comb

if not __debug__:
    raise RuntimeError("Enable assertions")


def system(n,h):
    m = n-h+int(h>2)
    I = range(m)
    z,p = m,m+1
    extra = range(m+2,n)
    labels = [0]*m + [2 if h>2 else 0,1] + list(range(3,h))
    assert len(labels)==n and len(set(labels))==h

    def automaton(kind, a=None, b=None):
        # remap the removed constant, erase that state. All transitions are
        # materialized. Each rule returns a retained state.
        constants = tuple(b if c==a else c for c in range(n))
        states = set(constants)
        assert len(states)==n-int(kind!='target')
        transitions = {}
        for state in states:
            row = []
            for j in I:
                v = p if state==j else z
                if kind=='cross' and state==b and j==a:
                    v = p
                if kind=='diag2' and state==b:
                    v = z
                if kind=='pos' and state==p and j==a:
                    v = p
                if kind=='shift' and v==z:
                    v = (j+b)%m
                row.append(v)
            assert set(row)<=states
            transitions[state] = tuple(row)
        return (kind,a,b),constants,transitions

    machines = [automaton('target')]
    pairs = list(combinations(I,2))
    machines.extend(automaton('cross',i,j) for i,j in pairs)
    machines.extend(automaton('pos',i,p) for i in I)
    if h==2:
        machines.extend(automaton('diag',i,z) for i in I)
        machines.extend(automaton('shift',z,r) for r in range(1,m))
    else:
        machines.extend(automaton('diag2',i,j) for i,j in pairs)
        machines.extend(automaton('extra',i,z) for i in extra)

    names, constants, transitions = zip(*machines)
    base = set(zip(*constants))
    # For words every initial state is the interpretation of constant z.
    # A reset letter moves to the designated tuple in base, regardless of state.
    # Thus every test tree can occur, and no new tuples arise.
    initial = tuple(c[z] for c in constants)
    assert initial in base and len(base)==n

    stack = list(base)
    seen = set()
    supports = set()
    while stack:
        states = stack.pop()
        if states in seen:
            continue
        seen.add(states)
        out = labels[states[0]]
        hits = frozenset(names[i] for i,x in enumerate(states) if labels[x]!=out)
        if hits:
            supports.add(hits)
        rows = [table[s] for table,s in zip(transitions,states)]
        stack.extend(zip(*rows))
    assert set.union(*(set(s) for s in supports))==set(names[1:])
    if h==2:
        assert all(len(s)==1 for s in supports), (n,h,supports)
        lower = len(supports)
        assert lower == comb(m,2)+2*m+m-1
        q = n-1
        assert n+m == 2*q
        assert lower == (q*q+3*q-6)//2
    else:
        # The only multi-rival effects are all edges incident to a single vertex.
        stars = {frozenset(('diag2',i,j) for i,j in pairs if v in (i,j)) for v in I}
        rest = {frozenset([name]) for name in names[1:] if name[0]!='diag2'}
        assert supports==stars|rest
        lower = len(rest)+m-1
        assert lower == comb(m,2)+m+(h-3)+m-1
    k = n-h
    B = n+k*(k+3)//2
    assert lower == B-(3 if h==2 else 2)
    return Counter(targets=1,rivals=len(names)-1,shifts=(m-1 if h==2 else 0),
                   joint_tuples=len(seen),disagreement_supports=len(supports))


def upper(m):
    """Check the matching certificate with arbitrary deterministic rivals.

    First verify all separators on the target. For a surviving machine with
    at most m+1 states, renumber its distinct m constant states and w as
    0,...,m. Enumerate every remaining possibility on the u_0 path.
    """
    assert m >= 2
    z,p = m,m+1
    w = (0,0,0)
    tests = {(i,) for i in range(1,m)}
    tests.update((j,i) for i in range(m) for j in range(i,m))
    tests.update(w+(i,) for i in range(m))
    assert len(tests) == comb(m,2)+3*m-1
    assert max(map(len,tests)) == 4 <= 2*(m+2)-2

    def label(word):
        s = word[0]
        for j in word[1:]:
            s = p if s==j else z
        return int(s==p)

    rows = [(i,) for i in range(m)]+[w]
    for x,y in combinations(rows,2):
        assert any(x+(j,) in tests and y+(j,) in tests and
                   label(x+(j,)) != label(y+(j,)) for j in range(m))
    assert all((i,) in tests and label((i,))==0 for i in range(1,m))
    # Since a 0-labelled state is required on each of constants 1..m-1,
    # only labels of 0 and m are unknown. This relaxes all other constraints.
    v = m
    cases = 0
    for b0,bv in product((0,1), repeat=2):
        out = [b0]+[0]*(m-1)+[bv]
        for a,b in product(range(m+1),repeat=2):
            # The state sequence on c_0,u_0(c_0),w,u_0(w) is 0,a,v,b.
            path = [0,a,v,b]
            edges = dict(zip(path,path[1:]))
            if any(edges[s]!=t for s,t in zip(path,path[1:])):
                continue
            cases += 1
            assert not (out[a]==label((0,0)) and out[b]==label(w+(0,)))
    return cases


def swap():
    # Up to three tests on the core, reduced modulo 2. Try all 2-state
    # permutations with 3 independently chosen constant values.
    core = list(product(range(3), range(2)))
    def target(c,r):
        return 0 if c==2 else c^r
    can_match = set()
    for c in product(range(2),repeat=3):
        for swap in range(2):
            mask = sum((target(i,r) == (c[i]^(r*swap))) << j
                       for j,(i,r) in enumerate(core))
            can_match.add(mask)
    assert sum(any(x&m==x for m in can_match) for x in range(64) if x.bit_count()<4)==42
    # Test the 4-word upper example against all two-state self-maps.
    assert not any((c,z,t[c],t[z])==(0,0,1,0) for c,z in product(range(2),repeat=2)
                   for t in product(range(2),repeat=2))
    print("three-constant swap example | required tests 4 | q=2 words upper 4")


if __name__=="__main__":
    swap()
    total = Counter()
    for n in range(3,19):
        for h in range(2,n):
            total.update(system(n,h))
    print("joint closure",dict(total))
    assert total['targets']==136 and total['rivals']-total['shifts']==8432
    cases = sum(upper(m) for m in range(2,33))
    print("matching certificate | m=2..32 | label and path cases",cases,"survivors 0")
    for m in (2,3,4,8,12,16,24,32):
        q = m+1
        b = m+2+m*(m+3)//2
        print("m",m,"q",q,"lower",b-3,"upper",b-1,"rivals",system(m+2,2)['rivals'])
    print("OK")

"""Construct test suites for a finite deterministic bottom-up tree automaton.

Inputs: labels[q] is a hashable output label for each q in range(n).
Equality must be an equivalence relation consistent with hashing.
ops is a list of (arity, table) pairs. The table maps each ordered tuple
of child states to a state. Nullary symbols have the single key ().
A tree is stored as a DAG. No expanded tree needs to be materialized.
Python 3.10+, standard library. Run without -O.
"""
from itertools import product
from collections import Counter


def _check_machine(labels, ops):
    n = len(labels)
    states = range(n)
    if any(not (a == a) for a in labels):
        raise ValueError("labels must have reflexive equality")
    if n < 2 or len(set(labels)) < 2:
        raise ValueError("use at least two visible labels")
    for k, table in ops:
        if type(k) is not int or k < 0 or len(table) != n**k or any(
                type(t) is not tuple or len(t) != k or
                any(type(q) is not int or q not in states for q in (*t, v))
                for t, v in table.items()):
            raise ValueError("invalid operation table")


def build(labels, ops):
    """Return representative recipes, contexts and three cell selections."""
    _check_machine(labels, ops)
    n = len(labels)
    states = range(n)
    # Pass j computes the optimum for trees with at most j vertices per path.
    cost, recipes = {}, {}
    for _ in states:
        old = cost.copy()
        for op, (arity, table) in enumerate(ops):
            for args, q in table.items():
                if any(c not in old for c in args):
                    continue
                leaves = sum(old[c][0] for c in args) if arity else 1
                nodes = 1 + sum(old[c][1] for c in args)
                if q not in cost or (leaves, nodes) < cost[q]:
                    cost[q] = leaves, nodes
                    recipes[q] = op, args
        if cost == old:
            break
    if len(cost) < n:
        raise ValueError("inaccessible state")

    # A frame is (symbol, args), with None in its unique hole.
    # Contexts list frames from the hole towards the root.
    cols, contexts, heavy = [tuple(labels)], [()], []
    # Keep one integer block identifier per state. Comparing the complete
    # row at each trial frame would introduce an unnecessary factor of n.
    def blocks(values):
        codes = {}
        return [codes.setdefault(a, len(codes)) for a in values]
    signature = blocks(labels)
    while True:
        if len(set(signature)) == n:
            break
        best = None
        for op, (k, tab) in enumerate(ops):
            for hole in range(k):
                for args in product(states, repeat=k-1):
                    price = sum(cost[c][0] for c in args)
                    if best is not None and price >= best[0]:
                        continue
                    a, b = args[:hole], args[hole:]
                    step = tuple(tab[a + (i,) + b] for i in states)
                    prior = {}
                    for i, j in enumerate(step):
                        other = prior.setdefault(signature[i], j)
                        if signature[j] != signature[other]:
                            col = next(r for r, c in enumerate(cols) if c[j] != c[other])
                            best = (price, col, step, (op, a+(None,)+b),
                                    max((cost[c][0] for c in args), default=0))
                            break
        if best is None:
            raise ValueError("target is not minimal")
        _, col, step, frame, largest = best
        cols.append(tuple(cols[col][j] for j in step))
        signature = blocks(zip(signature, cols[-1]))
        contexts.append((frame,) + contexts[col])
        heavy.append(largest)

    # For long chains, evaluate the split score by intersecting bit masks.
    classes = []
    for col in cols:
        by_label = {}
        for q, value in enumerate(col):
            by_label[value] = by_label.get(value, 0) | (1 << q)
        classes.append(tuple(by_label.values()))

    def sparse(force_first):
        chosen = []
        stack = [(list(states), force_first)]
        while stack:
            rows, first = stack.pop()
            if len(rows) < 2:
                continue
            mask = sum(1 << q for q in rows)
            def score(j):
                return sum((mask & part).bit_count()**2 for part in classes[j])
            idx = 0 if first else min(range(len(cols)), key=score)
            groups = {}
            for q in rows:
                groups.setdefault(cols[idx][q], []).append(q)
                chosen.append((q, idx))
            assert len(groups) > 1
            stack.extend((part, False) for part in groups.values())
        return tuple(sorted(chosen))

    cells = sparse(True)
    balanced = cells if len(cols) == 1 else sparse(False)
    return dict(representatives=recipes, contexts=contexts, labels=cols,
                weights=cost, frame_maxima=heavy, cells=cells,
                balanced=balanced, pruned=_prune(labels, cols, cells))


def _prune(labels, cols, cells):
    # With one nonsingleton class we can recover one singleton output
    # at a split. Delete its root observation BEFORE coalescing equal terms.
    repeated = [v for v, count in Counter(labels).items() if count > 1]
    if len(repeated) != 1:
        return cells
    common, = repeated
    other = next(cols[j][q] for q, j in cells
                 if labels[q] == common and cols[j][q] != common)
    omitted = (labels.index(other), 0)
    return tuple(c for c in cells if c != omitted)


def validate(labels, ops, cert):
    """Check a build-format certificate. Return the largest full-table leaf count.

    Representatives are verified in vertex order. A table context has an
    earlier suffix, so its outputs and exact leaf counts require just one
    more frame. Its DAG uses at most n representative nodes plus its frames.
    """
    if not __debug__:
        raise RuntimeError("Enable assertions to validate certificates")
    _check_machine(labels, ops)
    n, h = len(labels), len(set(labels))
    states = range(n)
    d = max([2]+[k for k, _ in ops])
    limit = (d+1)*d**(n-1)-d**h
    assert set(cert) == {'representatives', 'weights', 'labels', 'contexts',
                         'frame_maxima', 'cells', 'balanced', 'pruned'}
    recipes, weights = cert['representatives'], cert['weights']
    for mapping in (recipes, weights):
        assert type(mapping) is dict and set(mapping) == set(states)
        assert all(type(q) is int for q in mapping)
    for pair in weights.values():
        assert type(pair) is tuple and len(pair) == 2
        assert all(type(v) is int and v > 0 for v in pair)

    def cost(args):
        return (sum(actual[s][0] for s in args) if args else 1,
                1 + sum(actual[s][1] for s in args))

    actual = {}
    for q in sorted(states, key=lambda s: weights[s][1]):
        op, args = recipes[q]
        assert type(op) is int and 0 <= op < len(ops)
        assert type(args) is tuple and len(args) == ops[op][0]
        assert all(type(s) is int and s in actual for s in args)
        assert ops[op][1][args] == q
        actual[q] = cost(args)
        assert actual[q] == weights[q] and actual[q][0] <= d**(n-1)
    # These inequalities prove optimality by induction on arbitrary terms.
    for _, table in ops:
        for args, q in table.items():
            assert actual[q] <= cost(args)

    contexts, cols, maxima = cert['contexts'], cert['labels'], cert['frame_maxima']
    assert 1 <= len(contexts) == len(cols) <= n-h+1
    assert contexts[0] == () and cols[0] == tuple(labels)
    assert type(maxima) is list and len(maxima) == len(contexts)-1
    assert all(type(w) is int and w >= 0 for w in maxima)
    offsets, earlier, measured = [0], {(): 0}, []
    blocks = list(labels)
    for j in range(1, len(contexts)):
        context = contexts[j]
        assert type(context) is tuple and context and context[1:] in earlier
        parent = earlier[context[1:]]
        op, frame = context[0]
        assert type(op) is int and 0 <= op < len(ops)
        k, table = ops[op]
        assert type(frame) is tuple and len(frame) == k and frame.count(None) == 1
        assert all(s is None or (type(s) is int and s in states) for s in frame)
        side = [actual[s][0] for s in frame if s is not None]
        price = sum(side)
        measured.append(max(side, default=0))
        offsets.append(offsets[parent] + price)
        assert n + len(context) <= 2*n-h
        hole = frame.index(None)
        image = [table[frame[:hole]+(q,)+frame[hole+1:]] for q in states]
        assert cols[j] == tuple(cols[parent][r] for r in image)
        # Reject any cheaper split of the OLD partition.
        if price:
            for arity, tab in ops:
                for pos in range(arity):
                    for args in product(states, repeat=arity-1):
                        if sum(actual[q][0] for q in args) >= price:
                            continue
                        prior = {}
                        for q in states:
                            r = tab[args[:pos]+(q,)+args[pos:]]
                            assert prior.setdefault(blocks[q], blocks[r]) == blocks[r]
        grouped = {}
        new = [grouped.setdefault(key, len(grouped)) for key in zip(blocks, cols[j])]
        assert len(grouped) > len(set(blocks))
        blocks = new
        earlier[context] = j
    assert len(set(blocks)) == n and measured == maxima
    for i, weight in enumerate(sorted(measured, reverse=True), 1):
        assert weight <= d**(n-i)
    largest = max(offsets) + max(w[0] for w in actual.values())
    assert largest <= limit

    # For each row accumulate all rows with a different observed label
    # in at least one common column.
    for key in ('cells', 'balanced'):
        rows, values = [0]*len(cols), [{} for _ in cols]
        for q, j in cert[key]:
            assert type(q) is int and q in states
            assert type(j) is int and 0 <= j < len(cols)
            assert not (rows[j] >> q) & 1
            rows[j] |= 1 << q
            value = cols[j][q]
            values[j][value] = values[j].get(value, 0) | (1 << q)
        covered = [1 << q for q in states]
        for q, j in cert[key]:
            covered[q] |= rows[j] ^ values[j][cols[j][q]]
        assert all(mask == (1 << n)-1 for mask in covered)
        if key == 'cells':
            assert rows[0] == (1 << n)-1
    bound = n+(n-h)*(n-h+3)//2
    assert len(cert['cells']) <= bound
    assert cert['pruned'] == _prune(labels, cols, cert['cells'])
    assert len(cert['pruned']) <= bound - (n > h)
    return largest


def extremal(n,d,h):
    labels = [min(q,h-1) for q in range(n)]
    ops = [(0,{():0})]
    for sign in (1,-1):
        ops.append((d,{a:min(n-1,max(0,min(a)+sign)) for a in product(range(n),repeat=d)}))
    return labels,ops


def test():
    count = 0
    for values in product(range(3),repeat=9):
        tab = dict(zip(product(range(3),repeat=2),values))
        ops = [(0,{():0}),(2,tab)]
        for singled in range(3):
            labels = [q==singled for q in range(3)]
            try:
                cert = build(labels,ops)
            except ValueError as err:
                if str(err) not in ('inaccessible state','target is not minimal'):
                    raise
                continue
            validate(labels,ops,cert)
            count += 1
    assert count == 26900
    print("small minimal targets",count,flush=True)
    total = balanced = 0
    for n in range(2,13):
        for d in (2,3,4):
            for h in range(2,n+1):
                labels,ops = extremal(n,d,h)
                c = build(labels,ops)
                assert validate(labels,ops,c) == (d+1)*d**(n-1)-d**h
                total += 1
                if h == 2:
                    k = n.bit_length()-1
                    assert len(c['balanced']) == n*k+2*(n-2**k)
                    balanced += 1
    print("extremal targets",total,"binary balanced tables",balanced,flush=True)
    # Unary operations and multiple constants, with ties in representative size.
    labels = (0,0,0,1)
    ops = [(0,{():0}),(0,{():1}),(1,{(i,):(i+1)%4 for i in range(4)})]
    c = build(labels,ops)
    assert validate(labels,ops,c) == 1
    assert total == 198 and balanced == 33
    print("unary and nullary control OK")


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions to run the checks")
    test()

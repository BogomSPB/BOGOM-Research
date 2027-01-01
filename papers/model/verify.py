"""BOGOM Research. Score the recorded F11 series and check conditional signs.
Run with standard CPython 3.10+ and assertions enabled. Inputs are synthetic.
"""
from csv import reader
from fractions import Fraction as Q
from math import gcd, fsum
from pathlib import Path
if not __debug__:
    raise RuntimeError("Run without -O")

HOME = Path(__file__).resolve().parent
N = 10**9
L, H = Q(38, 62), Q(61, 39)
EPS, T = 10, 42  # assumed z uncertainty and consequent x allowance, in ticks
assert (1 + 2*H)*EPS <= T
MIN = 6*N//100 - T
CAP = [78*N//100 + T]*16 + [N + T]*64


def rows(name, count):
    with (HOME/name).open(encoding="ascii", newline="") as stream:
        r = reader(stream)
        next(r)
        for w in range(32):
            block = [next(r) for _ in range(count)]
            assert all(int(x[0]) == w for x in block)
            yield block
        assert next(r, None) is None


def solve(a, b):
    """Gauss-Jordan elimination with pivoting. Solve A X = B."""
    m = [list(x)+list(y) for x, y in zip(a, b, strict=True)]
    for i in range(8):
        k = max(range(i, 8), key=lambda r: abs(m[r][i]))
        m[i], m[k] = m[k], m[i]
        pivot = m[i][i]
        assert abs(pivot) > 1e-10
        m[i] = [x/pivot for x in m[i]]
        for k in range(8):
            if k != i:
                m[k] = [x-m[k][i]*y for x, y in zip(m[k], m[i])]
    return [r[8:] for r in m]


def transform(block):
    """Estimate A, ring and z from the first eight logged commands and baselines."""
    assert [int(r[1]) for r in block] == list(range(80))
    y = [list(map(float, r[2:10])) for r in block]
    d = [list(map(float, r[10:18])) for r in block[:8]]
    v = [[float(x)-b for x,b in zip(r[18:], y[i], strict=True)]
         for i,r in enumerate(block[:8])]
    a = list(zip(*solve(d, v)))
    plus = []
    for i, line in enumerate(a):
        j, = [k for k in range(8) if i != k and abs(line[k]) > .1]
        plus.append(j)
        assert .78 < line[i] < 1.28
        assert all(abs(t/line[i] - (k == i) - .24*(k == j)) < 1e-10
                   for k,t in enumerate(line))
    k, visited = 0, set()
    for _ in range(8):
        visited.add(k)
        k = plus[k]
    assert len(visited) == 8 and k == 0
    z = list(zip(*solve(a,zip(*y))))
    ticks = [[round(N*x) for x in row] for row in z]
    return z, ticks, plus


# Homogeneous integer vertices (l,m,q) represent (lambda,mu)=(l/q,m/q).
# All geometric operations below use unbounded integers or exact fractions.
def point(l, m, q):
    assert q
    g = gcd(l, m, q) * (1 if q > 0 else -1)
    return (l//g, m//g, q//g)


def vertex(l, w):
    return point(l.numerator*w.denominator, l.numerator*w.numerator,
                 l.denominator*w.denominator)


LOW, HIGH = Q(28, 100), Q(72, 100)
BOX = [vertex(L, LOW), vertex(H, LOW), vertex(H, HIGH), vertex(L, HIGH)]


def value(p, inequality):
    # Numerator of a*lambda+b*mu-c. For a state row this is x in ticks times q.
    l, m, q = p
    a, b, c = inequality
    return l*a + m*b - q*c


def clip(poly, a, b, c):
    """Intersect polygon with a*lambda+b*mu <= c. Preserve boundary points."""
    f = [value(p, (a, b, c)) for p in poly]
    if max(f) <= 0:
        return poly
    out = []
    for j, p in enumerate(poly):
        u, v = f[j-1], f[j]
        if (u < 0 < v) or (v < 0 < u):
            out.append(point(*(v*x-u*y for x, y in zip(poly[j-1], p))))
        if v <= 0:
            out.append(p)
    assert out, "Empty feasible polygon. Check structural assumptions."
    return out


def synchronize(polys):
    projections = [[Q(l,q) for l, _, q in poly] for poly in polys]
    l, h = max(map(min, projections)), min(map(max, projections))
    assert l <= h
    return [clip(clip(p, -l.denominator, 0, -l.numerator),
                 h.denominator, 0, h.numerator) for p in polys]


def forced(poly, row, gap):
    # Either the true state is >= .06 or <= -.06 when the margin is assumed.
    # Otherwise use only the uncertainty radius T around the center.
    f = [(value(p, row), p[2]) for p in poly]
    threshold = -MIN if gap else T
    pos = all(x > threshold*q for x, q in f)
    neg = all(-x > threshold*q for x, q in f)
    assert not (pos and neg)
    return int(pos) - int(neg)


def decisions(cols, polys, gap):
    return [[forced(poly, row, gap) for row in col]
            for col, poly in zip(cols, polys)]


def infer(ticks, plus):
    # Column i has one mu_i for all 80 objects. All share lambda.
    cols = [[(r[plus.index(i)]-r[i], r[plus[i]]-r[plus.index(i)], r[i])
             for r in ticks] for i in range(8)]
    polys = [BOX]*8
    layers = [decisions(cols, polys, gap) for gap in (False, True)]
    for i, col in enumerate(cols):
        p = polys[i]
        for (a,b,c), bound in zip(col,CAP):
            p = clip(clip(p,a,b,bound+c),-a,-b,bound-c)
        polys[i] = p
    polys = synchronize(polys)
    layers.extend(decisions(cols, polys, gap) for gap in (False, True))
    before = layers[-1]
    for _ in range(641):
        for i,col in enumerate(cols):
            p = polys[i]
            for (a,b,c), sign in zip(col, before[i]):
                if sign:
                    p = clip(p, -sign*a, -sign*b, -MIN-sign*c)
            polys[i] = p
        polys = synchronize(polys)
        after = decisions(cols, polys, True)
        if before == after:
            break
        assert all(not x or x == y for a,b in zip(before, after)
                   for x,y in zip(a,b))
        before = after
    else:
        raise AssertionError("Signs did not stabilize")
    layers.append(after)
    return layers


def witness(ticks, plus):
    """Two completions in the continuous model, chosen after the experiment."""
    rho = Q(437,1000)
    assert Q(38,100) <= rho <= Q(61,100)
    completions = []
    for t in (402,574):
        weights = [Q(k,1000) for k in (656,376,414,701,450,702,t,531)]
        assert all(LOW <= w <= HIGH for w in weights)
        states = {}
        for j,r in enumerate(ticks):
            for i,w in enumerate(weights):
                v = w*r[plus[i]]+(1-w)*r[plus.index(i)]
                x = (rho*v-r[i])/(1-rho)
                assert r[i]-rho*v == -(1-rho)*x
                assert MIN+2*T < abs(x) < CAP[j]-2*T
                states[j,i] = x/N
        print("w[6] = %.3f | x[49,6] = %+.9f | 640 bounds OK" %
              (weights[6],states[49,6]))
        completions.append(states)
    a,b = completions
    assert [ij for ij in a if a[ij]*b[ij]<0] == [(49,6)]


def main():
    recovered, all_signs = [], []
    for w,block in enumerate(rows("readings.csv",80)):
        z,ticks,plus = transform(block)
        recovered.append(z)
        all_signs.append(infer(ticks,plus))
        if w == 5:
            witness(ticks,plus)
    # Scoring only. No target, archived forecast or original sign entered infer().
    issued = wrong = 0
    totals = [0]*5
    misses = []
    for w,block in enumerate(rows("signs.csv",512)):
        for idx,r in enumerate(block):
            j,i = divmod(idx,8)
            assert [j,i] == list(map(int,r[1:3]))
            x,estimate = map(float,r[3:5])
            sign = int(r[5])
            assert sign in (-1,0,1) and .06 <= abs(x) <= 1
            assert abs(recovered[w][16+j][i]-estimate)<1e-10
            assert sign == 0 or sign*estimate > 0
            issued += sign != 0
            wrong += sign*x < 0
            for k,layer in enumerate(all_signs[w]):
                v = layer[i][16+j]
                assert v*x >= 0
                totals[k] += v != 0
            if v == 0:
                misses.append((w,j,i))
    assert (issued,wrong) == (16265,15522)
    print("issued %d/16384 | abstentions %d | wrong %d (%.2f%%) | reversed errors %d" %
          (issued,16384-issued,wrong,100*wrong/issued,issued-wrong))
    errors = []
    for block in rows("responses.csv",2048):
        for idx,r in enumerate(block):
            k,rem = divmod(idx,512)
            assert [k,rem//8,rem%8] == list(map(int,r[1:4]))
            errors.append(abs(float(r[4])-float(r[5])))
    assert len(errors)==65536 and max(errors)<6.56e-15
    print("response components %d | mean abs %.5g | max abs %.5g" %
          (len(errors),fsum(errors)/len(errors),max(errors)))
    assert totals == [15186,15623,16003,16221,16383]
    assert misses == [(5,33,6)]
    print("conditional signs", *totals, "| errors 0 at every stage")
    print("unresolved (world, test, axis)",misses)
    print("OK")


if __name__ == "__main__":
    main()

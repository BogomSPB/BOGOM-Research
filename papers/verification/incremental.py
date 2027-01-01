"""Round-limited binary verification. Exact integer and rational costs.
Solver(costs, edges, rounds).next(q, r) returns value and optimal batch.
q uses -1 for unread. Each input edge has increasing endpoints.
Use Python 3.10+ without -O. No third-party libraries are required."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import lcm
from random import Random
from time import process_time
import sys


class Solver:
    def __init__(self, costs, edges, rounds, method='filter'):
        costs = list(costs)  # Materialize one-pass iterables before validation.
        assert costs and all(type(x) in (int, F) and x > 0 for x in costs)
        fees = list(map(F, costs))
        self.scale = lcm(*(x.denominator for x in fees))
        self.w = w = [int(x*self.scale) for x in fees]*2
        self.n = n = len(fees)
        assert type(rounds) is int and rounds >= 0
        self.edges = list(edges)
        # On 2n lifted nodes every reachable entry from layer 1 on is
        # at most sum(w), by retaining a simple lifted walk at threshold 0.
        # The finite sentinel dominates those costs and every root fee.
        self.big = B = 16*sum(w)
        d = self.blank()
        for i in range(2*n):
            d[i][i] = 0
        for a,b in self.edges:
            assert 0 <= a < b < n
            d[a][b+n] = d[b+n][a] = d[b][a+n] = d[a+n][b] = 0
        self.tables = [(d,None)]
        self.checks = self.insertions = self.thresholds = 0
        for _ in range(min(n,rounds)):
            A = sorted((d[i][j],i,j) for i,j in combinations(range(2*n),2) if d[i][j]<B)
            self.insertions += len(A)
            self.thresholds += len({h for h,i,j in A})
            d,h = self.floyd(A) if method=='floyd' else self.increment(A,method)
            self.tables.append((d,h))

    def blank(self):
        return [[self.big]*len(self.w) for _ in self.w]

    def increment(self,A,method):
        assert method in ('filter','all')
        w = self.w
        I = range(len(w))
        f,d,t = self.blank(),self.blank(),self.blank()
        for i in I:
            f[i][i] = w[i]
            d[i][i] = t[i][i] = 0
        for h,u,v in A:
            # Snapshot both endpoint rows before updating either orientation.
            a,b = f[u][:],f[v][:]
            if method == 'filter':
                X = [i for i in I if a[i]+w[v]<b[i]]
                Y = [j for j in I if b[j]+w[u]<a[j]]
            else:
                X = Y = I
            self.checks += len(X)*len(Y)
            for i in X:
                row = f[i]
                for j in Y:
                    z = a[i]+b[j]
                    if z<row[j]:
                        row[j] = f[j][i] = z
                        s = h+z-w[i]-w[j]
                        if s<d[i][j]:
                            d[i][j] = d[j][i] = s
                            t[i][j] = t[j][i] = h
        return d,t

    def floyd(self,A):
        I = range(len(self.w))
        d,t = self.blank(),self.blank()
        for i in I:
            d[i][i] = t[i][i] = 0
        for h in sorted({x for x,u,v in A}):
            f = self.blank()
            for i in I:
                f[i][i] = 0
            for x,u,v in A:
                if x>h:
                    break
                f[u][v] = f[v][u] = 0
            for k in I:
                for i in I:
                    if f[i][k]==self.big:
                        continue
                    a = f[i][k]+self.w[k]
                    self.checks += len(I)
                    r,b = f[i],f[k]
                    for j in I:
                        z = a+b[j]
                        if z<r[j]:
                            r[j] = z
            for i in I:
                for j in I:
                    z = h+f[i][j]
                    if z<d[i][j]:
                        d[i][j],t[i][j] = z,h
        return d,t

    def next(self,q,r):
        n,B = self.n,self.big
        assert r>=0 and min(r,n)<len(self.tables) and len(q)==n and set(q)<={-1,0,1}
        fixed = {q[i] for i,j in self.edges if q[i]==q[j]!=-1}
        if len(fixed)==2:
            return 'mismatch',()
        if fixed:
            return 0,()
        r = min(r,n)
        d,t = self.tables[r]
        Q = [i for i in range(n) if q[i]>=0]
        best = min((self.w[i]+d[i][i+n],i,i+n,True) for i in range(n))
        for i in Q:
            for j in Q:
                v = j+n*(q[i]==q[j])
                best = min(best,(d[i][v],i,v,False))
        z,x,y,cycle = best
        if z>=B:
            return 'inf',()
        while True:
            h = t[x][y]
            old = self.tables[r-1][0]
            I = range(2*n)
            dist,pred = [B]*(2*n),[None]*(2*n)
            dist[x] = 0
            left = set(I)
            while left:
                a = min(left,key=lambda i:(dist[i],i))
                if a==y:
                    break
                left.remove(a)
                for b in left:
                    cand = dist[a]+self.w[b]
                    if old[a][b]<=h and cand<dist[b]:
                        dist[b],pred[b] = cand,a
            assert h+dist[y]-self.w[y]==d[x][y]
            packet = {x} if cycle else set()
            p = pred[y]
            while p!=x:
                packet.add(p%n)
                p = pred[p]
            packet = tuple(sorted(i for i in packet if q[i]<0))
            if packet:
                return F(z,self.scale),packet
            r -= 1
            d,t = self.tables[r]
            assert r>0 and d[x][y]+(self.w[x] if cycle else 0)==z


def check_game(cost,edges,counts):
    n = len(cost)
    worlds = [(truth,bits) for truth in (0,1) for bits in product((0,1),repeat=n)
              if all(bits[i]==truth or bits[j]==truth for i,j in edges)]
    S = Solver(cost,edges,n)
    big = 1+sum(cost)
    def play(belief,packet,r):
        groups = {}
        for t,y in belief:
            key = tuple(y[i] for i in packet)
            groups.setdefault(key,[]).append((t,y))
        return min(big,sum(cost[i] for i in packet)+
                   max(value(tuple(g),r-1) for g in groups.values()))
    @lru_cache(None)
    def value(belief,r):
        if len({t for t,y in belief})==1:
            return 0
        if not r:
            return big
        unknown = [i for i in range(n) if len({y[i] for t,y in belief})==2]
        return min((play(belief,P,r) for k in range(1,len(unknown)+1)
                    for P in combinations(unknown,k)),default=big)
    for q in product((-1,0,1),repeat=n):
        belief = tuple((t,y) for t,y in worlds if all(a<0 or a==b for a,b in zip(q,y)))
        if not belief:
            counts['rejected_pairs'] += 1
        for r in range(n+1):
            z,p = S.next(q,r)
            want = value(belief,r) if belief else 'mismatch'
            if want==big:
                want = 'inf'
            assert z==want,(q,r,z,want,cost,edges)
            if z in ('mismatch','inf',0):
                assert not p
                counts[str(z)] += 1
            else:
                assert p and all(q[i]<0 for i in p) and play(belief,p,r)==z
                counts['packet'] += 1
    counts['cases'] += 1


def test():
    counts = dict(cases=0,mismatch=0,inf=0,packet=0,rejected_pairs=0)
    counts['0'] = 0
    for n in range(1,5):
        e = list(combinations(range(n),2))
        for mask in range(1<<len(e)):
            graph = [b for i,b in enumerate(e) if mask>>i&1]
            for costs in ([1]*n,[F(i+2,2*i+1) for i in range(n)]):
                check_game(costs,graph,counts)
    c5 = [(0,1),(1,2),(2,3),(3,4),(0,4)]
    check_game([10]*5+[1],c5+[(0,5)],counts)
    check_game([7,2,4,8,1],c5,counts)
    for fees in ([2**53,1,1],[2**1200,F(1,103),F(2,101)]):
        check_game(fees,[(0,1),(1,2),(0,2)],counts)
    rejected = counts.pop('rejected_pairs')
    assert (counts['mismatch'], rejected) == (1668, 296)
    print('world minimax',counts,'instance-history-horizon cases',sum(counts.values())-counts['cases'])
    print('inconsistent instance-history pairs', rejected)
    print('leaf',Solver([10]*5+[1],c5+[(0,5)],3).next([-1]*6,3))


def compare(timed):
    print('n density edges thresholds inserts floyd all filter', *(['CPU_seconds_F_A_X'] if timed else []))
    for n in [8,12,16,20,24]:
        for density in ('path','dense','clique'):
            rng = Random(n)
            e = [(i,j) for i,j in combinations(range(n),2)
                 if j==i+1 or (i,j)==(0,2) or density=='clique'
                 or (density=='dense' and rng.random()<0.45)]
            w = Random(31*n).sample(range(1,10000),n)
            rows = []
            times = []
            for method in ('floyd','all','filter'):
                start = process_time()
                s = Solver(w,e,3,method)
                times.append('%.6f'%(process_time()-start))
                if not rows:
                    ref = s.tables
                assert s.tables==ref
                rows.append(s.checks)
            print(n,density,len(e),s.thresholds,s.insertions,*rows,*(times if timed else []),flush=True)


if __name__=='__main__':
    if not __debug__: raise RuntimeError("Enable assertions to run the checks")
    test()
    compare('--time' in sys.argv)

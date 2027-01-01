"""Exhaustive five-vertex check. Pure CPython. No project imports."""
from itertools import combinations,product
from functools import lru_cache
from collections import Counter
import math
INF=math.inf
n=5
V=range(n)
edges=list(combinations(V,2))
unread=-1
def charge(price, remainder):
    return INF if remainder == INF else price + remainder
def layer(D,w):
    # Minimize walk toll independently at each allowed threshold, by relaxation.
    R={}
    for h in sorted(set(D.values())):
        E=[e for e in D if D[e]<=h]
        for src in V:
            dist={(src,0):0}
            for _ in range(2*n):
                d=dict(dist)
                for i,j,p in E:
                    for bit in (0,1):
                        if (i,bit) not in dist:continue
                        val=dist[i,bit]+(0 if (i,bit)==(src,0) else w[i])
                        if val<d.get((j,p^bit),INF):d[j,p^bit]=val
                if d==dist:break
                dist=d
            for (dst,bit),v in dist.items():
                e=(src,dst,bit)
                R[e]=min(R.get(e,INF),h+v)
    return R
def table(E,w):
    D={(i,i,0):0 for i in V}
    for i,j in E:D[i,j,1]=D[j,i,1]=0
    layers=[]
    for r in range(n+1):
        U=min(charge(w[i],D.get((i,i,1),INF)) for i in V)
        layers.append((U,D))
        if r<n:D=layer(D,w)
    return layers
@lru_cache(None)
def options(y):
    left=[i for i in V if y[i]==unread]
    batches=[]
    for m in range(1,len(left)+1):
        for batch in combinations(left,m):
            child=[]
            for replies in product((0,1),repeat=m):
                z=list(y)
                for k,v in zip(batch,replies):z[k]=v
                child.append(tuple(z))
            batches.append((batch,child))
    return batches
def run():
    ys=list(product((-1,0,1),repeat=n))
    for w in [(1,)*n,(2,3,5,7,11)]:
        cnt=Counter()
        for bits in range(1<<len(edges)):
            E=[e for j,e in enumerate(edges) if bits>>j&1]
            # Brute game. Every partial response compatible with two truths continues.
            # Compatible with one truth => zero. Incompatible replies are excluded.
            state={y:2-len({y[i] for i,j in E if y[i]==y[j]!=unread}) for y in ys}
            T=table(E,w)
            history=[y for y in ys if state[y]]
            cnt['rejected histories']+=len(ys)-len(history)
            menus={y:[(sum(w[j] for j in b),[z for z in child if state[z]]) for b,child in options(y)] for y in history if state[y]==2}
            for r,(u,d) in enumerate(T):
                values={}
                for y in history:
                    if state[y]==1:cost=0
                    elif r==0:cost=INF
                    else:cost=min((charge(fee,max(prev[z] for z in replies)) for fee,replies in menus[y]),default=INF)
                    values[y]=cost
                    obs=[i for i in V if y[i]!=unread]
                    candidate=min(u,min((d.get((i,j,1^y[i]^y[j]),INF) for i in obs for j in obs),default=INF))
                    if cost!=candidate:raise ValueError((E,w,y,r,cost,candidate))
                    cnt['compared']+=1
                    cnt['zero' if not cost else 'infinite' if cost==INF else 'positive']+=1
                prev=values
        print(w,dict(cnt),flush=True)
if __name__=='__main__':run()

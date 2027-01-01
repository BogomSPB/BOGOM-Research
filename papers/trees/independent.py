"""Independent product saturation. No project imports. CPython 3.10+."""
from itertools import product
from collections import Counter
import math
def saturate(c0,ops):
    # Keys are product states. Independent best leaf costs and path vertex counts.
    cur={c0:(1,1)}
    while True:
        new=cur.copy()
        for k,op in ops:
            for args in product(cur,repeat=k):
                dest=op(args)
                old=new.get(dest,(math.inf,math.inf))
                new[dest]=(min(old[0],sum(cur[i][0] for i in args)),min(old[1],1+max(cur[i][1] for i in args)))
        if cur==new:break
        cur=new
    return cur

def compare(cur, output):
    diff=[v for q,v in cur.items() if output(q)]
    return tuple(min(x[i] for x in diff) for i in (0,1)) if diff else None
def check3():
    # A single binary operation and one nullary symbol. Relabel states to pin the constant to 0.
    # After global output inversion one state is singled out. The two-state competitor
    # either has constant output, or labels state 0 to match the constant leaf.
    cnt=Counter()
    for a in product(range(3),repeat=9):
        known={0}
        for _ in range(2):known|={a[3*i+j] for i in known for j in known}
        if len(known)<3:continue
        for singled in range(3):
            # Two equal-output states must separate by at least one elementary context.
            i,j=[x for x in range(3) if x!=singled]
            if not any((a[u]==singled)!=(a[v]==singled) for t in range(3) for u,v in [(3*i+t,3*j+t),(3*t+i,3*t+j)]):continue
            cnt['targets']+=1
            base=int(singled==0)
            for b in [None]+list(product(range(2),repeat=4)):
                def step(args):
                    (x,s),(y,t)=args
                    return a[x*3+y],b[s*2+t] if b else 0
                res=compare(saturate((0,0),[(2,step)]),lambda q:(q[0]==singled)!=(q[1]^base))
                if not res or res[0]>8 or res[1]>4:raise ValueError((a,b,singled,res))
                cnt['pairs']+=1
                cnt['worst leaves']=max(cnt['worst leaves'],res[0])
                cnt['worst path']=max(cnt['worst path'],res[1])
    print(dict(cnt),flush=True)
def extremal():
    count=0
    for n in range(2,13):
        for d in range(2,5):
            def up(args):return tuple(min(cap,min(z[i] for z in args)+1) for i,cap in enumerate((n-1,n-2)))
            def down(args):return tuple(max(0,min(z[i] for z in args)-1) for i in (0,1))
            # Changing h relabels outputs but never changes the reachable states.
            states=saturate((0,0),[(d,up),(d,down)])
            for h in range(2,n+1):
                ans=compare(states,lambda q:min(h-1,q[0])!=min(h-1,q[1]))
                count+=1
                if ans!=((d+1)*d**(n-1)-d**h,2*n-h):raise ValueError((n,d,h,ans))
                if (n,d,h)==(5,2,2):print('example',n,d,h,ans,flush=True)
    print('extremal pairs',count,flush=True)
if __name__=='__main__':check3();extremal()

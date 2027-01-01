"""Check the model article's raw counts and two parameter witnesses from decimal inputs."""
from csv import DictReader
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as D
P=Path(__file__).resolve().parent
def rows(name):
    with (P/(name+'.csv')).open() as f:
        yield from DictReader(f)
signs=list(rows('signs'))
issued=[x for x in signs if int(x['issued'])]
wrong=sum(int(x['issued'])*D(x['x'])<0 for x in issued)
diff=[abs(D(x['forecast'])-D(x['observed'])) for x in rows('responses')]
print('signs, issued, wrong, reversed wrong, decimal response entries, max abs')
print(len(signs),len(issued),wrong,len(issued)-wrong,len(diff),max(diff))
assert (len(signs),len(issued),wrong,len(diff))==(16384,16265,15522,65536)
# Solve one right hand side at a time by exact forward elimination and substitution.
I=range(8)
def solve(a,b):
    v=[list(row)+[r] for row,r in zip(a,b)]
    for k in I:
        t=next(i for i in range(k,8) if v[i][k])
        v[k],v[t]=v[t],v[k]
        for j in range(k+1,8):
            c=v[j][k]/v[k][k]
            v[j]=[x-c*y for x,y in zip(v[j],v[k])]
    x=[0]*8
    for i in reversed(I):x[i]=(v[i][-1]-sum(v[i][j]*x[j] for j in range(i+1,8)))/v[i][i]
    return x
raw=sorted([x for x in rows('readings') if x['world']=='5'],key=lambda x:int(x['object']))
assert len(raw)==80
commands=[[F(x['d'+str(j)]) for j in I] for x in raw[:8]]
A=[solve(commands,[F(x['yd'+str(j)])-F(x['y'+str(j)]) for x in raw[:8]]) for j in I]
forward=[max((j for j in I if i!=j),key=lambda j:abs(A[i][j])) for i in I]
assert sorted(forward)==list(I)
assert max(abs(A[i][j]/A[i][i]-(i==j)-F(6,25)*(j==forward[i])) for i in I for j in I)<F(1,10**10)
reverse=[forward.index(i) for i in I]
Z=[[round(z,9) for z in solve(A,[F(x['y'+str(j)]) for j in I])] for x in raw]
runs=[]
for t in (402,574):
    w=[F(i,1000) for i in (656,376,414,701,450,702,t,531)]
    r=F(437,1000)
    X={(j,i):(r*(w[i]*z[forward[i]]+(1-w[i])*z[reverse[i]])-z[i])/(1-r) for j,z in enumerate(Z) for i in I}
    slack=min(min(abs(x)-F(6,100),(F(78,100) if j<16 else 1)-abs(x)) for (j,i),x in X.items())
    print(t,'x[49,6]',float(X[49,6]),'minimum slack across 640 bounds',float(slack))
    assert slack>0
    runs.append(X)
flip=[k for k in runs[0] if runs[0][k]*runs[1][k]<0]
assert flip==[(49,6)]
print('different signs (including calibration offset)',flip)

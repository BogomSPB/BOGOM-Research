"""Regenerate the F11 mechanism and replay the fitted search policy with NumPy.
Synthetic inputs only. No imports from the verification program.
"""
from pathlib import Path
from dataclasses import dataclass
import numpy as np
if not __debug__:
    raise RuntimeError("Run without -O")

HOME = Path(__file__).resolve().parent
I,J = np.triu_indices(8,1)


def world(seed):
    # Keep the original stream order, including unused draws.
    obj = np.random.default_rng([51133,11,seed])
    local = obj.standard_normal((80,8))
    shared = obj.standard_normal((80,1))
    u = obj.random((80,8))
    local[:16] += .2*shared[:16]
    local[16:] += .78*shared[16:]
    mag = .06+.72*u**1.25
    mag[16:] = .06+.94*(1.-(1.-u[16:])**1.9)
    x = mag*np.where(local>=0.,1.,-1.)
    rng = np.random.default_rng([51109,11,seed])
    ring = rng.permutation(8)
    S = np.zeros((8,8))
    S[ring,np.roll(ring,-1)] = 1.
    rng.permutation(8)
    rng.permutation([-1.]*4+[1.]*4)
    D = np.diag(rng.uniform(.78,1.28,8))
    rng.uniform(.62,1.24,8)
    rng.uniform(.27,.55,8)
    A = D@(np.eye(8)+.24*S)
    weight = rng.uniform(.28,.72,(8,1))
    W = weight*S+(1.-weight)*S.T
    rho = rng.uniform(.38,.61)
    B = -(1.-rho)*np.linalg.inv(np.eye(8)-rho*W)
    z = x@B.T
    return x,z,lambda d:(z+d)@A.T


# Inverse candidate selection and adaptive probes.

def limit(x):return np.clip(x,-1.,1.)
def rms(x):return float(np.sqrt(np.mean(np.square(x))))
def solve(D,Y,reg):
    if not reg:return np.linalg.lstsq(D,Y,rcond=1e-10)[0]
    return np.linalg.solve(D.T@D+reg*np.eye(D.shape[1]),D.T@Y)
def basis(y,name,pre=None):
    if name=='linear':return y
    u=y if pre is None else y@pre
    if name=='project':return np.hstack((u,u*abs(u),u**3,np.tanh(2*u)))
    if name=='cubic':return np.hstack((y,y**2,y**3))
    if name=='pairs':return np.hstack((y,y**2,y[:,I]*y[:,J]))
    if name=='mixed':return np.hstack((y,y**2,y**3,y[:,I]*y[:,J],y*abs(y)))
    if name=='odd':return np.hstack((y,y*abs(y),np.tanh(1.7*y),y**3))
    if name=='kernel':
        q=np.random.default_rng(5151)
        w=q.normal(0,.61,(8,80))
        b=q.uniform(-np.pi,np.pi,(1,80))
        return np.hstack((y,np.cos(y@w+b)-np.cos(b)))
    raise KeyError(name)
@dataclass
class Rule:
    kind:str
    w:np.ndarray
    pre:object=None
    def __call__(self,y):
        return basis(y,self.kind,self.pre)@self.w
def inverse(y,z,d,name):
    if name=='diag':
        v=z-y
        return Rule('linear',np.diag((d*v).sum(0)/((v*v).sum(0)+1e-12)))
    pre=solve(z-y,d,1e-4) if name=='project' else None
    diff=basis(z,name,pre)-basis(y,name,pre)
    lam=0 if name=='linear' else .001 if name=='kernel' else .0001
    return Rule(name,solve(diff,d,lam),pre)
def collect(y,query,adaptive):
    rng=np.random.default_rng(5100)
    Y=[];D=[];Z=[]
    for i in range(11):
        d=rng.uniform(-.86,.86,(16,8))
        if i<8 and i%2==1 and adaptive:
            one=inverse(*map(np.vstack,(Y,Z,D)),'linear')
            center=limit(-one(y))
            d=limit(center+(.12 if i in (3,7) else .43)*d)
        Y.append(y);D.append(d);Z.append(query(d))
    return tuple(np.vstack(m) for m in (Y,Z,D))
def search(baseline,probe):
    """No state labels or hidden parameters. Freeze the fitted maps before scoring."""
    y = baseline[:16].copy()
    log = []
    def query(d):
        r = probe(d,0)
        log.append((d,r))
        return r
    data = collect(y,query,True)
    y,v,d = data
    grades = {}
    for kind in ('linear','cubic','odd','project','pairs','mixed','kernel'):
        g = inverse(y[:128],v[:128],d[:128],kind)
        e = g(v[128:])-g(y[128:])-d[128:]
        grades[kind] = rms(e)+.00003*g.w.shape[0]
    best = min(grades,key=grades.get)
    # This series selected linear in each world. No alternative branch needed.
    assert best == 'linear'
    g = inverse(y,v,d,best)
    est = g(y)
    f = Rule('linear',solve(np.vstack((est,est+d)),np.vstack((y,v)),0))
    init = g(baseline[16:])
    d1 = limit(-init)
    r1 = g(probe(d1,16))
    x1 = r1-d1
    small = np.max(abs(r1),axis=1)<1e-6
    offset = np.random.default_rng(5113).uniform(-.31,.31,x1.shape)
    d2 = limit(-x1+small[:,None]*offset)
    x2 = g(probe(d2,16))-d2
    state = np.where(small[:,None],x1,x2)
    issued = np.where((abs(state)>.008+1.5*abs(x1-x2)) & (abs(state)<=1.075),
                      np.where(state>=0,1,-1),0)
    return state,issued,f,log[0]


def run(w):
    seed = 510000+w
    x,z,read = world(seed)
    y = read(np.zeros_like(x))
    def probe(d,start):
        a = np.zeros((80,8))
        a[start:start+len(d)] = d
        return read(a)[start:start+len(d)].copy()
    state,issued,f,(d,v) = search(y,probe)
    test = np.random.default_rng([51199,seed,111]).uniform(-.65,.65,(4,80,8))
    preds = np.stack([f(state+t[16:])-f(state) for t in test])
    effects = np.stack([read(t)[16:]-y[16:] for t in test])
    assert np.max(abs(state-z[16:])) < 1e-12
    return y,d[:8],v[:8],x[16:],state,issued,preds,effects


def main():
    calculated = list(map(np.stack,zip(*(run(w) for w in range(32)))))
    y,d,v,x,state,issued,preds,effects = calculated
    def load(file,cols):
        return np.loadtxt(HOME/file,skiprows=1,usecols=cols,delimiter=',')
    base = load('readings.csv',range(2,10))
    extra = np.genfromtxt(
        HOME/'readings.csv',skip_header=1,usecols=range(10,26),delimiter=',')
    extra = extra.reshape(32,80,16)[:,:8]
    t = load('signs.csv',(3,4,5))
    u = load('responses.csv',(4,5))
    expected = [base,extra[:,:,:8],extra[:,:,8:],*t.T,*u.T]
    assert np.array_equal(issued.ravel(),t[:,2])
    for name,a,b in zip(('y','d','yd','x','estimate','issued','forecast','observed'),
                         calculated,expected,strict=True):
        err = np.max(abs(a.ravel()-b.ravel()))
        print('%s | max abs deviation from record %.6g' % (name,err))
        assert err < 1e-11
    print("regenerated worlds 32 | signs and abstentions match exactly")
    print("response components",preds.size,"| max abs forecast error %.6g" %
          np.max(abs(preds-effects)))
    print("OK")


if __name__ == '__main__':
    main()

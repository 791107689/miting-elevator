from joined import *
import json,os
so=root/'boost.so'
if not so.exists() or so.stat().st_mtime<(root/'enhance.cpp').stat().st_mtime:
 subprocess.run('g++ -O3 -std=c++17 -fPIC -shared enhance.cpp -o boost.so'.split(),cwd=root,check=True)
code=ct.CDLL(str(so))
code.improve.restype=ct.c_double;code.verify.restype=ct.c_int64
def pick(t,v,exact=False):
    v=np.asarray(v,dtype=np.int64 if exact else np.float64).copy()
    act=np.zeros(len(v),np.int32)
    val=(code.verify if exact else code.improve)(len(v),len(t.par),ptr(t.par),ptr(t.act),ptr(v),ptr(act))
    return val,np.flatnonzero(act)
def get8():
    A,_,tag,_,_,_=load()
    e=np.load(root/'data/proof8.npz')
    Q=ints(e['local']>0);Q[-11]=np.load(root/'roweight.npy')
    return A,ints(e['C']),tag,Q,e['X'],e['Y']
def getall():
    A,B,tag,P,x,y=load(full=True)
    _,C,_,Q,_,_=get8()
    return A,np.vstack([B,C[20:]]),tag,np.hstack([P,Q[:,20:]]),None,None
def prep(name,i,j):
    zk=root/f'cache_{name}_{i}_{j}.npz'
    if zk.exists():
        d=np.load(zk)
        return [Tree(None,d['p'+s],d['a'+s],d['h'+s]) for s in ['0','1']],sp.csr_matrix((np.ones(len(d['ia']),dtype=np.int32),(d['ia'],d['ib'])),shape=[len(d['a'+s]) for s in ['0','1']])
    from growth import grow
    raw=grow(getall()) if name=="new" else getall() if name=="full" else get8() if name=='8' else load(name=='small',name=='small')
    g=Pair(raw,i,j)
    g.test()
    a,b=g.t
    ix=g.p==1
    np.savez(zk,ia=g.ia[ix],ib=g.ib[ix],p0=a.par,p1=b.par,a0=a.act,a1=b.act,h0=a.when,h1=b.when)
    return g.t,g.matrix().astype(np.int32)
def fit(w,N=10**12):
    w=np.maximum(0,w);w=w/w.sum()
    a=np.rint(w*N).astype(np.int64);a[a.argmax()]+=N-a.sum()
    assert a.min()>=0 and a.sum()==N
    return a

from expand import *
class Pair:
 def __init__(self,data,ca,cb,verbose=True):
    start=time.time()
    self.t=ta,tb=tree(data,0,ca),tree(data,1,cb)
    if verbose:print('labels',ca,cb,[(len(k.par),len(k.act)) for k in self.t],round(time.time()-start,1),flush=True)
    P=data[3]
    n,m=len(ta.act),len(tb.act)
    val=ta.labels.ravel().astype(np.int64)*m+tb.labels.ravel()
    val=2*val+P.ravel(); val=np.unique(val)
    keys=val//2;bits=val%2
    assert (np.diff(keys)>0).all()
    self.ia=ints(keys//m);self.ib=ints(keys%m);self.p=bits.astype(np.int32)
    if verbose:print('terminals',len(val),'winning',bits.sum(),round(time.time()-start,1),flush=True)
 def test(self):
    for seed in [10,100]:
      gen=np.random.default_rng(seed);vec=[]
      for t in self.t:
         z=gen.random(len(t.act));z[0]=1;z/=np.bincount(t.act+1,z)[t.act+1]
         for r in range(1,len(z)):z[r]*=z[t.par[t.act[r]]]
         vec.append(z)
      assert abs(vec[0][self.ia]@vec[1][self.ib]-1)<1e-9
 def matrix(self):
    idx=self.p==1
    return sp.csr_matrix((np.ones(idx.sum()),(self.ia[idx],self.ib[idx])),shape=[len(t.act) for t in self.t])
 def lp(self):
    A,B=[flow(t) for t in self.t];P=self.matrix()
    n,k=A.shape[1],B.shape[0]
    c=np.zeros(n+k);c[n]=-1
    print('LP size',A.shape,B.shape,P.nnz,flush=True)
    r=linprog(c,A_ub=sp.hstack([-P.T,B.T]),b_ub=np.zeros(B.shape[1]),A_eq=sp.hstack([A,sp.csr_matrix((A.shape[0],k))]),b_eq=np.r_[1,np.zeros(A.shape[0]-1)],bounds=[(0,None)]*n+[(None,None)]*k,method='highs-ds',options=dict(time_limit=60))
    print('solution',r.message,r.fun,flush=True)
    if r.success:
        x=r.x[:n];y=-r.ineqlin.marginals
        assert abs(x@(P@y)+r.fun)<1e-7
        return x,y
if __name__=='__main__':
 a,b=map(int,sys.argv[1:3]);sub='sub' in sys.argv
 game=Pair(load(sub,sub),a,b)
 game.test()
 if 'lp' in sys.argv:game.lp()

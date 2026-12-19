from oracle import *
class Reduce:
 def __init__(self,t,mask):
    assert mask[0] and (mask[t.par[t.act[mask][1:]]]).all()
    self.t=t
    counts=np.bincount(t.act[mask]+1,minlength=1+len(t.par))
    assert np.array_equal(counts[1:]>0,mask[t.par])
    idx=np.flatnonzero(mask)
    keep=counts>1;keep[0]=True
    v=keep[t.act+1]&mask
    self.big=np.flatnonzero(v)
    self.idx=idx
    L=np.cumsum(v)-1
    for i in idx[~v[idx]]: L[i]=L[t.par[t.act[i]]]
    self.subset=L[idx]
    self.root=Tree(None,ints(L[t.par[keep[1:]]]),ints((keep.cumsum()-2)[t.act[self.big]+1]),ints(t.when[keep[1:]]))

 def recover(self,v,N):
    t=self.root
    x=np.zeros(len(v),np.int64);x[0]=N
    L=np.argsort(t.act[1:],kind='stable')+1
    groups=np.bincount(t.act[1:]).cumsum()
    w=np.maximum(v,0.)
    for g,par in enumerate(t.par):
        if x[par]==0:continue
        ids=L[(groups[g-1] if g else 0):groups[g]]
        z=w[ids]
        if not z.sum():x[ids[0]]=x[par]
        else:x[ids]=fit(z,x[par])
    a=np.zeros(len(self.t.act),np.int64);a[self.idx]=x[self.subset]
    return a
def solve(a,b,Q):
    A,B=flow(a),flow(b)
    n,k=A.shape[1],B.shape[0]
    c=np.zeros(n+k);c[n]=-1
    r=linprog(c,A_ub=sp.hstack([-Q.T,B.T]),b_ub=np.zeros(B.shape[1]),A_eq=sp.hstack([A,sp.csr_matrix((A.shape[0],k))]),b_eq=np.r_[1,np.zeros(A.shape[0]-1)],bounds=[(0,None)]*n+[(None,None)]*k,method='highs-ds',options=dict(time_limit=90,dual_feasibility_tolerance=1e-9, primal_feasibility_tolerance=1e-9))
    assert r.success,r.message
    x=r.x[:n];y=-r.ineqlin.marginals
    assert abs(x@(Q@y)+r.fun)<1e-6
    return x,y
def play(name,ta,tb,steps=200):
 tic=time.time()
 (a,b),P=prep(name,ta,tb);PT=P.T.tocsr()
 m,n=P.shape
 M=np.zeros(m,bool);L=np.zeros(n,bool)
 M[pick(a,np.zeros(m))[1]]=True;L[pick(b,np.zeros(n))[1]]=True
 best=-1;worst=10**12+1;N=10**12
 if (root/f"warm_{name}_{ta}.npz").exists():
    d=np.load(root/f"warm_{name}_{ta}.npz")
    M|=d['X']>0;L|=d['Y']>0
 if (root/f'pre_{name}.npz').exists():
    c=ct.CDLL(str(root/'parallel.so'));d=np.load(root/f'pre_{name}.npz')
    for k,g,t in [('m',M,a),('l',L,b)]:
       g[:]=d[k]
       c.closure(len(g),len(t.par),ptr(t.par),ptr(t.act),ptr(g))
       print('active',k,g.sum(),len(g),flush=True)
 for i in range(steps):
    B=Reduce(b,L);A=Reduce(a,M)
    q=P[A.idx,:][:,B.idx].tocoo()
    Q=sp.csr_matrix((q.data.astype(float),(A.subset[q.row],B.subset[q.col])),shape=(len(A.big),len(B.big)))
    x,y=solve(A.root,B.root,Q)
    u,v=A.recover(x,N),B.recover(y,N)
    h,r=pick(a,P@v,True);k,s=pick(b,-(PT@u),True)
    l=-k
    if l>best: X=u;best=l
    if h<worst: Y=v;worst=h
    print(i,Q.shape,Q.nnz,round(x@(Q@y),9),l/N,h/N,best/N,worst/N,round(time.time()-tic,2),flush=True)
    assert 0<=best<=worst<=N
    if i%20==0 or worst-best<1000 or i+1==steps:
        for t,w in zip((a,b),(X,Y)):
            assert w.min()>=0 and w[0]==N and np.all((flow(t)@w)[1:]==0)
        np.savez_compressed(root/f'fast_{name}_{ta}_{tb}',X=X,Y=Y,lo=best,hi=worst,N=N)
    if worst-best<1000:break
    M[r]=True;L[s]=True
    if i<200 and i%2==0:
        diff=PT@u
        out=np.zeros(n,np.int32)
        c.parallelCut(n,len(b.par),ptr(b.par),ptr(b.act),ptr(b.when),ptr(diff),ptr(out),24,ct.c_int64(int(worst)+1))
        j=out>0
        L[j]=True
        if i<50 or i%8==0:
            fav=P@out.astype(np.int64)
            _,aux=pick(a,fav,True);M[aux]=True
    if i%10==0:np.savez_compressed('latest.npz',m=M,l=L)
 print('FINAL',name,ta,tb,best,worst,N,flush=True)
if __name__=='__main__':play(sys.argv[1],*map(int,sys.argv[2:]))

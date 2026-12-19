from fast import *
from scipy.optimize import milp,LinearConstraint,Bounds
(a,b),P=prep('new',50,50)
data=np.load('fast_new_50_50.npz');X=data['X'];Y=data['Y'];N=int(data['N'])
r=np.rint(Y*12./N).astype(np.int64)
assert np.all((flow(b)@r)[1:]==0) and pick(a,P@r,True)[0]==6
I=np.flatnonzero(X);S=P[I].tocsr();D=flow(a)[:,I].tocsr();D=D[np.diff(D.indptr)>0]
print('size',len(I),S.shape,D.shape,flush=True)
base=(P.T@X)
slack=base.copy();best=np.full(len(b.par),2*N,dtype=np.int64)
for i in range(len(slack)-1,0,-1):
 h=b.act[i]
 if slack[i]<best[h]:
    slack[b.par[h]]+=slack[i]-(best[h] if best[h]<2*N else 0)
    best[h]=slack[i]
slack[1:]-=best[b.act[1:]]
slack[0]-=N//2
assert slack[0]==-1 and min(slack[1:])==0
keep=slack<1000000
for i in range(1,len(keep)):
 if keep[i]:keep[i]=keep[b.par[b.act[i]]]
F=flow(b).T.tocsr()[keep][:,np.r_[False,keep[b.par]]]
Z=sp.hstack([-S.T.tocsr()[keep],F]).tocsr()
A=sp.hstack([D,sp.csr_matrix((len(D.indptr)-1,F.shape[1]))]).tocsr()
print(Z.shape,Z.nnz,A.shape,flush=True)
for n in (3,6,12,60,120):
 n1=len(I);n2=F.shape[1]
 opt=milp(np.zeros(Z.shape[1]),integrality=np.r_[np.ones(n1),np.zeros(n2)],bounds=Bounds(np.r_[np.full(n1,-10*n),np.full(n2,-np.inf)],np.r_[np.full(n1,10*n),np.full(n2,np.inf)]),constraints=[LinearConstraint(A,0,0),LinearConstraint(Z,-np.inf,slack[keep]*n)],options={'time_limit':25.})
 print(n,opt.message,flush=True)
 if opt.x is None:continue
 z=X*n;z[I]+=np.rint(opt.x[:n1]).astype(np.int64)
 assert z[0]==N*n and z.min()>=0 and np.all((flow(a).astype(np.int64)@z)[1:]==0)
 assert -pick(b,-(P.T@z),True)[0]==N*n//2
 print('exact half!',n,flush=True)
 np.savez_compressed('proof_new_50_50.npz',X=z,Y=r*(N*n//12),lo=N*n//2,hi=N*n//2,N=N*n)
 break

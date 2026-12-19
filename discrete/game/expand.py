import ctypes as ct, numpy as np, scipy.sparse as sp, sys,time,subprocess,resource
from pathlib import Path
from scipy.optimize import linprog
from collections import namedtuple
root=Path(__file__).resolve().parent
so=root/'split.so'
if not so.exists() or max((root/f).stat().st_mtime for f in ['split.cpp','engine.hpp'])>so.stat().st_mtime:
 subprocess.run('g++ -O3 -std=c++17 -fPIC -fopenmp -shared split.cpp -o split.so'.split(),cwd=root,check=True)
lib=ct.CDLL(str(so));lib.tree.restype=ct.c_void_p
def ptr(x):return ct.c_void_p(x.ctypes.data)
def ints(v):return np.ascontiguousarray(v,np.int32)
def load(ia=False,ib=False,full=False,original=False):
 a=np.load(root/'data/merged.npz');s=np.load(root/'data/resolve.npz')
 T=a['T'];M=a['manual'];ans=s['answers'][:,0];n=(T==0).sum()
 T[T==0]=ans[:n];M[M==0]=ans[n:]
 assert not (ans==0).any()
 A=a['A'];B=a['B'];X=np.zeros((2,len(A)+22));Y=np.zeros(len(B),np.int64)
 X=X.astype(np.int64)
 for p,key,i,w in np.loadtxt(root/'data/mix.csv',delimiter=',',skiprows=1,dtype=np.int64):X[p,i]=w
 for j,w in np.loadtxt(root/'data/bobmix.csv',delimiter=',',skiprows=1,dtype=np.int64):Y[j]=w
 assert X.sum()==Y.sum()==10**14
 mask=np.flatnonzero(s['I'][0]==57)
 assert len(mask)==2421 and (s['I'][:,mask]==57).all()
 P=ints(np.vstack((T.reshape(-1,len(B)),M.T))>0)
 if not original and (root/"rowbase.npy").exists():P[-11]=np.load(root/"rowbase.npy")
 x=np.r_[X[:,:len(A)].ravel(),X[:,len(A):].sum(0)]
 tag=ints([(-1,i,p) for p in range(2) for i in range(len(A))]+[(k,0,int(9<=k<13)) for k in range(22)])
 ii=np.flatnonzero(x) if ia else np.arange(len(x));jj=np.arange(len(Y)) if full else (np.flatnonzero(Y) if ib else mask)
 return ints(A),ints(B[jj]),ints(tag[ii]),P[np.ix_(ii,jj)],x[ii],Y[jj]
Tree=namedtuple('Tree','labels par act when')
def tree(data,side,last):
 A,B,tag,P,x,y=data
 assert all(z.flags.c_contiguous and z.dtype==np.int32 for z in (A,B,tag,P))
 lab=np.full(P.shape,-1,np.int32)
 if last==0:
    size=P.shape[side]
    lab[:]=(np.arange(size)+1).reshape((-1,1) if side==0 else (1,-1))
    return Tree(lab,ints([0]),ints([-1]+[0]*size),ints([0]))
 counts=np.zeros(3,np.int32)
 obj=lib.tree(side,*P.shape,last,*map(ptr,(A,B,tag,lab,P,counts)))
 par=np.empty(counts[0],np.int32);act=np.empty(counts[1],np.int32);secs=np.empty_like(par)
 lib.readtree(ct.c_void_p(obj),ptr(par),ptr(act),ptr(secs))
 return Tree(lab,par,act,secs)
def flow(t):
 l,p,a,w=t
 return sp.csr_matrix((np.r_[np.ones(len(a)),-np.ones(len(p))],(np.r_[a+1,1+np.arange(len(p))],np.r_[np.arange(len(a)),p])),shape=(len(p)+1,len(a)))
def br(t,P,w,side):
 # Optimal score against a fixed integer distribution of the other player's scripts.
 lab,p,a,h=t
 score=np.zeros(len(a),np.int64)
 for j in np.flatnonzero(w):
    L,V=(lab[:,j],P[:,j]) if not side else (lab[j],1-P[j])
    ii=np.unique(L[V==1])
    score[ii]+=w[j]
 best=np.zeros(len(p),np.int64)
 for r in range(len(a)-1,0,-1):
    k=a[r]
    if score[r]>best[k]:
        score[p[k]]+=score[r]-best[k];best[k]=score[r]
 assert 0<=score[0]<=10**14
 return int(score[0] if side==0 else 10**14-score[0])

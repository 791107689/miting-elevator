from adaptive import *
from growth import grow
import tempfile
H=ints(np.vstack([chosen(),np.load('late.npz')['G']]))
A,B,T,P,_,_=grow(getall())
ix=np.load(root/'data/proof8.npz')['ia'];jj=np.r_[ix,np.arange(3592,4551)]
assert np.array_equal(B[jj],get8()[1])
src=(root/'engine.hpp').read_text().replace('if(x.h&&y.h&&x.door[0]>=OPEN&&x.door[1]>=OPEN)return 2;','')
assert 'return 2;' not in src[src.index('int resolve_one('):]
with tempfile.TemporaryDirectory() as td:
 out=Path(td)/'plain.so'
 subprocess.run('g++ -O3 -std=c++17 -shared -fPIC -fopenmp -x c++ - -o'.split()+[str(out)],input=src,text=True,check=True)
 plain=ct.CDLL(str(out))
 u,v=np.indices((2*len(H),len(B)));u=u.ravel();v=v.ravel()
 ix=ints(np.c_[np.full(len(u),-1),u%len(H),v,u//len(H)])
 R=np.zeros((len(ix),2),np.int32)
 plain.resolve_batch(len(ix),ptr(ix),ptr(H),ptr(B),ptr(R))
 assert np.all(R[:,0]!=0)
 W=R[:,0].reshape(2,len(H),-1)>0
 assert np.array_equal(W[:,:24].reshape(48,-1),P[-48:])
 assert np.array_equal(W[0][:,jj],W[1][:,jj])
 assert np.array_equal(W[0][:,jj],scor(H,ints(B[jj]))>0)
 print('direct check',len(u),'OK',np.unique(R[:,0],return_counts=True))
 q=np.load('data/bad0_50.npz')['bad']
 C=cover(W[0][:,jj],q)
 print('direct triple wins, cumulative',np.maximum.accumulate(C,axis=0).sum(1))
 print('10F vs eight',W[0][0,jj].sum(),'of 979',q[C[0]][:3])
 print('10F full',W[:,0,:].sum(1),'of 4551')

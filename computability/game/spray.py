from get import *
from itertools import product
subprocess.run('g++ -O3 -std=c++17 -shared -fPIC -fopenmp spray.cpp -o libspray.so'.split(),cwd=root,check=True)
so=ct.CDLL(str(root/'libspray.so'))
rows,R=loadto()
def test(G):
 G=ints(G);Z=np.zeros((len(rows),len(G)),np.int32)
 so.sweepall(len(rows),ptr(rows),ptr(tag),ptr(A),ptr(b),len(G),ptr(G),ptr(Z))
 ii=np.r_[0,np.flatnonzero(np.diff(rows[:,0]))+1]
 W=np.add.reduceat((Z>0)*rows[:,2,None],ii,axis=0)
 mx=W.max();i,j=np.unravel_index(W.argmax(),W.shape)
 print(len(G),mx,rows[ii[i],0],G[j],flush=True)
 print('best split',np.add.reduceat(Z.max(1).clip(0,1)*rows[:,2],ii).max(),flush=True)
 for k in [10,11,12]:
    u=np.flatnonzero(W.max(1)>=k)
    print(k,len(u),rows[ii[u[:8]],0],flush=True)
 ix=rows[:,0]==rows[ii[i],0]
 for r0,z0 in zip(rows[ix],Z[ix,j]):print(J[r0[1]],r0[2],z0,flush=True)
 return Z
if __name__=='__main__':
 for i,G in enumerate([list(product(range(13),range(1,14),[0],[0])),list(product(range(0,16,2),[2,5,8,9,10,11,12,13],[2,5,8,13],[0,1,2]))]):
    Z=test(G)
    np.savez_compressed(f'work/plan{i}.npz',Z=Z,G=G)

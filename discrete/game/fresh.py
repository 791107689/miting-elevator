from oracle import *
def gens():
 for t in range(26,43):
  for f in [1,2,3,4,5,6,7,8,9,10,11,13]:
   for mode,wt,dest in [(0,0,1)]+([(1,w,1) for w in range(1,20)]+[(9,0,j) for j in range(2,14) if j!=f]+[(2,0,1),(3,0,1),(4,0,1),(7,0,1),(8,0,1)] if f!=1 else []):
    for pre in ([0,1] if t>26 else [0]):
     g=[1,t-1,0,pre,0,1,2]+[f,0]*4+[0]*4+[mode]*4+[wt,dest,1]
     yield g
G=ints(list(gens()))
def scor(g,B):
 u,v=np.indices((len(g),len(B)));u=u.ravel();v=v.ravel()
 ix=ints(np.c_[np.full(len(u),-1),u,v,np.zeros(len(u))])
 R=np.zeros((len(ix),2),np.int32)
 lib.resolve_batch(len(ix),ptr(ix),ptr(g),ptr(B),ptr(R))
 if (R[:,0]==0).any():print('undecided',np.count_nonzero(R[:,0]==0),flush=True)
 return R[:,0].reshape(-1,len(B))
def cover(d,combos):
 W=d>0
 C=np.ones((len(W),len(combos)),bool)
 for j in range(combos.shape[1]):C&=W[:,combos[:,j]]
 return C
def greedy(C):
 rem=np.ones(C.shape[1],bool);sel=[]
 while rem.sum():
    a=C[:,rem].sum(1);i=a.argmax()
    if a[i]==0:break
    print('new',i,'covers',a[i],'of',rem.sum(),flush=True)
    sel.append(i);rem&=~C[i]
 return sel,rem
if __name__=='__main__':
 A,B,T,P,x,y=get8()
 q=np.load(root/'data/bad0_50.npz')['bad'];J,z=np.unique(q,return_inverse=True)
 print('data',G.shape,len(J),flush=True)
 Z=scor(G,ints(B[J]));C=cover(Z,z.reshape(q.shape))
 print('max',C.sum(1).max(),'unmet',len(q)-C.any(0).sum(),flush=True)
 sel,rem=greedy(C)
 for i in sel:print(i,G[i],flush=True)
 print(q[rem][:10])
 np.savez_compressed('fresh.npz',G=G[sel],W=Z[sel],I=J,Q=q[rem],ids=sel)

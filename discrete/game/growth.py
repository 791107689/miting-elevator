from oracle import *
def grow(d,n=24):
 A,B,tag,P,_,_=d
 H=ints(np.vstack([np.load(root/(n+'.npz'))['G'] for n in ['fresh','next0','next1']]))
 if n>=28:H=ints(np.vstack([H,np.load(root/'late.npz')['G']]))
 if n>=30:H=ints(np.vstack([H,np.load(root/'cracked.npz')['g']]))
 assert len(H)==n
 g=ints(np.vstack([A,H]))
 add=ints([[-1,len(A)+i,p] for p in [0,1] for i in range(len(H))])
 z=ints(np.vstack([tag,add]))
 u,v=np.indices((len(add),len(B)));u=u.ravel();v=v.ravel()
 ix=ints(np.c_[add[u,:2],v,add[u,2]])
 R=np.zeros((len(ix),2),np.int32)
 lib.resolve_batch(len(ix),ptr(ix),ptr(g),ptr(B),ptr(R))
 assert np.all(R[:,0]!=0)
 V=ints(np.vstack([P,R[:,0].reshape(len(add),-1)>0]))
 print('enlarged',len(H),V.shape,V[len(P):].sum(),flush=True)
 return (g,B,z,V,None,None)

from count import *
A,B,T,P=inputs(0)
for start in range(0,len(T),100):
 tags=T[start:start+100];m=len(tags)
 idx=np.empty((m,len(B),4),np.int32)
 idx[:,:,:2]=tags[:,None,:2]
 idx[:,:,2]=np.arange(len(B))
 idx[:,:,3]=tags[:,None,2]
 out=np.zeros((m,len(B),2),np.int32)
 lib.resolve_batch(m*len(B),ptr(idx),ptr(A),ptr(B),ptr(out))
 assert (out[:,:,0]!=0).all()
 assert np.array_equal(out[:,:,0]>0,P[start:start+m]),start
print('old matrix replay OK',P.shape,P.size)

from adaptive import *
def late():
 for t in range(42,60):
  for f in [1,2,3,4,5,6,7,8,9,10,11,13]:
   for k in [0,1,8,9,10,11,13]:
    if k and k==f:continue
    for pre in [0,1,13]:
     for mode in [0,1,4,7,8,2,3]:
      for wait in range(1,17) if mode==1 else [0]:
       yield [1,t,0,pre,0,1,2]+[f,k]*4+[0]*4+[mode]*4+[wait,2,1]
q=np.load('next1.npz')['Q']
g=ints(list(late()));J,z=np.unique(q,return_inverse=True);B=ints(get8()[1][J])
print(len(g),len(J),flush=True)
Z=np.vstack([scor(ints(chunk),B) for chunk in np.array_split(g,10)])
C=cover(Z,z.reshape(q.shape));sel,rem=greedy(C)
print('remain',rem.sum(),q[rem][:5],flush=True)
for i in sel:print(i,g[i],flush=True)
np.savez_compressed('late.npz',G=g[sel],W=Z[sel],I=J,Q=q[rem],ids=sel)
H=ints(np.vstack([chosen(),g[sel]]))
for t in [50,64]:
 X=residual(H,t)
 np.save(f'later{t}.npy',X)

from fresh import *
def gen2():
 for t in range(26,43):
  for f in [1,2,3,4,5,6,7,8,9,10,11,13]:
   for k in [0,1,2,3,4,5,6,7,8,9,10,11,13]:
    if k and k<=f:continue
    for mode in [0,1,4,7,8,2,3]:
     for wait in [0,3,7,13] if mode==1 else [0]:
      for send in [0,1]:
       if k==0 and send==0:continue
       yield [1,t-1,0,0,0,1,2]+[f,k]*4+[send]*4+[mode]*4+[wait,2,2]
def gen3():
 for t in range(26,43):
  for f in [2,3,4,5,6,7,8,9,10,11,13]:
   for pre in [0,1]:
    for m1 in [0,1,2,3,4,5,6,7,9]:
     for m2 in [0,1,2,3,4,5,6,7,9]:
      for y in [2,5,11,12,13] if 9 in (m1,m2) else [2]:
       yield [1,t-1,0,pre,0,1,2]+[f,0]*4+[0]*4+[m1,m2,m1,m2]+[5,y,3]
A,B,T,P,x,y=get8()
q=np.load(root/'fresh.npz')['Q']
for number,gen in enumerate([gen2,gen3]):
 J,z=np.unique(q,return_inverse=True)
 g=ints(list(gen()))
 print('data',g.shape,len(J),flush=True)
 Z=np.vstack([scor(ints(chunk),ints(B[J])) for chunk in np.array_split(g,12)]);C=cover(Z,z.reshape(q.shape))
 print('max',C.sum(1).max(),'unmet',len(q)-C.any(0).sum(),flush=True)
 sel,rem=greedy(C)
 for i in sel:print(i,g[i],flush=True)
 print(q[rem][:10]);q=q[rem]
 np.savez_compressed(f'next{number}.npz',G=g[sel],W=Z[sel],I=J,Q=q,ids=sel)
 if not len(q):break

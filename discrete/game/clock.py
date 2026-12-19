from adaptive import *
H=ints(np.vstack([chosen(),np.load('late.npz')['G']]))
for t in range(50,65):
 q=residual(H,t)
 print('residual triples',.5*t,len(q),flush=True)
 if not len(q):break
 last=q
np.save('critical.npy',last)

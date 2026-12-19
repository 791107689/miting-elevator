from count import *
subprocess.run('g++ -std=c++17 -O3 -fPIC -shared hand.cpp -o hand.so'.split(),cwd=base,check=True)
so=ct.CDLL(str(base/'hand.so'))
A,B,T,P=inputs()
X=np.load(base/'bad2_64.npz')['bad']
W=np.zeros((10,len(B)),np.int32)
R=np.zeros((10,len(B),3),np.int32)
for mode in range(10):
 for i,b in enumerate(B):
    detail=(f'{mode}/{i}' in sys.argv)
    W[mode,i]=so.replay(ptr(b),mode,int(detail),ptr(R[mode,i]))
    if detail:print(mode,i,W[mode,i],R[mode,i],flush=True)
assert (W!=0).all()
Y=(W[:,X]>0).all(2)
for i,row in enumerate(W):
 print('mode',i,'floor 1',sum(row==1),'stationary',sum(row==2),'triples',sum(Y[i]),'covered so far',Y[:i+1].any(0).sum())
for g in [18,23,63]:
 print('index',g,'score',W[0,g],'ticks [end, prior state, first joint guard]',R[0,g].tolist())
print('missing',X[~Y.any(0)].tolist())
np.savez_compressed(base/'hand.npz',W=W,R=R,covered=Y)
assert Y[[1,3,8,9]].any(0).all()
print('modes 1,3,8,9 cover each triple separately')

from growth import *
from verify import br
d0=grow(getall())
game=Pair(d0,50,50)
game.test()
a,b=game.t
P=game.matrix().astype(np.int64)
u=np.load(root/'support.npz')
d=np.load(root/'proof_new_50_50.npz')
Y=d['Y'];N=int(d['N'])
for t,w0 in [(a,d['X']),(b,Y)]:
 assert w0[0]==N and min(w0)>=0 and (flow(t).astype(np.int64)@w0)[1:].max()==0 and (flow(t).astype(np.int64)@w0)[1:].min()==0
assert N%12==0 and (Y%(N//12)==0).all()
w=Y//(N//12)
assert int(w[0])==12
# At each information set distribute exactly the tickets which reach its own parent.
kids=[[] for _ in b.par]
for i,h in enumerate(b.act[1:],1):
 if w[i]:kids[h].append(i)
bits=np.zeros(len(Y),np.uint16);bits[0]=4095
for h,ids in enumerate(kids):
 mask=int(bits[b.par[h]])
 for i in ids:
    z=0
    for _ in range(int(w[i])):
       unit=mask&-mask
       assert unit
       z|=unit;mask-=unit
    bits[i]=z
 assert mask==0
assert all(int(v).bit_count()==k for v,k in zip(bits,w))
wins=np.zeros(len(a.act),np.int64)
payout=[]
for k in range(12):
 y=((bits>>k)&1).astype(np.int64)
 assert y[0]==1 and np.all((flow(b).astype(np.int64)@y)[1:]==0)
 s=P@y
 payout.append(int(d['X']@s))
 wins+=s
print('winning tickets for the best adaptive Alice',br(a,wins),'of 12')
print('payoff vs each pure ticket for certified Alice',payout,'denominator',N)
assert br(a,wins)==6 and payout==[N//2]*12
assert np.array_equal(bits,np.load(root/'tickets.npz')['bits'])
used=np.flatnonzero(bits[b.labels].max(axis=0)>0)
assert np.array_equal(used,u['J'])
assert np.array_equal(b.labels[:,used],u['L'])
assert br(b,np.asarray(P.T@d['X']).ravel()*(-1))==-N//2
print('Both security checks and all projection checks passed')

from oracle import *
from verify import br
(a,b),P=prep('new',50,50)
d=np.load(root/'proof_new_50_50.npz')
Y=d['Y'];N=int(d['N'])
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
np.savez_compressed(root/'tickets.npz',bits=bits)

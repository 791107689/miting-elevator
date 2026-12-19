from growth import *
d=grow(getall());A,B,tag,V,_,_=d
Y=np.load('proof_new_50_50.npz')['Y']
b=tree(d,1,50)
used=Y[b.labels].max(axis=0)>0
assert len(b.act)==len(Y) and np.all((flow(b).astype(np.int64)@Y)[1:]==0)
print('labels on support',used.sum(),flush=True)
def first(g):
 f,m,t=map(int,g[:3])
 if 1<f<=13:m|=1<<f
 return (t if t<100 else 0,(m&-m).bit_length()-1,f!=1)
print('delay, lowest initial target, Bob boards',set(first(g) for g in B[used]),flush=True)
assert all(first(g)==(0,9,True) for g in B[used])
for j in (0,1721,3450,3464):
 u=np.unique(b.labels[j])
 print('Alice',j,'nonzero weights in twelfths',sorted(int(x//500000000000) for x in Y[u] if x))

from growth import *
from verify import br
d=grow(getall());A,B,tag,V,_,_=d
Y=np.load(root/'proof_new_50_50.npz')['Y']//500000000000
if (root/'support.npz').exists() and '--rebuild' not in sys.argv:
 u=np.load(root/'support.npz');J=u['J'];L=u['L']
else:
 b=tree(d,1,50)
 J=np.flatnonzero(Y[b.labels].max(axis=0)>0);L=ints(b.labels[:,J]);np.savez_compressed(root/'support.npz',J=J,L=L)
assert len(J)==137
print('relevant columns',len(J),flush=True)
V=ints(V[:,J]);data=A,ints(B[J]),tag,V,None,None
for t in [50,51,52,53,54,55,56,60,63,64,66,68,72,80,90,100,128]:
 a=tree(data,0,t)
 def report(p):
    x=np.unique(a.labels[p].astype(np.int64)*len(Y)+L[p])
    score=np.zeros(len(a.act),np.int64)
    np.add.at(score,x//len(Y),Y[x%len(Y)])
    return br(a,score),-br(a,-score)
 total=report(Y[L]>0)
 assert total==(12,12)
 win=report((V>0)&(Y[L]>0))
 print('seconds',t/2,'wins of 12',win[0],flush=True)

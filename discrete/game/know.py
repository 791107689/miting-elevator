from growth import *
from verify import br
d=grow(getall());A,B,tag,V,_,_=d
Y=np.load(root/'proof_new_50_50.npz')['Y']//500000000000
u=np.load(root/'support.npz');J=u['J'];L=u['L']
V=ints(V[:,J]);data=A,ints(B[J]),tag,V,None,None
for t in [50,51,52,54,60,64,80,100,128]:
 a=tree(data,0,t)
 win=(V>0)&(Y[L]>0)
 seq=a.labels[win];g=L[win]
 replace=(seq>0)&(a.when[a.act[seq]]>=t)
 seq[replace]=a.par[a.act[seq[replace]]]
 x=np.unique(seq.astype(np.int64)*len(Y)+g)
 score=np.zeros(len(a.act),np.int64)
 np.add.at(score,x//len(Y),Y[x%len(Y)])
 val=br(a,score)
 print('seconds',t/2,'revelation upper',val,flush=True)
 assert val<=12

from count import *
def br(data,tick,weights,clairvoyant=False):
 A,B,T,P=data
 J=np.flatnonzero(weights)
 Z=ints(P[:,J]);lab,p,a,h=tree((A,ints(B[J]),T,Z),tick)
 if clairvoyant:
    end=np.r_[False,h[a[1:]]>=tick]
    for j in range(len(J)):
       L=lab[:,j];H=a[L];idx=end[L]
       win=np.unique(H[idx&(Z[:,j]>0)])
       Z[idx&np.isin(H,win),j]=1
 scores=[0]*len(a)
 for j in range(len(J)):
    for k in np.unique(lab[Z[:,j]>0,j]):scores[k]+=int(weights[J[j]])
 arcs=[[] for _ in p]
 for i in range(1,len(a)):arcs[a[i]].append(i)
 for e in reversed(range(len(p))):
    scores[p[e]]+=max(scores[u] for u in arcs[e])
 return scores[0]
for new in [0,2]:
 d=inputs(new)
 J=[18,23,63]
 assert np.array_equal(d[3][np.ix_([24,28,124],J)],[[1,1,0],[1,0,1],[0,1,1]])
 weights=np.zeros(len(d[1]),np.int64)
 weights[J]=1
 assert br(d,64,weights,True)==2
 print('variant',new,'[18,23,63] exact score 2/3, even with revelation at 32s')
 weights[:]=0;weights[[23,54,58,71,87,184,194]]=1
 print('7 uniform columns, ticks 50',br(d,50,weights),'/',weights.sum())
 weights=np.load(base/'weights50.npy')
 assert weights.min()>=0 and weights.sum()==10**13
 print('Bob support',sum(weights>0),'ticks 50',br(d,50,weights),'/',weights.sum())

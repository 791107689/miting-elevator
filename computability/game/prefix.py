from growth import *
from verify import br
A,B,tag,V,_,_=grow(getall())
u=np.load(root/'support.npz');J=u['J'];L=u['L']
T=np.load(root/'tickets.npz')['bits']
Y=np.array([int(t).bit_count() for t in T],dtype=np.int64)
V=ints(V[:,J]);b=ints(B[J]);data=A,b,tag,V,None,None
a=tree(data,0,50)
subprocess.run('g++ -O3 -std=c++17 -shared -fPIC -fopenmp horizon.cpp -o horizonlib.so'.split(),cwd=root,check=True)
so=ct.CDLL(str(root/'horizonlib.so'))
r,c=np.nonzero(Y[L]>0);par=ints(np.c_[r,c]);rec=np.zeros((len(par),10),np.int32)
so.scan(len(par),ptr(par),ptr(A),ptr(b),ptr(tag),ptr(rec))
x,ii,inv=np.unique(a.labels[r,c].astype(np.int64)*len(Y)+L[r,c],return_index=True,return_inverse=True)
inv=inv.ravel()
ia,ib=x//len(Y),x%len(Y)
print('size',len(r),len(x),'labels',len(a.act),flush=True)
assert np.all(V[r,c][ii][inv]==V[r,c])
def score(w):
 assert np.all(w[ii][inv]==w)
 s=np.zeros(len(a.act),np.int64);np.add.at(s,ia,Y[ib]*w[ii]);v,I=pick(a,s,True);assert br(a,s)==v
 return v,I
assert score(V[r,c])[0]==6
w=(rec[:,0]>=0)|(rec[:,0]<-50)
np.savez('work/sim.npz',r=r,c=c,rec=rec,lab=a.labels,p=a.par,act=a.act,when=a.when,A=A,b=b,V=V,J=J,L=L,tag=tag,T=T,Y=Y)
for t in [50,66,72,80,90]:
 counts=np.bincount(r[~((rec[:,0]>=0)|(rec[:,0]<-t))],minlength=len(tag))
 safe=np.flatnonzero(counts==0)
 print(t,'safe',len(safe),flush=True)
 cand=np.unique(a.labels[safe,0],return_index=True)[1]
 print('num label for B0',len(cand),flush=True)
 counts=np.bincount(r[~V[r,c].astype(bool)],minlength=len(tag))
 if len(safe):
    S=safe[np.argsort(counts[safe])[:10]]
    print('IDs',S,counts[S],flush=True)
    for i in S[:1]:
       print(tag[i],A[tag[i,1]],flush=True)
       for j in np.flatnonzero(r==i)[:16]:
          print(i,J[c[j]],int(T[L[r[j],c[j]]]),V[r[j],c[j]],rec[j].tolist(),flush=True)

from growth import *
from verify import br
N=6000000000000
d=grow(getall(),30)
A,B,tag,P,_,_=d
idx=np.r_[np.arange(3464+24),3464+30+np.arange(24)]
src=np.load(root/'proof_new_50_50.npz')
D=(A,B,ints(tag[idx]),ints(P[idx]),None,None)
g=Pair(d,50,50)
b=g.t[1]
old=tree(D,1,50)
Y=src['Y']
# Match old terminal pairs on histories already present, extend to new branches.
w=np.zeros(len(b.act),np.int64)
w[b.labels[idx]]=Y[old.labels];w[0]=N
assert np.all(w[b.labels[idx]]==Y[old.labels])
kids=[[] for _ in b.par]
for i,j in enumerate(b.act[1:],1):kids[j].append(i)
for j in range(len(kids)-1,-1,-1):
 k=b.par[j];w[k]=max(w[k],sum(w[c] for c in kids[j]))
assert w[0]==N
for j,o in enumerate(kids):
 k=b.par[j];s=sum(w[c] for c in o);assert s<=w[k]
 w[o[0]]+=w[k]-s
assert np.all((flow(b).astype(np.int64)@w)[1:]==0)
M=g.matrix().astype(np.int64)
assert max(M.shape)*N<2**63
z=br(g.t[0],M@w)
print('responding to extension',z,N,z/N,flush=True)
np.savez_compressed('wide.npz',Y=w,N=N,hi=z)

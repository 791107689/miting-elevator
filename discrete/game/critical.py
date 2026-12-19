from quartet import *
from verify import br
def run(Q,t):
 J=np.unique(Q)
 V,L,p,a=reduced(J,t)
 lost=0
 for g in Q:
    ids=np.searchsorted(J,g)
    vec=np.zeros(len(a),np.int64)
    for j in ids:vec[np.unique(L[V[:,j]>0,j])]+=1
    s=br(Tree(None,p,a,None),vec)
    assert s in (2,3)
    lost+=s==2
 print(len(Q),t/2,'unwinnable',lost,flush=True)
if __name__=='__main__':
 for q,times in [(np.load('critical.npy'),[63,64]),(np.load('late.npz')['Q'],[51,52])]:
    for t in times:run(q,t)

from fresh import *
import triple
def residual(G,t=50,old=True,sel=None):
 A,B,T,P,x,y=get8()
 q=np.load(root/'data/bad0_50.npz')['bad'] if sel is None else sel;J=np.unique(q);b=ints(B[J])
 W=scor(G,b)
 n=len(J);assert n<=256 and (W!=0).all()
 if old:
    lab=ints(np.vstack([T,ints([[-1,i+len(A),0] for i in range(len(G))])]))
    g=ints(np.vstack([A,G]));V=ints(np.vstack([P[:,J],W>0]))
 else:
    lab=ints([[-1,i,0] for i in range(len(G))]);g=G;V=ints(W>0)
 d=(g,b,lab,V);lab,p,a,h=triple.tree(d,t)
 stats=np.zeros(4,np.int32);ids=np.zeros((1200000,3),np.int32);deg=np.zeros(n,np.int32)
 r=triple.lib.scan(n,len(d[2]),len(a),len(p),*map(ptr,(lab,p,a,d[3],stats,ids)),len(ids),ptr(deg))
 assert stats[1]==0
 print('timing',t,'added',len(G),'opp',n,'total bad triples',r,'examples',J[ids[:min(4,r)]],flush=True)
 return J[ids[:r]]
def chosen():
 return ints(np.vstack([np.load(root/(n+'.npz'))['G'] for n in ['fresh','next0','next1']]))
if __name__=='__main__':
 H=chosen()
 for n in [1,4,len(H)]:
    Z=residual(ints(H[:n]))
    np.save(f'bad{n}.npy',Z)
 Z2=residual(H,64)
 np.save('left64.npy',Z2)

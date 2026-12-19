import ctypes as ct,numpy as np,sys,os,subprocess,time
from pathlib import Path
base=Path(__file__).resolve().parent
folder=base/'data' if (base/'data').exists() else base.parent.parent/'s9'/'fixed'/'data'
if not (base/'tri256.so').exists() or (base/'tri256.so').stat().st_mtime < max(p.stat().st_mtime for p in [base/'tri.cpp',base/'engine.hpp',base/'split.cpp']):
 subprocess.run('g++ -fopenmp -std=c++17 -O3 -fPIC -shared -march=native tri.cpp -o tri256.so'.split(),cwd=base,check=True)
lib=ct.CDLL(str(base/'tri256.so'));lib.tree.restype=ct.c_void_p
def ptr(x):return ct.c_void_p(x.ctypes.data)
def ints(x):return np.ascontiguousarray(x,np.int32)
def inputs(new=False):
 a=np.load(folder/'merged.npz');e=np.load(folder/'proof8.npz')
 A=ints(a['A']);B=ints(e['C']);P=ints(e['local']>0)
 P[-11]=np.load(folder.parent/'roweight.npy' if (folder.parent/'roweight.npy').exists() else folder/'roweight.npy')
 T=ints([(-1,i,p) for p in range(2) for i in range(len(A))]+[(k,0,int(9<=k<13)) for k in range(22)])
 if new:
    G=ints([[1,tick-1,0,0,0,1,2]+[f,0]*4+[0]*9+[2,3] for tick in range(26,49) for f in range(2,12)])
    if new==1:G=G[29:30].copy()
    tag=ints([(-1,len(A)+i,p) for p in (0,1) for i in range(len(G))]);A=ints(np.vstack([A,G]));m=len(G)
    u,v=np.indices((2*m,len(B)));u=u.ravel();v=v.ravel()
    ix=ints(np.c_[np.full(len(u),-1),u%m,v,u//m]);out=np.zeros((len(ix),2),np.int32)
    lib.resolve_batch(len(ix),ptr(ix),ptr(G),ptr(B),ptr(out));assert (out[:,0]!=0).all()
    P=np.vstack([P,ints(out[:,0].reshape(-1,len(B))>0)]);T=np.vstack([T,tag])
 return A,B,T,P
def tree(d,tick):
 A,B,T,P=d;lab=np.full_like(P,-1);counts=np.zeros(3,np.int32)
 obj=lib.tree(0,*P.shape,tick,*map(ptr,(A,B,T,lab,P,counts)))
 p=np.empty(counts[0],np.int32);a=np.empty(counts[1],np.int32);h=np.empty_like(p)
 lib.readtree(ct.c_void_p(obj),ptr(p),ptr(a),ptr(h));return lab,p,a,h
if __name__=="__main__":
 new=int(sys.argv[1]);d=inputs(new);n=len(d[1])
 for tick in map(int,sys.argv[2:]):
   start=time.time();lab,p,a,h=tree(d,tick)
   print('tree',tick,new,len(a),len(p),time.time()-start,flush=True)
   stats=np.zeros(4,np.int32);ids=np.zeros((1_000_000,3),np.int32);deg=np.zeros(n,np.int32)
   r=lib.scan(n,len(d[2]),len(a),len(p),*map(ptr,(lab,p,a,d[3],stats,ids)),len(ids),ptr(deg))
   print('ticks',tick,'new',new,'total, bad pairs, triples with all pairs, bad triples',stats,'time',time.time()-start,flush=True)
   print('max degree',deg.max(),deg.argmax(),'active',(deg>0).sum(),'examples',ids[:min(r,6)],flush=True)
   np.savez_compressed(base/f'bad{new}_{tick}.npz',bad=ids[:r],stats=stats,deg=deg)

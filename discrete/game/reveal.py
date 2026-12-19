from quartet import *
subprocess.run('g++ -O3 -std=c++17 -shared -fPIC -fopenmp reveal.cpp -o watch.so'.split(),cwd=root,check=True)
J=np.array([23,54,71,87])
b=ints(get8()[1][J])
X=np.load('cracked.npz');g=ints(X['g']);V=ints(X['w'])
assert np.array_equal(scor(g,b)>0,V)
d=(g,b,ints([[-1,0,0],[-1,1,0]]),V)
p=triple.tree(d,50)
print('wins sets',family((V,*p[:3])),flush=True)
so=ct.CDLL(str(root/'watch.so'))
for j,i in enumerate(J):
 s=int(np.argmax(V[:,j]));T=np.zeros((240,10),dtype=np.int32)
 e=so.run(ptr(g[s]),ptr(b[j]),ptr(T))
 print('B',i,'plan',s,'end',e/2,flush=True)
 for k in range(26,min(abs(e) if e else len(T),240)):
    if T[k,0] and (k==26 or (T[k]!=T[k-1]).any()):print(k/2,*T[k],flush=True)
import tempfile
src=(root/'engine.hpp').read_text().replace('if(x.h&&y.h&&x.door[0]>=OPEN&&x.door[1]>=OPEN)return 2;','')
start=src.index('int resolve_one(')
src=src[:start]+src[start:].replace('if(x.h==1)return 1;', 'if(x.h==1){*extra=t;return 1;}')
with tempfile.TemporaryDirectory() as tmp:
 out=Path(tmp)/'replay.so'
 subprocess.run('g++ -O3 -std=c++17 -shared -fPIC -fopenmp -x c++ - -o'.split()+[str(out)],input=src,text=True,check=True)
 test=ct.CDLL(str(out))
 tag=ints([[-1,i,j,0] for i in range(2) for j in range(4)])
 ans=np.zeros((8,2),np.int32)
 test.resolve_batch(8,ptr(tag),ptr(g),ptr(b),ptr(ans))
 assert np.array_equal(ans[:,0].reshape(2,4)>0,V)
 print('replay without shortcuts (program, Bob, outcome, arrival or period ticks)',flush=True)
 for j,i in enumerate(J):
    s=int(np.argmax(V[:,j]))
    print(s,i,*ans[4*s+j],flush=True)
assert family((V,*p[:3]))=={15}

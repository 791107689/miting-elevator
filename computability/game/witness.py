from growth import *
import sys
a,b,tag,v,_,_=grow(getall())
u=np.load(root/'support.npz');J=u['J'];L=u['L']
T=np.load(root/'tickets.npz')['bits']
assert tuple(tag[885])==(-1,885,0)
subprocess.run('g++ -O3 -std=c++17 -shared -fPIC -fopenmp witness.cpp -o libwitness.so'.split(),cwd=root,check=True)
so=ct.CDLL(str(root/'libwitness.so'))
total=0;H={}
for j in np.flatnonzero(T[L[885]]>0):
 mask=int(T[L[885,j]]);assert not total&mask;total|=mask
 z=np.zeros((501,11),np.int32)
 e=so.replay(ptr(a[885]),ptr(b[J[j]]),int('--verbose' in sys.argv),ptr(z))
 print('tickets',np.flatnonzero(mask&(1<<np.arange(12)))+1,'Bob program',J[j],'floor shown at 34:',z[68,1],'outcome',e/2,flush=True)
 assert e>0
 for t in range(e):
    ob=z[:t+1,:6].tobytes();act=tuple(z[t,6:])
    assert H.setdefault(ob,act)==act
assert total==4095

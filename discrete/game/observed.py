from growth import *
d=grow(getall());A,B,tag,V,_,_=d
subprocess.run('g++ -O3 -std=c++17 -shared -fPIC -fopenmp observed.cpp -o door.so'.split(),cwd=root,check=True)
so=ct.CDLL(str(root/'door.so'))
for i,j in [(1721,64),(1721,50),(1721,398),(2665,815),(3358,893)]:
 T=np.zeros((240,10),dtype=np.int32)
 r=tag[i];assert r[2]==1 and r[0]==-1
 print('Alice',i,'Bob',j,'win',V[i,j],'parameters',A[r[1]].tolist(),flush=True)
 e=so.run(ptr(A[r[1]]),ptr(B[j]),ptr(T))
 for k in range(23,min(abs(e) if e else len(T),90)):
    if T[k,0] and (k==23 or (T[k]!=T[k-1]).any() or k in (55,56)):print(k/2,*T[k],flush=True)

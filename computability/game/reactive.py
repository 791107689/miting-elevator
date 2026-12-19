from get import *
rows,R=loadto()
z=[np.load('work/plan%d.npz'%k) for k in range(2)]
G=ints(np.concatenate([a['G'] for a in z]));Z=ints(np.column_stack([a['Z'] for a in z]))
subprocess.run('g++ -O3 -std=c++17 -shared -fPIC -fopenmp paths.cpp -o libpath.so'.split(),cwd=root,check=True)
so=ct.CDLL(str(root/'libpath.so'))
def search(i,pairs,q):
 P=ints(pairs);tr=np.zeros((len(P),len(G),172,2),np.int32)
 so.traces(len(P),ptr(P),ptr(tag),ptr(A),ptr(b),len(G),ptr(G),ptr(tr))
 def meet(k,cand):
    if len(cand)==1:return {l:z[0] for l,z in cand.items()}
    if k>=171:return None
    groups={};result={}
    for l,z in cand.items():
        obs=tr[l,z[0],k,0]
        if obs==-2:result[l]=z[0]
        else:groups.setdefault(obs,{})[l]=z
    for part in groups.values():
        def choose():
          if len(part)==1:return {l:z[0] for l,z in part.items()}
          l0=min(part,key=lambda t:len(part[t]))
          for a in np.unique(tr[l0,part[l0],k,1]):
             out={}
             for l,z in part.items():
                y=z[tr[l,z,k,1]==a]
                if not len(y):break
                out[l]=y
             else:
                r0=meet(k+1,out)
                if r0:return r0
        res=choose()
        if not res:return None
        result.update(res)
    return result
 v=meet(0,{h:np.flatnonzero(row) for h,row in enumerate(q)})
 if v:
    print('WIN',i,[(int(J[P[l,1]]),G[v[l]].tolist()) for l in range(len(P))],flush=True)
    np.savez('work/best.npz',P=P,G=ints([G[v[l]] for l in range(len(P))]),tr=tr[range(len(P)),[v[l] for l in range(len(P))]])
    return True
for i in [932,885,203,255,527,3045]+list(R):
 if i not in R:continue
 pairs=R[i];q=Z[rows[:,0]==i]>0
 if not q.max(1).min():continue
 if search(i,pairs,q):break

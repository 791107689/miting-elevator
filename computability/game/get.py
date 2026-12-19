import ctypes as ct,numpy as np,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
def ints(x):return np.ascontiguousarray(x,np.int32)
def ptr(x):return ct.c_void_p(x.ctypes.data)
u=np.load('work/sim.npz')
globals().update(dict(u))
mats=[];seen=set()
for i in range(len(A)*2):
 ids=np.flatnonzero(T[L[i]]>0)
 key=tuple(sorted(set(zip(lab[i,ids],L[i,ids]))))
 if key in seen:continue
 seen.add(key)
 sel=ids[np.unique(L[i,ids],return_index=True)[1]]
 if Y[L[i,sel]].sum()!=12:continue
 mats.append((i,sel))
print(len(mats),'unique',flush=True)
def loadto():
 out=[];R={}
 for i,sel in mats:
    ii=np.flatnonzero(r==i)
    # Cannot let a prefix whose in-library early jump terminates pre-25 change decisions on such histories. Treat those as frozen wins.
    if any(x<0 and x>=-50 for x in rec[ii,0]):continue
    rows=[]
    for j in sel:rows.append([i,j,Y[L[i,j]]])
    R[i]=rows;out+=rows
 return ints(out),R

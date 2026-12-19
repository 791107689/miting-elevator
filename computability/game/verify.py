"""Rebuild terminal pairs and check exact mass and best response values.
Usage: python -B verify.py full 36 36 or python -B verify.py 8 50 50.
"""
from pathlib import Path
import tempfile,shutil,sys
import scipy.sparse as sp
import numpy as np

def basis(t):
    n,k=len(t.act),len(t.par)
    idx=np.arange(1,n)
    assert (idx>t.par[t.act[1:]]).all()
    piv=np.zeros(k,dtype=int)
    np.maximum.at(piv,t.act[1:],idx)
    non=np.ones(n,bool)
    non[piv]=False
    free=np.flatnonzero(non)
    rows,cols,entries=[free],[np.arange(n-k)],[np.ones(n-k,dtype=np.int64)]
    blocks=[[] for _ in range(k)]
    for i,r in enumerate(free[1:],1):
        blocks[t.act[r]].append(i)
    coord=np.cumsum(non)-1
    for e,r in enumerate(piv):
        c=[]
        while True:
            c.extend(blocks[e])
            p=t.par[e]
            if non[p]:break
            e=t.act[p]
        rows.append(np.full(len(c)+1,r))
        cols.append(np.array([coord[p],*c]))
        entries.append(np.array([1]+[-1]*len(c)))
    return sp.csr_matrix((np.concatenate(entries),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n-k))

def br(t,v):
    scores=list(map(int,v))
    branches=[[] for _ in t.par]
    for i,h in enumerate(t.act[1:],1):
        branches[h].append(i)
    for h in reversed(range(len(t.par))):
        scores[t.par[h]]+=max(scores[i] for i in branches[h])
    return scores[0]

def test(src,tmp,name,ca,cb):
    for f in ['oracle.py','joined.py','expand.py','engine.hpp','split.cpp','enhance.cpp','growth.py','fresh.npz','next0.npz','next1.npz']:
        shutil.copy2(src/f,tmp)
    for f in ['roweight.npy','rowbase.npy']:shutil.copy2(src/f,tmp)
    (tmp/'data').symlink_to(src/'data',target_is_directory=True)
    sys.path.insert(0,str(tmp))
    from oracle import getall,get8,load,Pair,flow
    from growth import grow
    g=Pair(grow(getall()) if name=="new" else getall() if name=="full" else get8() if name=='8' else load(name=='small',name=='small'),ca,cb)
    a,b=g.t
    q,r=map(basis,g.t)
    W=sp.csr_matrix((np.ones(len(g.ia),dtype=np.int64),(g.ia,g.ib)),shape=(q.shape[0],r.shape[0]))
    D=(q.T@W@r).tocsr()
    D.eliminate_zeros()
    assert D.nnz==1 and D[0,0]==1
    print('integer mass identity for all realization plans: OK',D.shape,flush=True)
    key=f'{name}_{ca}_{cb}.npz'
    cache=src/('cache_'+key)
    if cache.exists():
        with np.load(cache) as c:
            for i,t in enumerate(g.t):
                for f,v in zip('pah',t[1:]):
                    assert np.array_equal(v,c[f+str(i)])
            assert np.array_equal(c['ia'],g.ia[g.p>0]) and np.array_equal(c['ib'],g.ib[g.p>0])
        print('cached winning pairs and trees: OK')
    proof=src/('proof_'+key)
    if proof.exists():
        with np.load(proof) as d:
            x,y,N=d['X'],d['Y'],int(d['N'])
            assert max(len(x),len(y))*N<2**63
            for t,z in zip(g.t,[x,y]):
                assert z.min()>=0 and z[0]==N and z.max()<=N
                assert (flow(t).astype(np.int64)@z)[1:].sum()==0
                assert np.all((flow(t).astype(np.int64)@z)[1:]==0)
            P=g.matrix().astype(np.int64)
            lo=-br(b,-(P.T@x));hi=br(a,P@y)
            assert lo==d['lo'] and hi==d['hi'] and lo<=hi
            print('independent exact best responses: OK',lo,hi,N)
if __name__=='__main__':
    here=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(dir=here) as folder:
        test(here,Path(folder),sys.argv[1],*map(int,sys.argv[2:]))

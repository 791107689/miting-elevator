"""The rider's second split (30 s) is independent from the split at 25 s."""
import csv,json,math,sys
from fractions import Fraction as Q
from pathlib import Path
from event_graph import Game
root=Path(__file__).resolve().parent
def profiles(t):
    name=f'better{t}_coverage.csv'
    with open(root/name,newline='') as fp:
        rows=list(csv.DictReader(fp))
    cols=list(rows[0])[1:-2]
    M={r['history']:{n:Q(r[n]) for n in cols} for r in rows}
    return cols,M
def solve(t):
    cols,R=profiles(t)
    H='top/27/crit/'
    R[H+'P']['P']=Q(3,4)
    for n in cols[8:]:
        R[H+'T'][n]=Q(31,325)
    R[H+'delayed']=R[H+'T'].copy()
    for n in cols[8:]:
        R[H+'delayed'][n]=Q(17,260)
    R[H+'delayed']['P']=Q(1,4)
    for h,r in R.items():
        r.pop('T09')
        r['Y01']=r['T01'];r['Y02']=r['T02']
        if h=='11/active_down_or_up/T02':r['Y01']=0
        if h=='11/active_down_or_up/T03':r['Y02']=0
        if h.startswith('11/empty_active'):r['Y01']=r['Y02']=1
    for h,n in [('11/empty_active','T10'),('11/empty_active_up13','X09')]:
        R[h+'_late']=R[h].copy()
        R[h+'_late']['Y01']=0
        R[h+'_late'][n]=1
    for k in range(2,11):
        key='11/active_down_or_up/T%02d'%k
        t0='T%02d'%(k+1) if k!=8 else 'X09'
        assert R[key][t0]==0
        R[key][t0]=Q(1,2*k+3)
    for k in range(2,10):
        j=k+2
        key="11/active_down_or_up/T%02d"%k
        t0="T%02d"%j if j!=9 else "X09"
        assert R[key][t0]==0
        R[key][t0]=Q(2*k+4,(2*k+5)*(2*k+7))
    # Replace 1/15 T11 by Y02 on early upward first-stop 12.
    k='11/active_down_or_up/T12'
    R[k+'early']=R[k].copy()
    R[k+'early']['T11']=0
    R[k+'early']['Y02']=1
    cols.remove('T09')
    cols+=['Y01','Y02']
    g=Game()
    for n in cols:g.add_plan(n,'')
    for name,row in R.items():g.leaf([name],lambda n,p:row[n])
    d=g.solve()
    q={u:Q(v) for (u,_),v in d['support']}
    assert set(q)==set(cols)
    N=10**10
    manual={n:math.ceil(v*N)for n,v in q.items()}
    for w,floor in [(q,1),(manual,N)]:
        assert w['Y02']*15>=w['T11']
        assert min(w['A']+w['B'],w['C']+w['D'])>=sum(w[u]for u in ['T11','T12','X09'])
        assert sum(w[n]for n in 'GPFH')+Q(47,100)*(w['C']+w['D'])>floor
    total=sum(manual.values())
    d.update(manual=manual,total=total,minimum_credit=N,rounded_upper=str(1-Q(N,total)))
    d['percentage']=float(Q(d['upper'])*100)
    with open(root/f'more{t}_upper.json','w')as fp:json.dump(d,fp,indent=2)
    with open(root/f'more{t}_coverage.csv','w',newline='')as fp:
        c=csv.writer(fp)
        c.writerow(['history',*cols,'credit','manual_credit'])
        for name,row in R.items():
            score=sum(row[n]*q[n]for n in cols)
            p=sum(row[n]*manual[n]for n in cols)
            assert score>=1 and p>=N
            c.writerow([name,*[row[n]for n in cols],score,p])
    print(t,d['percentage'],d['rounded_upper'],float(Q(d['rounded_upper'])*100),manual)
    for name in R:
        if name.startswith(H):print(name,float(sum(R[name][n]*q[n]for n in cols)))
if __name__=='__main__':
    for t in [4,3]:solve(t)

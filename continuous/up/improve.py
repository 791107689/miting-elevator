"""Refine the tenth-round coverage matrix; all new entries are exact fractions."""
import csv,json,math
from fractions import Fraction as Q
from pathlib import Path
from event_graph import Game
root=Path(__file__).resolve().parent
def nested(k,count):
    """Start a fresh upward recursion, never relying on the absence of a caller."""
    z=Q(1)
    save=Q(0)
    for i in range(k+2,14):
        z=1-z*three[i]
        save+=1-z
    total=12*count
    if k>=3:
        total=min(total, 4+2*(13-k)+1 if count==2 else (k-2)+2+3*(13-k)+2)
    return Q(10**9 // (total-save),10**9)
three={13:Q(1,13)}
for k in range(12,1,-1):
    three[k]=nested(k,3)
two={k:nested(k,2) for k in range(2,13)}
B2={}
for k in range(13,6,-1):
    B2[k]=4+2*(13-k)+sum(B2[i] for i in range(k+1,14))-max(0,11-k)
def conservative(k):
    # After the first downward stop, one additional upward miss can be recovered.
    z={k:Q(1)}
    for i in range(k+1,14):
        z[i]=1-z[i-1]*(Q(1,2) if i==13 else two[i])
    return Q(10**9 //(1+sum(z.values())),10**9)
def crit(strong):
    a={2:two[2]}
    for k in range(3,12):
        j=k-1
        z={i:Q(1) for i in range(1,14)}
        for i in range(2,j):
            z[i]=1-z[i-1]*a[i]
        if strong:
            for i in range(k+1,14):
                z[i]=1-z[i-1]/13
        else:
            for i in range(k+1,14):
                z[i]=1-z[i-1]*three[i]
        assert min(z.values())>0 and z[j]==z[k]==1
        a[k]=Q(10**9 //sum(z.values()),10**9)
    z={i:Q(1) for i in range(1,14)}
    a[13]=Q(1,13)
    for k in (*range(2,10),11,13):
        extra=z[11]/15 if k==13 else 0
        z[k]=1-z[k-1]*a[k]-extra
        assert z[k]+z[k-1]*a[k]+extra==1
    W=1/sum(z.values())
    assert min(z.values())>0 and z[10]==z[12]==1
    return W,{k:v*W for k,v in z.items()},a
def solve(tier):
    with (root/('updated%d_coverage.csv'%tier)).open(newline='') as f:
        rows=list(csv.DictReader(f))
    g=Game()
    names=list(rows[0])[1:-2]
    W,z,a=crit(tier==3)
    for n in names:g.add_plan(n,'')
    for row in rows:
        r={n:Q(row[n]) for n in names}
        key=row['history']
        if key=='11/active_down_or_up/T02':
            assert r['T01']<=two[2]
            r['T01']=two[2]
        if tier==4 and key.startswith('11/active_down_or_up/T') and 7<=int(key[-2:])<=10:
            j=int(key[-2:])
            ticket='T%02d'%(j-2)
            assert r[ticket]==0
            r[ticket]=Q(1,B2[j])
        if key=='11/active_down_or_up/T12':
            assert r['T11']==0
            r['T11']=Q(1,15)
        if key=='11/active_down_or_up/T13':
            assert r['T11']==Q(1,15)
            r['T11']=Q(1,15)
        if tier==4 and key.startswith('11/active_down_or_up/T'):
            k=int(key[-2:])
            if 3<=k<=10:
                ticket='X09' if k==10 else 'T%02d'%(k-1)
                assert r[ticket]<=conservative(k)
                r[ticket]=conservative(k)
        if key=='top/27/crit/T':
            for n in names[8:]:
                assert r[n]<=W
                r[n]=W
        g.leaf([key],lambda n,p:r[n])
    res=g.solve()
    w={name:Q(v) for (name,_),v in res['support']}
    assert set(w)==set(names)
    assert sum(w[n] for n in names[8:])==1
    assert min(w['T09'],w['T12'])>0 and w['T09']>=w['T11']/15
    assert w['X09']+w['T09']+w['T11']+w['T12']<=w['C']+w['D']
    assert w['X09']+w['T09']+w['T11']+w['T12']<=w['A']+w['B']
    assert (w['C']+w['D'])*Q(1,2)>1-sum(w[n] for n in 'GPFH')
    N=10**9
    manual={n:math.ceil(N*v) for n,v in w.items()}
    assert manual['T09']*15>=manual['T11']
    total=sum(manual.values())
    assert (manual['C']+manual['D'])*Q(458,1000)>N-sum(manual[n] for n in 'GPFH')
    assert sum(manual[n] for n in ['X09','T09','T11','T12'])<=min(manual['C']+manual['D'],manual['A']+manual['B'])
    res.update(two_floor=B2,manual=manual,minimum_credit=N,total=total,rounded_upper=str(1-Q(N,total)))
    res.update(three={k:str(v)for k,v in three.items()},two={k:str(v)for k,v in two.items()})
    res.update(local={k:str(v) for k,v in a.items()},W=str(W),time_30_split={k:str(v) for k,v in z.items()})
    res['percentage']=float(Q(res['upper'])*100)
    with (root/('better%d_coverage.csv'%tier)).open('w',newline='') as f:
        fout=csv.writer(f)
        fout.writerow(['history',*names,'credit','manual_credit'])
        for name,row in zip(g.names,g.matrix):
            score=sum(v*w[n] for v,n in zip(row,names))
            assert score>=1
            numerical=sum(v*manual[n] for v,n in zip(row,names))
            assert numerical>=N
            fout.writerow([name,*row,score,numerical])
    (root/('better%d_upper.json'%tier)).write_text(json.dumps(res,indent=2))
    print(tier,res['percentage'],res['rounded_upper'],float(W))
    return res
if __name__=='__main__':
    for i in (4,3):solve(i)

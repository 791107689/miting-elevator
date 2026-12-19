"""Compare the new and old upper-bound certificates with exact fractions."""
from fractions import Fraction as Q
import csv, json
from pathlib import Path
if not __debug__:raise RuntimeError('Do not run with optimization')
root=Path(__file__).resolve().parent
def table(filename):
    with (root/filename).open(newline='') as f:
        rows=list(csv.DictReader(f))
    return {r['history']: {k:Q(v) for k,v in r.items() if k!='history'} for r in rows}
for t in (4,3):
    data=json.loads((root/f'new{t}_upper.json').read_text())
    old=table(f's6k10tier{t}_coverage.csv')
    new=table(f'new{t}_coverage.csv')
    assert old.keys()==new.keys() and len(new)==95
    rates={int(i):Q(x) for i,x in data['local'].items()}
    assert rates[2]==Q(1,24) and rates[13]==Q(1,13)
    for k in range(3,12):
        z=[0]+[Q(1)]*13
        for i in range(2,k-1):z[i]-=z[i-1]*rates[i]
        for i in range(k+1,14):
            z[i]-=z[i-1]/(13 if t==3 or i==13 else 36)
        assert min(z)==0 and sum(z)*rates[k]==1
    b={int(i):Q(x) for i,x in data['time_30_split'].items()}
    c=Q(data['W'])
    assert min(b.values())>0 and sum(b.values())==1
    for i in range(1,14):
        add=rates[i]*b[i-1] if i not in (1,10,12) else 0
        assert b[i]+add+(b[11]/15 if i==13 else 0)==c
    w={item[0]:Q(v) for item,v in data['support']}
    u={item:Q(v) for item,v in data['dual']}
    assert len(w)==22 and min(w.values())>=0 and min(u.values())>=0 and sum(w.values())==sum(u.values())
    v=data['manual']
    N=10**8
    assert sum(v.values())==data['total'] and all(a>=0 and type(a)==int for a in v.values())
    for key,row in new.items():
        for name in w:
            x=old[key][name]
            if key=='11/active_down_or_up/T02' and name=='T01':x+=Q(1,24)
            if key=='11/active_down_or_up/T13' and name=='T11':x+=Q(1,15)
            if t==4 and key.startswith('11/active_down_or_up/T') and 3<=int(key[-2:])<=10:
                k=int(key[-2:])
                if name==('X09' if k==10 else 'T%02d'%(k-1)):
                    weights=[Q(1)]
                    while k+len(weights)<=13:
                        weights.append(1-weights[-1]/(2 if k+len(weights)==13 else 24))
                    assert min(weights)>0
                    x=1/(1+sum(weights))
            if key=='top/27/crit/T' and name[0] in 'TX':x=c
            assert row[name]==x
        assert sum(row[n]*w[n] for n in w)==row['credit']>=1
        assert sum(row[n]*v[n] for n in v)==row['manual_credit']>=N
    for name in w:
        assert sum(new[k][name]*u[k] for k in u)<=1
    for vec,n in [(w,1),(v,N)]:
        assert min(vec['A']+vec['B'],vec['C']+vec['D'])>=sum(vec[name] for name in ['X09','T09','T11','T12'])
        assert sum(vec[name] for name in 'GPFH')+Q(458,1000)*(vec['C']+vec['D'])>n
    assert 1-1/sum(w.values())==Q(data['upper'])
    assert Q(data["upper"]) < (Q(63981790,10**8) if t==4 else Q(63976016,10**8))
    assert 1-Q(N,sum(v.values()))==Q(data['rounded_upper']) < (Q(63981791,10**8) if t==4 else Q(63976017,10**8))
    print('Verified tier',t,'exact percent',float(Q(data['upper'])*100),'rounded percent',float(Q(data['rounded_upper'])*100))
# Relations below are affine. Check their extrema on the closed boxes.
for g in (Q(-1,8),Q(1)):
    for u in (Q(0),Q(1,8)):
        for v in (Q(3),Q(25,8)):
            assert u-g+1<2
            assert v-(u+3)+1<2
            assert g+5<=v+3<g+7 and v+5<g+10
            assert g+2>u and v<5
for g in (Q(-1,8),Q(2),Q(3)):
    f=max(0,g-2)
    for offset in (Q(0),Q(1,32)):
        h=f+offset
        assert h-g<1 and g<=h+2 and h+5<g+10 and h<5

for d in (Q(-1,2),Q(0)):
    assert Q(1,8)-d<1 and d+5<6<Q(49,8)<d+7 and Q(65,8)<d+10
for q in (Q(0),Q(1)):
    for d in (Q(-1,2),Q(3,4),Q(1),Q(2)):
        for early in (Q(1,4),Q(3,8)):
            for mid in (Q(25,8),Q(13,4)):
                for late in (Q(4),Q(4)+(1-q)/8):
                    assert early-d<1 and late-(early+3)<1
                    assert mid-(early+3)<1 and late-(mid+3)<1
                    assert late+q<=5 and late+5<d+10
                    if d>=Q(3,4):assert d+5<=late+3<d+7
                    if d<=1:assert d+5<mid+3<d+7
for eps in (Q(0),Q(1,8)):
    for delta in (Q(0),eps/2):
        for extra in (Q(0),Q(2)):
            for g in (-2+eps,Q(2)):
                assert delta-g<=2 and delta+2>=g and delta+2<=g+4
                assert delta+7<g+10 and delta+1+extra<5
for w in (Q(3),Q(4)):
    assert 3<w+2<=6
print('Checked new timing inequalities. Exact ties at open endpoints excluded by construction.')

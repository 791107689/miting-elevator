"""Pure Python exact arithmetic verifier for the two combined tables."""
from pathlib import Path
import csv,json
from fractions import Fraction as Q
if not __debug__:raise RuntimeError('Run without -O')
root=Path(__file__).resolve().parent
def load(name):
    with open(root/name,newline='') as fp:
        rows=list(csv.DictReader(fp))
    return {r['history']:{k:Q(v)for k,v in r.items() if k!='history'} for r in rows}
for t in (4,3):
    old=load(f'better{t}_coverage.csv')
    new=load(f'more{t}_coverage.csv')
    d=json.loads((root/f'more{t}_upper.json').read_text())
    H='top/27/crit/'
    I='11/active_down_or_up/'
    E='11/empty_active'
    assert len(old)==95 and set(new)==set(old)|{H+'delayed',E+'_late',E+'_up13_late',I+'T12early'}
    w={a[0]:Q(v)for a,v in d['support']}
    assert len(w)==23 and set(w)==set(d['manual'])
    q={k:Q(v)for k,v in d['dual']}
    assert set(q)<=set(new) and min(w.values())>0 and min(q.values())>=0
    assert sum(w.values())==sum(q.values())==Q(d['value'])
    v=d['manual']; N=d['minimum_credit'];assert N==10**10
    assert all(isinstance(v[k],int) and w[k]*N<=v[k]<1+w[k]*N for k in w)
    assert sum(v.values())==d['total']
    for k,row in new.items():
        for n in w:
            src={'Y01':'T01','Y02':'T02'}.get(n,n)
            if k.startswith(H):
                a=Q(n in ['C','G','H'])
                if k==H+'P' and n=='P':a=Q(3,4)
                if k==H+'D' and n=='D':a=Q(1)
                if k==H+'T' and n[0] in 'TXY':a=Q(31,325)
                if k==H+'delayed':
                    if n=='P':a=Q(1,4)
                    if n[0] in 'TXY':a=Q(17,260)
            elif k==I+'T12early':
                a=old[I+'T12'][src]
                if n=='Y02':a=1
                if n=='T11':a=0
            elif k.startswith(E):
                a=old[k.removesuffix('_late')][src]
                if n=='Y02':a=1
                if n=='Y01' and not k.endswith('_late'):a=1
                if k==E+'_late' and n=='T10':a=1
                if k==E+'_up13_late' and n=='X09':a=1
            elif (k,n) in [(I+'T02','Y01'),(I+'T03','Y02')]:a=0
            else:a=old[k][src]
            # Independently assemble the two new diagonals by column.
            if n in ('T03','T04','T05','T06','T07','T08','X09','T10','T11'):
                j=int(n[1:])
                if k==I+'T%02d'%(j-1):
                    assert not a
                    a=1/Q(2*j+1)
                if j>=4 and k==I+'T%02d'%(j-2):
                    assert not a
                    a=Q(2*j,2*j+1)/Q(2*j+3)
            assert row[n]==a,(k,n,row[n],a)
        assert sum(w[n]*row[n]for n in w)==row['credit']>=1
        assert sum(v[n]*row[n]for n in w)==row['manual_credit']>=N
    for n in w:assert sum(q[k]*new[k][n]for k in q)<=1
    for x,m in ((w,1),(v,N)):
        assert min(x['A']+x['B'],x['C']+x['D'])>=sum(x[k]for k in ['X09','T11','T12'])
        assert sum(x[k]for k in 'GPFH')+Q(47,100)*(x['C']+x['D'])>m
        assert sum(x[k]for k in ['G','P','F','H','X09','T11','T12'])>=m
        assert 15*x['Y02']>=x['T11']
    assert 1-1/sum(w.values())==Q(d['upper'])
    assert 1-Q(N,sum(v.values()))==Q(d['rounded_upper'])>Q(d['upper'])
    print('Verified',t,len(new),'rows',len(w),'plans',float(Q(d['upper'])*100),float(Q(d['rounded_upper'])*100),d['rounded_upper'])
# New clock inequalities. Endpoints included whenever possible.
assert Q(3,4)+Q(1,4)==1==13*Q(17,260)+5*Q(3,100)
assert 30+2+1==33 and 33+1==34
assert 32+2+2==36<30+2+3+2<38
assert 32+3-Q(133,4)==Q(7,4)<36-Q(133,4)
assert 32+8>35
for w in (32,33):
    E=w+2
    assert 33<E<=35<32+4+2
for s in (Q(30),Q(241,8)):
    assert s+5<40
    for i in range(1,12):assert 34+14-i-(s+17-i)>=Q(7,8)
print('Exact timing offsets and probability splits checked')

# Change of signal for Y01 & Y02 and their first-stop coverage.
for t in (Q(0),Q(1,8)):
    assert 28+t < 27+3 < Q(231,8)+3
    assert 27+4+11==42<=42+t
    assert Q(231,8)+4+10<43+t
    assert 31+t<32 and 32+t<33
    assert 31+t+5==26+t+10
    assert 32+t+6==26+t+12
print('Additional timing offsets checked')
assert 32+3+2==37 and 37+5==42 and 37+3==40
assert 40+2==42 and Q(83,2)<42
assert Q(79,2)+3==Q(85,2)
assert Q(83,2)+9+2==Q(105,2)
for u in (Q(40),Q(321,8)):
    assert 37<=u-3<u-2<42
    assert u+3<34+10 and u+4<40+10
    assert u+1 < Q(85,2) and u+1+2 < Q(105,2)
    assert u+2-u==2
print('Added stop, common displays and paired return windows checked')

assert Q(1,2)-Q(42,2000)>Q(47,100)
assert Q(3,100)+Q(17,260)==Q(31,325)
assert 30+Q(1,8)+7<38 and 30+Q(1,8)+5<40
for delta in (Q(1,10**6), Q(1,8)):
    assert 0<1-delta<1< Q(9,5)<2-delta<2
    assert 2-delta+2==4-delta
print('Extended first stop checks and additive top split verified.')

"""Exact check of all matrix coefficients, weights, dual values and timing margins."""
from fractions import Fraction as Q
from pathlib import Path
import csv,json
if not __debug__: raise RuntimeError("Run without optimization")
p=Path(__file__).parent
def table(name):
    with (p/name).open(newline="")as f:
        return {r["history"]:{n:Q(v)for n,v in r.items()if n!="history"}for r in csv.DictReader(f)}
def rounded(x):
    return Q(int(x*10**9),10**9)
def read(d,key):
    return {int(k):Q(x) for k,x in d[key].items()}
for t in (4,3):
    old=table(f'updated{t}_coverage.csv')
    new=table(f'better{t}_coverage.csv')
    d=json.loads((p/f'better{t}_upper.json').read_text())
    assert old.keys()==new.keys() and len(old)==95
    three,two,a,z=(read(d,k) for k in ('three','two','local','time_30_split'))
    assert three[13]==a[13]==Q(1,13)
    for k in range(2,13):
        u={k+1:Q(1)}
        for i in range(k+2,14):
            u[i]=1-u[i-1]*three[i]
        assert min(u.values())>0
        for m,r in [(2,two),(3,three)]:
            base=m*12
            if k>2:
                base=min(base,(31-2*k if m==2 else 41-2*k))
            total=base-len(u)+sum(u.values())
            assert 0<r[k]<=1/total and 1/total-r[k]<Q(1,10**9)
    assert a[2]==two[2] and a[2]>Q(1,24)
    for k in range(3,12):
        u=[0]+[Q(1)]*13
        for i in range(2,k-1):u[i]-=u[i-1]*a[i]
        for i in range(k+1,14):u[i]-=u[i-1]*(three[i] if t==4 else Q(1,13))
        assert min(u)==0 and rounded(1/sum(u))==a[k]
    c=Q(d["W"])
    assert sum(z.values())==1 and min(z.values())>0
    for i in range(1,14):
        add=z[i-1]*a[i] if i not in (1,10,12) else 0
        assert z[i]+add+(z[11]/15 if i==13 else 0)==c
    w={n[0]:Q(x)for n,x in d['support']}
    v=d['manual']
    u={k:Q(x)for k,x in d['dual']}
    b=read(d,'two_floor')
    assert b==dict(zip(range(7,14),[367,183,91,45,22,10,4]))
    for k in b:
        targets={i:1 for i in range(k+1,14)}
        for i in range(k+1,14):targets[i-2]=b[i]
        assert 4+(13-k)+sum(targets.values())==b[k]
    N=10**9
    assert len(w)==22 and set(w)==set(v) and sum(w.values())==sum(u.values())==Q(d['value'])
    assert min(w.values())>0 and min(u.values())>=0 and all(type(n)==int and n>0 for n in v.values())
    assert sum(v.values())==d['total']
    for k,row in new.items():
        for n in w:
            x=old[k][n]
            if k=='11/active_down_or_up/T02' and n=='T01':x=two[2]
            if k=='11/active_down_or_up/T12' and n=='T11':x=Q(1,15)
            if t==4 and k.startswith('11/active_down_or_up/T') and 7<=int(k[-2:])<=10:
                j=int(k[-2:])
                if n=='T%02d'%(j-2):x=1/b[j]
            if k=='top/27/crit/T' and n[0] in 'TX':x=c
            if t==4 and k.startswith('11/active_down_or_up/T') and 3<=int(k[-2:])<=10:
                j=int(k[-2:])
                if n==('X09' if j==10 else 'T%02d'%(j-1)):
                    y=[Q(1)]
                    for i in range(j+1,14):
                        y.append(1-y[-1]*(Q(1,2) if i==13 else two[i]))
                    assert min(y)>0
                    x=rounded(1/(1+sum(y)))
            assert row[n]==x>=old[k][n]
        assert sum(w[n]*row[n]for n in w)==row['credit']>=1
        assert sum(v[n]*row[n]for n in w)==row['manual_credit']>=N
    for n in w:
        assert sum(u[k]*new[k][n]for k in u)<=1
    for vector,minimum in [(w,1),(v,N)]:
        assert 15*vector['T09']>=vector['T11']
        assert min(vector['A']+vector['B'],vector['C']+vector['D'])>=sum(vector[n]for n in ['T09','T11','T12','X09'])
        assert sum(vector[n]for n in 'GPFH')+Q(458,1000)*(vector['C']+vector['D'])>minimum
    assert 1-1/sum(w.values())==Q(d['upper'])
    assert 1-Q(N,sum(v.values()))==Q(d['rounded_upper'])
    assert Q(d['upper'])<Q(d['rounded_upper'])<(Q(63977490,10**8)if t==4 else Q(63974246,10**8))
    print("verified",t,"rows",len(new),"percent",float(Q(d['upper'])*100),"rounded",float(Q(d['rounded_upper'])*100))
# f=0, F=-q. All endpoint inequalities are affine on each box.
for depth in range(13):
    for g in (-Q(7,8)-Q(depth,512),Q(3,4),Q(2)):
        for q in (Q(0),Q(1)):
            for early in (Q(0),Q(1,512)):
                for mid in (Q(11,4),Q(23,8)):
                    for late in (Q(4),Q(4)+(1-q)/8):
                        assert early-g<1 and mid-(early+3)<1 and late-(mid+3)<1
                        assert early+3<g+5 and mid+5<g+10 and late+q<=5
                        if g<=Q(3,4):assert g+5<=mid+3<g+7
                        if g>=Q(3,4):assert g+5<=late+3<g+7 and late+5<g+10
                        assert g-early>=-Q(7,8)-Q(depth+1,512)
print("checked timing margins, with open endpoints as specified in Upper.md")

# Time offsets are rational. Equal endpoints in these boxes use strict
# exclusions as specified in Upper.md. Each inequality is affine in its box.
for q in (0,1):
    for late in (Q(4),Q(4)+(1-q)/8):
        for g in (Q(3,4),Q(2)):
            for early in (Q(1,4),Q(3,8)):
                assert early-g<1 and late-early-3<1
                assert g+5<=late+3<g+7 and late+5<g+10
        for low,high,h,c in [(Q(3,4),Q(5,2),Q(1,2),Q(5,2)),(Q(5,2),4,2,4),
                            (4,Q(11,2),Q(7,2),Q(11,2)),(Q(11,2),late+3,late,7)]:
            assert h<=5-q and h+2<=c and c<low+2 and high<=h+3
        assert late+2<=7 and late+3>=7 and Q(3)+2==5
# T09 and T11.
assert Q(231,8)+7<36 and Q(231,8)+2-(31+Q(1,8))==-Q(1,4)
for q in (1,2):
    for late in (3,3+(2-Q(q))/4):
        for early in (Q(1,8),Q(1,4)):
            for g in (-Q(1,4),1):
                assert early-g<1 and late<early+4 and late<=5-q
                assert g+5<=late+3<g+7 and late+5<g+10
                assert 3<=5-q and early+5>5 and late+2<=6
# Two-floor guard timing and recursion.
assert Q(1,8)+6*Q(1,64)<Q(1,4)
for g in (-Q(1,4),0):
    for h0 in (Q(1,128),Q(1,64)):
        for hm in (Q(2),2+Q(1,256)):
            hl=hm+1
            assert g+5<=hm+3 and hl+3<g+7 and hl+6<g+10
            assert hl<h0+3
            for low,high,c in [(g,Q(27,10),Q(27,10)),(Q(27,10),hl+3,Q(11,2))]:
                assert low+2>c-1 and high+2<c+3 and high<c+1
for j in range(5,12):
    assert 2*j+Q(97,4)<6*j+5
print("checked guard times, T09/T11, two-floor recovery")

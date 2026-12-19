"""Exact endpoints and intervening intervals for Short.md (stdlib only)."""
from fractions import Fraction as Q
if not __debug__: raise RuntimeError('Do not run with -O')
rec={'E':(9,7,14),'F':(1,8,16),'G':(8,9,16),'K':(1,11,18)}
def weight(names):
    assert len(set(names))==len(names)
    return sum(rec[n][0] for n in names)
def open_at(n,t):
    _,first,next_start=rec[n]
    return (0<=t<5 or first<=t<first+5 or
            (t>=next_start and (t-next_start)%7<5))
def safe(n,a):
    return n=='E' or n=='F' or (n=='G' and a>8) or (n=='K' and a>10)
def available(names,a,t):
    for n in names:
        assert (safe(n,a) or t<5) and open_at(n,t),(a,t,n)
def one(t):
    assert t>=14
    phase=(t-14)%7
    return 'EK' if phase<2 else 'EF' if phase<5 else 'FGK'
def hidden(a,b):
    assert b<=a<b+6
    assert a-3<b+3 and a-1<b+5 and b+2<=a+2 and b+5<a+7
def early_q(a):
    # Q can interrupt immediately if a is in (6,6.5), ignoring the
    # intended reopening at 8.5. If already reopening, wait until full.
    if a<=6:
        launch=next(x for x in [4,6] if x>=a)
    elif a<Q(13,2): launch=a+2
    else: launch=Q(17,2)
    assert a<=launch<=a+2
def check(a):
    q=Q(17,2)
    if a<Q(9,2): movers='EF';assist=0
    elif a<10: movers='';assist=10;hidden(a,Q(9,2))
    elif a<14:
        movers='E' if a<12 else 'FG' if a<13 else 'GK'
        assist=1;hidden(a,q)
    else:movers=one(a);assist=0
    available(movers,a,a)
    assert weight(movers)+assist>=10
    untaken=[n for n in rec if n not in movers and safe(n,a)]
    assert 9+int(a<q)+weight(untaken)>=10
    # First pass through 2. The choice of one unit of late guard
    # anticipates a+3 using only the clocks known at a.
    early=late=''
    if a<4:early='EFGK'
    elif a<5:
        # All ordinary tickets can interrupt together at 5.
        late='EF'; assert weight(late)==10 and a+3>=7 and a+3<12
    elif a<9:late='EF'
    elif a<11:early,late='EF','G'
    else:late=one(a+3)
    if not 4<=a<5:
        available(early,a,a+1)
        available(late,a,a+3)
        assert weight(early)*Q(5,6)+weight(late)>=10
    assert not set(early)&set(late)
    if a<q:early_q(a)
    elif a<14:hidden(a,q)
    else:
        other=[n for n in rec if n not in late and safe(n,a)]
        assert weight(other)>=1
        assert any(open_at(n,a) or open_at(n,a+2) for n in other)
    if a>=14:
        for n in rec:
            assert open_at(n,a)==open_at(n,a+7)
            assert open_at(n,a+3)==open_at(n,a+10)
# Every cut is an integer or half-integer. Cover endpoints and one
# representative of each interior cell. After 14 all clocks repeat in 7s.
for i in range(12,85): check(Q(i,4))
assert weight(rec)==19
m=Q(2989,1024)
L=m*m/(1+m);N=m*L/(1+L)
assert L==Q(8934121,4109312) and N==Q(26704087669,13356475392)
assert N>=Q(19,10) and L*Q(5,6)>=1
assert 1/(1+m)+L/m==1 and 1/(1+L)+N/m==1
V=1/(8+N)
assert V==Q(13356475392,133555890805) and V>Q(1,10)
print('Verified all short clocks and 19/10 ordinary units. Conditional on the ordinary lemma:')
print('M',m,'L',L,'N',N,'lower',V,'percent',float(100*V))

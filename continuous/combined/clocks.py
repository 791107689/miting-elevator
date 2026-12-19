"""Affine timing checks on the closed parameter envelopes. Equalities are noted separately."""
from fractions import Fraction as Q
from itertools import product
def f(s):return Q(str(s))
def check_guard(g,u,guards,dist,k):
    start=g
    for h,c,end in guards:
        assert h+2<=c and start<=end<=c<start+dist+1
        assert end<=h+3
        if end==h+3:assert end==u
        assert h+4+k+dist-1>max(c,end+2)
        start=end
    assert start==u
    assert guards[-2][2]<g+5<=u and guards[-1][1]<g+7
def seq(g,times,r):
    w=g
    for h in times:
        if r<0: assert h-w < -r
        if r>=0: assert h+r<=w
        w=h+3
for k,d,x in product(range(2,11),(Q(0),Q(1,8)),(Q(1,2),Q(1,4))):
    g=3-d
    l=5-x*d
    # l+3-(g+5)=(1-x)*d>0 in the open domain.
    assert (1-x)>0 and l+3>=g+5 and l+3<g+7
    seq(g,[f(1.8),f(3.7),l],1)
    seq(g,[f(2.2),l],-1)
    check_guard(g,l+3,[(f(2.8),f(4.8),f(4.8)),(f(4.6),f(6.6),f(6.6)),(l,8,l+3)],1,k)
    assert f(1.8)<2-d<=2<f(2.2)
for m,d,x in product(range(2,10),(Q(0),Q(1,8)),(Q(1,10),Q(1,5))):
    g=4-d
    a,b=f(5.4)+x,f(6.4)+x
    u=a+3
    assert b==a+1 and u<g+5<u+1<g+6 and u+4<g+9
    for h in (a,b,f(5.6)):
        assert 2-d<h-f(2.1)<5 and h-f(2.1)<h-2<g+2
    seq(g,[f(1.8),f(2.75),f(3.7),f(4.65),f(5.6),b],2)
    assert f(3.8)<g and b<f(3.8)+3
    seq(g,[f(3.5),b],-2)
    check_guard(g,u+1,[(f(4.8),f(6.8),f(6.8)),(b,f(9.65),u+1)],2,m)
    assert 5+2*(m-2)+2+2+2==2*m+7 and (2*m+4)<(2*m+7)
print('Checked one- and two-floor timing envelopes.')

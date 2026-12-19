"""Standalone exact capacity check; only Python's standard library is needed.
The previous continuous 2F entry and the empty-car trap are lemmas in s8.
"""
from fractions import Fraction as R
if not __debug__: raise RuntimeError('Run without -O')
m0 = R('2.90681')
q = R('0.25596')
assert 1/(1+m0)>q
alpha=R('2.7065')
delta=R('0.28')
p=R('0.269796')
assert 1/(1+alpha)>p
assert alpha/m0+delta*q>1
# In the normal v in (0,1) branch of N, the s8 active quota is strictly
# > 1/m0. The P cohort has mass > .47 in the original unit weights.
assert alpha/m0*R(7,5)>1 and alpha/m0*R(6,5)>1 and alpha/m0>delta
assert R(744,1000)/R('1.5625')>R('.47')
assert (1+R('.47'))*R(5,6)>R('1.2')
# Known v>=6 at 2F. P=x0, the other five groups x each.
x0=1/(2-q)
x=1-x0
assert x0+x==1 and 2*x+q*x0==1 and x0+5*x<alpha and 3*x>1
print('m6',x0+5*x,float(x0+5*x))
def cols(*ints):
    return tuple(R(i,10**9) for i in ints)
# H,P,L,E,D,Z0,F,G,K0,Y,K1,Z1,J. J is a subset of P.
rounds=[
    ('0.2568272',cols(167816211,483124704,359045139,381294938,297386832,29938932,83908106,359045139,441271644,235728526,0,53969175,124079565)),
    ('0.256902366',cols(167982906,483120066,359005378,381279454,297288001,29974630,83991453,359005378,441126361,235570624,0,54016824,124114688)),
    ('0.256913472',cols(168007531,483119382,358999503,381277166,297273401,29979905,84003766,358999503,441104899,235547299,0,54023861,124119878)),
    ('0.256915113',cols(168011169,483119281,358998636,381276828,297271244,29980684,84005585,358998636,441101728,235543853,0,54024901,124120645)),
    ('0.256915355',cols(168011706,483119266,358998508,381276779,297270926,29980799,84005853,358998508,441101260,235543344,0,54025055,124120758)),
    ('0.256915391',cols(168011785,483119264,358998489,381276771,297270879,29980816,84005893,358998489,441101190,235543269,0,54025077,124120775)),
    ('0.256915396',cols(168011796,483119263,358998486,381276770,297270872,29980818,84005898,358998486,441101181,235543258,0,54025081,124120777))]
def verify(weights,q):
    H,P,L,E,D,Z0,F,G,K0,Y,K1,Z1,J=weights
    K=K0+K1
    Z=Z0+Z1
    assert min(weights)>=0
    a=q*(P+K0)+p*K1
    z=q*Z0+p*Z1
    U=E+D+Z; W=U+F+G; X=W-Z
    assert W>=1 and X>=1
    tests=[]
    def stop(S,C,r,e):
        tests.extend([S+e-1,C+r-1,S+r+e-2])
    stop(W,W,H+Y,L+q*J)
    stop(W,W,K,L+q*J)
    tests.extend([H+K+L+q*J-1,K-Y,W+H+Y+L+P/3-2,
                  W+H+K+L-2,1-H-Y-L,1-H-K-L,P-J,
                  (W+H+Y+L-1)*5/6+(P+K)/3-1,(W+H+Y+L-1+P)*5/6-1])
    tests.extend([H+P+K0+p*K1-(1-q)*J-1,H+P+q*K0+p*K1+Y-1])
    stop(U,E+Z,H+Y+a,L+a)
    stop(E+D+F,E+D,H+Y+a,L+a)
    stop(X,E,H+Y+a,L+a)
    stop(X,F+G,H+Y+a,L+a)
    stop(X,F+G+D,Y+a,L+a)
    stop(X,F+G,Z+Y+a,L+a)
    stop(X,E+G,Z0+p*Z1+a,L+a)
    for C in (E+G,E+D+F,X,D+F+G):
        stop(X,C,a+z,L+a+z)
        tests.extend([C+a+z-1,1-a-z,X+L+2*(a+z)-2])
    tests.extend([U+a-1,H+Y+L+a-1,Z+Y+L+a+F-1,D+Y+L+a-1,G-F,
                  (E+Z)*5/6+D+F+a-1, L+Y+G+a-1,
                  E+D+F+a-1,L+G+Z0+p*Z1+a-1,
                  E+D+F+a+Z/3-1,F+G+E*5/6+a+Z/3-1,
                  E+G+F*5/6+a-1,E+D+F+(G-F)*5/6+a-1])
    assert min(tests)>=0, min(tests)
    print('margins',len(tests), 'min',min(tests),'cost',sum(weights[:-1]))
m=R('2.8936673')
for rate,weights in rounds:
    assert R(rate)<1/(1+m)
    verify(weights,R(rate))
    m=sum(weights[:-1])
# Branch when A was seen to be >=3 at t=5, with first down-crossing <=8.
# Half a unit each of E,D,G,L,Y. D fully open at 8,16,23,... .
# Each pair covers one unit. Pre-14.2: H absent and Y covers v>=8.
# Pass: at v in [10,11), take E,D early and G late.
assert R(1,2)+R(5,6)>=1 and R(5,2)<=alpha
# Uniform bounds for the nontarget floor case using the all-stop trap.
# F in [4,57], t in (8, 8.25), eta <=1/32. Automatic closure can
# raise the first usable time to at most c+2.
eta = R(1,32)
cmax=R('8.25')+2+eta
assert cmax<11 and 8+55-max(57,cmax+2)>5+2*eta
# Top-level reduction
N=m**3/(m*m+m+1)
L=m*m/(m+1)
V=1/(8+N)
assert R('1.9')<N<2 and L*5/6>1
print('m',m,float(m),'L',float(L),'N',float(N))
print('V',V,float(100*V),'%')

# Additional rational checks for the new clocks. For each constant choice of
# guard, test the entire half-open interval analytically, including whether
# the right-hand boundary itself must be available.
def covers(group,left,right,at=0,include_right=False,first_D=R('8.5')):
    first={'E':7,'D':first_D,'Z':7,'F':9,'G':11}
    second={'E':14,'D':16,'F':16,'G':18}
    for key in group:
        starts=[first[key]]
        if key!='Z':
            starts += [second[key]+7*j for j in range(3)]
        assert any(t<=left+at and
            (right+at<t+5 if include_right else right+at<=t+5)
            for t in starts),(key,left,right,at)
for group,lo,hi in [('EZ',7,9),('ED',9,10),('E',10,12),
                    ('FG',12,R('12.5')),('DFG',R('12.5'),13),
                    ('FG',13,14),('EG',14,15)]:
    covers(group,lo,hi,include_right=(hi in (9,10,13)))
for group,lo,hi in [('EDZ',7,9),('DF',9,9),('FG',9,11),('EG',11,13),
                    ('EDF',13,15)]:
    covers(group,lo,hi,at=3,include_right=(lo==hi))
for group,lo,hi in [('EZ',9,9),('E',9,11),('F',11,13),('G',13,14)]:
    covers(group,lo,hi,at=1,include_right=(lo==hi))
for group,lo,hi in [('ED',7,9),('DG',9,10),('G',10,11),
                    ('EG',11,13),('ED',13,R('14.2'))]:
    covers(group,lo,hi,at=3,first_D=8)
covers('ED',10,11,at=1,first_D=8)
for group,lo,hi in [('EG',14,16),('EDF',16,18),('EDFG',18,19),('DFG',19,21)]:
    covers(group,lo,hi)
    covers(group.replace('F',''),lo,hi,first_D=8)
# The regular 3F detour J at v=5, and R at u=6, have the same one-second
# lag. A must immediately return to 1 to tie, prior to the first difference
# in B's display. N opens safely after A's departure.
for v,t in [(5,6),(6,7)]:
    assert t+6==v+7 and t+3==v+4<t+4
    assert v+4<t+5<v+10
print('Rational clock windows and the two departure ties checked.')

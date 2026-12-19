"""Positive Bernstein coefficients for all local score margins, stdlib only.
Run ../lower/final.py for the independent timing checks, which are unchanged.
"""
from fractions import Fraction as R
if not __debug__:raise RuntimeError('Use Python without -O')
def margins(q):
    out=[]
    g=(4*q+1)*(q*q-2*q+2)
    h=R(0)
    F=Z=6*q-3*q*q-1
    H=2*Z
    P=(1-q)*(4*q+1)
    G=L=(1-q)*P
    E=q**3-q**2+q+1
    D=(q-1)*(q*q+3*q-2)
    K=6*q*q-8*q+3
    Y=(1-q)*(2*q*q-9*q+3)
    fields=(h,H,P,L,E,D,Z,F,G,K,Y)
    out.extend(fields)
    assert sum(fields)==8*q**3-12*q**2+7*q+8
    U=E+D+Z; W=U+F+G; X=W-Z
    a=q*(P+K);z=q*Z
    assert h+H+L+K==g
    out.extend((g-1,h+H+P+K-g,h+H+P+q*K+Y-g,H+L+a+Y-g,K-Y, W-K+Y-g,(W-K+Y)*5/6+(P+K)/3-g, (W-K+Y+P)*5/6-g,
                U+a-g,Z+L+a+F+Y-g,D-F,G-F))
    def stop(mobile,opened,rider,empty):
        out.extend((mobile+empty-g,opened+rider-g,mobile+rider+empty-2*g))
    stop(W,W,h+H+Y,L)
    stop(W,W,h+K,L)
    stop(U,E+Z,h+H+Y+a,L+a)
    stop(E+D+F,E+D,h+H+Y+a,L+a)
    stop(X,E,H+Y+a,L+a)
    stop(X,F+G,H+Y+a,L+a)
    stop(X,F+G,Z+Y+a,L+a)
    stop(X,E+G,Z+Y+a,L+a)
    for awake in (E+G,E+D+F+G,E+D+F,D+F+G):
        stop(X,awake,a+z,L+a+z)
        out.extend((awake+a+z-g,g-a-z,X+L+2*(a+z)-2*g))
    out.extend((E+D+F+a+Z/3-g,F+G+E*5/6+a+Z/3-g,
                E+G+F*5/6+a-g,E+D+F+(G-F)*5/6+a-g))
    return out
left=R(25,100);right=R(256,1000)
# All margins are polynomials in q of degree <=3. Recover the four
# Bernstein coefficients from equally spaced evaluation points.
samples=[margins(left+i*(right-left)/3) for i in range(4)]
for x,y,z,w in zip(*samples):
    b=27*y-8*x-w
    c=27*z-x-8*w
    mid1=(2*b-c)/18
    mid2=(2*c-b)/18
    assert min(x,mid1,mid2,w)>=0,(x,mid1,mid2,w)
print('Nonnegative cubic score margins:',len(samples[0]),'on',left,right)
def poly(m):return 2*m**4+4*m**3-20*m**2-21*m-11
def step(m):return (8*m**3+31*m**2+26*m+11)/((m+5)*(2*m**2+2*m+1))
def top(m):return m**3/(m*m+m+1)
l=R('2.9068063691451');u=R('2.9068063691453')
assert poly(l)<0<poly(u)
assert 1/(1+l)<right and 1/(1+R(3))>=left
assert l*l/(1+l)*R(5,6)>1
assert R(19,10)<top(l)<top(u)<2
assert 1/(8+top(u))>R('0.10012278507054')
print('M enclosed by',l,u)
print('V > 0.10012278507054')
m=R(3)
for i in range(1,7):
    q=1/(1+m)
    assert left<=q<=right and min(margins(q))>=0
    m=step(m)
    print(i,float(m),float(100/(8+top(m))))
# Endpoints for the two early probes. Strict inequalities at the open
# endpoints are justified by v in (1,4) or (8.2,11).
for b,lo,hi in [(R('0.49'),1,4),(R(1),1,4),(R('8.2'),R('8.2'),11)]:
    T=b+5
    assert hi-1<b+3 and hi+1<T<=lo+5
    assert T<lo+7 and T+5<lo+14
    assert hi<=(b+4)
assert R('0.49')+5<R('4.5')+1
assert R('8.75')+1>R('12.5')-3 and R('8.75')+3<R(5)+7
assert R('10.3')+1>R('14.2')-3 and R('10.3')<R('6.49')+4
m2=step(step(R(3)))
assert 1/(8+top(m2))==R(39965783703463968273,399239815267332989216)
print('Early signals and exact two-step bound checked.')

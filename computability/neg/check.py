"""Exact arithmetic for the finite guard, exposure signal and tail estimate."""
from fractions import Fraction as F
if not __debug__: raise RuntimeError('Assertions required')
def union_covers(intervals,lo,hi):
    # Closed left endpoint, open right endpoint.
    x=lo
    for a,b in sorted(intervals):
        if x>=hi:break
        if b<=x:continue
        assert a<=x
        x=b
    assert x>=hi
def full(a):return [(t,t+5) for t in a]
# Three phases. After 3.5 there are identical opportunities every 2 seconds.
H=[F(2),F(11,4),F(7,2)]
assert all(2<=x<4 for x in H)
h=sorted(x+2*j for j in range(4) for x in H)
assert h[0]<=3 and h[-1]>=3+2 and max(q-p for p,q in zip(h,h[1:]))<1
assert [x+2 for x in h[:-3]]==h[3:]
# Two receive-at-2 clocks. From 17 onwards both are periodic every 7 seconds.
A=[0,7,14,21,28,35]
B=[0,F(17,2),17,24,31,38]
for seq in (A,B):
 assert all(7<=q-p<9 for p,q in zip(seq,seq[1:]))
union_covers(full(A)+full(B),14,14+3*7)
assert A[3:]==[x+7 for x in A[2:-1]] and B[3:]==[x+7 for x in B[2:-1]]
early=[(5,7),(12,14)]
for (v,w),x in zip(early,[F(9,2),F(23,2)]):
 assert x<v and x+3>w and x+5<v+7
union_covers(full(A)+full(B)+early,0,3*7)
ts=[F(3),F(9,2),F(7),F(19,2),F(23,2)]
assert all(any(x<=t<y for x,y in full(A)) for t in ts)
assert ts[0]<4 and ts[-1]+3>14 and max(y-x for x,y in zip(ts,ts[1:]))<3
K=2+2+2+11*len(ts)
N=len(H)*(9+1+K)+2+K+2
assert (K,N)==(61,278) and N<=512
# 1F silence and single recall branch.
reopen=F(7); select=F(21,2); depart=select+2; first2=depart+1; down=F(55,4)
assert reopen+2<=select<reopen+7 and 13<first2<down<14 and first2+2>14
assert 2+5+7<20
q=F(1,1024)
assert q<F(1,512)
assert F(1,512)-q>F(1,2**22) and q*F(2,3)/512>F(1,2**22)
assert q/F(512)/4==F(1,2**21)
assert F(1,4)/(1-F(1,4))==F(1,3)
print('Checked 3 guard phases, two door clocks, 61 second-floor tickets, 278 of 512 guard tickets, silence trigger and probability margins.')

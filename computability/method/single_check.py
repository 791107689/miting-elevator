"""Exact time offsets for Single.md. Integers below count half seconds.
Does not model hidden commands, strategies, or all possible continuations."""
from fractions import Fraction as Q
if not __debug__:raise RuntimeError('Run with assertions')
for e in (0,1,2,5,10**6):
    F=26+20*e
    # A picked up at r-3 seconds, moves after closing two seconds.
    weak=F+24
    for r in (weak, F+40, F+40+4*17, F+40+4*10**6):
        assert (r-F)%4==0 and r-10>F+6
        assert r-10+4+4+2==r
        if r==weak:
            assert r+10<r+11<r+12<r+14
            assert 2+10//2==7
            assert r+12+6<=r+20
            continue
        # Consecutive visits to 2, 1, 2, as signalled by A.
        assert r+4+4+2==r+10
        assert r+10+4+4+2==r+20
        assert r+8+8==r+16
        assert r+10+4==r+14
        for n in (0,1,8,10**6):
            s=r+24+4*n
            assert (s-r-20)%4==0 and s-6>=r+14
            assert s-6-r-14==4*(1+n)
assert 4*71+2+63==349
assert 4*71+2+62==348
for e in (0,1,2,30):
    a=Q(1,4**(e+1))
    assert sum(3*Q(1,4**(j+1)) for j in range(e+1))+a==1
    assert a<2*a<3*a
print('Half-second schedules, command windows, guard counts, and base-four margins checked.')

"""Check the exact clock bounds used in Positive.md; no strategy enumeration."""
from fractions import Fraction as Q
if not __debug__:
    raise RuntimeError("Run without -O.")
sweep = {h:(h-1)*(2+1+2) for h in range(2,14)}
assert max(sweep.values()) == 60
assert 2 + max(sweep.values()) == 62
assert sweep[12]==55 and sweep[2]-2==3
# r >= 2, s=r+3, z <= max(13, s+2).
# Thus z-r <= max(13-2,3+2) = 11, and the travel time is 2+11+2.
assert max(13-2,3+2) + (2+11+2) == 26 < sweep[12]
# Illustrative fractional boundaries. The proof covers the whole interval 0<=T-2k<2.
for k in (0,1,4,10**9):
    for f in (Q(0),Q(1,2000),Q(1,2),Q(1),Q(199999,100000)):
        T=2*k+f
        r=2*(T//2+1)
        assert T<r<=T+2
        assert all(r+s<=T+62 for s in sweep.values())
print('All-stop visits after release',sweep)
print('Sweep by T+62; counter-strategy at 1 by r+26; Bob at 12 at r+55.')

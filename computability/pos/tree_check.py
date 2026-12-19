"""Half-second clock arithmetic for TreePolicy.md, separate from game logic."""
if not __debug__: raise RuntimeError('Use without -O')
for Q in (12,13):
    assert 4*(1+Q-4+61+(Q==12))+2==286
    assert Q+7-(Q+2+1)==4
assert 286+63<=512
for lag in range(4,100):
    assert (lag - (4+lag%4))%4==0
    assert lag >= 4+lag%4
for index in range(100):
    assert 2**index-1>=index
T=26
for j,n in enumerate([0,1,0,19,10**6,4,0,77]*8):
    t=T+4+4*n
    if j==0: assert t==20+4*(n+1)+4+2
    v=t+11
    assert v==t+5+4+2
    assert t+10<v<t+12
    assert t+6 < v+4 < t+18
    assert v+5>v+4 and v+7<v+8
    assert v+11<v+12
    assert v+18-(v+11)>=4
    assert v+7+4+2==t+24
    T=v+11
    for nn in (0,1,8,10**6):
        assert v+5+4*(nn+1)+4+2==T+4+4*nn
print("Clock examples and integer offsets consistent. No strategy enumeration.")

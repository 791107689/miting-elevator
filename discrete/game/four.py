from quartet import *
J=np.array([23,54,71,87])
for t in [50,64]:
 for show in (False,True):
    R=family(reduced(J,t,show))
    print('t',.5*t,'reveal',show,'sets of winners',[[int(h) for i,h in enumerate(J) if s&(1<<i)] for s in sorted(R)],flush=True)
    if t==64:assert R=={7,11,13,14}
b=ints(get8()[1][J])
for g in (G,):
 w=scor(g,b)
 ok=np.flatnonzero((w>0).all(1))
 print('wins all directly',len(ok))
 if len(ok):print('example',ok[0],g[ok[0]],w[ok[0]])

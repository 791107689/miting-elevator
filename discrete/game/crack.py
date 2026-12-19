from quartet import *
exec((root/'hunt.py').read_text().split('A,B,T,P,x,y=get8')[0])
exec((root/'late.py').read_text().split("q=np.load('next1")[0])
J=np.array([23,54,71,87])
b=ints(get8()[1][J])
for fn in [gens,gen2,gen3,late]:
 H=ints(list(fn()));w=scor(H,b)
 ok=np.flatnonzero((w>0).all(1))
 print(fn.__name__,len(H),'wins all directly',len(ok),flush=True)
 if len(ok):print('example',ok[0],H[ok[0]],w[ok[0]],flush=True)

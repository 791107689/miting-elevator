from quartet import *
exec((root/'hunt.py').read_text().split('A,B,T,P,x,y=get8')[0])
exec((root/'late.py').read_text().split("q=np.load('next1")[0])
J=np.array([23,54,71,87])
A,B,T,P,_,_=get8();b=ints(B[J]);V0=ints(P[:,J])
H=ints(np.vstack([chosen(),np.load('late.npz')['G']]))
U=ints(np.vstack([A,H]));W=ints(np.vstack([V0,scor(H,b)>0]));tags=ints(np.vstack([T,ints([[-1,i+len(A),0] for i in range(len(H))])]))
def can(g,w,t):
    tag=ints(np.vstack([tags,ints([[-1,i+len(U),0] for i in range(len(g))])]))
    val=ints(np.vstack([W,w]))
    d=ints(np.vstack([U,g])),b,tag,val
    lab,p,a,h=triple.tree(d,t)
    return 15 in family((val,lab,p,a))
for fn in [gens,gen2,gen3,late]:
 g=ints(list(fn()));w=ints(scor(g,b)>0)
 m=w.any(1);g=ints(g[m]);w=ints(w[m])
 for tick in [50,64]:
    print(fn.__name__,len(g),tick,flush=True)
    if can(g,w,tick):
       L=np.arange(len(g))
       parts=2
       while len(L)>1:
          for dropped in np.array_split(L,parts):
             n=np.setdiff1d(L,dropped)
             if can(ints(g[n]),ints(w[n]),tick):
                L=n;parts=max(2,parts-1);break
          else:
             if parts==len(L):break
             parts=min(len(L),parts*2)
       print('cracked',len(L),g[L].tolist(),w[L].tolist(),flush=True)
       np.savez_compressed('cracked.npz',g=g[L],w=w[L])
       break

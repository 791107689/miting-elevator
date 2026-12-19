from adaptive import *
from itertools import combinations
def reduced(J,t=64,clair=False):
 H=ints(np.vstack([chosen(),np.load('late.npz')['G']]))
 A,B,T,P,x,y=get8()
 V=ints(np.vstack([P[:,J],scor(H,ints(B[J]))>0]))
 tag=ints(np.vstack([T,ints([[-1,i+len(A),0] for i in range(len(H))])]))
 d=ints(np.vstack([A,H])),ints(B[J]),tag,V
 lab,p,a,h=triple.tree(d,t)
 if clair:
    end=np.r_[False,h[a[1:]]>=t]
    for j in range(len(J)):
       L=lab[:,j];M=a[L];ii=end[L]
       win=np.unique(M[ii&(V[:,j]>0)])
       V[ii&np.isin(M,win),j]=1
 return V,lab,p,a
def pareto(L):
 if len(L)<2:return L
 ans=[]
 for x in sorted(L,key=int.bit_count,reverse=True):
    if not any(y&x==x for y in ans):ans.append(x)
 return set(ans)
def family(d):
 V,lab,p,a=d
 W=[0]*len(a)
 for j in range(V.shape[1]):
    for k in np.unique(lab[V[:,j]>0,j]): W[k]|=1<<j
 arcs=[[] for _ in p];opt={}
 for i in range(1,len(a)):arcs[a[i]].append(i)
 for e in reversed(range(len(p))):
    C=set()
    for i in arcs[e]:
        if i in opt:C.update(opt.pop(i))
        else:C.add(W[i])
    C=pareto(C);u=p[e]
    if C=={0}:continue
    H=opt.pop(u,{W[u]})
    opt[u]=pareto({x|y for x in C for y in H})
 return opt.get(0,{W[0]})
def review(J,clair=False):
 R=family(reduced(J,64,clair))
 print('set',len(J),'reveal',clair,'maximal',len(R),'max win',max(x.bit_count() for x in R),flush=True)
 for n in range(4,7):
    count=0
    for c in combinations(range(len(J)),n):
       m=sum(1<<j for j in c)
       if any(m&x==m for x in R):continue
       count+=1
       if count==1:print('example',J[list(c)],flush=True)
    print('k',n,'incompatible',count,flush=True)
    if count:break

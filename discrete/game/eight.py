from growth import *
from verify import br
d=grow(getall());A,B,tag,V,_,_=d
Y=np.load(root/'proof_new_50_50.npz')['Y']//500000000000
u=np.load(root/'support.npz');J=u['J'];L=u['L']
V=ints(V[:,J]);data=A,ints(B[J]),tag,V,None,None
T=np.load(root/'tickets.npz')['bits']
for t in (54,55,56):
 a=tree(data,0,t)
 m=(Y[L]>0)
 x,ii=np.unique((a.labels[m].astype(np.int64)*len(Y)+L[m]),return_index=True)
 ia,ib=x//len(Y),x%len(Y)
 w=V[m][ii]
 s=np.zeros(len(a.act),np.int64);np.add.at(s,ia,Y[ib]*w)
 val,idx=pick(a,s,True)
 assert val==br(a,s)
 mask=np.zeros(len(a.act),np.int64);mask[idx]=1
 assert mask[0]==1 and (flow(a)@mask)[1:].max()==0 and (flow(a)@mask)[1:].min()==0
 selected=mask[ia]>0
 bits=np.zeros(12,np.int64);wins=bits.copy()
 rows,cols=np.nonzero(m)
 print('cutoff',t*.5,'best',val,flush=True)
 for z in np.flatnonzero(selected):
    ticket=(int(T[ib[z]])>>np.arange(12))&1
    bits+=ticket;wins+=ticket*w[z]
    print('tickets',np.flatnonzero(ticket)+1,'representative Alice row',rows[ii[z]],'Bob column',J[cols[ii[z]]],'won',w[z],flush=True)
 assert (bits==1).all() and wins.sum()==val
 print('won tickets',np.flatnonzero(wins)+1,flush=True)
 if val==8:np.savez_compressed(root/f'best_{t}.npz',idx=idx,J=J)

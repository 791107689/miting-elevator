from count import *
for new in [0,2]:
 A,B,T,P=inputs(new)
 x=np.load(f'bad{new}_64.npz')['bad']
 for tick in (64,80,120,160,240,360,1000,2400):
    J=np.unique(x); d=A,ints(B[J]),T,ints(P[:,J]);lab,p,a,h=tree(d,tick)
    end= np.r_[False,h[a[1:]]>=tick]
    opt=d[3].copy()
    for j in range(len(J)):
      L=lab[:,j];H=a[L];idx=end[L];win=np.unique(H[idx&(opt[:,j]>0)]);opt[idx&np.isin(H,win),j]=1
    stats=np.zeros(4,np.int32);ids=np.zeros((len(x),3),np.int32);deg=np.zeros(len(J),np.int32)
    r=lib.scan(len(J),len(T),len(a),len(p),*map(ptr,(lab,p,a,opt,stats,ids)),len(ids),ptr(deg))
    assert r<=len(x) and stats[1]==0
    Y=J[ids[:r]]
    assert set(map(tuple,Y))<=set(map(tuple,x))
    print('type',new,'ticks',tick,'residual guaranteed',r,'extra wins',(opt-d[3]).sum(),'active',len(np.unique(Y)),Y[:3].tolist(),flush=True)
    if r==len(x):break

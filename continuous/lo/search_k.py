"""Re-synthesize integer candidate tickets. verify_k.py is independent."""
import numpy as np
from scipy.optimize import linprog
H,P,L,E,D,Z0,F,G,K0,Y,K1,Z1,J=np.eye(13)
Z=Z0+Z1; K=K0+K1
U=E+D+Z; W=U+F+G; X=W-Z
p=.269796
q=.256915397
k=.259391
f=.01868
data=[]
for i in range(7):
    A=[]; labels=[]
    def add(label,expr,b=1):
        A.append([*expr,b]);labels.append(label)
    def stop(label,S,C,r,e):
        add(label+' empty',S+e)
        add(label+' rider',C+r)
        add(label+' both',S+r+e,2)
    a=q*P+k*K0+p*K1
    z=q*Z0+p*Z1
    stop('0-4.9',W,W,H+Y,L+q*J)
    stop('4.9-5',W,W,K,L+q*J)
    add('5',H+K+L+q*J)
    add('early pass',W+H+K+L,2)
    add('early J',P-J,0)
    add('K>=Y',K-Y,0)
    add('5-6.4',H+P+(1-f)*K0+p*K1-(1-q)*J)
    add('6.4-7',H+P+k*K0+p*K1+Y)
    add('5-7 empty',W)
    stop('7-9',U,E+Z,H+Y+a,L+a)
    stop('9-10',E+D+F,E+D,H+Y+a,L+a)
    stop('10-12',X,E,H+Y+a,L+a)
    stop('12-12.5',X,F+G,H+Y+a,L+a)
    stop('12.5-13',X,F+G+D,Y+a,L+a)
    stop('13-14',X,F+G,Z+Y+a,L+a)
    stop('14-15',X,E+G,Z0+p*Z1+a,L+a)
    for i,C in enumerate([E+G,D+F+G,E+D+F]):
        stop('late'+str(i),X,C,a+z,L+a+z)
    add('0-1 through',(W+H+Y+L+P)*5/6,1+5/6)
    add('4-4.5 through',W+H+Y+L+P/3,2)
    add('early sprint',-H-Y-L,-1)
    add('middle sprint',-H-K-L,-1)
    add('7-9 through',U+a)
    add('7-12.5 rider',H+Y+L+a)
    add('9-10 early recall',E+D+F+a+Z/3)
    add('9-11 guard',F+G+E*5/6+a+Z/3)
    add('11-13 guard',E+G+F*5/6+a)
    add('12.5-13 rider',L+Y+D+a)
    add('13-14 guard', E+D+F+(G-F)*5/6+a)
    add('13-14 rider',Z+L+Y+F+a)
    add('G>=F',G-F,0)
    add('14-15 guard',E+D+F+a)
    add('14-15 rider',L+G+Z0+p*Z1+a)
    add('1-4 through',(W+H+Y+L)*5/6+(P+K)/3,1+5/6)
    add('9 guard',(E+Z)*5/6+D+F+a)
    add('13 rider',L+Y+G+a)
    B=np.array(A)
    r=linprog(np.r_[np.ones(12),0],-B[:,:-1],-B[:,-1],method='highs')
    assert r.success, r.message
    w=np.ceil(r.x*1e9).astype(int)
    w[1]+=1
    print(q,r.fun,1e9/(1e9+sum(w[:-1])),w.tolist())

    data.append("    ('%s',cols(%s))"%(str(q),','.join(map(str,w))))
    q=np.floor(1e18/(1e9+sum(w[:-1])))/1e9
print(',\n'.join(data))

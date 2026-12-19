"""All possible maximin values of m specified pure rows vs an arbitrary set of binary columns.
Uses integer Gauss-Jordan elimination. No enumeration of elevator policies is assumed."""
from fractions import Fraction as Q
import sys
def candidate(rows,n):
    a=[[v>>k&1 for k in range(n)]+[int(i==j) for j in range(n)] for i,v in enumerate(rows)]
    # fraction-free elimination, producing determinant (up to sign) times [I|inverse].
    last=1
    for k in range(n):
        i=next((i for i in range(k,n) if a[i][k]),None)
        if i is None:return
        a[k],a[i]=a[i],a[k]
        pivot=a[k][k]
        for i in range(n):
            if i==k:continue
            v=a[i][k]
            a[i]=[(u*pivot-v*b)//last for u,b in zip(a[i],a[k])]
        last=pivot
    x=[sum(r[n:]) for r in a]
    if any(t*last<=0 for t in x): return
    y=[sum(col) for col in zip(*(r[n:] for r in a))]
    if any(t*last<0 for t in y): return
    assert all(sum(x[k] for k in range(n) if v>>k&1)==last for v in rows)
    assert all(sum(y[i] for i,v in enumerate(rows) if v>>k&1)==last for k in range(n))
    return Q(last,sum(x))
def clutters(n):
    # Relabel columns so the first row is a prefix of ones of minimum row weight.
    def ext(chosen,opts):
        if len(chosen)==n:
            yield chosen
            return
        for j,x in enumerate(opts):
            if len(opts)-j<n-len(chosen):break
            yield from ext(chosen+[x],[z for z in opts[j+1:] if z&x not in (x,z)])
    for k in range(1,n+1):
        x=(1<<k)-1
        yield from ext([x],[z for z in range(x+1,1<<n) if z.bit_count()>=k and z&x!=x])
def main(N):
    S={Q(0)}
    for n in range(1,N+1):
        num=0
        for rows in clutters(n):
            num+=1;v=candidate(rows,n)
            if v is not None:S.add(v)
        assert S=={1-x for x in S}
        print('m',n,'checked',num,'spectra',*sorted(S),flush=True)
if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 5)

"""Run checks from any location. Use regular Python, with asserts enabled."""
import sys,subprocess,os,json,csv
from pathlib import Path
from fractions import Fraction as Q
if not __debug__:raise RuntimeError("Run without -O")
p=Path(__file__).resolve().parent
for sub in ('s8/main/verify.py','s8/short/verify.py','s8/upper/verify.py',
            's10/lo/verify.py','s10/up/verify.py','lo/verify.py','lo/verify_k.py',
            'lo/verify_extra.py','up/verify.py','up/check_higher.py','early/check.py',
            'combined/clocks.py','combined/verify.py'):
    print('Running',sub,flush=True)
    subprocess.run([sys.executable,'-B',Path(sub).name],check=True,cwd=(p/sub).parent,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
for a,b,s in [('s8/upper','s10/up','new'),('s10/up','up','updated'),('up','early','better'),('up','combined','better')]:
    for i in (3,4):
        fname=f'{s}{i}_coverage.csv'
        assert (p/a/fname).read_bytes()==(p/b/fname).read_bytes(),fname
m=Q(1445067853,500000000)
n=m**3/(m*m+m+1)
L=m*m/(1+m)
assert 1/(1+m)+L/m==1 and 1/(1+L)+n/m==1
assert L*5/6>1 and n>Q(19,10)
lo=1/(8+n)
d=json.loads((p/'combined/more4_upper.json').read_text())
hi=Q(d['rounded_upper'])
assert lo==Q(1530377513137014804500000000,15260641286335874188236059477)
assert hi==Q(8850027831,13850027831)
assert Q('10.02826476')<100*lo<100*hi<Q('63.89898952')
print('Table links verified. Default continuous-time lower and integer upper:',lo,hi)
print('Exact arithmetic OK. The case analysis is a human-readable proof, not formally verified.')

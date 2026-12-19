"""Strategy search in a reduced game with shared observations and certified end positions."""
from fractions import Fraction as Q
from collections import defaultdict,Counter
import math,json,itertools
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

class Game:
    def __init__(self):
        self.actions=[]
        self.edges={}
        self.nodes=set()
        self.names=[]
        self.matrix=[]
    def add_plan(self,block,policy):
        self.actions.append((block,policy))
    def leaf(self,nodes,score):
        key='start'
        for p in nodes:
            k=(key,p)
            if k not in self.edges:
                self.edges[k]=len(self.nodes)
                self.nodes.add(self.edges[k])
            key=self.edges[k]
        self.names.append('/'.join(str(a) for a in nodes))
        self.matrix.append(tuple(score(b,p) for b,p in self.actions))
    def solve(self):
        small={}
        for i,v in enumerate(self.matrix):
            if v not in small:small[v]=i
        m=list(small)
        result=linprog(np.ones(len(self.actions)),A_ub=-np.array(m,dtype=float),b_ub=-np.ones(len(m)),bounds=(0,None),method='highs')
        if not result.success:return {"blocked":self.names[small[tuple([0]*len(self.actions))]]}
        # Recover an exact basic optimum, including denominators too large for
        # rational reconstruction by rounding each coefficient independently.
        def restore(M,approx):
            keep=[i for i,r in enumerate(approx) if r>1.e-8]
            equations=[[Q(row[j]) for j in keep]+[Q(1)] for row in M
                if abs(sum(float(c)*v for c,v in zip(row,approx))-1)<1.e-8]
            for i in range(len(keep)):
                p=next(k for k in range(i,len(equations)) if equations[k][i])
                equations[i],equations[p]=equations[p],equations[i]
                pivot=equations[i][i]
                eq=equations[i]=[v/pivot for v in equations[i]]
                for k,r in enumerate(equations):
                    if i!=k and r[i]:
                        equations[k]=[x-r[i]*y for x,y in zip(r,eq)]
            vec=[Q(0) for _ in approx]
            for j,i in enumerate(keep):
                vec[i]=equations[j][-1]
            return vec
        x=restore(m,result.x)
        y=restore(list(zip(*m)),-result.ineqlin.marginals)
        mine=min(sum(a*b for a,b in zip(x,row) if b) for row in m)
        upper=max(sum(a*b for a,b in zip(y,col) if a) for col in zip(*m))
        assert all(a>=0 for a in x+y) and mine==1 and upper==1 and sum(x)==sum(y)
        return dict(nodes=len(self.nodes)+1,histories=len(self.matrix),constraints=len(m),plans=len(self.actions),
           value=str(sum(x)),upper=str(1-1/sum(x)),support=[(a,str(b)) for a,b in zip(self.actions,x) if b],
           dual=[(self.names[small[k]],str(w)) for k,w in zip(m,y) if w],min_credit=str(mine),max_price=str(upper))
def clock_cuts(a,b,critical):
    q=sorted({Q(a),Q(b),*(Q(k) for k in critical if a<=k<=b)})
    return sorted(set(q+[(x+y)/2 for x,y in zip(q,q[1:])]))

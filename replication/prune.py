# remove redundant pieces, check row implication with exact non-negative rational multipliers
from decision import projected
from paircert import matrix,fm
import numpy as np
from scipy.optimize import linprog
from fractions import Fraction
from math import lcm
import json,gzip,sys
def go(n,r):
 v=matrix(n)
 for _ in range(n-1):v=fm(v)
 k=v[v[:,-2]<0];o=v[v[:,-2]==0];a=np.eye(n+5,dtype=int)
 A=np.vstack([o,-a[n:n+4]])
 active=[]
 for w in sorted(k,key=lambda t:np.abs(t).sum()):
    if 'replay' in sys.argv:rec=json.loads(next(r))
    else:
        z=linprog(-w,A,np.zeros(len(A)),bounds=(-1,1),method='highs')
        assert z.success
        rec=[]
        if z.fun>=-1.e-8:
            h=np.nonzero(z.ineqlin.marginals<-1.e-10)[0];u=[Fraction(float(-z.ineqlin.marginals[i])).limit_denominator(100000)for i in h]
            d=lcm(*(x.denominator for x in u));m=[int(x*d)for x in u]
            if np.array_equal(np.array(m,object)@A[h],w.astype(object)*d):rec=[h.tolist(),m,d]
        print(json.dumps(rec),file=r)
    if rec:
        ix,m,d=rec;assert d>0 and min(m)>=0 and 0<=min(ix)<=max(ix)<len(A)
        assert np.array_equal(np.array(m,object)@A[ix],w.astype(object)*d)
    else:active.append(w);A=np.vstack([A,w])
 active.append(-a[n+3]);active=np.array(active)
 p='facets%d.txt'%n
 if 'replay' in sys.argv:assert np.array_equal(active,np.loadtxt(p,dtype=int))
 else:np.savetxt(p,active,fmt='%d')
 print(n,len(k),len(active),flush=True)
with gzip.open('facets.jsonl.gz','rt' if 'replay' in sys.argv else 'wt') as r:
 for i in range(1,6):go(i,r)
 if 'replay' in sys.argv:assert not r.read()

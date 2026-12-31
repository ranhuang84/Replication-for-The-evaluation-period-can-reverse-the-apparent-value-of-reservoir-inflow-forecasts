"""Interval of minimizers of mean member-specific capacity with one common action."""
import ctypes as c, numpy as np
from functools import lru_cache
lib=c.CDLL('./solver.so');hull=lib.hull
dp=c.c_void_p
hull.restype=None;hull.argtypes=[c.c_int]*3+[dp,dp]+[c.c_double]*6+[dp]
@lru_cache(None)
def forms(n):
 w=np.loadtxt('facets%d.txt'%n)
 a=w/(-w[:,-2,None]);v=a[a[:,-1].argsort()]
 assert len(np.unique(a[:,-1]))<300
 return np.ascontiguousarray(v[:,list(range(n+3))+[-1]])
def solve(q,r,b,h,d=0.,past=0.,ref=None):
 q=np.ascontiguousarray(np.atleast_2d(q),dtype=np.float64);m,n=q.shape
 A=forms(n);v=np.empty(5)
 if ref is None:ref=r
 hull(n,m,len(A),A.ctypes.data,q.ctypes.data,r,b,h,d,past,ref,v.ctypes.data)
 assert v[0]<=v[1]+1e-7 and v[2]>=past-1e-6 and v[2]<=v[3]+1e-6,(n,r,b,h,d,past,ref,v)
 return v
if __name__=='__main__':
 import decision as test
 rng=np.random.default_rng(812);E=[];L=[]
 for j in range(500):
    n=j%5+1;r=rng.uniform(0,40);b=40.;h=rng.choice([2,8,40]);d=rng.uniform(-50,50);p=2*abs(d)+rng.uniform(0,10)
    q=rng.uniform(1,55,(int(rng.choice([1,2,9,40])),n))
    ref=rng.uniform(max(0,r-h),min(b,r+h))
    f=solve(q,r,b,h,d,p,ref)
    t=test.curves(q,r,b,h,d,p)
    x=test.opt(t)
    E.append(max(abs(test.evalf(t,u)-f[2])for u in (f[0],f[1],x)))
    E.append(abs(test.evalf(t,ref)-f[3]))
    if j<50:
        L.append(abs(test.lp(q,r,b,h,d,p)-f[2]))
        L.append(abs(test.lp(q,r,b,h,d,p,fix=ref)-f[3]))
 print(len(E),max(E),len(L),max(L))
 assert max(E+L)<1.e-6

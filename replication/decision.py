"""Realized capacity losses. All daily volumes in million cubic metres. No rounding within a decision."""
from paircert import matrix,fm
import numpy as np
from scipy.optimize import linprog
from functools import lru_cache
@lru_cache(None)
def projected(n):
    v=matrix(n)
    for j in range(n-1):
        assert abs(v).max()<100000000
        v=fm(v)
    w=v[v[:,-2]<0]
    p=np.zeros(v.shape[1],int);p[-2]=-1;w=np.vstack((w,p))
    a=w/(-w[:,-2,None]);a=a[a[:,-1].argsort()]
    m,i=np.unique(a[:,-1],return_index=True)
    assert m[0]==-2*n and m[-1]==2*n
    return a,m,i

def curves(Q,R,b,rho,d=0.,past=0.,lo=0.):
    """V(x) = max of affine lines m*x+c, x is absolute daily release."""
    Q=np.atleast_2d(Q);k,n=Q.shape
    a,m,idx=projected(n)
    z=np.empty((n+3,k));z[:n]=Q.T-R;z[0]+=d
    z[n:]=np.array([R-lo,b-R,rho])[:,None]
    c=np.maximum.reduceat(a[:,:-2]@z,idx,axis=0)-m[:,None]*R
    c[m==0]=np.maximum(c[m==0],past)
    return m,c.T,max(lo,R-rho),min(b,R+rho)
def opt(f):
    """Minimize equally weighted mean of piecewise linear functions. Use midpoint for any flat optimum."""
    m,c,L,U=f
    if U-L<1e-10:return L
    # For each active line (in each path) compute its reachable interval on the upper hull.
    # Convexity gives the optimum by cumulative slope jumps, without a grid.
    if len(c)==1:
        c=c[0];i=0;stack=[]
        for a,y in zip(m,c):
            while stack and y-stack[-1][1] >= (stack[-1][0]-a)*stack[-1][2]:
                stack.pop()
            x=L if not stack else (stack[-1][1]-y)/(a-stack[-1][0])
            stack.append((a,y,x))
        neg=next((x for a,y,x in stack if a>=0),U)
        pos=next((x for a,y,x in stack if a>0),U)
        return (max(L,min(neg,U))+max(L,min(pos,U)))/2
    # Vectorized hull, one stack per path
    k=len(c);J=np.arange(k);top=np.zeros(k,int)
    D=np.zeros_like(c);D[:,0]=L
    I=np.zeros(c.shape,int)
    for i in range(1,len(m)):
        while True:
            ix=I[J,top]
            start=(c[J,ix]-c[:,i])/(m[i]-m[ix])
            bad=(top>0)&(start<=D[J,top])
            if not bad.any():break
            top-=bad.astype(int)
        low=(top==0)&(start<=L)
        top+=1-low.astype(int)
        I[J,top]=i;D[J,top]=np.maximum(L,start)
    valid=np.arange(len(m))[None,:]<=top[:,None]
    delta=np.diff(m[I],axis=1,prepend=m[0])[valid]
    x=D[valid];z=delta>1.e-13
    delta=delta[z];x=x[z]
    perm=np.argsort(x)
    d=np.cumsum(delta[perm])+m[0]*k
    assert abs(d[-1]-k*m[-1])<1.e-7
    return float(np.clip(x[perm[[np.argmax(d>=-1.e-8),np.argmax(d>1.e-8)]]],L,U).mean())
def evalf(f,x):
    m,c,L,U=f
    assert L-1e-6<=x<=U+1e-6
    return np.max(c+m*x,axis=1).mean()
def lp(Q,R,b,rho,d=0.,past=0.,lo=0.,fix=None):
    """Independent direct LP with one shared first release and separate recourse."""
    from scipy.sparse import lil_matrix
    Q=np.atleast_2d(Q);k,n=Q.shape
    a=lil_matrix((4*n*k,1+n*k));y=[];obj=np.zeros(1+n*k);B=[(lo,b)if fix is None else(fix,fix)]
    for i,row in enumerate(Q):
        v=[0]+list(range(1+i*n,(i+1)*n));C=(i+1)*n;obj[C]=1/k
        B+=[(lo,b)]*(n-1)+[(past,None)]
        for t in range(n):
            for sign in [-1,1]:
                j=len(y);a[j,v[t]]=sign
                if t:a[j,v[t-1]]=-sign
                y.append(rho+(sign*R if t==0 else 0))
                j=len(y);a[j,v[:t+1]]=sign;a[j,C]=-.5
                y.append(sign*(d+row[:t+1].sum()))
    z=linprog(obj,A_ub=a.tocsr(),b_ub=y,bounds=B)
    assert z.success,z.message
    return z.fun
if __name__=='__main__':
    rng=np.random.default_rng(715)
    e=[]
    for i in range(160):
        n=i%5+1;k=[1,3,19,42][i%4]
        q=rng.uniform(0,26,(k,n));b=rng.uniform(4,30);l=rng.random()*b/2
        r=rng.uniform(l,b);rho=b*rng.choice([.01,.2,.5,1]);d=rng.uniform(-15,15);past=2*abs(d)+rng.uniform(0,5)
        args=q,r,b,rho,d,past,l
        f=curves(*args);x=opt(f)
        e.append(abs(evalf(f,x)-lp(*args)))
        a=rng.uniform(f[2],f[3]);e.append(abs(evalf(f,a)-lp(*args,fix=a)))
        assert max(e)<1e-6,(i,e[-2:])
    print('Direct LP',len(e),'worst absolute error',max(e))

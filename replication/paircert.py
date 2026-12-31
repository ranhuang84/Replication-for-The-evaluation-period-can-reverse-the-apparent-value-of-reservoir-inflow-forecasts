"""Project the release polytope for one path to day-one decisions using integer rows.
Each row is a homogeneous inequality v.z <= 0, z=(q1,...,qT, lower',upper',rho,C,r1,..,rT).
Center about r0. lower' is available space to reduce r. """
import numpy as np
from scipy.optimize import linprog
from fractions import Fraction as F
from math import gcd
from functools import reduce
def matrix(T):
    eye=np.eye(2*T+4,dtype='int64')
    q=eye[:T];a,b,r,C=eye[T:T+4];R=eye[T+4:]
    rows=[]
    for j in range(T):
        u=R[j];d=u-(0 if j==0 else R[j-1]);e=(q[:j+1]-R[:j+1]).sum(axis=0)
        rows.extend([u-b,-u-a,d-r,-d-r,2*e-C,-2*e-C])
    return np.array(rows)
def fm(A):
    P=A[A[:,-1]>0];M=A[A[:,-1]<0];Z=A[A[:,-1]==0]
    v=np.concatenate([Z,(M[:,None,:]*P[None,:,-1:]-P[None,:,:]*M[:,None,-1:]).reshape(-1,A.shape[1])])[:,:-1]
    v=v[(v!=0).any(axis=1)]
    v=v//np.gcd.reduce(abs(v),axis=1)[:,None]
    return np.unique(v,axis=0)
def pair(T):
    A=matrix(T)
    for _ in range(T-1):
        A=fm(A)
        # Pure q,C feasibility does not enter next elimination.
        A=A[(A[:,T+4:]!=0).any(axis=1)]
    up=A[(A[:,-1]>0)&(A[:,T+3]<0)]
    dn=A[(A[:,-1]<0)&(A[:,T+3]<0)]
    print(T,len(up),len(dn),flush=True)
    return up,dn
if __name__=='__main__':
    for T in range(2,7):pair(T)
def cert(T,H):
    # Pair of paths with K common days, only day-one action shared.
    # For H=T-2 this covers all trees exactly by interval intersection.
    import itertools
    K=H+1
    up,dn=pair(T)
    up=up[(up[:,K:T]!=0).any(axis=1)]
    dn=dn[(dn[:,K:T]!=0).any(axis=1)]
    # variables: shared q, qA, qB, a, b, rho, C, R^A, R^B
    N=2*T-K;M=N+4+2*T
    def subset(i):
        return list(range(K))+list(range(K+i*(T-K),K+(i+1)*(T-K)))+list(range(N,N+4))+list(range(N+4+i*T,N+4+(i+1)*T))
    B=np.zeros((12*T+3,M),int)
    for i in range(2): B[6*T*i:6*T*(i+1),subset(i)]=matrix(T)
    B[-3:,N:N+3]=-np.eye(3,dtype=int)
    A=np.delete(B,N+3,axis=1);b=-B[:,N+3]
    best=F(1);row=None;n=0
    for u,v in itertools.product(up,dn):
        z=np.zeros(M,int)
        z[subset(0)[:T+4]]+=(-v[-1])*u[:-1]
        z[subset(1)[:T+4]]+=u[-1]*v[:-1]
        den=-z[N+3];c=np.delete(z,N+3)
        ans=linprog(-c,A,b,bounds=(None,None),method='highs')
        assert ans.success
        # Exact primal and dual certificate for every objective.
        def exact(x):return np.array([F(float(t)).limit_denominator(100000) for t in x],object)
        x=exact(ans.x);y=exact(-ans.ineqlin.marginals)
        assert min(y)>=0 and (y@A==c).all() and (A@x<=b).all() and y@b==x@c
        val=(x@c)/int(den)
        n+=1
        if val>best:best=val;row=(u,v,x)
    print('result',T,H,n,best,flush=True)
    return n,best,row

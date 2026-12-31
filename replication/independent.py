"""Direct state-space LP. No projection, no cumulative row construction, no C++."""
import numpy as np,csv
from scipy.sparse import coo_matrix
from scipy.optimize import linprog
from functools import lru_cache
from fractions import Fraction as F
from datetime import date,timedelta
from pathlib import Path
@lru_cache(None)
def operators(k,n):
    # x0 (single), all k x (n-1) later actions, all states, k capacities
    A=[];E=[]
    def row(m,j,z):m.append((j,*z))
    size=1+2*k*n
    for i in range(k):
        for j in range(n):
            v=1+i*(n-1)+j-1 if j else 0
            old=v-1 if j>1 else 0
            d=1+k*(n-1)+n*i+j
            c=size-k+i
            l=i*n+j
            row(E,l,(d,1));row(E,l,(v,1))
            if j:row(E,l,(d-1,-1))
            for offset,sg in enumerate([1,-1]):
                z=4*l+offset
                row(A,z,(d,sg*2));row(A,z,(c,-1))
                row(A,z+2,(v,sg))
                if j:row(A,z+2,(old,-sg))
    def sparse(L,w):
        a,b,z=zip(*L);return coo_matrix((z,(a,b)),shape=(w,size)).tocsr()
    return sparse(A,4*n*k),sparse(E,k*n),size
def raw(Q,r,b,h,weights,I,d=0,p=0):
    k,n=Q.shape;A,E,size=operators(k,n)
    costs=np.zeros(size);costs[-k:]=weights
    rhs=np.zeros((k,n,4));rhs[:,:,2:]=h;rhs[:,0,2]+=r;rhs[:,0,3]-=r
    u=Q.copy();u[:,0]+=d
    B=[I]+[(0,b)]*((n-1)*k)+[(None,None)]*(n*k)+[(p,None)]*k
    z=linprog(costs,A,rhs.ravel(),E,u.ravel(),bounds=B,method='highs',options={'primal_feasibility_tolerance':1.e-9,'dual_feasibility_tolerance':1.e-9})
    assert z.success,z.message
    return z.fun,z.x[0]
def test():
    out=[]
    # exact saturation cases including zero movement and endpoint only.
    for n in [1,2,3,5,8,17,31]:
        for R in [0.,2.,4.,5.,8.,10.]:
            for h in [0.,2.,3.,10.]:
                for sign in [-1,1]:
                    m=sum(j*h<(10-R if sign==1 else R) for j in range(n))
                    eps=1/(1+m) if h else 1.
                    Q=np.array([[R]*n,[(20. if sign==1 else 0.)]*n])
                    for y in ([eps] if eps==1 else [max(0.,eps-.02),eps,eps+.02]):
                        w=[1-y,y]
                        a,x=raw(Q,R,10,h,w,(0,10))
                        v,_=raw(Q,R,10,h,w,(R,R))
                        assert (v-a>1e-7)==(y>eps),(n,R,h,sign,eps,y,x,v-a)
                        out.append([n,R,h,sign,eps,y,v-a])
    with open('synthetic.csv','w')as f:
        wr=csv.writer(f);wr.writerow(['n','R','h','direction','boundary','weight','gap']);wr.writerows(out)
    print(len(out),'synthetic',flush=True)
    # Independent parsing of original forecast and threshold fractions.
    v=86400*.028316846592/1e6
    rmap={(u['site'],u['start']):float(u['cap']) for u in csv.DictReader(open('timing.csv'))if u['step']=='1'}
    before={(u['site'],u['start']):float(u['prior']) for u in csv.DictReader(open('cases.csv')) if u['mode']=='HEFS' and u['hour']=='20' and u['rule']=='mid' and u['ramp']=='0.2'}
    count=0;z0=[];z1=[]
    with open('adversarial.csv','w')as f:
        wr=csv.writer(f);wr.writerow('site start direction delta eps weight free bounded gap argfree argbounded'.split())
        for t in csv.DictReader(open('exact.csv')):
            if t['mode']!='HEFS' or t['delta']!='0.001':continue
            s,st=t['site'],t['start']
            b=rmap[s,st];r=before[s,st];h=.2*b
            p=Path('raw',s,(date.fromisoformat(st)-timedelta(days=1)).strftime('%Y%m%d'))
            hourly=np.array([list(map(float,line.split(',')[1:])) for line in p.read_text().splitlines()[22:143]])
            Q=np.array([np.trapezoid(hourly[j:j+25],axis=0)/24 for j in range(0,120,24)]).T*1000*v
            x=float((F(t['left_cfs'])+F(t['right_cfs']))/2)*v
            e=float(F(t['radius']));sg=1 if F(t['ep'])<=F(t['em']) else -1
            H=np.vstack((Q,np.full(5,2*b if sg>0 else 0.)))
            for y in [e,min(e+.02,1.)]:
                w=[(1-y)/len(Q)]*len(Q)+[y]
                a,l=raw(H,r,b,h,w,(0,b))
                u,j=raw(H,r,b,h,w,(max(x-.001*b,0),min(x+.001*b,b)))
                wr.writerow([s,st,sg,.001,e,y,a,u,u-a,l,j])
                (z0 if y==e else z1).append(u-a)
            count+=1
            if count%100==0:print(count,flush=True)
    print('at',len(z0),max(map(abs,z0)),'beyond',len(z1),min(z1),sum(g>1e-8 for g in z1))
if __name__=='__main__':test()

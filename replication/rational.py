"""Audit Theorems 24,25 from decimal input. All envelope comparisons are integer or Fraction."""
from fractions import Fraction as F
from decimal import Decimal
from collections import defaultdict
import csv,numpy as np
from datetime import date,timedelta
from pathlib import Path
import math
U=1200000 # integer units per cfs
V=0.0024465755455488
A=np.loadtxt('facets5.txt',dtype=np.int64);M=420
assert all(M%w==0 for w in -A[:,-2])
A*=(-M//A[:,-2])[:,None]
A=A[np.argsort(A[:,-1])]
slopes,inds=np.unique(A[:,-1],return_index=True);slopes=slopes.tolist()
def numeric(z):
 x=F(z)*U
 assert x.denominator==1
 return int(x)
def readQ(s,t):
 b=Path('raw',s,t.strftime('%Y%m%d')).read_bytes().splitlines()
 # QINE reported to 5 decimals in kcfs. Trapezoid over 24h gives denominator 4800 in cfs.
 def integer(x):
    i,_,r=x.partition(b'.')
    assert i.isdigit() and len(r)<=5 and (not r or r.isdigit()),x
    return int(i)*100000+int(r.ljust(5,b'0'))
 w=np.array([[integer(x)for x in line.split(b',')[1:]]for line in b[22:143]],dtype=np.int64)
 assert w.shape[0]==121 and w.max()<10**10
 return ((w[:-1]+w[1:]).reshape(5,24,-1).sum(axis=1).T)*(U//4800)
def forms(Q,R,b,h):
 z=np.column_stack([Q-R,np.broadcast_to([R,b-R,h],(len(Q),3))])
 assert int(abs(z).max())*int(abs(A).max())*10<2**62
 c=z@A[:,:8].T-A[:,-1]*R
 return np.maximum.reduceat(c,inds,axis=1).tolist()
def interval(c,L,U):
 if L==U:return F(L),F(U)
 events=defaultdict(int);derivative=0
 for cc in c:
    stack=[]
    for m,v in zip(slopes,cc):
        while stack:
            a,b,x=stack[-1]
            d=m-a;k=b-v
            if x is None or k*x.denominator>x.numerator*d:break
            stack.pop()
        stack.append((m,v,F(k,d) if stack else None))
    derivative+=stack[0][0]
    for j in range(1,len(stack)):
        m,v,x=stack[j];step=m-stack[j-1][0]
        if x<=L:derivative+=step
        elif x<U:events[x]+=step
 left=F(L) if derivative>=0 else None
 if derivative>0:return F(L),F(L)
 for x in sorted(events):
    derivative+=events[x]
    if derivative>=0 and left is None:left=x
    if derivative>0:return left,x
 return left if left is not None else F(U),F(U)
def at(c,x):
 m,d=x.numerator,x.denominator;res=[]
 for cc in c:
    v=[w*m+z*d for w,z in zip(slopes,cc)]
    peak=max(v);i=v.index(peak);j=len(v)-1-v[::-1].index(peak)
    res.append((peak,slopes[j],-slopes[i]))
 return res
def margin(c,Q,x,L,H):
 counts=[0,0,0];m,d=x.numerator,x.denominator
 for (v,_,_),q in zip(at(c,x),Q):
    gap=int(q[0])*d-m
    assert v>=2*M*abs(gap)
    if v==2*M*abs(gap):counts[1+(gap>0)-(gap<0)]+=1
 low,equal,high=counts
 return min(equal+sign*(low-high)-5*(len(Q)-sum(counts)) for sign,ok in [(1,x<H),(-1,x>L)] if ok)
def radius(c,x,dist,L,H,b,h):
 a=max(x-dist,L);u=min(x+dist,H);ans=[]
 for sign,X,ok in [(1,u,u<H),(-1,a,a>L)]:
    if not ok:ans.append(F(1));continue
    num=sum(v[1 if sign==1 else 2]for v in at(c,F(X)))
    days=sum((b-X if sign==1 else X)>j*h for j in range(5))
    assert days>=1
    ans.append(F(num,num+2*days*len(c)*M) if num>=0 else F(-1))
 return ans
def execute():
 data={};B={}
 for s in ['FOL','ORO','SHA']:
    sample=[]
    for t in csv.DictReader(open('raw/'+s+'.csv')):
        if t['SENSOR_NUMBER']!='23':continue
        try:v=numeric(t['VALUE'])
        except ValueError:continue
        d=date.fromisoformat(t['DATE TIME'][:8])
        data[s,d]=v
        if d<date(2019,10,1) and v>=0:sample.append(v)
    sample.sort();k,r=divmod(99*(len(sample)-1),100)
    B[s]=((100-r)*sample[k]+r*sample[k+1])//100
    assert B[s]%1000==0
 print('b',B,flush=True)
 rows=list(csv.DictReader(open('band.csv')))
 group=defaultdict(list)
 for row in rows:group[row['site'],row['start']].append(row)
 err=0.;total=0
 with open('exact.csv','w')as f:
    out=csv.writer(f);out.writerow('site season start mode delta left_cfs right_cfs A24_num members ep em radius discrepancy'.split())
    for (s,t),rr in group.items():
        yesterday=date.fromisoformat(t)-timedelta(days=1)
        b=B[s];h=b//5;R=data[s,yesterday];L=max(0,R-h);H=min(b,R+h)
        Q=readQ(s,yesterday);c=forms(Q,R,b,h)
        l,u=interval(c,L,H);j,k=interval(forms(np.repeat(Q[:,:1],5,axis=1),R,b,h),L,H)
        v=margin(c,Q,(j+k)/2,L,H)
        if v>=0:assert l<=(j+k)/2<=u
        if v>0:assert l==u==(j+k)/2
        for row in rr:
            a,z=(l,u) if row['mode']=='HEFS' else (j,k)
            x=(a+z)/2;assert abs(float(x/U)*V-float(row['x']))<1.e-7
            d=F(row['delta'])*b
            p,m=radius(c,x,d,L,H,b,h)
            diff=max(abs(float(p)-float(row['ep'])),abs(float(m)-float(row['em'])))
            err=max(err,diff);total+=1
            out.writerow([s,row['season'],t,row['mode'],row['delta'],a/U,z/U,v,len(c),p,m,min(p,m),diff])
        if total%800==0:print('checked',total,err,flush=True)
 print(total,err)
if __name__=='__main__':execute()

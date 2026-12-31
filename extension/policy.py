"""Independent release LP, common future controls and terminal penalty in planning."""
from replay import *
from scipy.sparse import coo_matrix, vstack
from concurrent.futures import ProcessPoolExecutor
def direct(w,r,b,d,p,common=False,pen=False,a=1.,fixed=None):
 m=len(w); n=5; l=5 if common else 1+m*4; nv=l+m*(1+int(pen))
 obj=np.r_[np.zeros(l),np.ones(nv-l)]
 bounds=[(max(0,r-.2*b),min(b,r+.2*b))]+[(0,b)]*(l-1)+[(p,None)]*m+[(0,None)]*(nv-l-m)
 R=[];C=[];V=[];B=[]
 def row(cols,coefs,y):
  R.extend([len(B)]*len(cols));C.extend(cols);V.extend(coefs);B.append(y)
 for i,v in enumerate(w.cumsum(1)+d):
  ix=[0]+[4*(0 if common else i)+j for j in range(1,5)]
  for j in range(5):
   row(ix[:j+1]+[l+i],[1]*(j+1)+[-a/(1+a)],v[j])
   row(ix[:j+1]+[l+i],[-1]*(j+1)+[-1/(1+a)],-v[j])
   if j>0 and (not common or i==0):
    row(ix[j-1:j+1],[1,-1],.2*b);row(ix[j-1:j+1],[-1,1],.2*b)
  if pen: row(ix+[l+m+i],[1]*5+[-1],v[-1])
 A=coo_matrix((V,(R,C)),shape=(len(B),nv)).tocsr()
 def sol(c):
  z=linprog(c,A,B,bounds=bounds,method='highs',options={'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8})
  assert z.success,z.message
  return z
 best=sol(obj)
 if fixed is not None:
  bounds[0]=(fixed,fixed)
  return (sol(obj).fun-best.fun)/m
 A=vstack([A,obj[None,:]]);B.append(best.fun+1e-9)
 c=np.zeros(nv);c[0]=1
 return (sol(c).x[0]+sol(-c).x[0])/2
def task(args):
 s,st,mode=args;t=date.fromisoformat(st);b=cap[s];q=np.array([obs[s][t+i*day,76] for i in range(19)])
 rows=[]
 for arm in 'HS':
  r=obs[s][t-day,23];d=p=0.;xs=[]
  for i in range(5):
   w=forecast(s,t+i*day)
   if arm=='S':w=np.repeat(w[:,:1],5,axis=1)
   r=direct(w,r,b,d,p,mode=='common',mode=='terminal');xs.append(r)
   d+=q[i]-r;p=max(p,2*abs(d))
  for k in K:
   y=p if k==5 else opt(q[5:k],r,b,d,p)
   rows.append([s,st,mode,arm,k,y,d,p]+xs)
 return rows
if __name__=='__main__':
 jobs=[(r.site,r.start,m) for r in base.query("season=='winter'").itertuples() for m in ['common','terminal']]
 rows=[]
 with ProcessPoolExecutor(4) as pool:
  for i,x in enumerate(pool.map(task,jobs)):
   rows.extend(x)
   if i%50==0:print(i,flush=True)
 v=pd.DataFrame(rows,columns=['site','start','mode','model','end','C','d5','p5','x1','x2','x3','x4','x5'])
 write(v,'policy')
 print(v.groupby(['mode','end','model']).C.mean().unstack().eval('S-H'))

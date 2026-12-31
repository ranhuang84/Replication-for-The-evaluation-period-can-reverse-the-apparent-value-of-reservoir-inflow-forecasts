"""Run from package root with python extension/replay.py, after compiling solver.so."""
import sys,os
from pathlib import Path
ext=Path(__file__).resolve().parent
os.chdir(ext.parent/'replication');sys.path.insert(0,os.getcwd())
from run import fc,vec,solve,cap,day,date,obs
from engine import forms
from functools import lru_cache
import numpy as np,pandas as pd
from scipy.optimize import linprog
base=pd.read_csv('paired9.csv').query("common and end==5")
D=pd.read_csv('daily.csv').query("plan=='M'").set_index(['site','start','model','j'])
K=[5,6,8,12,19]
@lru_cache(None)
def forecast(s,d):
 # Use the same timestamp and station checks for both sets of extracts.
 from types import FunctionType
 def paths(*args):
  f=Path(*args)
  return f if f.exists() else ext/f
 load=FunctionType(fc.__code__,dict(fc.__globals__,Path=paths))
 w=load(s,d,0)
 return None if w is None else vec(w,20,5)
orig=forms(5).copy()
def asym(a):
 # Change the assumed start from C/2 to a*C/(1+a).
 # Substituting d+(f-1/2)C into each exact projected lower bound.
 scale=1-(a/(1+a)-.5)*orig[:,0]
 assert scale.min()>0
 v=orig/scale[:,None];v[:,-1]=v[:,-1].round(12)
 forms(5)[:]=v[v[:,-1].argsort()]
def path(s,t,model,n,b,a=1):
 d=p=0.; r=obs[s][t-day,23];assert r<=b+1e-8
 out=[]
 for i in range(n):
  z=t+i*day;w=forecast(s,z);q=obs[s][z,76]
  if w is None or not np.isfinite(q) or q<0:break
  l,u,y,*_=solve(w if model=='H' else np.repeat(w[:,:1],5,axis=1),r,b,.2*b,d,p)
  old=r;r=(l+u)/2
  assert -1e-7<=r<=b+1e-7 and abs(old-r)<=.2*b+1e-7
  d+=q-r;p=max(p,-(1+1/a)*d,(1+a)*d)
  out.append([i+1,q,r,d,p,l,u,y])
 return np.array(out)
def opt(q,r,b,d,p,a=1,terminal=0):
 # Separate optimal continuation with optional terminal deficit cost
 n=len(q);Y=d+np.cumsum(q);T=np.tril(np.ones((n,n)));B=np.eye(n)-np.eye(n,k=-1)
 z=np.r_[r,np.zeros(n-1)]
 A=np.vstack([T,-T,B,-B,T[-1:]])
 bounds=[(0,b)]*n+[(p,None),(0,None)]
 result=linprog([0]*n+[1,terminal],np.column_stack((A,np.r_[np.full(n,-a/(1+a)),np.full(n,-1/(1+a)),np.zeros(2*n+1)],np.r_[np.zeros(4*n),-1.])),np.r_[Y,-Y,.2*b+z,.2*b-z,Y[-1]],bounds=bounds)
 assert result.success
 return result.fun
def greedy(q,r,b,d,p,prior):
 for t,v in enumerate(q):
  r=np.clip(prior+d,max(0,r-.2*b),min(b,r+.2*b));d+=v-r;p=max(p,2*abs(d));prior=v
 return p
def write(df,k):df.to_csv(ext/(k+'.csv'),index=False)
def run(core_only=False):
 rows=[];seasons=[];cases=[];daily=[]
 for e in base.itertuples():
  s=e.site;t=date.fromisoformat(e.start);b=cap[s];q=np.array([obs[s][t+i*day,76] for i in range(19)])
  key=[e.season,e.year,s,e.start];h=60 if t.day==15 and t.month in (3,12) else 19
  for model in 'HS':
   u=path(s,t,model,h,b)
   assert len(u)>=5
   truth=D.loc[(s,e.start,model,5)]
   assert np.max(np.abs(u[4,2:5]-[truth.r,truth.d,truth.p]))<1e-6
   r,d,p=u[4,2:5]
   for j in u:daily.append(key+[model]+j.tolist())
   if h==60:
    for i in (5,8,19,30,45,60):
     if i<=len(u):seasons.append(key+[model,i,u[i-1,4]])
   for k in K:
    x=u[k-1,4] if len(u)>=k else np.nan
    g=greedy(q[5:k],r,b,d,p,q[4])
    # Score stored-water deficits that remain at the selected endpoint.
    v=[p+a*max(-d,0) if k==5 else opt(q[5:k],r,b,d,p,terminal=a) for a in [0,1,2]]
    assert g>=v[0]-1e-6 and (np.isnan(x) or x>=v[0]-1e-6)
    rows.append(key+[model,k,len(u)>=19,x,g]+v)
   if s=='FOL' and model=='H' and e.season=='winter':
    for i in range(5):
     z=forecast(s,t+i*day);f=z.sum(1)
     cases.append(key+[i+1,q[i:i+5].sum(),np.median(f),f.mean(),(z.max(1)>b).mean(),q[i:i+5].max(),u[i,2],u[i,3],u[i,4],q[5:].max(),q.max(),(q>b).sum()])
 ids=['season','year','site','start']
 out=pd.DataFrame(rows,columns=ids+['model','end','complete','rolling','lagged','perfect','terminal1','terminal2'])
 write(out,'controls');write(pd.DataFrame(seasons,columns=ids+['model','end','peak']),'long')
 write(pd.DataFrame(daily,columns=ids+['model','j','q','r','d','p','lo','hi','obj']),'continuous')
 write(pd.DataFrame(cases,columns=ids+['j','observed5','median5','mean5','fraction_above','max5','r','d','p','maxlater','max19','days_above']),'folsom')
 for complete in [False,True]:
  w=out[out.complete] if complete else out
  print('fixed sample' if complete else 'all windows (rolling available cases)',w.groupby(['season','end']).size()/2,flush=True)
  print(w.groupby(['season','end','model'])[['rolling','lagged','perfect','terminal1','terminal2']].mean().groupby(level=[0,1]).diff().dropna(how='all').round(4),flush=True)
 if core_only:return
 rows=[]
 for a,c in [(2,1),(5,1),(.5,1),(1,.8),(1,1.25),(1,1.5)]:
  asym(a)
  for e in base.itertuples():
   s=e.site;t=date.fromisoformat(e.start);b=cap[s]*c
   if obs[s][t-day,23]>b:continue
   q=np.array([obs[s][t+i*day,76] for i in range(19)])
   for model in 'HS':
    u=path(s,t,model,5,b,a)
    r,d,p=u[4,2:5]
    for k in K:
     cv=p if k==5 else opt(q[5:k],r,b,d,p,a)
     rows.append([e.season,e.year,s,e.start,model,k,a,c,cv,r,d,p,*u[:,2]])
  print('finished',a,c,flush=True)
  write(pd.DataFrame(rows,columns=ids+['model','end','alpha','multiplier','C','release5','d5','p5']+['x%d'%i for i in range(1,6)]),'asym')
 asym(1)
if __name__=='__main__':run('--controls-only' in sys.argv)

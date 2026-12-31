"""Rolling trial. By default wait for fetched files per window. 'final' skips missing."""
from archives import sites,blocks
from engine import solve
from collections import defaultdict
from pathlib import Path
from datetime import datetime,date,timedelta
import csv,numpy as np,sys,time,json
from functools import lru_cache
day=timedelta(days=1);V=86400*.028316846592/1e6;tol=1e-6
def num(t):
 try:return float(t)
 except:return np.nan
obs={};cap={}
for s in sites:
 x=defaultdict(lambda:np.nan)
 for t in csv.DictReader(open('raw/'+s+'.csv')):
    if int(t['SENSOR_NUMBER']) in [23,76]:
        assert t['UNITS']=='CFS'
        dt=date.fromisoformat(t['DATE TIME'][:8]);i=int(t['SENSOR_NUMBER'])
        x[dt,i]=num(t['VALUE'])*V
 cap[s]=np.quantile([v for (d,i),v in x.items() if i==23 and v>=0 and d<date(2019,10,1)],.99)
 obs[s]=x
@lru_cache(None)
def times(dt):return dt.strftime('%Y-%m-%d %H:%M:%S').encode()
def fc(s,t,j):
    p=Path('raw',s,(t-day).strftime('%Y%m%d'));N=141-24*j
    if not p.is_file():return None
    a=p.read_bytes().splitlines()
    assert set(a[0].split(b',')[1:])=={sites[s][1].encode()} and set(a[1].split(b',')[1:])=={b'QINE'}
    b=datetime.combine(t-day,datetime.min.time())+timedelta(hours=12)
    assert all(v[:19]==times(b+timedelta(hours=k))for k,v in enumerate(a[2:N+2]))
    w=np.fromstring(b','.join(v[20:]for v in a[2:N+2]).decode(),sep=',')
    assert len(w)==N*a[0].count(b',')
    w=w.reshape(N,-1)
    if not np.isfinite(w).all() or np.min(w)<0:return None
    return w
def scores(q,Q):
 w=Q.sum(1);z=q.sum()
 return float(abs(w-z).mean()-abs(w[:,None]-w).mean()/2)
def vec(w,h,n):
    v=w[h:h+24*n+1]
    return ((v[1:]+v[:-1])/2).reshape(n,24,-1).mean(1).T*V*1000
def generate(seas,y,s,t,raw,q,hr):
 x=obs[s];steps=[]
 for j,w in enumerate(raw):
    d=t+j*day;n=5-j;v=vec(w,hr,n)
    hist=[]
    for yr in range(2010,2019):
        z=d.replace(year=yr+(d.month!=12));r=[x[z+i*day,76]for i in range(n)]
        if np.isfinite(r).all() and min(r)>=0:hist.append(r)
    assert len(hist)>=4,(s,d,len(hist))
    u=v.copy();u[:,0]=q[j]
    steps.append({'HEFS':v,'short':np.repeat(v[:,:1],n,axis=1),'clim':np.array(hist),'persist':np.full((1,n),x[d-day,76]),'mean':v.mean(axis=0,keepdims=True),'observed':u,'flat':np.full((1,n),q[j]),'known':q[None,j:]})
 return steps
def loop(seas,y,s,t,steps,q,hr,ratio,rule):
 b=cap[s];h=ratio*b;r0=obs[s][t-day,23];g=min(r0+h,b,max(0.,q[0],r0-h))
 names=list(steps[0])if rule=='mid' and hr==20 else ['HEFS','short','observed','flat']
 out=[]
 for name in names:
    d=p=0.;r=r0;prev=None;loss=0.;mx=0.;mn=0.;nr=0;nb=0;arr=[]
    for j,step in enumerate(steps):
        w=step[name]
        a,u,pred,base,good=solve(w,r,b,h,d,p,g if j==0 else r)
        z=(a+u)/2 if rule=='mid' else min(u,max(a,r))
        assert -tol<=z<=b+tol and abs(z-r)<=h+tol
        al,au,pre,post,_=solve(q[j:],r,b,h,d,p,z)
        if prev is not None:assert abs(prev-pre)<tol
        if j==0:
            first=[len(w),a,u,z,pre,post-pre,pred,scores(q,w),int(good),al,au,base]
            if name=='observed' and good*6>5*len(w):
                assert max(abs(a-g),abs(u-g))<=tol,(t,name,g,a,u)
        prev=post;loss+=post-pre
        nr+=int(abs(abs(z-r)-h)<tol);nb+=int(z<tol or z>b-tol)
        d+=q[j]-z;mx=max(mx,d);mn=min(mn,d);p=max(p,2*abs(d))
        arr+=[q[j],z,d,post-pre]
        assert post-pre>=-tol
        r=z
    if len(steps)==5:assert abs(first[4]+loss-p)<tol
    if name=='known':assert abs(loss)<tol
    out.append([seas,y,s,t.isoformat(),hr,ratio,rule,name,len(steps),r0,b,*first,loss,mx,-mn,nr,nb,*arr])
 return out
def run(seas,y,s,t,first_only=False):
 x=obs[s];b=cap[s];start=x[t-day,23]
 q=np.array([x[t+j*day,76] for j in range(5)])
 bad=[]
 if not np.isfinite(q).all() or q.min()<0:bad.append('inflow')
 if not 0<=start<=b:bad.append('prior_release')
 if not 0<=x[t-day,76]:bad.append('prior_inflow')
 raw=[fc(s,t+j*day,j)for j in range(1 if first_only else 5)]
 if raw[0] is None:bad.append('first_forecast')
 if bad:return '+'.join(bad),[]
 if any(w is None for w in raw):raw=raw[:1]
 out=[]
 for hr in ([20,19]if seas=='spring'else [20]):
    f=generate(seas,y,s,t,raw,q,hr)
    for ratio,rule in ([(.2,'mid'),(.2,'near'),(.05,'mid'),(1.,'mid')] if hr==20 else [(.2,'mid')]):
        out.extend(loop(seas,y,s,t,f,q,hr,ratio,rule))
 return 'ok' if len(raw)==5 else 'first_only',out
columns='season year site start hour ramp rule mode steps prior b members left right action pi L1 predicted crps active pi_left pi_right ref_cost loss upper lower rate_hits band_hits'.split()+[a+str(i)for i in range(1,6)for a in ('q','r','d','loss')]
if __name__=='__main__':
 path=Path('work');path.mkdir(exist_ok=True)
 jobs=list(blocks());N=0
 while jobs:
    wait=[]
    for seas,y,s,t in jobs:
        dst=path/(s+str(t)+'.json')
        if dst.exists():continue
        if 'final' not in sys.argv and any(not Path('raw',s,(t+day*(i-1)).strftime('%Y%m%d')).is_file() for i in range(5)):
            wait.append((seas,y,s,t));continue
        flag,arr=run(seas,y,s,t)
        dst.write_text(json.dumps([[seas,y,s,str(t),flag],arr]))
        N+=1
        if N%20==0:print('processed',N,len(wait),flush=True)
    jobs=wait
    if wait:
        if Path('finished').exists():'final' in sys.argv or sys.argv.append('final')
        time.sleep(6)
 with open('cases.csv','w')as f,open('audit.csv','w')as z:
    a,b=csv.writer(f),csv.writer(z);a.writerow(columns);b.writerow('season year site start status'.split())
    for p in sorted(path.glob('*.json')):
        flag,out=json.loads(p.read_text());b.writerow(flag);a.writerows(out)
 print('done',len(list(path.glob('*.json'))))

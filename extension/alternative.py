"""Conditional historical trajectories matched to each lead-one prediction, preserving member count."""
from replay import *
@lru_cache(None)
def analog(s,t):
 w=forecast(s,t)
 rows=[]
 for year in range(2010,2019):
  dt=t.replace(year=year+(t.month!=12))
  for lag in range(-15,16):
   z=dt+lag*day
   if z<date(2010,10,1) or z+4*day>=date(2019,10,1):continue
   path=np.array([obs[s][z+i*day,76] for i in range(5)])
   if np.isfinite(path).all() and path.min()>=0:rows.append(path)
 pool=np.array(rows);assert len(pool)>=100
 y=pool[abs(w[:,0,None]-pool[None,:,0]).argmin(axis=1)].copy()
 y[:,0]=w[:,0]
 return y
def main():
 rows=[]
 for x in base.itertuples():
  t=date.fromisoformat(x.start);s=x.site;b=cap[s]
  for arm in ['AA','HA','AH']:
   d=p=0.;r=obs[s][t-day,23]
   for j in range(1,20):
    dt=t+(j-1)*day
    w=(analog if arm[int(j>5)]=='A' else forecast)(s,dt)
    lo,hi,*_=solve(w,r,b,.2*b,d,p);r=(lo+hi)/2
    d+=obs[s][dt,76]-r;p=max(p,2*abs(d))
    rows.append([x.season,x.year,s,x.start,arm,j,r,d,p])
 keys='season year site start end'.split()
 a=pd.DataFrame(rows,columns='season year site start arm end r d C'.split())
 write(a,'analog')
 z=a.pivot(index=keys,columns='arm',values='C').reset_index().query('end>=5').merge(pd.read_csv(ext/'cuts.csv').query('cut==5')[keys+['HH']],on=keys,validate='one_to_one')
 assert len(z)==459*15
 z['total']=z.AA-z.HH;z['bothH']=z.AH-z.HH;z['bothA']=z.AA-z.HA;z['early']=(z.bothH+z.bothA)/2
 w=z.groupby(['season','end'])[['total','bothH','bothA','early']].mean().reset_index()
 print(w.round(4).to_string(index=False));write(w,'analog_means')
if __name__=='__main__':main()

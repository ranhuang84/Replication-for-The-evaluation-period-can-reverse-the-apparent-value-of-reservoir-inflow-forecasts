"""Alternative outcomes at all sites. Simulated storage starts at the recorded prior day's value.
Use either the recorded daily water balance residual or zero residual. No clipping."""
from replay import *
def field(site):
 x=pd.read_csv('raw/'+site+'.csv',low_memory=False)
 x['dt']=pd.to_datetime(x['DATE TIME'],format='%Y%m%d %H%M').dt.date
 x['VALUE']=pd.to_numeric(x.VALUE,errors='coerce')
 v=x.pivot(index='dt',columns='SENSOR_NUMBER',values='VALUE')
 v[[15,94]]*=.00123348184;v[[23,76]]*=.0024465755455488
 a=pd.read_csv(ext/'continuous.csv').query("site==@site and j<=19")
 z=[]
 for e in base.query("site==@site").itertuples():
  t=date.fromisoformat(e.start)
  w=v.loc[[t+i*day for i in range(-1,19)]]
  h=a.query("start==@e.start and model=='H'");s=a.query("start==@e.start and model=='S'")
  assert len(s)==len(h)==19
  if not np.isfinite(w.iloc[1:][[15,94,23,76]]).all().all() or not np.isfinite(w.iloc[0][15]):continue
  x0=w.iloc[0][15];w=w.iloc[1:]
  for rule in ['residual','zero']:
   for m,u in [('H',h),('S',s)]:
    assert max(abs(w[76].values-u.q.values))<1e-7
    Y=w[15].values+np.cumsum(w[23].values-u.r.values) if rule=='residual' else x0+u.d.values
    top=w[94].values;rf=w[15].values;diff=Y-top
    for j in range(19):
     z.append([e.season,e.year,e.start,rule,m,j+1,x0,Y[j],top[j],rf[j],max(0,max(diff[:j+1])),max(0,x0-Y[j]),Y[j]-x0,sum(diff[:j+1]>0)])
 data=pd.DataFrame(z,columns='season year start rule model end initial storage line observed peak deficit change above_days'.split())
 data['site']=site
 ids=['season','year','start','rule','end']
 h=data.query('model=="H"').set_index(ids);s=data.query('model=="S"').set_index(ids)
 out=s[['peak','deficit','above_days']]-h[['peak','deficit','above_days']]
 out['retained']=h.change-s.change
 print(site)
 summary=out.groupby(['season','rule','end']).mean().reset_index()

 print(data.groupby(['season','rule']).storage.agg(['min','max']))
 print(summary.query('end in [5,8,10,19]').round(3).to_string(index=False))
 for nm,g in out.reset_index().groupby(['season','rule']):
  for label in ['peak','deficit','retained']:
   y=g.pivot(index='start',columns='end',values=label)
   print(nm,label,len(y),((y[5]<-1e-6)&(y[19]>1e-6)).sum(),((y[5]>1e-6)&(y[19]<-1e-6)).sum(),(y[19]>1e-6).sum(),(y[19]<-1e-6).sum(),(y[19].abs()<1e-6).sum())
 print(out.reset_index().query("start=='2025-01-29' and end in [5,8,19]"))
 return data,out.reset_index().assign(site=site)
if __name__=='__main__':
 data,scores=map(pd.concat,zip(*[field(s) for s in ['FOL','ORO','SHA']]))
 write(data,'line_days')
 write(scores,'line_scores')
 t=scores.query('rule=="residual" and end in [5,19]')
 print(t.groupby(['season','site','end']).agg(n=('peak','size'),peak=('peak','mean'),short=('deficit','mean'),retained=('retained','mean')).round(3))
 print(t.groupby(['season','end'])[['peak','deficit','retained']].mean().round(3))

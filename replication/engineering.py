import numpy as np,pandas as pd
from pathlib import Path
def read(p):
 x=pd.read_csv(p);x.VALUE=pd.to_numeric(x.VALUE,errors='coerce')
 x['dt']=pd.to_datetime(x['DATE TIME'],format='%Y%m%d %H%M')
 return x
z=read('raw/FOL.csv')
assert set(z[z.SENSOR_NUMBER.isin([15,94])].UNITS)=={'AF'}
d=z.pivot(index='dt',columns='SENSOR_NUMBER',values='VALUE')
a=pd.read_csv('timing.csv',parse_dates=['day','start']).query("site=='FOL'").set_index('day').sort_index()
a=a[['season','year','start','step','level','rate']].copy()
a['S']=d[15];a['TOC']=d[94];a['margin']=a.TOC-a.S
a['recorded_release']=d[23];a['previous_margin']=(d[94]-d[15]).shift(1)
a['TOC_obstime']=z[z.SENSOR_NUMBER==94].set_index('dt')['OBS DATE']
a.to_csv('folsom.csv')
z=[]
for p in sorted(Path('field').glob('FOL*')):
 r=read(p);r=r[r.SENSOR_NUMBER.eq(23)]
 assert set(r.UNITS)=={'CFS'}
 v=r.set_index('dt').VALUE.sort_index()
 u=v-v.reindex(v.index-pd.Timedelta(hours=2)).to_numpy()
 g=pd.DataFrame(dict(flow=v,change2h=u,day=(v.index-pd.Timedelta(hours=1)).normalize()))
 z.append(g[g.day.isin(a.index)])
hour=pd.concat(z).sort_index();assert hour.index.is_unique
hour.to_csv('hourly.csv')
print('hourly',len(hour),hour.change2h.count(),hour.change2h.min(),hour.change2h.max())
for k,g in a.groupby('season'):
 print(k,len(g),'TOC gaps',g.margin.isna().sum(),'positive incursion',(g.margin<0).sum(),'TOC range',g.TOC.min(),g.TOC.max(),'median margin',g.margin.median(),'max release',g.recorded_release.max())
 f=g[g.step==1]
 print('initial',f.previous_margin.count(),f.previous_margin.min(),f.previous_margin.median(),(f.previous_margin<0).sum())
 print('windows with incursion',g[g.margin<0].start.nunique())
print(a.loc['2025-01-29':'2025-02-02',['S','TOC','margin','previous_margin']])

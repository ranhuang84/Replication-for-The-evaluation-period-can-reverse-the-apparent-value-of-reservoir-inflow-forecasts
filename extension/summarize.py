import pandas as pd,numpy as np,os
from pathlib import Path
from itertools import combinations
os.chdir(Path(__file__).resolve().parent)
ids=['season','year','site','start']
q=pd.read_csv("cross.csv").pivot(index=ids+['end'],columns='arm',values='C').reset_index()
s=q.query("season=='winter'").copy()
assert len(s)==243*15
s['rolling']=s.SS-s.HH;s['useH']=s.SH-s.HH;s['useS']=s.SS-s.HS;s['early']=(s.useH+s.useS)/2
s['late']=s['rolling']-s.early
print('sites',s.query("end==19").groupby('site')[['rolling','useH','useS']].mean().round(4))
u=s.query('end==19').set_index(['site','start'])
print('dates FOL',u.loc['FOL'].nsmallest(3,'rolling')['rolling'])
print('minmax')
rows=[]
for k,g in s.groupby('end'):
 for key in ['rolling','useH','useS','early','late']:
  y=g[key]; annual=g.groupby('year')[key].agg(['size','sum']);looy=(y.sum()-annual['sum'])/(len(y)-annual['size'])
  cal=g.groupby('start')[key].agg(['size','sum']);i,j=np.triu_indices(len(cal),1)
  n,z=cal.values.T
  loo2=(y.sum()-z[i]-z[j])/(len(y)-n[i]-n[j])
  rows.append([k,key,y.mean(),y.median(),(y>1e-6).sum(),(y<-1e-6).sum(),looy.min(),looy.max(),loo2.min(),loo2.max(),(loo2>0).sum()])
out=pd.DataFrame(rows,columns=['end','contrast','mean','median','pos','neg','minYr','maxYr','min2','max2','positive2'])
out.to_csv('influence.csv',index=False);print(out.query("end==19 or (end in [5,7,8] and contrast=='rolling')").round(3).to_string(index=False))
v=s.pivot(index=ids,columns='end',values='rolling')
def sign(x):return np.sign(x.where(x.abs()>1e-6,0))
print(pd.crosstab(sign(v[5]),sign(v[19])))
print('first8',s.merge(pd.read_csv('bridge.csv').query('switch'),on=ids).query('end==19')[['site','start','rolling','useH','useS']].round(1))
print('size',pd.read_csv('bridge.csv').query('season=="winter"').groupby(['stable','changed']).size())

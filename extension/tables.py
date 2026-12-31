from pathlib import Path
import pandas as pd, numpy as np
p=Path(__file__).resolve().parent
def load(f):return pd.read_csv(p/(f+'.csv'))
def out(x,n):x.to_csv(p/(n+'.csv'),index=False)
v=load('cuts').query('cut==5 and season=="winter"').copy()
v['phase']=(pd.to_datetime(v.start)-pd.to_datetime(v.year.astype(str)+'-12-15')).dt.days//5%4
w=v.query('end==19')
for field in ['year','phase','site','start']:
 a=w.groupby(field).agg(n=('total','size'),total=('total','mean'),early=('early','mean'),late=('late','mean'),early_sum=('early','sum'))
 a['day5']=v.query('end==5').groupby(field).total.mean()
 a['omit_early']=(w.early.sum()-a.early_sum)/(len(w)-a.n)
 if field!='start':print(a.round(3))
 out(a.reset_index(),'by_'+field)
print('signs', [(w.early>1e-6).sum(),(w.early< -1e-6).sum()])
print('range',v.query('end>=10').groupby('end').early.mean().agg(['max','min']))
s=load('line_scores')
m=s.groupby(['season','site','rule','end']).agg(n=('peak','size'),peak=('peak','mean'),deficit=('deficit','mean'),retained=('retained','mean'),above_days=('above_days','mean')).reset_index()
out(m,'line_means')
print(s.query('end in (5,19)').groupby(['season','rule','end'])[['peak','deficit','retained','above_days']].mean().round(4))
z=s.query('season=="winter" and end==19 and rule=="residual"')
print(z[z.peak.abs()>1e-6].round(4).to_string(index=False))
print(s.query('season=="winter" and rule=="residual"').groupby('end')[['peak','deficit','retained']].mean().round(3))
print(z.merge(w,on=['site','start']).total.mean());print(load('line_days').query('season=="winter" and rule=="residual" and end==19').groupby('model').peak.agg(['mean','max']))
print('saturation',load('surface').query('season=="winter" and cut==1 and end in [1,5,10,19]'))

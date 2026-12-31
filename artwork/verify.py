"""Check manuscript figures and printed statistics from the tabular records. No hydrology re-fit."""
from pathlib import Path
import re,sys
from fractions import Fraction
import numpy as np
import pandas as pd
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('data')
read=lambda s:pd.read_csv(root/(s+'.csv'))
def ck(a,b): np.testing.assert_allclose(a,b,atol=1e-8,rtol=0)
v=read('daily').sort_values(['site','start','plan','model','j'])
idx=['season','site','start']; eps=1e-6
assert len(v)==9300
g=v.assign(net=v.q-v.r).groupby(idx+['plan','model'])
ck(g.net.cumsum(),v.d)
ck(v.r,(v.lo+v.hi)/2)
assert ((v.r-v.prior).abs()<=.2*v.b+eps).all()
assert ((v.r>=-eps)&(v.r<=v.b+eps)).all()
ck(v.assign(both=2*v.d.abs()).groupby(idx+['plan','model']).both.cummax(),v.p)
f=v.query("j==1 and plan=='M'").pivot(index=idx,columns='model',values=['r','crps','lo','hi'])
better=f.crps.S-f.crps.H>eps
same=abs(f.r.S-f.r.H)<=eps
over=(f.lo.max(axis=1)-f.hi.min(axis=1))<=eps
a=read('primary').set_index(idx).sort_index()
for b,k in [(better,'improved'),(same,'same'),(over,'overlap')]:
 assert (a[k]==b).all()
for s,counts in [('winter',[174,122,144]),('spring',[119,91,102])]:
 assert [int(u.loc[s].sum())for u in (better,better&same,better&over)]==counts
print('Five releases x four arms x 465 windows, mass balance, ramps, running capacity and Fig. 2a OK')
w=read('paired9')
ck(w.M,w.MS-w.MH);ck(w.D,w.DS-w.DH);ck(w.M-w.D,w.dS-w.dH)
for (p,m),rows in v.query('j==5').groupby(['plan','model']):
 ck(rows.set_index(idx).p.sort_index(),w.query('end==5').set_index(idx)[p+m].sort_index())
for s,nn in [('winter',243),('spring',216)]:
 u=w[(w.season==s)&w.common].pivot(index=['site','start','year'],columns='end',values=['M','D','MS','MH','DS','DH'])
 assert len(u)==nn
 assert (u[['MS','MH','DS','DH']].values.reshape(nn,4,5)[:,:,1:]>=u[['MS','MH','DS','DH']].values.reshape(nn,4,5)[:,:,:-1]-eps).all()
 d=u.M[19]-u.M[5]
 if s=='spring':
  assert max(abs(d))<=eps and max(abs(u.D[19]-u.D[5]))<=eps
  continue
 assert ((d>eps).sum(),(d< -eps).sum(),(abs(d)<=eps).sum())==(20,4,219)
 for z,n in [(u.M,8),(u.D,5)]:
  assert ((z[5]*z[19]<0)&(abs(z[5])>eps)&(abs(z[19])>eps)).sum()==n
 ck(u.M.median().to_numpy(),np.zeros(5))
 z=d.groupby('start').sum().sort_values(ascending=False)
 assert len(z)==84 and list(z.index[:3])==['2025-01-29','2022-12-25','2025-12-30']
 print('Top three share of net change',z.head(3).sum()/z.sum())
 assert round(100*z.head(3).sum()/z.sum(),1)==72.
 years=u.index.get_level_values('year')
 om=np.stack([u.M[years!=y].mean().values for y in years.unique()])
 print('Winter matched means and deletion extrema',np.c_[u.M.mean(),u.D.mean(),om.min(axis=0),om.max(axis=0)].round(3))
 for j in [0,1,2]:
  ck(u.M[~u.index.get_level_values('start').isin(z.index[:j])].mean().values,read('ranked').query('drop==@j').M.values)
m=read('exact').query("mode=='HEFS'").copy()
for s,expected in [('winter',[45,158,216,248]),('spring',[28,62,206,216])]:
 t=m[m.season==s];passes=t.radius.map(lambda x:Fraction(x)>=Fraction(1,20))
 assert passes.groupby(t.delta).sum().tolist()==expected
print('Figs. 2–4 OK')
obs=pd.read_csv(root/('SHA.csv' if (root/'SHA.csv').exists() else 'raw/SHA.csv'))
obs=obs[obs.SENSOR_NUMBER==76].set_index('DATE TIME')
q=obs.loc[['2026010%d 0000'%j for j in (4,5,6)],'VALUE'].astype(float).values*.0024465755455488
for m in 'HS':
 a=v.query("site=='SHA' and start=='2025-12-30' and j==5 and plan=='M' and model==@m").iloc[0]
 assert (q>a.b).all() and a.r+.2*a.b>=a.b
 c=np.maximum(a.p,2*np.abs(a.d+np.cumsum(q-a.b)))
 ck(c[[0,2]],w.query("site=='SHA' and start=='2025-12-30' and end in [6,8]")['M'+m].values)
 print('Shasta',m,'capacity at 5, 6 and 8',a.p,c[0],c[2])
print('Shasta lower bounds and attainment OK')

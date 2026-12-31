"""Cross-check headline estimates and archived table digests. Run in package root."""
from pathlib import Path
import pandas as pd
import numpy as np
import hashlib
r=Path('replication')
a=Path('artwork/source_data')
def ck(x,y):np.testing.assert_allclose(x,y,rtol=0,atol=1e-8)
def fig(s):return pd.read_csv(a/('Fig'+s+'.csv'))
d=pd.read_csv('audit/replay_comparison.csv')
assert len(d)==19
for v in d.itertuples():
 assert v.original_sha256==v.replayed_sha256==hashlib.sha256((r/v.record).read_bytes()).hexdigest(),v.record
w=pd.read_csv(r/'paired9.csv')
assert len(w)*4==9244
s=w.query("common and season=='winter'")
g=s.groupby('end')
for key in ['MH','MS','DH','DS','M','D','dH','dS']:
 ck(g[key].mean().values,fig('S2_means')[key].values)
ck(g.M.mean().round(3).values,[-3.041,-1.698,1.472,1.887,1.974])
p=fig('S5b_paired_omissions')
assert len(p)==3486 and p.day5.max()<0 and (p.day8<0).sum()==1 and p.day19.min()>0
u=s.pivot(index=['start','site'],columns='end',values='M')
values=(u[19]-u[5]).groupby(level=0).sum()/243
z=fig('S5a_dates')
ck(z.contribution.values,values.loc[z.date].values)
c=fig('S5c_sites').set_index(['site','end']).sort_index()
ck(c.M.values,s.groupby(['site','end']).M.mean().values)
f=fig('1ab_water_balance')
for arm in ['H','S']:
 dev=(f.inflow-f[arm+'_outflow']).cumsum()
 ck(dev,f[arm+'_deviation'])
 ck(2*dev.abs().cummax().iloc[[4,5,7]],fig('1c_capacity')['M'+arm])
m=pd.read_csv(r/'primary.csv').groupby('season')
ck(m.first_cert.apply(lambda x:(x==1).sum()).values,[165,144])
ck(m.first_strict.apply(lambda x:(x==1).sum()).values,[101,91])
x=fig('S4a_decisions').set_index('season')
ck(x.loc['winter'].values,[30,22,122])
ck(x.loc['spring'].values,[17,11,91])
y=fig('S4b_threshold').set_index('season')
ck(y.loc['winter'].values,[45,158,216,248])
ck(y.loc['spring'].values,[28,62,206,216])
print('19 matching hashes, 9,244 capacities, winter means, 3,486 omissions, site estimates, water balance and first-action counts verified.')
t=pd.read_csv(r/'exact.csv').query("mode=='short' and delta==0").groupby('season').A24_num
ck(t.apply(lambda x:(x>=0).sum()).values,[165,144])
ck(t.apply(lambda x:(x>0).sum()).values,[101,91])
print('Strict and weak cases verified from exact numerators.')
x=Path('extension')
cross=pd.read_csv(x/'cross.csv')
assert len(cross)==459*4*15
cross=cross.query("season=='winter'").pivot(index=['site','start','end'],columns='arm',values='C')
e=fig('3_replay')
assert (e.n==243).all()
for key,values in {'continuous':cross.SS-cross.HH,'bothH':cross.SH-cross.HH,'bothS':cross.SS-cross.HS}.items():
 ck(e[key],values.groupby('end').mean())
ck(e['first'],(e.bothH+e.bothS)/2)
ck(e['first']+e.later,e.continuous)
ck(e.perfect[e.end.isin([5,6,8,12,19])],g.M.mean().values)
for name,N,var in [('asym_check',990,'error'),('cross_check',1836,'gap')]:
 z=pd.read_csv(x/(name+'.csv'))
 assert len(z)==N and z[var].abs().max()<1e-6
q=fig('5a_inflow')
assert q.groupby('site').above.first().to_dict()=={'FOL':42,'ORO':44}
ck(q.groupby('site')['observed'].sum().values,q.groupby('site').observed5.first().values)
print('Continuous and crossed policies, numerical checks and two-site example verified.')

# Figures 1 and S3 use the same water balance for the Shasta window.
water=fig('1ab_water_balance')
capacity=fig('1c_capacity')
assert water.day.tolist()==list(range(1,9))
assert (water.inflow[5:]>water.limit[5:]).all()
for arm in ['H','S']:
    out=water[arm+'_outflow']
    ck(out[5:],water.limit[5:])
    dev=(water.inflow-out).cumsum()
    ck(dev,water[arm+'_deviation'])
    ck(2*dev.abs().cummax().iloc[capacity.end-1],capacity['M'+arm])
    ck(dev.iloc[-1]-dev.iloc[4],103.40559192586)
u=fig('3_replay').iloc[-1]
assert u.end==19 and u.n==243 and round(100*u.later/u.continuous)==79
ck(u['first'],(u.bothH+u.bothS)/2)
ck(u['first']+u.later,u.continuous)
print('Shasta schematic, capacities and allocation of the day-19 mean verified.')
w=fig('2b_events')
assert len(w)==8 and abs(w.gain-w.ceiling).lt(1e-6).sum()==4
z=fig('3_timing').query('season=="winter"')
assert len(z)==190
ck(z.query('cut==5').early,fig('3_replay')['first'])
v=fig('4a_winter')
assert len(v)==7 and (v.early>0).sum()==2
u=fig('4b_date')
assert len(u)==84
ck(u.early_sum.sum()/243,e['first'].iloc[-1])
a=fig('5c_sites').query('season=="winter" and rule=="residual" and end==19')
assert a.n.sum()==170
ck(np.average(a.peak,weights=a.n).round(3),3.849)
ck(np.average(a.retained,weights=a.n).round(3),-6.529)
print('Figures 2–5 verified against the expanded analyses.')

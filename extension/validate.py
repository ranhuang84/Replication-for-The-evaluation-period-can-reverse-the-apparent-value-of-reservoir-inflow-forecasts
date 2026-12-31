"""Independent checks of the new tables and recorded decisions."""
from replay import *
from policy import direct
from hashlib import sha256
v=pd.read_csv(ext/'inventory_extra.csv',dtype={'issue':str})
assert len(v)==489
for u in v.itertuples():
 assert sha256((ext/'raw'/u.site/u.issue).read_bytes()).hexdigest()==u.sha256
 assert len(forecast(u.site,date.fromisoformat(u.issue)+day))==u.members
clos=lambda a,b:np.testing.assert_allclose(a,b,atol=1e-6,rtol=0)
c=pd.read_csv(ext/'cross.csv')
assert len(c)==459*4*15
g=c.pivot(index=['season','site','start','end'],columns='arm',values='C').reset_index()
c1=pd.read_csv(ext/'controls.csv')
assert c1.complete.all()
v=pd.read_csv(ext/'continuous.csv')
p=pd.read_csv(ext/'daily_opt.csv')
a=pd.read_csv(ext/'bridge.csv').query('switch')
for w in a.itertuples():
 t=date.fromisoformat(w.start);b=cap[w.site]
 y=[obs[w.site][t+day*i,76]-min(b,w.Sr+.2*b*(i-4)) for i in range(5,19)]
 clos(2*(w.Sd+max(np.cumsum(y))),w.Sp+w.Sgrowth)
for model in 'HS':
 h=c1.query('model==@model')
 y=h.merge(g,on=['season','site','start','end'])
 clos(y[model*2],y['rolling'])
 clos(y.perfect,h.merge(p.query('model==@model'),on=['season','site','start','end']).C)
 assert np.min(y['rolling']-y.perfect)>-1e-6
w=pd.read_csv('paired9.csv').query('common')
for m in 'HS':
 v1=w.merge(c1.query('model==@m'),on=['season','site','start','end'])
 clos(v1['M'+m],v1.perfect)
v=c.query('end==19').pivot(index=['season','site','start'],columns='arm',values='C')
for sea in ['spring','winter']:
 t=v.loc[sea];print(sea,len(t),np.round((t.SS-t.HH).mean(),6))
# Audit all crossed continuations at every step, and one daily LP per arm per window.
errs=[]
for (s,st,arm),h in c.groupby(['site','start','arm']):
 t=date.fromisoformat(st);b=cap[s];z=D.loc[(s,st,arm[0],5)]
 r,d,p=z.r,z.d,z.p
 test=6+(t.toordinal()+sum(map(ord,s+arm)))%14
 for step in h.itertuples():
  j=step.end
  if j>5:
   time=t+day*(j-1);q=obs[s][time,76];W=forecast(s,time)
   if arm[1]=='S':W=np.repeat(W[:,:1],5,axis=1)
   if j==test:
    gap=direct(W,r,b,d,p,fixed=step.r);errs.append([s,st,arm,j,gap])
   assert 0-1.e-6<=step.r<=b+1.e-6 and abs(step.r-r)<=.2*b+1.e-6
   r=step.r;d+=q-r;p=max(p,2*abs(d))
  assert max(abs(p-step.C),abs(d-step.d),abs(r-step.r))<1e-6
q=pd.DataFrame(errs,columns=['site','start','arm','j','gap'])
print(len(q),q.gap.abs().max());assert q.gap.abs().max()<1e-6
write(q,'cross_check')

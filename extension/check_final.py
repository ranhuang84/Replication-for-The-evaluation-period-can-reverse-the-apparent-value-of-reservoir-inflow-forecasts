"""Checks on the expanded switch, ceiling and storage-line calculations."""
from alternative import analog
from replay import *
from policy import direct
from scipy.optimize import linprog
read=lambda k:pd.read_csv(ext/(k+'.csv'))
c=read('cuts')
assert len(c)==459*190
close=lambda a,b:np.testing.assert_allclose(a,b,atol=1e-6,rtol=0)
close(c.early+c.late,c.SS-c.HH)
for arm in ['HH','HS','SH','SS']:
 assert (c.groupby(['site','start','cut'])[arm].diff().dropna()>=-1e-7).all()
ref=c.query('cut==5').set_index(['site','start','end'])
for arm in ['HH','HS','SH','SS']:
 u=read('cross').query('arm==@arm').set_index(['site','start','end'])
 close(ref[arm],u.C.reindex(ref.index))
from collections import Counter
d0=read('continuous').query('j<=19').set_index(['site','start','model','j'])
cut=c.set_index(['site','start','cut','end'])
an=read("analog").query("arm=='AA'").set_index(["site","start","end"])
errs=[]
for i,e in enumerate(base.itertuples()):
 s=e.site;t=date.fromisoformat(e.start);b=cap[s];l=1+(i%18)
 for arm in ['HS','SH']:
  z=d0.loc[(s,e.start,arm[0],l)];r,d,p=z.r,z.d,z.p
  for j in range(l+1,20):
   dt=t+(j-1)*day;w=forecast(s,dt)
   if arm[1]=='S':w=np.repeat(w[:,:1],5,axis=1)
   x,y,*_=solve(w,r,b,.2*b,d,p);a=(x+y)/2
   if j==l+1:errs.append(direct(w,r,b,d,p,fixed=a))
   r=a;d+=obs[s][dt,76]-r;p=max(p,2*abs(d))
   close(p,cut.loc[(s,e.start,l,j),arm])
 nd=i%19+1
 if nd==1:r=obs[s][t-day,23];d=p=0
 else:
  z=an.loc[(s,e.start,nd-1)];r,d,p=z.r,z.d,z.C
 z=an.loc[(s,e.start,nd)]
 errs.append(direct(analog(s,t+(nd-1)*day),r,b,d,p,fixed=z.r))
print('checked actions',len(errs),max(abs(np.array(errs))));close(errs,0)
L=read('limits')
assert len(L)==6426 and (L.loc[L.ordered,'gain']<=L.loc[L.ordered,'ceiling']+1e-6).all()
a=read('reversals');assert len(a)==8 and ((a.gain-a.ceiling).abs()<1e-6).sum()==4
# Exhibit a common wet continuation attaining the upper bound for each ordered winter loser.
a=read('bridge').query('season=="winter" and g5< -1e-6 and Hd<=Sd and Hr>=Sr')
for v in a.itertuples():
 b=cap[v.site];h=b*.2
 for n in [1,2,5,14]:
  q=np.full(n,2*b+max(v.Hp,v.Sp)+abs(v.Hd)+abs(v.Sd))
  U=opt(q,v.Sr,b,v.Sd,v.Sp)-opt(q,v.Hr,b,v.Hd,v.Hp)
  close(U,2*(v.Sd-v.Hd+sum(min(b,v.Hr+i*h)-min(b,v.Sr+i*h) for i in range(1,n+1))))
print(len(a)*4,'attainments')
x=read('line_days');g=x.query('rule=="residual"').pivot(index=['site','start','end'],columns='model',values='storage')
v=read('continuous').query('j<=19').pivot(index=['site','start','j'],columns='model',values='d')
close(g.H-g.S,(v.H-v.S).reindex(g.index))
print('storage pairs',len(g))

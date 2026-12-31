from replay import *
from fractions import Fraction
w=pd.read_csv('paired9.csv').query('common and end in [5,19]').pivot(index=['season','year','site','start'],columns='end',values='M').reset_index()
e=pd.read_csv('exact.csv').query("delta==0.01 and mode=='HEFS'").set_index(['site','start'])
def sign(z):return np.where(abs(z)<1e-6,0,np.sign(z))
rows=[];daily=[]
for sea,y,s,st,g5,g19 in w.values:
 t=date.fromisoformat(st);q=np.array([obs[s][t+i*day,76] for i in range(19)])
 b=cap[s];rec=D.loc[s,st];hs=[rec.loc[m].sort_index() for m in 'HS']
 diff=np.abs((hs[0].r-hs[1].r).values)>1.e-6
 disjoint=(np.maximum(hs[0].lo,hs[1].lo)-np.minimum(hs[0].hi,hs[1].hi)).iloc[0]>1.e-6
 stable=Fraction(e.loc[(s,st),'radius'])>=Fraction(1,20)
 row=[sea,y,s,st,g5,g19,stable,disjoint,int(diff.argmax()+1) if diff.any() else 0,g5*g19<0 and min(abs(g5),abs(g19))>1e-6,abs(g19-g5)>1e-6]
 for arm,h in zip('HS',hs):
  r,d,p=h.loc[5,['r','d','p']];j=np.arange(1,15)
  floor=d+np.cumsum(q[5:]-np.minimum(b,r+j*.2*b))
  ceil=d+np.cumsum(q[5:]-np.maximum(0.,r-j*.2*b))
  excess=max(0.,2*floor.max()-p,-2*ceil.min()-p)
  row.extend([r,d,p,excess])
  for k in range(5,20):
   v=opt(q[5:k],r,b,d,p) if k>5 else p
   bound=max(0.,2*floor[:k-5].max()-p,-2*ceil[:k-5].min()-p) if k>5 else 0.
   assert v>=p+bound-1e-6
   daily.append([sea,y,s,st,arm,k,v,bound,v-p-bound])
  row.append(v-p)
 rows.append(row)
keys=['season','year','site','start']
a=pd.DataFrame(rows,columns=keys+['g5','g19','stable','disjoint','first','switch','changed']+[u+x for u in 'HS' for x in ['r','d','p','excess','growth']])
write(a,'bridge');z=pd.DataFrame(daily,columns=keys+['model','end','C','forced','residual']);write(z,'daily_opt')
assert np.max(abs(a.g5+a.Sgrowth-a.Hgrowth-a.g19))<1e-6
print(z.query("season=='winter'").groupby(['end','model']).C.mean().unstack().eval('S-H'))
print(a.groupby(['season','first']).agg(n=('first','size'),stable=('stable','sum'),switch=('switch','sum'),changed=('changed','sum')))
print(a[a.switch].round(2).to_string(index=False))
print('resid',z[z.residual>1e-6].groupby(['season','end']).size())
for season,g in a.groupby('season'):
 print(season,pd.crosstab(g.stable,g['first']),pd.crosstab((abs(g.g5)<1e-6)&(abs(g.g19)<1e-6),g['first']))

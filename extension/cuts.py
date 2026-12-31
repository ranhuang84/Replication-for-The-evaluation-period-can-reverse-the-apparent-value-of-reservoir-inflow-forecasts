"""Recompute both orders of a forecast switch for every day and score every endpoint."""
from replay import *
def run():
 z=pd.read_csv(ext/'continuous.csv').query('j<=19').set_index(['site','start','model']).sort_index()
 out=[]
 for k,e in enumerate(base.itertuples()):
  s=e.site;t=date.fromisoformat(e.start);b=cap[s];h=.2*b
  u,v=[z.loc[(s,e.start,m)].sort_values('j') for m in 'HS']
  assert len(u)==len(v)==19
  q=u.q.values
  W=[forecast(s,t+i*day) for i in range(19)]
  H={'H':W,'S':[np.repeat(w[:,:1],5,axis=1) for w in W]}
  for l in range(1,20):
   hh=u.p.values;ss=v.p.values
   def swap(a,m):
    r,d,p=a[l-1]; vals=[p]
    for i in range(l,19):
     lo,hi,*_=solve(H[m][i],r,b,h,d,p)
     y=(lo+hi)/2
     assert abs(y-r)<h+1e-6 and -1e-6<=y<=b+1e-6
     r=y;d+=q[i]-r;p=max(p,2*abs(d));vals.append(p)
    return np.array(vals)
   hs=swap(u[['r','d','p']].values,'S')
   sh=swap(v[['r','d','p']].values,'H')
   for i in range(l-1,19):
    a=sh[i-l+1]-hh[i];c=ss[i]-hs[i-l+1];E=(a+c)/2
    out.append([e.season,e.year,s,e.start,l,i+1,hh[i],hs[i-l+1],sh[i-l+1],ss[i],a,c,E,ss[i]-hh[i]-E,ss[i]-hh[i]])
  if k%50==0:print(k,flush=True)
 df=pd.DataFrame(out,columns='season year site start cut end HH HS SH SS useH useS early late total'.split())
 ix=['season','year','site','start','end']
 z=pd.read_csv(ext/'cross.csv').pivot(index=ix,columns='arm',values='C')
 a=df.query('cut==5').set_index(ix)[['HH','HS','SH','SS']]
 assert len(a)==459*15
 err=(a-z.loc[a.index,a.columns]).abs().max().max();print('max diff',err)
 assert err<1e-6
 write(df,'cuts')
 write(df.groupby(['season','cut','end'])[['useH','useS','early','late','total']].mean().reset_index(),'surface')
if __name__=='__main__':run()

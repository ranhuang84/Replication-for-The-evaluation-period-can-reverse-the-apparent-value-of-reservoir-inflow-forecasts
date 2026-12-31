"""Verify ordered-history bound over every post-cut endpoint. Derive the first unavoidable crossing."""
from replay import *
def main():
 a=pd.read_csv(ext/'bridge.csv')
 optdata=pd.read_csv(ext/'daily_opt.csv').pivot(index=['site','start','end'],columns='model',values='C')
 arr=[]
 for x in a.itertuples():
  d=x.Sd-x.Hd;s=x.site;b=cap[s];r=.2*b;t=date.fromisoformat(x.start)
  q=np.array([obs[s][t+i*day,76] for i in range(5,19)])
  k=np.arange(1,15)
  uh=np.minimum(b,x.Hr+k*r);us=np.minimum(b,x.Sr+k*r)
  H=x.Hd+np.cumsum(q-uh);S=x.Sd+np.cumsum(q-us)
  L=np.maximum.accumulate(2*S)
  upper=np.maximum(x.Sp-x.Hp,2*(d+np.cumsum(uh-us)))
  warm=(d>=0 and x.Hr>=x.Sr)
  for j in range(14):
   h,ss=optdata.loc[(s,x.start,j+6),['H','S']]
   assert L[j]<=ss+1e-6
   flood=(q[:j+1]>=b).all()
   if flood:
    np.testing.assert_allclose([h,ss],[max(x.Hp,2*H[j]),max(x.Sp,2*S[j])],rtol=0,atol=1e-6)
    if x.g5< -1e-6: assert (ss-h>1e-6)==(2*S[j]-max(x.Hp,2*H[j])>1e-6)
   if warm: assert ss-h<=upper[j]+1e-6
   arr.append([x.season,x.site,x.start,j+6,x.g5,ss-h,d,flood,warm,L[j],upper[j] if warm else np.nan,2*d if warm else np.nan,h,ss])
 y=pd.DataFrame(arr,columns='season site start end g5 gain delta flood ordered forced ceiling initial H S'.split())
 write(y,'limits')
 print(len(y),y.ordered.sum(),y.flood.sum())
 z=y.query("season=='winter' and g5< -1e-6")
 w=z.query('end==19 and gain>1e-6').copy()
 w['first']=[z.query('site==@e.site and start==@e.start and gain>1e-6').end.min() for e in w.itertuples()]
 print(w.round(3).to_string(index=False));write(w,'reversals')
 print('ordered losers',len(z.query("ordered and end==19")))
 print('spring, winter daily any reverse',y.query("g5< -1e-6 and gain>1e-6").groupby(['season','site','start']).size())
if __name__=='__main__':main()

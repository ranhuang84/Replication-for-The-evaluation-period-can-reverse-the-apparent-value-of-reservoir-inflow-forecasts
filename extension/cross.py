"""A 2 x 2 continuation experiment. Choose H or S separately on either side of day five."""
from replay import *
from hashlib import sha256
def main():
 rows=[];log=[]
 for file in sorted((ext/'raw').glob('*/*')):
  s=file.parent.name;daykey=file.name
  assert not Path('raw',s,daykey).exists()
  w=forecast(s,date.fromisoformat(daykey)+day)
  assert w is not None
  log.append([s,daykey,len(w),sha256(file.read_bytes()).hexdigest()])
 write(pd.DataFrame(log,columns=['site','issue','members','sha256']),'inventory_extra')
 for e in base.itertuples():
  s=e.site;t=date.fromisoformat(e.start);b=cap[s]
  for one in 'HS':
   z=D.loc[(s,e.start,one,5)]
   for two in 'HS':
    r,d,p=z.r,z.d,z.p
    for j in range(5,20):
     if j>5:
      time=t+(j-1)*day;w=forecast(s,time)
      if w is None: break
      W=w if two=='H' else np.repeat(w[:,:1],5,axis=1)
      lo,hi,*_=solve(W,r,b,.2*b,d,p)
      assert abs((lo+hi)/2-r)<.2*b+1e-6
      r=(lo+hi)/2; d+=obs[s][time,76]-r;p=max(p,2*abs(d))
     rows.append([e.season,e.year,s,e.start,one+two,j,r,d,p])
 ids=['season','year','site','start']
 a=pd.DataFrame(rows,columns=ids+['arm','end','r','d','C']);write(a,'cross')
 b=a.pivot(index=ids+['end'],columns='arm',values='C').reset_index()
 assert not b.isna().any().any()
 z=b[b.groupby(ids).end.transform('max')==19].copy()
 z['keep']=z.SS-z.HH;z['useH']=z.SH-z.HH;z['useS']=z.SS-z.HS
 z['early']=(z.useH+z.useS)/2;z['late']=z.keep-z.early
 v=z.groupby(['season','end']).agg(n=('keep','size'),continuous=('keep','mean'),bothH=('useH','mean'),bothS=('useS','mean'),first=('early','mean'),later=('late','mean')).reset_index()
 write(v,'cross_means')
 print('additional forecasts',len(log));print(v.round(3).to_string(index=False))
 print(z[z.end==19].groupby(['season','site']).keep.agg(['mean','count']))
 print('influence')
 d=z.query("season=='winter'").pivot(index=ids,columns='end',values='keep')
 print((d[19]-d[5]).groupby('start').sum().sort_values().iloc[[-2,-1,0,1,2,3]])
 print('year deletions',[(y,round(d.loc[d.index.get_level_values('year')!=y,19].mean(),3)) for y in range(2019,2026)])
if __name__=='__main__':main()

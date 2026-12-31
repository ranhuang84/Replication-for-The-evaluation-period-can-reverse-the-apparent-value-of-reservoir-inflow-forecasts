from policy import direct
from replay import *
x=pd.read_csv(ext/'asym.csv').query("end==19 and multiplier==1")
errs=[]
for a in [.5,2,5]:
 z=x[x.alpha==a]
 for s in ['FOL','ORO','SHA']:
  for arm in 'HS':
   for row in z.query('site==@s and model==@arm').sort_values('start').iloc[::15].itertuples():
    t=date.fromisoformat(row.start);d=p=0.;r=obs[s][t-day,23];b=cap[s]
    for j in range(5):
     w=forecast(s,t+j*day)
     if arm=='S':w=np.repeat(w[:,:1],5,axis=1)
     new=getattr(row,'x'+str(j+1))
     err=direct(w,r,b,d,p,a=a,fixed=new)
     errs.append([a,s,row.start,arm,j+1,err]);r=new;d+=obs[s][t+j*day,76]-r;p=max(p,(1+a)*d,-(1+1/a)*d)
    assert abs(p-row.p5)<1e-6
v=pd.DataFrame(errs,columns=['alpha','site','start','model','j','error'])
print(len(v),v.error.abs().max());assert v.error.abs().max()<1e-6
write(v,'asym_check')

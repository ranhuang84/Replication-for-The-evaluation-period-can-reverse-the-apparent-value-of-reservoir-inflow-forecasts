import pandas as pd,numpy as np
from fractions import Fraction as F
from pathlib import Path
tol=1e-6
ids=['season','year','site','start']
A=pd.read_csv('audit9.csv')
print(A.groupby(['season','status']).size())
D=pd.read_csv('daily.csv');D['arm']=D.plan+D.model
T=pd.read_csv('tails.csv');T['arm']=T.plan+T.model
prev=pd.read_csv('primary.csv')[ids+['skill','same','improved','gain','diff1']]
old=pd.read_csv('cases.csv').query("ramp==.2 and hour==20 and rule=='mid' and mode in ['HEFS','short']").copy()
old['arm']='D'+old['mode'].str[0].str.upper()
e=[]
for j in range(1,6):
 u=D[(D.plan=='D')&(D.j==j)].merge(old,on=ids+['arm'],validate='1:1',suffixes=('','_old'))
 for col in ['q','r','d','loss']:e.extend(abs(u[col]-u[col+str(j)]))
def pivot(x,f,inds=ids):return x.pivot(index=inds,columns='arm',values=f)
z=pivot(D[D.j==1],'r');assert abs(z.DH-z.MH).max()<1.e-10 and abs(z.DS-z.MS).max()<1.e-10
w=pivot(T,'cost',ids+['end']).reset_index()
w['D']=w.DS-w.DH;w['M']=w.MS-w.MH
w['dH']=w.MH-w.DH;w['dS']=w.MS-w.DS;w['delta']=w.M-w.D
w['common']=w.groupby(ids).end.transform('size')==5
assert abs(w['delta']-(w.dS-w.dH)).max()<1e-8
oldtail=pd.read_csv('tail.csv');oldtail['end']=5+oldtail['tail']
u=w.merge(oldtail,on=ids+['end'],validate='1:1');assert len(u)==len(w)
e.extend(abs(u.DH-u.long_hefs));e.extend(abs(u.DS-u.long_short));print('r8 direct checks',len(e),max(e));assert max(e)<tol
B=pd.read_csv('timing.csv')
B['timing_ok']=B.lead20.between(1,20);B['obs_ok']=B.level<=1
d=B.groupby(ids)[['timing_ok','obs_ok']].all().reset_index()
w=w.merge(d,on=ids).merge(prev,on=ids)
w.to_csv('paired9.csv',index=False)
fields=['DH','DS','MH','MS','D','M','delta','dH','dS']
agg=[];date9=[];loo=[];influence=[]
for (season,end),g in w.groupby(['season','end']):
 for scheme,v in [('available',g),('common',g[g.common]),('timing',g[g.timing_ok]),('timing_common',g[g.common&g.timing_ok])]:
    for site,z in [('all',v),*v.groupby('site')]:
        agg.append([season,end,scheme,site,len(z),*z[fields].mean(),z.M.median(),(z.M>tol).sum(),(z.M<-tol).sum(),(z.delta>tol).sum(),(z.delta<-tol).sum()])
    for t,z in v.groupby('start'):
        date9.append([season,end,scheme,t,len(z),*z[fields].mean()])
    for y,z in v.groupby('year'):
        a=v[v.year!=y]
        loo.append([season,end,scheme,y,len(a),*a[fields].mean()])
    for k in ['D','M','delta']:
        m=v.groupby('start')[k].sum();a=v[v.start!=m.idxmax()];b=v[v.start!=m.idxmin()]
        influence.append([season,end,scheme,k,len(m),v[k].mean(),v.groupby('start')[k].mean().mean(),m.idxmax(),a[k].mean(),m.idxmin(),b[k].mean()])
q=['season','end','sample']
def frame(rows,cols,name):
 x=pd.DataFrame(rows,columns=q+cols);x.to_csv(name+'.csv',index=False);return x
P=frame(agg,['site','N']+fields+['median','win','lose','betterM','worseM'],'summary9')
dates=frame(date9,['start','N']+fields,'dates9')
L=frame(loo,['omit','N']+fields,'loo9')
I=frame(influence,['metric','dates','average','date_average','max_date','drop_max','min_date','drop_min'],'influence9')
V=w[w.end==5].copy()
print('day 5',P.query("end==5 and sample=='available'").round(4).to_string(index=False))
print('tail',P.query("site=='all' and sample=='common'")[['season','end','N','D','M','delta','dH','dS']].round(4).to_string(index=False))
print('timing',P.query("site=='all' and sample=='timing' and end==5")[['season','N','D','M','delta']].round(4))
x=D.groupby(ids+['arm']).agg(total=('loss','sum'),pi=('pre','first'),C=('p','last'),top=('d',lambda t:max(t.max(),0.)),low=('d',lambda t:max(-t.min(),0.))).reset_index()
assert np.max(abs(x.total+x.pi-x.C))<tol
t=pivot(x,'total').reset_index().merge(V,on=ids,suffixes=('_ex',''))
assert np.max(abs(t.MS_ex-t.MH_ex-t.M))<tol
x.to_csv('losses.csv',index=False)
print(x.groupby(['season','arm'])[['total','C','top','low']].mean().round(4))
u=pivot(D,'loss',ids+['j']).reset_index()
u['M']=u.MS-u.MH;u['D']=u.DS-u.DH
j=u.groupby(['season','j'])[['D','M']].mean();j.to_csv('stages.csv');print(j.round(4))
for k,z in V.groupby('season'):
 print(k,'largest changes')
 print(z.loc[z.delta.abs().nlargest(4).index,['site','start','D','M','dH','dS','delta']].round(3).to_string(index=False))
 print('intersection',z.groupby(['improved','same']).M.agg(['count','mean']).round(3))
 print('loo',L.query("season==@k and sample=='available' and end==5")[['D','M','delta']].agg(['min','max']).round(4))
 print('influential',I.query("season==@k and sample=='available' and end==5").round(4).to_string(index=False))
 for mode in ['D','M']:
    m=w[(w.season==k)&w.common].pivot(index=ids,columns='end',values=mode)
    print(mode,'changes',len(m),(abs(m[19]-m[5])>tol).sum(),'reversals',(((m[5]>tol)&(m[19]<-tol))|((m[5]<-tol)&(m[19]>tol))).sum())
r=pd.read_csv('exact.csv');r['f']=r.radius.map(F)
print(r.query("mode=='HEFS'").groupby(['season','delta']).f.apply(lambda x:sum(a>=F(1,20)for a in x)))
r=r.query("mode=='short' and delta==0")
for k,g in r.groupby('season'):
 print(k,'cert', (g.A24_num>=0).sum(),(g.A24_num>0).sum(),sum(a>=0 for a in g.f))

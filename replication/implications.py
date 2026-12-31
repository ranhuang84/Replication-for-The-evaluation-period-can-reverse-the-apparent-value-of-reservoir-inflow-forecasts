import pandas as pd,numpy as np
fields=['D','M','delta','dS','dH']
w=pd.read_csv('paired9.csv')
tol=1e-6
out=[]
for k,g in w[w.common].groupby('season'):
 d=g.pivot(index=['year','site','start'],columns='end',values=fields)
 t=d.xs(19,level=1,axis=1)-d.xs(5,level=1,axis=1)
 a=t.groupby(level='start').sum().sort_values('M')
 print(k,'common impact mean',t.mean().round(4).to_dict())
 print(a.iloc[[0,-1]].round(4))
 z=t.groupby(level='year').sum()
 for f in fields:
    loo=(t[f].sum()-z[f])/(len(t)-t.groupby(level='year').size())
    print(f,'leave-one-year change',round(loo.min(),4),round(loo.max(),4))
    ind=t[f].groupby(level='start').sum()
    for date in ind.index:
        keep=t.index.get_level_values('start')!=date
        out.append([k,f,date,ind[date]/len(t),t[f][keep].mean(),d[f][5][keep].mean(),d[f][19][keep].mean()])
 print('influential',t.M.abs().nlargest(4).round(4))
 print('positive count shifts', (t.M>tol).sum(),(t.M<-tol).sum())
 print('median',d.M.median().round(4).to_dict())
 print('by site mean',d.M.groupby(level='site').mean().round(3))
 print('peak influence drop',a.index[-1],d.M[t.index.get_level_values('start')!=a.index[-1]].mean().round(3).to_dict())
pd.DataFrame(out,columns='season metric date contribution omitted_change omitted5 omitted19'.split()).to_csv('calendar_influence.csv',index=False)
# Post-hoc influence diagnostic only. Drop ranked dates, not individual reservoirs.
p=w[w.common&(w.season=='winter')]
H=pd.read_csv('calendar_influence.csv').query("season=='winter' and metric=='M'").sort_values('contribution',ascending=False)
print('share top three changes',H.head(3).contribution.sum()/H.contribution.sum())
out=[]
for i in range(4):
 a=p[~p.start.isin(H.head(i).date)]
 for k,z in a.groupby('end'):out.append([i,k,len(z),z.D.mean(),z.M.mean()])
d=pd.DataFrame(out,columns='drop end n D M'.split());d.to_csv('ranked.csv',index=False)
print(d.round(4))

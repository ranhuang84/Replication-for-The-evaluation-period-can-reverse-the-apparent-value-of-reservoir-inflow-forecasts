from replay import *
rows=[]
for s in ['FOL','ORO','SHA']:
 t=date(2025,1,29);b=cap[s]
 for j in range(1,6):
  z=t+day*(j-1);W=forecast(s,z)
  q=np.array([obs[s][z+day*i,76] for i in range(5)])
  print(s,j,len(W),np.round([np.median(W.sum(1)),q.sum(),sum(W.max(1)>b),q.max(),b],2))
  for i in range(5):
   rows.append([s,j,j+i,b,q[i],*np.quantile(W[:,i],[.1,.5,.9]),np.median(W.sum(1)),q.sum(),int((W.max(1)>b).sum()),len(W)])
 print('max19',max(obs[s][t+day*i,76] for i in range(19)))
write(pd.DataFrame(rows,columns=['site','issue_day','day','limit','observed','p10','p50','p90','median5','observed5','above','members']),'contrast')

"""Independent primal LP checks after rolling decisions, archive match and no-anticipation tests."""
from trial import *
from independent import raw
import pandas as pd
import hashlib
from email.utils import parsedate_to_datetime
def test():
 y=pd.read_csv('daily.csv');u=y.query("plan=='M' and (start.str.endswith('12-15') or start.str.endswith('03-15'))",engine='python')
 rows=[]
 for (s,t,name),g in u.groupby(['site','start','model']):
    g=g.sort_values('j');dt=date.fromisoformat(t);b=cap[s];h=b*.2;d=p=0.
    q=np.array([obs[s][dt+i*day,76] for i in range(19)])
    X=[vec(fc(s,dt+i*day,0),20,5)for i in range(5)]
    for z in g.itertuples():
        A=X[z.j-1];Q=A if name=='H' else np.repeat(A[:,:1],5,axis=1)
        v=raw(Q,z.prior,b,h,np.ones(len(Q))/len(Q),(0,b),d,p)[0]
        c=raw(Q,z.prior,b,h,np.ones(len(Q))/len(Q),(z.r,z.r),d,p)[0]
        v2=raw(q[None,z.j-1:5],z.prior,b,h,[1.],(z.r,z.r),d,p)[0]
        # change actual future from day j inclusively, retaining every past observation and forecast
        alt=q.copy();alt[z.j-1:]=b*.65
        paths,_=rollout(X,alt,g.iloc[0].prior,b,'M',name)
        rows.append([s,t,name,z.j,v-z.pred,c-z.pred,v2-z.post,paths[z.j-1][10]-z.r])
        d,p=z.d,z.p
 a=pd.DataFrame(rows,columns='site start model j free fixed outcome future'.split())
 a.to_csv('rolling_audit.csv',index=False)
 print(len(a),a.iloc[:,4:].abs().max().to_dict())
 assert a.iloc[:,4:].abs().max().max()<tol
if __name__=='__main__':test()

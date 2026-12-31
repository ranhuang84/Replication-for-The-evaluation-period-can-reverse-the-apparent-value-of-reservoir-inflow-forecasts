from run import obs,day,tol,fc,vec,cap,solve,scores,blocks,date,Path
from decision import lp
import numpy as np,csv,time,sys,json,os
ids=['season','year','site','start']
keys=ids+['plan','model','j','n','members','prior','b','q','lo','hi','r','pred','d','p','pre','post','loss','crps','med1','medN']
tails=ids+['plan','model','end','cost']
audit={(w['site'],w['start']):w['status'] for w in csv.DictReader(open('audit.csv'))}
def rollout(windows,q,r0,b,plan,model):
    # Only the current forecast, previous release, signed storage and peak enter the control.
    r=r0;d=0.;p=0.;old=None;a=[]
    for j,W in enumerate(windows):
        n=5 if plan=='M' else 5-j
        Q=W[:,:n] if model=='H' else np.repeat(W[:,:1],n,axis=1)
        l,u,best,*_=solve(Q,r,b,.2*b,d,p)
        x=(l+u)*.5
        assert -tol<=x<=b+tol and abs(x-r)<=.2*b+tol
        # evaluation only
        _,_,pre,post,_=solve(q[j:5],r,b,.2*b,d,p,x)
        assert (old is None or abs(old-pre)<tol)and post>=pre-tol
        old=post
        d+=q[j]-x;p=max(p,2*abs(d))
        crps=scores(q[j:j+n],Q) if np.isfinite(q[j:j+n]).all() and min(q[j:j+n])>=0 else None
        a.append([plan,model,j+1,n,len(Q),r,b,q[j],l,u,x,best,d,p,pre,post,post-pre,crps,np.median(Q[:,0]),np.median(Q.sum(1))])
        r=x
    assert abs(old-p)<tol
    z=[[plan,model,5,p]]
    for k in [1,3,7,14]:
        tail=q[5:5+k]
        if not np.isfinite(tail).all() or min(tail)<0:continue
        C=lp(tail,r,b,.2*b,d,p)
        assert C>=z[-1][-1]-tol
        z.append([plan,model,5+k,C])
    return a,z
def experiment(sea,y,s,t,final):
    idx=[sea,y,s,str(t)];a=[];z=[]
    reason=audit[s,str(t)]
    if reason!='ok':return idx+[reason],a,z
    paths=[Path('raw',s,(t+(i-1)*day).strftime('%Y%m%d')) for i in range(5)]
    if not all(p.exists() and len(p.read_bytes().splitlines())>=143 for p in paths):
        if final:return idx+['short_archive'],a,z
        return None
    mats=[fc(s,t+i*day,0)for i in range(5)]
    if any(w is None for w in mats):return idx+['invalid_full'],a,z
    forecasts=[vec(w,20,5)for w in mats]
    q=np.array([obs[s][t+j*day,76] for j in range(19)])
    for plan in ['D','M']:
        for model in ['H','S']:
            aa,zz=rollout(forecasts,q,obs[s][t-day,23],cap[s],plan,model)
            a.extend([idx+v for v in aa]);z.extend([idx+v for v in zz])
    return idx+['ok'],a,z
if __name__=='__main__':
    work=Path('jobs9');work.mkdir(exist_ok=True)
    todo=list(blocks());n=0
    while todo:
        left=[]
        for k in todo:
            dst=work/(k[2]+str(k[3])+'.json')
            if dst.exists():continue
            result=experiment(*k,'final' in sys.argv or Path('done').exists())
            if not result:left.append(k);continue
            dst.write_text(json.dumps(result));n+=1
            if n%30==0:print('completed',n,flush=True)
        todo=left
        if todo:time.sleep(7)
    with open('audit9.csv','w')as a,open('daily.csv','w')as b,open('tails.csv','w')as c:
        A,B,C=map(csv.writer,(a,b,c));A.writerow(ids+['status']);B.writerow(keys);C.writerow(tails)
        for p in sorted(work.glob('*.json')):
            i,x,y=json.loads(p.read_text());A.writerow(i);B.writerows(x);C.writerows(y)
    print('done',flush=True)

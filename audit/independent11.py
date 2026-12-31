"""Independent endpoint and trajectory audit from the retained CNRFC/CDEC text files.
Run from a directory containing replication/. The frozen ledgers serve as comparators.
"""
from pathlib import Path
from datetime import date, timedelta
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import csv, os, warnings
import numpy as np
import pandas as pd
from scipy.optimize import linprog, OptimizeWarning
from scipy.sparse import coo_matrix, vstack, csr_matrix

BASE=Path(os.environ.get("NW_REPLICATION","replication"))
DAY=timedelta(days=1)
SITES={"FOL":"FOLC1","ORO":"ORDC1","SHA":"SHDC1"}
UNIT=0.3048**3*86400/1e6
IDS=["site","start","plan","model"]
warnings.filterwarnings("ignore",category=OptimizeWarning, message="Unrecognized options.*")

@lru_cache
def operators(m,n):
    # Common x, member-specific future releases, member-specific peak capacities.
    size=1+m*(n-1)+m
    rows=[]; cols=[]; vals=[]; row=0
    for i in range(m):
        releases=[0]+[1+i*(n-1)+k for k in range(n-1)]
        cap=size-m+i
        for j in range(n):
            for sign in (1,-1):
                for u in releases[:j+1]:
                    rows.append(row);cols.append(u);vals.append(-2*sign)
                rows.append(row);cols.append(cap);vals.append(-1)
                row+=1
            if j:
                for sign in (1,-1):
                    rows.extend((row,row));cols.extend(releases[j-1:j+1]);vals.extend((-sign,sign))
                    row+=1
    A=coo_matrix((vals,(rows,cols)),shape=(row,size)).tocsr()
    objective=np.r_[np.zeros(size-m),np.ones(m)]
    return A,objective,vstack((A,csr_matrix(objective)),format='csr')

def program(Q,prior,b,delta,peak,endpoints=True):
    m,n=Q.shape
    A,obj,extended=operators(m,n)
    totals=(delta+np.cumsum(Q,axis=1)).ravel()
    rhs=np.empty((m,n,4));rhs[:,:,0]=(-2*totals).reshape(m,n);rhs[:,:,1]=(2*totals).reshape(m,n);rhs[:,:,2:]=.2*b
    select=np.ones((m,n,4),dtype=bool);select[:,0,2:]=False
    rhs=rhs[select]
    lo=max(0.,prior-.2*b);hi=min(b,prior+.2*b)
    bounds=[(lo,hi)]+[(0,b)]*(m*(n-1))+[(peak,None)]*m
    options=dict(threads=1,primal_feasibility_tolerance=1e-9,dual_feasibility_tolerance=1e-9)
    def run(c,mat,right):
        v=linprog(c,A_ub=mat,b_ub=right,bounds=bounds,method="highs",options=options)
        if not v.success:raise RuntimeError(v.message)
        return v
    value=run(obj,A,rhs).fun
    if not endpoints:return value/m
    direction=np.zeros_like(obj);direction[0]=1
    right=np.r_[rhs,value+1e-9]
    minimum=run(direction,extended,right).x[0]
    maximum=run(-direction,extended,right).x[0]
    return minimum,maximum,value/m

@lru_cache
def observations(site):
    df=pd.read_csv(BASE/"raw"/(site+".csv"),dtype=str)
    df=df[df.SENSOR_NUMBER.isin(["76","23"])].copy()
    assert (df.UNITS=="CFS").all() and (df.STATION_ID==site).all()
    df["day"]=pd.to_datetime(df["DATE TIME"],format="%Y%m%d %H%M").dt.date
    df["flow"]=pd.to_numeric(df.VALUE,errors="coerce")*UNIT
    grid=df.pivot(index="day",columns="SENSOR_NUMBER",values="flow")
    ref=grid.loc[date(2010,10,1):date(2019,9,30),"23"].dropna()
    return grid, np.quantile(ref[ref>=0],.99,method="linear")

def ensemble(site,dt):
    issue=dt-DAY
    path=BASE/"raw"/site/issue.strftime("%Y%m%d")
    with path.open() as f:
        rows=csv.reader(f)
        head=next(rows); kind=next(rows)
        assert head[0]=="GMT" and set(head[1:])=={SITES[site]} and set(kind[1:])=={"QINE"}
        records=list(rows)[:141]
    tm=pd.DatetimeIndex([r[0] for r in records],dtype="datetime64[ns]")
    assert tm.equals(pd.date_range(str(issue)+" 12:00",periods=141,freq="h"))
    hourly=np.asarray([r[1:] for r in records],dtype=float)
    assert hourly.shape[1]==len(head)-1 and np.isfinite(hourly).all() and hourly.min()>=0
    # Integrate first differences on the fixed 08 UTC daily grid.
    blocks=np.lib.stride_tricks.sliding_window_view(hourly[20:],25,axis=0)[::24]
    return ((blocks[:,:,0]+blocks[:,:,-1])/2+blocks[:,:,1:-1].sum(axis=2)).T*UNIT*1000/24

def forecast_score(Q,actual):
    members=np.sort(Q.sum(axis=1));m=len(members)
    return np.mean(abs(members-actual))-np.dot(2*np.arange(1,m+1)-m-1,members)/m**2

def init():
    global ledger, tails
    ledger=pd.read_csv(BASE/"daily.csv").set_index(IDS).sort_index()
    tails=pd.read_csv(BASE/"tails.csv").set_index(IDS).sort_index()

def window(task):
    site,start,season=task; grid,b=observations(site)
    idx=[start+j*DAY for j in range(19)]
    q=grid["76"].reindex(idx).to_numpy()
    R=grid.at[start-DAY,"23"]
    forecasts=[ensemble(site,d) for d in idx[:5]]
    info=dict(site=site,start=str(start),season=season,files=5,arms=0,endpoints=0,
              minimum_members=min(map(len,forecasts)),maximum_members=max(map(len,forecasts)),
              action_error=0.,interval_error=0.,prediction_error=0.,score_error=0.,flow_error=0.,tail_error=0.)
    if not np.isfinite(q[:5]).all() or min(q[:5])<0:return dict(info,status="inflow")
    if R<0 or R>b or not np.isfinite(R):return dict(info,status="prior_release")
    for plan in ("D","M"):
        for model in ("H","S"):
            key=(site,str(start),plan,model)
            saved=ledger.loc[key].sort_values("j")
            prior=R;delta=peak=0.
            for j,row in enumerate(saved.itertuples()):
                n=5 if plan=="M" else 5-j
                Q=forecasts[j][:,:n] if model=="H" else np.repeat(forecasts[j][:,:1],n,axis=1)
                lo,hi,pred=program(Q,prior,b,delta,peak)
                x=(lo+hi)/2
                info["interval_error"]=max(info["interval_error"],abs(row.lo-lo),abs(row.hi-hi))
                info["action_error"]=max(info["action_error"],abs(row.r-x))
                info["prediction_error"]=max(info["prediction_error"],abs(row.pred-pred))
                if np.isfinite(q[j:j+n]).all() and min(q[j:j+n])>=0:
                    info["score_error"]=max(info["score_error"],abs(row.crps-forecast_score(Q,q[j:j+n].sum())))
                else: assert pd.isna(row.crps)
                assert row.n==n and row.members==len(Q)
                info["flow_error"]=max(info["flow_error"],abs(row.b-b),abs(row.prior-prior),abs(q[j]-row.q))
                # Condition the next check on the archived executed action only after verifying this decision.
                prior=row.r;delta+=q[j]-prior;peak=max(peak,2*abs(delta))
                info["flow_error"]=max(info["flow_error"],abs(row.d-delta),abs(row.p-peak))
                info["arms"]+=1
            recorded=tails.loc[key].set_index("end")
            for k in (5,6,8,12,19):
                if not np.isfinite(q[:k]).all() or min(q[:k])<0:
                    assert k not in recorded.index
                    continue
                cost=peak if k==5 else program(q[None,5:k],prior,b,delta,peak,False)
                info["tail_error"]=max(info["tail_error"],abs(cost-recorded.at[k,"cost"]))
                info["endpoints"]+=1
    return dict(info,status="ok")

if __name__=="__main__":
    tasks=[]
    for season,first,stop,m in [("winter",2019,2026,12),("spring",2020,2026,3)]:
        for y in range(first,stop):
            for j in range(12):
                tasks.extend((site,date(y,m,15)+DAY*5*j,season) for site in SITES)
    workers=int(os.getenv("NW_WORKERS","6"))
    with ProcessPoolExecutor(workers,initializer=init) as pool,open("independent_window_checks.csv","w") as dest:
        for i,res in enumerate(pool.map(window,tasks,chunksize=1)):
            if i==0:
                writer=csv.DictWriter(dest,fieldnames=res);writer.writeheader()
            writer.writerow(res);dest.flush()
            if (i+1)%30==0:print("Finished windows",i+1,flush=True)
    results=pd.read_csv("independent_window_checks.csv")
    audit=pd.read_csv(BASE/"audit9.csv")
    on=["site","start"]
    assert results.merge(audit,on=on,validate="1:1").eval("status_x==status_y").all()
    cols=[c for c in results if c.endswith("_error")]
    print(results[["files","arms","endpoints"]].sum(),results[cols].max(),sep="\n")
    assert results[cols].max().max()<1e-6

"""Verify frozen records, time screens and endpoints against the actual archive used for the paper."""
from pathlib import Path
import hashlib
import os
import pandas as pd
from datetime import date
base=Path(os.environ.get('NW_REPLICATION','replication'))
t=pd.read_csv(base/'timing.csv')
times=pd.to_datetime(t.modified,utc=True)
cutoff=pd.to_datetime(t.day,utc=True)+pd.Timedelta(hours=8)
lead=(cutoff-times).dt.total_seconds()/3600
assert (t.lead20-lead).abs().max()<1e-9
bad=~lead.between(1,20)
print('Extraordinary file dates',bad.sum(),'site-windows',t[bad].groupby(['site','start']).ngroups,'distinct init dates',t[bad].issue.nunique(),'dates',sorted(t[bad].start.unique()),'lead range',lead.min(),lead.max())
for site in ['FOL','ORO','SHA']:
 d=pd.read_csv(base/'raw'/f'{site}.csv',dtype=str)
 d['day']=pd.to_datetime(d['DATE TIME'],format='%Y%m%d %H%M')
 d['v']=pd.to_numeric(d.VALUE,errors='coerce')
 ref=d[(d.SENSOR_NUMBER=='23')&(d.day>='2010-10-01')&(d.day<'2019-10-01')&(d.v>=0)]
 print(site,'valid baseline days',len(ref),'quantile cfs',ref.v.quantile(.99))
 q=d[(d.SENSOR_NUMBER=='76')].set_index('day').v
 a=pd.read_csv(base/'audit9.csv').query("site==@site and status=='ok' and season=='winter'")
 for st in pd.to_datetime(a.start):
  vals=q.reindex(pd.date_range(st,periods=19));missing=vals[~(vals>=0)]
  if len(missing):print(site,st.date(),'follow-up missing/negative',[(str(x.date()),y) for x,y in missing.items()])

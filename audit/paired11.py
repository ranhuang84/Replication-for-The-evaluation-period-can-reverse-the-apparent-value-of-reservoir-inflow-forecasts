"""Reconstruct event contributions and accounting diagnostics from frozen actions and costs."""
import os
from pathlib import Path
import numpy as np
import pandas as pd
base=Path(os.environ.get('NW_REPLICATION','replication'))
cost=pd.read_csv(base/'tails.csv').pivot(index=['season','year','site','start'],columns=['plan','model','end'],values='cost').dropna()
for season in ['winter','spring']:
    z=cost.loc[season]
    gain=z['M','S']-z['M','H']
    change=gain[19]-gain[5]
    print(season,'mean gains',gain.mean().round(6).to_dict())
    change_full=z['M','H'][19]-z['M','H'][5]
    change_persist=z['M','S'][19]-z['M','S'][5]
    tied=change.abs()<=1e-6
    for name, mask in [('all',np.ones(len(z),dtype=bool)),('unchanged gain',tied)]:
        print(name,len(z[mask]),'peak grew in full, persistence, both',*[int((m&mask).sum()) for m in (change_full>1e-6,change_persist>1e-6,(change_full>1e-6)&(change_persist>1e-6))])
    print('day 5 to 19 sign transition (rows=5, cols=19)')
    def sign(a):return np.where(a>1e-6,'positive',np.where(a< -1e-6,'negative','zero'))
    print(pd.crosstab(sign(gain[5]),sign(gain[19])))
    if season=='winter':
        ranks=change.groupby('start').sum().sort_values(ascending=False)
        print('Three leading start dates and individual site changes')
        print(change.loc[change.index.get_level_values('start').isin(ranks.index[:3])].rename('change').reset_index().to_string(index=False))
        print('Top three net shares', (ranks.head(3)/ranks.sum()).round(5))
        # The endpoint rank of each calendar deletion pair describes the targeted omission.
        summed=gain.groupby('start').sum()
        counts=gain.groupby('start').size()
        from itertools import combinations
        pairs=[]
        for a,b in combinations(summed.index,2):
            mean=(gain.sum()-summed.loc[a]-summed.loc[b])/(len(gain)-counts[a]-counts[b])
            pairs.append(dict(first=a,second=b,n=len(gain)-counts[a]-counts[b],day5=mean[5],day8=mean[8],day19=mean[19]))
        pairs=pd.DataFrame(pairs)
        pairs.to_csv('calendar_pairs.csv',index=False)
        print('All pairs',len(pairs),'negative at day 8,19; max5,min8,min19',int((pairs.day8<0).sum()),int((pairs.day19<0).sum()),pairs.day5.max(),pairs.day8.min(),pairs.day19.min())
daily=pd.read_csv(base/'daily.csv')
for d in ranks.index[:3]:
    for site,z in daily.query("plan=='M' and start==@d").groupby('site'):
        h=z[z.model=='H'].set_index('j');s=z[z.model=='S'].set_index('j')
        diff=abs(h.r-s.r)>1e-6
        if diff.any():
            j=diff.idxmax();l=max(h.lo[j],s.lo[j]);u=min(h.hi[j],s.hi[j])
            print('First divergence',site,d,j,'overlap',round(u-l,6),'H, S optimal intervals',*(round(v,5) for v in (h.lo[j],h.hi[j],s.lo[j],s.hi[j])))

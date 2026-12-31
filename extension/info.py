import pandas as pd,numpy as np
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
pd.set_option('display.width',150)
def gain(df,variables):
 z=df.set_index([v for v in ['season','year','site','start','alpha','multiplier','end','j','model'] if v in df])[variables].unstack('model');return z.xs('S',axis=1,level=1)-z.xs('H',axis=1,level=1)
g=gain(pd.read_csv('controls.csv').query("complete"),['perfect','lagged','rolling']).reset_index()
print(g.query("season=='winter'").groupby(['site','end'])[['rolling','perfect','lagged']].mean().round(3))
cont=pd.read_csv('continuous.csv')
print('lengths',cont.query("model=='H'").groupby(['season','site','start']).j.max().clip(upper=19).groupby(level=0).value_counts())
print(cont.query("site=='SHA' and start=='2025-12-30' and 5<=j<=8")[['model','j','r','d','p']].round(3))
l=pd.read_csv('long.csv');l=l[l.groupby(['season','site','start']).end.transform('max')==60]
print(gain(l,['peak']).groupby(['season','end']).peak.agg(['mean','median','count']).round(3))
f=pd.read_csv('folsom.csv');print(f.query('start in ["2025-01-29","2023-01-04","2025-12-20"]')[['start','j','observed5','median5','fraction_above','max5','d','maxlater','max19','days_above']].round(1).to_string(index=False))
if Path('asym.csv').exists():
 a=gain(pd.read_csv('asym.csv'),['C']).reset_index()
 for df in [a,a.query("site=='FOL' and season=='winter'")]:
  print(df.pivot_table(index=['season','alpha','multiplier'],columns='end',values='C').round(3))

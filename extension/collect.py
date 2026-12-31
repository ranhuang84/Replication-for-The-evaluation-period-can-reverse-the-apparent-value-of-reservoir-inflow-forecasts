"""Optional network refresh into extension/raw (only missing forecast days)."""
import os,sys
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root.parent/'replication'))
from archives import read,sites
from datetime import date,timedelta
import csv
from concurrent.futures import ThreadPoolExecutor
todo=set()
Path('headers').mkdir(exist_ok=True)
for r in csv.DictReader(open('../replication/paired9.csv')):
 if r['common']!='True' or r['end']!='5': continue
 s=r['site'];Path('raw',s).mkdir(parents=True,exist_ok=True)
 for i in range(5,19):
  key=(date.fromisoformat(r['start'])+timedelta(days=i-1)).strftime('%Y%m%d')
  if not Path('../replication/raw',s,key).exists() and not Path('raw',s,key).exists():todo.add((s,key,141))
print('needed',len(todo),flush=True)
with ThreadPoolExecutor(7) as pool:list(pool.map(lambda k:read(*k),sorted(todo,key=lambda k:(int(k[1][4:6])>3,k[1],k[0]))))

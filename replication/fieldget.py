from pathlib import Path
import subprocess,concurrent.futures as f,datetime as dt,time
def get(k):
 s,y,w=k
 t=dt.date(y,12,10) if w=='winter' else dt.date(y,3,10)
 end=t+dt.timedelta(days=70)
 url=f'https://cdec.water.ca.gov/dynamicapp/req/CSVDataServlet?Stations={s}&SensorNums=15,76,23&dur_code=H&Start={t}&End={end}'
 p=Path('field',f'{s}_{w}_{y}.csv')
 if p.exists() and p.stat().st_size>500:return
 z=subprocess.run(['curl','--retry','1','--max-time','55','-fsSL',url,'-o',str(p)])
 print(k,z.returncode,p.stat().st_size if p.exists() else 0,flush=True)
 time.sleep(.25)
if __name__=='__main__':
 Path('field').mkdir(exist_ok=True)
 with f.ThreadPoolExecutor(3)as e:list(e.map(get,[(s,y,w) for w in ['winter','spring']for y in range(2025,2018 if w=='winter' else 2019,-1)for s in ['FOL','ORO','SHA']]))

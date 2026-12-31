"""Extract observations and 12 UTC operational forecasts. Cached files are not downloaded twice."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date,timedelta
from pathlib import Path
import csv,io,zipfile,subprocess,hashlib,json,time
sites={'FOL':('american','FOLC1'),'ORO':('FeatherYuba','ORDC1'),'SHA':('UpperSacramento','SHDC1')}
def fetch(site_day):
 s,day=site_day
 g,id=sites[s];p=Path('raw',s,day);p.parent.mkdir(exist_ok=True,parents=True)
 if p.exists():return
 url=f'https://www.cnrfc.noaa.gov/csv/{day}12_{g}_hefs_csv_hourly.zip'
 try:
    b=subprocess.check_output(['curl','--fail','--retry','1','--max-time','55','-sSL',url])
    z=zipfile.ZipFile(io.BytesIO(b))
    with z.open(z.namelist()[0]) as f:
        rd=csv.reader(io.TextIOWrapper(f))
        head=next(rd);h=next(rd)
        ix=[i for i,k in enumerate(head) if k==id and h[i]=='QINE']
        assert len(ix)>20, (len(ix),set(t for t,k in zip(h,head) if k==id))
        t=io.StringIO();w=csv.writer(t)
        for a in [head,h]+[next(rd)for _ in range(169)]:w.writerow([a[0]]+[a[i]for i in ix])
        p.write_bytes(t.getvalue().encode())
        print(s,day,len(ix),hashlib.sha256(b).hexdigest(),flush=True)
 except Exception as e:print('failed',s,day,e,flush=True)
 time.sleep(.35)
if __name__=='__main__':
 Path('raw').mkdir(exist_ok=True)
 for s in sites:
    p=Path('raw',s+'.csv')
    if not p.exists():subprocess.run(['curl','--fail','-sSL','https://cdec.water.ca.gov/dynamicapp/req/CSVDataServlet?Stations='+s+'&SensorNums=15,76,23,94&dur_code=D&Start=2010-10-01&End=2026-03-01','-o',str(p)],check=True)
 tasks=[(s,(date(y,12,14)+timedelta(days=j)).strftime('%Y%m%d')) for j in range(0,60,5)for y in range(2019,2026)for s in sites]
 with ThreadPoolExecutor(6)as ex:list(ex.map(fetch,tasks))

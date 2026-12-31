"""NOAA archive, fixed 12Z, range reading only required prefix of the single CSV."""
from retrieve import sites
from pathlib import Path
import datetime as D,struct,zlib,subprocess,hashlib,sys,json,time,re,os
from concurrent.futures import ThreadPoolExecutor
def blocks():
 for a in range(12):
    for season,start,end,m,d in [('winter',2019,2026,12,15),('spring',2020,2026,3,15)]:
        for y in range(start,end):
            for s in sites:
                yield season,y,s,D.date(y,m,d)+D.timedelta(days=a*5)
def tasks():
 for phase in [[0],[1,2,3,4]]:
    for seas,y,s,start in blocks():
        for j in phase:
            yield s,(start+D.timedelta(days=j-1)).strftime('%Y%m%d'),141-24*j
def dec(b,s,day,n):
    assert b[:4]==b'PK\003\004' and b[8:10]==b'\x08\x00'
    a,c=struct.unpack_from('<HH',b,26)
    assert day.encode() in b[30:30+a]
    d=zlib.decompressobj(-15).decompress(b[30+a+c:])
    lines=d.split(b'\n')
    if len(lines)<n+3:return None,len(lines)-1
    out=[]
    for j,row in enumerate(lines[:2+n]):
        cols=row.rstrip(b'\r').split(b',')
        if j==0:
            count=len(cols);ids=[i for i,k in enumerate(cols) if k==sites[s][1].encode()]
            assert len(ids)>20 and cols[0]==b'GMT',(s,len(ids))
        assert len(cols)==count
        if j==1:assert all(cols[i]==b'QINE' for i in ids)
        if j==2:assert cols[0].decode()==D.datetime.strptime(day+'12','%Y%m%d%H').strftime('%Y-%m-%d %H:%M:%S')
        out.append(b','.join([cols[0]]+[cols[i]for i in ids]))
    return b'\n'.join(out)+b'\n',len(ids)
def read(s,day,n,compare=False):
    p=Path('raw',s,day);group=sites[s][0];k=day+'12_'+group
    n=141
    if p.exists() and len(p.read_bytes().splitlines())>=143:return
    url=f'https://www.cnrfc.noaa.gov/csv/{k}_hefs_csv_hourly.zip'
    first=int((n+6)*({'FOL':4850,'ORO':7200,'SHA':6750}[s])*(1.52 if day<'20211001' else 1))+18000
    try:
        b=b'';hd=Path('headers',k)
        for _ in range(3):
            t=subprocess.check_output(['curl','--fail','--retry','1','--max-time','48','-sSL','-D',str(hd),'-r',f'{len(b)}-{first-1}',url],stderr=subprocess.PIPE)
            meta=hd.read_text()
            if t[:4]==b'PK\003\004' and 'content-range:' not in meta.lower():b=t
            else:b+=t
            out,A=dec(b,s,day,n)
            if out:
                if compare:assert p.read_bytes().splitlines()[:n+2]==out.splitlines()
                else:
                    if p.exists():assert out.startswith(p.read_bytes()), 'prefix changed'
                    tmp=p.with_suffix('.tmp');tmp.write_bytes(out);tmp.replace(p)
                m=re.findall('last-modified: (.+)',meta,re.I)
                print(s,day,n,A,len(b),hashlib.sha256(out).hexdigest(),m[-1] if m else 'NA',flush=True)
                return
            first=max(first+150000,int(len(b)*(n+15)/max(A,1)))
        raise ValueError('short')
    except Exception as e:print('FAIL',s,day,n,str(e)[:160],flush=True)
    finally:time.sleep(.22)
if __name__=='__main__':
 Path('headers').mkdir(exist_ok=True)
 for s in sites:Path('raw',s).mkdir(parents=True,exist_ok=True)
 jobs=list(tasks())
 if 'test' in sys.argv:
    for s in sites:read(s,'20221214',141,True)
 else:
    with ThreadPoolExecutor(int(os.getenv('NWORK','12')))as pool:list(pool.map(lambda arg: read(*arg),jobs))

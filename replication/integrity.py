from archives import tasks
from pathlib import Path
import hashlib,csv
from email.utils import parsedate_to_datetime
u={};errors=[]
for f in ['update.log','more.log','retry.log']:
 if not Path(f).exists():continue
 for line in open(f):
    if line.startswith('FAIL'):errors.append(line);continue
    s,t,n,m,B,H,z=line.strip().split(maxsplit=6)
    assert (s,t)not in u
    u[s,t]=(int(m),H,parsedate_to_datetime(z).isoformat())
a={(v['site'],v['issue']):v for v in csv.DictReader(open('timing.csv'))}
print('new',len(u),'logged failures',len(errors))
n=0;changed=0
with open('inventory.csv','w')as f:
 w=csv.writer(f);w.writerow('site issue members new source_hash prefix_n prefix_sha256 timestamp_match'.split())
 for s,t,k in tasks():
    p=Path('raw',s,t)
    if not p.exists():continue
    b=p.read_bytes();lines=b.splitlines()
    H=hashlib.sha256(b).hexdigest();m=lines[0].count(b',')
    assert len(lines)>=143
    prefix=hashlib.sha256(b'\n'.join(lines[:k+2])+b'\n').hexdigest()
    eq='reused'
    if (s,t)in u:
        mm,h,z=u[s,t];assert m==mm and h==H
        eq=(z==a[s,t]['modified'].replace(' ','T'))
        changed+=int(not eq)
    n+=1;w.writerow([s,t,m,int((s,t)in u),H,k,prefix,eq])
print('files',n,'timestamp changed',changed)
old={(v.split()[0],v.split()[1]):v.split()[5] for v in open('download.log') if not v.startswith('FAIL')}
z=0
for r in csv.DictReader(open('inventory.csv')):
 key=r['site'],r['issue']
 if key in old:
    assert old[key]==r['prefix_sha256'],key
    z+=1
print('archived prefixes matched',z)

from update import *
from collections import deque
# Work backwards from the latest blocks. The other queue skips anything already on disk.
def needed(s,d,n):return n<141 and not (s=='FOL' and d[4:6] in ['12','01','02'])
jobs=[t for t in tasks() if needed(*t)]
def fetch(it):
 i,t=it
 if i<sum(1 for _ in open('update.log'))+40:return
 read(*t)
with ThreadPoolExecutor(7)as pool:list(pool.map(fetch,list(enumerate(jobs))[::-1]))

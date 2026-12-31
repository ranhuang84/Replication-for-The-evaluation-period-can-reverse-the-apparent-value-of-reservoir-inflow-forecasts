"""The four analytical plates. All lengths and colours follow the source tables."""
from pathlib import Path
import numpy as np,pandas as pd,subprocess
from html import escape
from matplotlib.colors import LinearSegmentedColormap,to_hex,Normalize
P=Path('source_data')
def tab(s):return pd.read_csv(P/(s+'.csv'))
def write(df,s):df.to_csv(P/(s+'.csv'),index=False)
def data(n):return pd.read_csv('../extension/'+n+'.csv')
def sources():
 w=data('reversals').sort_values(['start','site']);write(w,'Fig2b_events')
 z=w.iloc[0];b=pd.read_csv('../replication/daily.csv').query("site=='FOL'").b.iloc[0]
 v=data('bridge').query('site=="FOL" and start==@z.start').iloc[0]
 j=np.arange(0,6)
 write(pd.DataFrame(dict(day=j+5,H=np.minimum(b,v.Hr+j*.2*b),S=np.minimum(b,v.Sr+j*.2*b),limit=b)),'Fig2a_release')
 for k,f in [('surface','Fig3_timing'),('by_year','Fig4a_winter'),('by_start','Fig4b_date'),('line_means','Fig5c_sites')]:write(data(k),f)
 write(data('line_days').query('site=="ORO" and start=="2025-01-29" and rule=="residual"'),'Fig5b_storage')
 write(data('contrast').query('issue_day==4 and site!="SHA"'),'Fig5a_inflow')
ink='#13384D';gray='#46657a';teal='#00796e';orange='#b94823';blue='#365798';lt='#dce7eb';dark='#103d57';gold='#d5911d'
def begin(h):
 global s
 s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="{h*180/1600}mm" viewBox="0 0 1600 {h}"><rect width="100%" height="100%" fill="white"/>']
 s.append('<defs><linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#6ed8dc"/><stop offset="1" stop-color="#2688b2"/></linearGradient></defs>')
def txt(x,y,t,z=32,c=ink,w=400,al='start'):
 s.append(f'<text x="{x}" y="{y}" font-family="Liberation Sans,Arial" font-size="{z}" font-weight="{w}" fill="{c}" text-anchor="{al}">{escape(str(t))}</text>')
def line(x,y,u,v,c=lt,w=2,d=''):
 s.append(f'<path d="M{x} {y}L{u} {v}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{d or "none"}"/>')
def rec(x,y,w,h,c,r=0):
 s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}"/>')
def path(xy,c='none',stroke='none',w=2):
 s.append('<path d="M'+' L'.join(str(i)+' '+str(j) for i,j in xy)+f'" fill="{c}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
def dot(x,y,r,c,e='white',b=2):s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{e}" stroke-width="{b}"/>')
def mark(x,y,c,k,r=9):
 if not k:dot(x,y,r,c)
 else:path([(x-r,y),(x,y-r),(x+r,y),(x,y+r),(x-r,y)],c,'white',1.6)
def title(x,y,a,t):
 txt(x,y,a,43,ink,700);txt(x+51,y,t,37,ink,700)
def legend(x,y,t,c,k):
 line(x,y,x+69,y,c,5);mark(x+35,y,c,k,11);txt(x+85,y+10,t,31,c,700)
def end(i):
 f=Path('figs/Fig'+str(i)+'.svg');f.write_text('\n'.join(s+['</svg>']))
 for ext in ['pdf','png']:subprocess.run(['inkscape',str(f),'--export-dpi=480','--export-filename='+str(f.with_suffix('.'+ext))],check=True)
def ticks(x,y,vals): 
 for q in vals:txt(x(q),y,q,30,gray,400,'middle')
def grid(x1,x2,Y,vals):
 for q in vals:
  line(x1,Y(q),x2,Y(q),lt if q else '#79919c',2 if q else 3)
  txt(x1-16,Y(q)+10,str(q).replace('-','−'),29,gray,400,'end')
def dam(x,y,r,wet=True):
 # A small hydraulic gate at the start of a release schedule.
 s.append(f'<g transform="translate({x} {y}) scale({r})">')
 rec(0,0,208,136,'#e2f2f4',10);dot(47,32,17,'#f5b940','none')
 path([(0,73),(60,35),(92,62),(120,42),(208,103),(208,128),(0,128)],'#85aebb')
 path([(36,50),(60,35),(79,51),(60,47),(53,51),(49,47)],'#fff')
 path([(0,58),(44,76),(79,65),(165,94),(208,66),(208,132),(0,132)],'#58927c')
 for a,b in [(12,82),(28,84),(191,96),(179,97)]:path([(a-12,b),(a,b-39),(a+12,b)],'#256458')
 rec(0,87 if wet else 62,106,46 if wet else 71,'url(#water)');rec(0,125,208,9,'#78ccdb')
 path([(98,32),(133,32),(137,76),(159,132),(96,132),(98,32)],'#ffefd8',ink,3)
 path([(129,32),(136,83),(158,131),(134,131),(118,32)],'#abbac0',ink,2)
 rec(91,29,50,8,ink);rec(103,8,27,21,ink);rec(107,12,18,13,'#d4ebee')
 rec(108,103,22,27,ink,7)
 h=18 if wet else 7
 path([(110,128-h),(126,128-h),(155,121),(192,133),(110,133)],'#77cddd','#1d819b',2)
 line(114,127-h/2,151,126,'#fff',3)
 s.append('</g>')
def fig2():
 begin(889);title(3,44,'a','How quickly can releases rise?');title(721,44,'b','How much of the advantage was realised?')
 line(693,75,693,863)
 a=tab('Fig2a_release');b=tab('Fig2b_events')
 txt(12,101,'Folsom   •   25 December 2022 start',33,gray)
 dam(22,146,.87);dam(361,146,.87,False)
 txt(22,311,'Full forecast',34,teal,700);txt(361,311,'Persistence',34,orange,700)
 txt(24,366,'Daily release  (million m³)',30,gray)
 X=lambda t:132+(t-5)*92;Y=lambda q:752-4.31*q
 grid(82,635,Y,[0,20,40,60,80])
 line(82,Y(a.limit[0]),638,Y(a.limit[0]),ink,2.3,'10 7')
 for j,row in a.iterrows():
  for k,col in enumerate([teal,orange]):
   q=row['HS'[k]];x=X(row.day)+(-21 if k==0 else 21)
   rec(x-18,Y(q),36,752-Y(q),col,3)
  if j==0:line(X(5)+46,394,X(5)+46,756,gray,2,'7 6')
 ticks(X,797,range(5,11));txt(350,852,'Day of the window',32,gray,400,'middle')
 txt(735,101,'Capacity advantage  (million m³)',31,gray)
 rec(740,138,46,22,teal);txt(802,161,'Realised',31)
 rec(974,138,46,22,'#c5e2e2');txt(1034,161,'Gap to upper bound',31)
 X=lambda q:1038+1.62*q
 for q in [0,100,200,300]:
  line(X(q),217,X(q),845);txt(X(q),209,q,29,gray,400,'middle')
 for i,z in enumerate(b.itertuples()):
  y=256+77*i
  dt=pd.Timestamp(z.start).strftime('%d %b %y')
  txt(736,y+11,z.site,30,ink,700);txt(825,y+11,dt,29,gray)
  rec(X(0),y-16,X(z.ceiling)-X(0),32,'#c5e2e2',3);rec(X(0),y-16,X(z.gain)-X(0),32,teal,2)
  line(X(z.ceiling),y-22,X(z.ceiling),y+22,ink,3.5)
  txt(X(z.gain)+(-9 if z.gain>37 else 12),y+10,f'{z.gain:.1f}',28,'white' if z.gain>37 else ink,700,'end' if z.gain>37 else 'start')
 txt(733,854,'Vertical marks show the limit set on day 5.',30,gray)
 end(2)
def fig3():
 begin(954);title(2,43,'a','When did an early advantage emerge?');title(831,43,'b','What did each period contribute?')
 a=tab('Fig3_timing').query("season=='winter'")
 col=LinearSegmentedColormap.from_list('balance',[(0,orange),(.18,'#efae7a'),(3.2/11,'#fcf9ef'),(.48,'#92d1c9'),(.72,'#258e8b'),(1,'#12426a')],512)
 co=lambda v:to_hex(col((v+3.2)/11))
 txt(26,102,'Early contribution  (million m³)',31,gray)
 for j in range(180):rec(44+j*3.98,126,4.3,22,co(-3.2+11*j/180))
 for i in [-3,0,3,6]:txt(44+(i+3.2)*716/11,185,str(i).replace('-','−'),29,gray,400,'middle')
 X=lambda t:138+33.4*(t-1);Y=lambda t:240+33.4*(t-1)
 for z in a.itertuples():rec(X(z.end)-16.4,Y(z.cut)-16.4,32.8,32.8,co(z.early),2)
 for e in [1,5,10,15,19]:
  txt(X(e),897,e,30,gray,400,'middle');txt(100,Y(e)+10,e,30,gray,400,'end')
 for j in (-1,1):line(X(5)-16,Y(5)+j*17,X(19)+16,Y(5)+j*17,ink,3)
 for n in [5,10,19]:dot(X(n),Y(5),8,ink,'white',2)
 txt(128,649,'Each row fixes the last',30,gray);txt(128,689,'day of the early period.',30,gray)
 txt(128,752,'The outlined row',30,ink,700);txt(128,791,'ends it on day 5.',30,ink,700)
 s.append('<g transform="translate(36 535)rotate(-90)">');txt(0,0,'Last day of early period',32,gray,400,'middle');s.append('</g>')
 txt(432,942,'Last day evaluated',32,gray,400,'middle')
 legend(858,95,'Total gain',dark,0);legend(1217,95,'Days 1–5',teal,1);legend(858,155,'Day 6 onwards',orange,1)
 x=lambda v:922+42.1*(v-5);y=lambda v:646-64*v
 grid(913,1525,y,[-3,0,2,4,6]);txt(1193,196,'Mean gain  (million m³)',30,gray)
 v=a.query('cut==5')
 for key,c,k in [('total',dark,0),('late',orange,1),('early',teal,1)]:
  points=[(x(t),y(g)) for t,g in zip(v.end,v[key])]
  path(points,'none',c,6)
  for u,w in points:mark(u,w,c,k,9)
  z=v[key].iloc[-1];txt(1588,y(z)-19,f'{z:.2f}',32,c,700,'end')
 ticks(x,897,[5,7,10,13,16,19]);txt(1225,942,'Last day evaluated',32,gray,400,'middle')
 end(3)
def fig4():
 begin(836);title(3,42,'a','Which winters favoured full forecasts?');title(830,42,'b','How much did one date matter?')
 a=tab('Fig4a_winter');b=tab('Fig4b_date')
 legend(16,100,'Total gain',dark,0);legend(348,100,'First five days',teal,1)
 txt(15,165,'Winter',30,gray);txt(196,165,'Mean gain on day 19  (million m³)',31,gray)
 x=lambda q:309+25*q
 for q in [-4,0,4,8,12,16]:
  line(x(q),218,x(q),798,lt if q else gray,2.5)
  txt(x(q),207,str(q).replace('-','−'),29,gray,400,'middle')
 for j,z in enumerate(a.itertuples()):
  y=260+j*83;txt(12,y+10,f'{z.year}–{str(z.year+1)[-2:]}',31,ink,700)
  for k,(q,c) in enumerate([(z.total,dark),(z.early,teal)]):
   v=y+(-16 if k==0 else 16)
   line(x(0),v,x(q),v,c,6);mark(x(q),v,c,k,11)
   al='end' if q<0 or q>17 else 'start'
   txt(x(q)+(17 if al=='start' else -17),v+9,f'{q:.2f}'.replace('-','−'),27,c,700,al)
 line(812,80,812,813)
 txt(835,108,'Early contribution after omitting one date',31,gray)
 txt(835,153,'Mean for remaining windows  (million m³)',30,gray)
 X=lambda i:933+i*7.51;Y=lambda q:740-320*q
 grid(917,1570,Y,[0,.5,1,1.5]);m=b.early_sum.sum()/b.n.sum()
 line(917,Y(m),1570,Y(m),teal,3,'11 6')
 for i,z in enumerate(b.itertuples()):
  xx=X(i);yy=Y(z.omit_early);c=orange if z.omit_early<.8 else dark
  line(xx,Y(m),xx,yy,c,2.6);dot(xx,yy,6 if c==dark else 10,c,'white',1)
 txt(925,285,'All dates   1.24',31,teal,700)
 for i,lbl in [(38,'25 Dec 2022'),(69,'29 Jan 2025')]:
  yy=Y(b.omit_early[i]);txt(X(i)-20,yy+10,lbl,31,orange,700,'end')
  txt(X(i)+18,yy+10,f'{b.omit_early[i]:.2f}',31,orange,700)
 for j in [0,2,4,6]:txt(X(j*12+5.5),785,2019+j,29,gray,400,'middle')
 txt(1242,825,'Winter starting year',31,gray,400,'middle')
 end(4)
def fig5():
 begin(1055);title(2,42,'a','A storm forecast for both catchments');title(835,42,'b','Storage at Oroville during the storm')
 a=tab('Fig5a_inflow');b=tab('Fig5b_storage')
 txt(13,98,'Daily inflow relative to the release limit',31,gray)
 legend(8,147,'Forecast median',blue,0);legend(413,147,'Observed',ink,1)
 for k,(site,nm) in enumerate([('FOL','Folsom'),('ORO','Oroville')]):
  z=a.query('site==@site');X=lambda t:67+390*k+75*(t-4);Y=lambda q:528-q*73
  txt(X(6),212,nm,33,ink,700,'middle')
  grid(X(4),X(8),Y,[0,1,2,3,4])
  pts=lambda key:[(X(t),Y(q/bb)) for t,q,bb in zip(z.day,z[key],z.limit)]
  path(pts('p90')+pts('p10')[::-1],'#d4e3f5')
  line(X(4),Y(1),X(8),Y(1),orange,3.5,'9 6')
  for j,(key,c) in enumerate([('p50',blue),('observed',ink)]):
   v=pts(key);path(v,'none',c,5)
   for u,w in v:mark(u,w,c,j,9)
  ticks(X,570,[4,5,6,7,8])
 txt(396,614,'Day of the window',31,gray,400,'middle')
 line(807,75,807,620)
 txt(842,98,'Storage relative to the daily line  (million m³)',31,gray)
 legend(844,147,'Full forecast',teal,0);legend(1205,147,'Persistence',orange,1)
 X=lambda t:960+(t-1)*34;Y=lambda q:310-q*.37
 grid(958,1575,Y,[-600,-300,0,300])
 for k,c in enumerate([teal,orange]):
  z=b[b.model=='HS'[k]]
  v=[(X(t),Y(q-l)) for t,q,l in zip(z.end,z.storage,z.line)]
  path(v,'none',c,5)
  for u,w in v:mark(u,w,c,k,7)
 ticks(X,570,[1,5,8,12,16,19])
 txt(1260,614,'Day of the window',31,gray,400,'middle')
 line(0,643,1600,643)
 title(3,696,'c','Less water above the line, less water left in storage')
 a=tab('Fig5c_sites').query('rule=="residual" and season=="winter" and end==19')
 for i,(key,t) in enumerate([('peak','Reduction in peak excess'),('retained','Change in end storage')]):
  txt(485+i*710,760,t+'  (million m³)',31,gray,700,'middle')
  X=lambda q: (326 if i==0 else 1440)+q*39
  for q in ([-2,0,5,10] if not i else [-10,-5,0]):
   line(X(q),787,X(q),996,gray if not q else lt,2)
   txt(X(q),1031,str(q).replace('-','−'),29,gray,400,'middle')
  for j,(site,name) in enumerate([('FOL','Folsom'),('ORO','Oroville'),('SHA','Shasta')]):
   z=a[a.site==site].iloc[0];q=z[key];y=818+j*72
   if not i:txt(6,y+11,name,32,ink,700)
   c=teal if q>=0 else orange
   line(X(0),y,X(q),y,c,15);dot(X(q),y,10,c)
   txt(X(q)+(18 if q>=0 else -18),y+10,f'{q:+.2f}'.replace('-','−'),31,c,700,'start' if q>=0 else 'end')
 end(5)
if __name__=='__main__':
 sources()
 for f in [fig2,fig3,fig4,fig5]:f()

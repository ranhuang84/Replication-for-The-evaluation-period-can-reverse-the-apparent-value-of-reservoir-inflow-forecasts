"""Measured reservoir comparison. Draws a vector cross section for each storage deviation.
Run with Python 3 and Inkscape from this folder. All quantities in million m³."""
import csv,subprocess,math,random
from pathlib import Path
from html import escape
def read(f):
 with open('source_data/'+f+'.csv') as fp:return list(csv.DictReader(fp))
daily=read('Fig1ab_water_balance');caps=read('Fig1c_capacity')
s=[]
def emit(t):s.append(t)
ink='#14364b';grey='#3d6073';teal='#00786e';orange='#b6441f'
def group(x,y,k=1):emit(f'<g transform="translate({x} {y}) scale({k})">')
def end():emit('</g>')
def path(d,fill='none',st='none',w=2,ex=''):emit(f'<path d="{d}" fill="{fill}" stroke="{st}" stroke-width="{w}" {ex}/>')
def rect(x,y,w,h,fill,st='none',sw=1,r=0):emit(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>')
def dot(x,y,r,c,st='none',sw=1):emit(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{st}" stroke-width="{sw}"/>')
def line(x,y,u,v,st=ink,w=2,ex=''):path(f'M{x},{y}L{u},{v}','none',st,w,ex)
def txt(x,y,t,size=31,c=ink,weight=400,align='start'):
 emit(f'<text x="{x}" y="{y}" font-family="Liberation Sans, Arial, sans-serif" font-size="{size}" fill="{c}" font-weight="{weight}" text-anchor="{align}">{escape(t)}</text>')
def pine(x,y,z,c):
 group(x,y,z);path('M-2,0 L0,-68 3,0Z','#614d3c')
 path('M0,-81 l-13,26 6,-2 -13,23 9,-3 -15,26 19,-4 7,3 23,2 -13,-26 8,2 -12,-23 7,2Z',c,'#22535b',1.1)
 path('M0,-79 L0,-13 23,-10 10,-36 18,-34 6,-57 13,-55Z','#174455','none',1,'opacity=".42"');end()
def cloud(x,y,z,f):
 group(x,y,z);path('M0,0 C-3,-10 6,-21 22,-18 C24,-45 69,-52 78,-21 C96,-27 104,-16 106,-12 Q124,-12 128,0Z',f);end()
def scene(x,y,d,arm):
 group(x,y);rng=random.Random(25)
 wet=d==8
 val=float(daily[d-1][arm+'_deviation']);level=167-.79*val
 emit('<g clip-path="url(#frame)">')
 rect(0,0,744,280,'url(#wet)' if wet else 'url(#sky)')
 if not wet:
  dot(136,54,28,'#f9bd51');cloud(34,82,.78,'#fffef8');cloud(460,49,.64,'#ffffff')
 else:
  cloud(5,52,1.06,'#8aaebe');cloud(79,45,.94,'#6d94aa');cloud(406,35,.76,'#96b9c7');cloud(460,45,1.0,'#759bad')
  for i in range(42):
   a=rng.choice([15,425])+rng.randrange(0,138);b=rng.randrange(50,121)
   line(a,b,a-5,b+11,'#5587a4',2.2)
 path('M0,115 L67,93 105,106 197,41 235,69 265,65 338,122 394,98 475,62 580,117 655,90 744,120 V220 H0Z','#a4c5d0')
 path('M128,90L197,41 235,69 265,65 322,109 265,78 240,99 217,74 185,86 194,63Z','#f3fbfc')
 path('M194,63L185,86 217,74 240,99 265,78 304,133 180,134 167,119Z','#78a1b5')
 path('M383,104 L475,62 534,93 483,80 464,88 444,83Z','#e9f3f6')
 path('M0,104 Q84,67 174,117 T350,131 Q459,78 566,115 T744,98 V205H0Z','#6c9f9c')
 path('M0,88 Q85,113 161,147 Q244,176 404,129 T665,119 L744,108 V244 H0Z','#4c8882')
 for i in range(78):
  a=i*10; b=152+17*math.sin((a-90)*.012)
  path(f'M{a-8},{b+5}l8,-{rng.randint(14,31)} 10,31Z','#39746b')
 path('M0,118 Q150,136 260,155 T476,141 T744,138 L744,260 H0Z','#306661')
 # Reservoir bed and adjacent hills
 path('M0,67 Q42,71 79,109 T145,152 L198,218 260,251 551,251 618,206 744,214 V284 H0Z','#ccaa79',ink,2)
 path('M0,102L82,152 130,218 210,255 296,270 350,283H0Z','#ae8560')
 path('M0,76 L60,95 124,148 176,207 208,242 151,209 100,152 0,118Z','#a0ae64')
 path('M0,123 L91,157 137,217 199,251 168,244 117,226 76,178 0,144Z','#d5b785')
 for a,b,z in [(12,109,1.1),(48,112,.94),(89,136,.73),(119,157,.58),(63,132,1.21),(24,133,.85),(143,178,.46),(697,206,.88),(721,209,1.4),(740,211,1.13)]:
  pine(a,b,z,rng.choice(['#4a9274','#5a9d79','#297262']))
 # The surface position is an affine encoding of volume, not elevation.
 emit('<g clip-path="url(#pool)">');path('M65 132 Q300 172 554 138 V266 H65Z','#d1b588')
 rect(0,level,581,275-level,'url(#water)')
 rect(0,level,581,4,'#117797');rect(0,level+4,581,4,'#b6f0ef')
 for j in range(37):
  a=rng.randint(78,524);b=level+10+rng.random()*(260-level-10)
  line(a,b,a+rng.randint(6,46),b,'#a3e4eb',rng.choice([1.8,2.6]),'opacity=".74"')
 end()
 # Masonry buttresses, maintenance access and a gated conduit
 path('M554,63 H609 L619,110 663,214 688,242 V258H544Z','#e8e4d8',ink,3)
 path('M592,64 L609,65 619,110 663,214 688,242 V258H621L596,146Z','#a9b9bc',ink,2)
 path('M568,67 L577,65 572,229 561,244Z','#c6ced0')
 for b in [114,157,197]:
  line(555,b,594+(b-98)*.12,b,'#b3b9b3',1.5)
 for a in range(547,621,12):line(a,62,a,48,ink,1.9)
 line(547,48,620,48,ink,2);rect(541,59,84,8,'#859ca2',ink,2.6)
 rect(562,23,43,36,'#fffff6',ink,2.6);rect(592,24,13,35,'#cddad8',ink,1.4)
 for a in [567,580,595]:rect(a,30,8,12,'#6c9ba9',ink,1.5)
 path('M554,24L566,13H599L613,24Z','#ec8e39',ink,2.8)
 line(576,13,576,1,ink,2);path('M576,2 l19,3 -19,4Z','#d66c29')
 rect(547,229,111,19,'#234959',ink,2.5);rect(548,233,112,11,'#5ec1d8')
 path('M654,231 Q677,231 702,248 L749,248 V266 H676 L653,243Z','#36a1bb',ink,2)
 path('M655,234Q677,236 702,252 T749,253','none','#c7f4f2',4)
 path('M0,265L103,254 149,258 211,266 482,265 539,251 616,251 646,267 746,265 V285H0Z','#bda382',ink,2)
 for a,b in [(45,247),(80,231),(102,244),(128,251),(501,262),(529,255),(140,261)]:
  path(f'M{a},{b} l12,-11 15,1 12,12 -28,1Z','#998570','#705d4b',1.6)
 for a in (660,691,722):line(a,262,a+24,262,'#d0ffff',2)
 # Reference line and a direct callout for the signed departure
 line(175,167,542,167,'#ffffff',5,'opacity=".8"')
 line(175,167,542,167,ink,2.8,'stroke-dasharray="12 8"')
 anchor=350;yy=max(36,min(level,167)-32)
 line(anchor,yy+17,anchor,level,ink,2.5)
 dot(anchor,level,5,ink,'white',2)
 rect(anchor-77,yy-27,154,48,'#ffffff',ink,1.7,12)
 txt(anchor,yy+9,('%+.1f'%val).replace('-','−'),37,ink,700,'middle')
 end();end()
def head(ch,y,label):
 txt(0,y,ch,43,ink,700);txt(50,y,label,38,ink,700)
emit('''<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="132.75mm" viewBox="0 0 1600 1180" stroke-linejoin="round" stroke-linecap="round">
<rect width="1600" height="1180" fill="white"/><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#dff1f7"/><stop offset=".56" stop-color="#fff9eb"/></linearGradient>
<linearGradient id="wet" x2="0" y2="1"><stop stop-color="#dbe6ef"/><stop offset=".5" stop-color="#f6fbff"/></linearGradient>
<linearGradient id="water" x2="0" y2="1"><stop stop-color="#61cad8"/><stop offset="1" stop-color="#2281aa"/></linearGradient>
<clipPath id="frame"><rect width="744" height="280" rx="15"/></clipPath><clipPath id="pool"><path d="M0,67 Q42,71 79,109 T145,152 L198,218 248,266 H568V0H0Z"/></clipPath>
</defs>''')
head('a',43,'Day 5   |   One operator makes room')
line(1172,31,1242,31,ink,3,'stroke-dasharray="12 8"')
txt(1260,42,'Starting storage',33,ink)
for x,t,c in [(49,'Full forecast',teal),(826,'Persistence',orange)]:
 txt(x+372,99,t,38,c,700,'middle')
scene(49,119,5,'H');scene(826,119,5,'S')
line(0,430,1598,430,'#afc5cf',2)
gain=sum(float(x['inflow'])-float(x['limit']) for x in daily[5:])
head('b',485,'Day 8   |   Both must store another %.1f million m³'%gain)
scene(49,517,8,'H');scene(826,517,8,'S')
line(0,828,1598,828,'#afc5cf',2)
head('c',886,'Which strategy needs less capacity?')
txt(1570,886,'All volumes in million m³',32,grey,400,'end')
for x,row in zip([49,826],[caps[0],caps[-1]]):
 txt(x,951,'Through day '+row['end'],36,ink,700)
 for j,(arm,color,name) in enumerate([('H',teal,'Full forecast'),('S',orange,'Persistence')]):
  a=float(row['M'+arm]);y=1023+j*82
  txt(x,y+9,name,32,color,700)
  rect(x+215,y-24,1.8*a,43,color)
  txt(x+215+1.8*a+15,y+11,'%.1f'%a,38,color,700)
endpath=Path('figs');endpath.mkdir(exist_ok=True)
emit('</svg>');p=endpath/'Fig1.svg';p.write_text('\n'.join(s))
for suffix in ['pdf','png']:
 subprocess.run(['inkscape',str(p),'--export-dpi=500','--export-filename='+str(p.with_suffix('.'+suffix))],check=True)

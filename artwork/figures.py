from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as p
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np,pandas as pd
from fractions import Fraction as F
from matplotlib.ticker import PercentFormatter
from matplotlib import font_manager
font_manager.fontManager.addfont('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf') if Path('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf').exists() else None
mpl.rcParams.update({'font.family':'Liberation Sans','font.size':8.5,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#90a1af','axes.labelcolor':'#20394c','text.color':'#152e3e','xtick.color':'#324758','ytick.color':'#324758','axes.linewidth':.6,'xtick.major.size':2.4,'ytick.major.size':2.4,'xtick.major.width':.5,'ytick.major.width':.5,'pdf.fonttype':42,'svg.fonttype':'none','axes.labelpad':3.5,'legend.frameon':False,'legend.fontsize':8,'axes.unicode_minus':True,'lines.solid_capstyle':'round'})
navy='#173959';teal='#007974';red='#ba4627';blue='#38599b';gray='#60758b';pale='#dce9ed';M='Million m³'
def read(k):return pd.read_csv('data/'+k+'.csv')
def head(ax,c,label,dy=.04):
 ax.text(-.01,1+dy,c,transform=ax.transAxes,weight='bold',fontsize=11,va='bottom')
 ax.text(.057 if ax.get_position().width<.53 else .035,1+dy,label,transform=ax.transAxes,weight='bold',fontsize=9,va='bottom')
def grid(ax,axis='y'):
 ax.set_axisbelow(True);ax.grid(axis=axis,color='#dce4e7',lw=.55)
def finish(fig,k):
 for ext in ['png','svg','pdf']:
    fig.savefig('figs/'+k+'.'+ext,dpi=500,bbox_inches='tight',pad_inches=.06,facecolor='white')
 p.close(fig)
def leg(k,col,m='o',ls='-'):return Line2D([0],[0],ls=ls,color=col,marker=m,ms=4,label=k,lw=1.6)
def zero(ax):ax.axhline(0,color='#596877',lw=.7,ls=(0,(3,2)),zorder=1)
def source(x,name):
 Path('source_data').mkdir(exist_ok=True);x.to_csv('source_data/'+name+'.csv',index=False)
S=read('summary9');W=read('paired9');L=read('loo9');K=[5,6,8,12,19];t=np.array(K)
def one():
    releases=read('daily').query("site=='SHA' and start=='2025-12-30' and plan=='M'")
    scores=W.query("site=='SHA' and start=='2025-12-30' and end<=8").sort_values('end')
    data=read('SHA').query("SENSOR_NUMBER==76").set_index('DATE TIME')
    dates=pd.date_range('2025-12-30',periods=8)
    inflows=data.loc[dates.strftime('%Y%m%d 0000')].VALUE.astype(float).to_numpy()*.0024465755455488
    limit=releases.b.iloc[0]
    assert (inflows[5:]>limit).all()
    series=pd.DataFrame(dict(date=dates,day=np.arange(1,9),inflow=inflows,limit=limit))
    palette=[('H',teal,'o','Full forecast'),('S',red,'s','Persistence')]
    f=p.figure(figsize=(7.10,5.03))
    a=f.add_axes([.105,.645,.855,.262])
    b=f.add_axes([.105,.14,.485,.342])
    c=f.add_axes([.727,.14,.25,.342])
    shade='#f3ede2'
    a.axvspan(5.5,8.5,color=shade,zorder=-3)
    a.bar(series.day,inflows,color='#afcbdd',width=.69)
    a.hlines(limit,5.53,8.48,color=navy,lw=1.4,ls='--')
    a.text(7,77,'Daily release limit',color=navy,ha='center',fontsize=8,weight='bold',bbox=dict(facecolor=shade,edgecolor='none',pad=1))
    a.text(7,151,'After the five decisions',ha='center',fontsize=8.3,weight='bold',color='#65512e')
    a.set(xticks=series.day,xticklabels=['30 Dec','31 Dec','1 Jan','2 Jan','3 Jan','4 Jan','5 Jan','6 Jan'],xlim=(.5,8.5),ylim=(0,170),yticks=[0,40,80,120,160],ylabel='Daily volume (million m³)')
    head(a,'a','Water entering and leaving Shasta Reservoir',.08)
    head(b,'b','Change in storage from the half-full start',.065)
    head(c,'c','Capacity required',.065)
    grid(a);grid(b);grid(c)
    b.axvspan(5,8.5,color=shade,zorder=-3)
    b.axhline(0,color=gray,ls=':',lw=1)
    b.set(xlim=(-.18,8.43),ylim=(-130,151),xticks=range(9),xlabel='Day',ylabel='Change (million m³)',yticks=[-100,-50,0,50,100,150])
    c.set(xlim=(-.6,1.6),ylim=(0,255),yticks=[0,50,100,150,200,250],xticks=[0,1],xticklabels=['Day 5','Day 8'],ylabel='Capacity (million m³)')
    for index,(model,col,marker,label) in enumerate(palette):
        v=releases[releases.model==model].sort_values('j')
        assert np.allclose(inflows[:5],v.q) and v.r.iloc[-1]+.2*limit>=limit
        r=np.r_[v.r,np.full(3,limit)]
        net=np.r_[0,np.cumsum(inflows-r)]
        score=2*np.maximum.accumulate(abs(net))
        assert np.allclose(score[[5,6,8]],scores['M'+model])
        series[model+'_outflow']=r
        series[model+'_deviation']=net[1:]
        a.plot(v.j,v.r,lw=1.85,marker=marker,ms=4.3,color=col)
        b.plot(range(6),net[:6],color=col,lw=1.75,marker=marker,ms=4.1)
        b.plot(range(5,9),net[5:],color=col,lw=1.65,ls=(0,(3,2)),marker=marker,ms=4.1,mfc='white')
        b.text(7.92,net[-1]+11,f'{net[-1]:+.1f}',color=col,weight='bold',ha='right',fontsize=8)
        xx=np.arange(2)+(index-.5)*.418
        yy=score[[5,8]]
        c.bar(xx,yy,width=.37,color=col)
        for x,y in zip(xx,yy):c.text(x,y+5,f'{y:.1f}',ha='center',color=col,fontsize=7.5,weight='bold')
    b.text(3.95,-117,'−92.8',ha='center',weight='bold',color=teal,fontsize=8)
    a.legend(handles=[Patch(facecolor='#afcbdd',label='Recorded inflow'),leg('Full forecast',teal),leg('Persistence',red,'s')],loc='upper left',ncol=3,fontsize=8,handlelength=1.33,columnspacing=1.05,borderpad=.05,handletextpad=.47)
    source(series,'Fig1ab_water_balance')
    source(scores[['end','MH','MS']],'Fig1c_capacity')
    finish(f,'FigS3')

def four():
    contributions=read('calendar_influence').query("season=='winter' and metric=='M'").sort_values('contribution',ascending=False)
    sites=S.query("sample=='common' and season=='winter' and site!='all'")
    mean=S.query("sample=='common' and season=='winter' and site=='all'").set_index('end')
    pairs=read('calendar_pairs')
    assert len(pairs)==3486
    source(contributions,'FigS5a_dates');source(pairs,'FigS5b_paired_omissions');source(sites,'FigS5c_sites')
    f=p.figure(figsize=(7.1,4.13))
    a=f.add_axes([.095,.62,.884,.29])
    b=f.add_axes([.095,.112,.35,.305])
    c=f.add_axes([.598,.112,.375,.305])
    top=contributions.contribution.to_numpy()
    cumulative=np.r_[0,np.cumsum(top)/top.sum()]
    a.plot(range(85),cumulative,lw=1.85,color=navy)
    a.scatter([3],[cumulative[3]],color=teal,edgecolor='white',lw=.7,s=38,zorder=5)
    a.annotate('72% from three dates',xy=(3,cumulative[3]),xytext=(15,.41),fontsize=9,weight='bold',color=teal,arrowprops=dict(arrowstyle='->',color=teal,lw=.9))
    a.set(xticks=[0,10,20,30,40,50,60,70,84],xlim=(-.5,85),ylim=(-.04,1.14),yticks=[0,.25,.50,.75,1],xlabel='Number of start dates included, largest contributions first',ylabel='Cumulative share')
    a.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    grid(a);a.axhline(1,ls=':',lw=.9,color=gray)
    head(a,'a','Which dates account for the change in mean forecast gain from day 5 to day 19?',.07)
    head(b,'b','Omitting any two start dates',.09)
    head(c,'c','Forecast gain at each reservoir',.09)
    for ax in (b,c):
        grid(ax);zero(ax)
        ax.set_ylabel('Gain (million m³)');ax.set_xlabel('Last day evaluated')
    for j,k in enumerate([5,8,19]):
        y=pairs['day'+str(k)]
        lo,hi=y.min(),y.max();j=k
        b.vlines(j,lo,hi,color=navy,lw=1.8)
        b.scatter([j,j],[lo,hi],marker='_',s=64,color=navy)
        b.scatter(j,mean.at[k,'M'],s=32,color=teal,edgecolor='white',lw=.7,zorder=4)
        b.text(j+.52,lo-.21,f'{lo:.2f}'.replace('-','−'),ha='left',va='center',fontsize=7.5,color=navy)
    b.set(xlim=(4,22.2),ylim=(-4.35,3.1),xticks=[5,8,19],xticklabels=[5,8,19],yticks=[-4,-2,0,2])
    for s,m,col,l in [('FOL','D',red,'Folsom'),('SHA','s',blue,'Shasta'),('ORO','o',teal,'Oroville')]:
        g=sites[sites.site==s];c.plot(t,g.M,color=col,lw=1.5,marker=m,ms=3.9)
        c.text(19.55,g.M.iloc[-1],l,va='center',color=col,weight='bold',fontsize=7.8)
    c.set(xticks=t,xticklabels=K,xlim=(3.9,25.3),ylim=(-5.2,5.4),yticks=[-4,-2,0,2,4])
    finish(f,'FigS5')
def two():
 h=read('primary').query('improved').copy()
 h['decision']=np.where(h.same,'Same midpoint',np.where(h.overlap,'Overlap, different midpoint','Disjoint'))
 assert (h.overlap|~h.same).all()
 A=pd.crosstab(h.season,h.decision).loc[['winter','spring']]
 g=read('exact').query("mode=='HEFS'").copy()
 g['pass5']=g.radius.map(lambda v:F(v)>=F(1,20))
 B=g.groupby(['season','delta']).pass5.sum().unstack().loc[['winter','spring']]
 source(A.reset_index(),'FigS4a_decisions');source(B.reset_index(),'FigS4b_threshold')
 f,(a,b)=p.subplots(1,2,figsize=(7.08,3.31),gridspec_kw={'width_ratios':[.91,1.19]});f.subplots_adjust(wspace=.38,left=.08,right=.989,bottom=.19,top=.74)
 for x in [a,b]:x.set_ylim(0,1.075);grid(x);x.yaxis.set_major_formatter(PercentFormatter(1))
 d=np.zeros(2)
 for k,col,tx in [('Same midpoint',teal,'white'),('Overlap, different midpoint','#b4d0da',navy),('Disjoint',red,'white')]:
    y=A[k].to_numpy()/A.sum(axis=1).to_numpy()
    a.bar([0,1],y,width=.71,bottom=d,label=k,color=col)
    for j in range(2):a.text(j,d[j]+y[j]/2,str(A[k].iloc[j]),va='center',ha='center',weight='bold',color=tx)
    d+=y
 a.set_xticks([0,1],['Winter\n174 improved','Spring\n119 improved']);a.set_ylabel('Share of improved forecasts')
 a.legend(bbox_to_anchor=(0,1.01),loc='lower left',borderaxespad=0,borderpad=.04,labelspacing=.16,handlelength=1.2)
 head(a,'a','When the forecast score improves',.24)
 for i,(c,nn) in enumerate([(teal,249),(blue,216)]):
    x=np.arange(4)+(i-.5)*.397;y=B.iloc[i].values
    b.bar(x,y/nn,width=.373,color=c,label=['Winter (249)','Spring (216)'][i])
    for xx,yy in zip(x,y):b.text(xx,yy/nn+.013,str(yy),ha='center',fontsize=7.6,color=c,weight='bold')
 b.set_xticks(range(4),['0','0.001b','0.01b','0.05b']);b.set_xlabel('Tolerance around the midpoint');b.set_ylabel('Share retaining an optimum')
 b.legend(loc='lower center',bbox_to_anchor=(.5,1.025),ncol=2,handlelength=1.2,columnspacing=1.2)
 head(b,'b','Stability at mixture weight ε = 0.05',.24)
 finish(f,'FigS4')
def three():
 g=S.query("sample=='common' and site=='all' and season=='winter'")
 h=L.query("sample=='common' and season=='winter'");source(g,'FigS2_means');source(h,'FigS2_omit_winter')
 f,(a,b)=p.subplots(1,2,figsize=(7.08,2.96));f.subplots_adjust(wspace=.34,left=.087,right=.985,bottom=.2,top=.83)
 for ax in (a,b):
    grid(ax);zero(ax);ax.set(xticks=t,xticklabels=K,xlabel='Last day evaluated',xlim=(4.15,19.7))
 for k,c,m,lab,j in [('M',navy,'o','Rolling plan',-.07),('D','#966630','s','Fixed end date',.07)]:
    u=h.groupby('end')[k].agg(['min','max']);y=g[k].to_numpy()
    a.plot(t+j,y,color=c,marker=m,lw=1.5,ms=4,zorder=3,label=lab)
    a.vlines(t+j,u['min'],u['max'],lw=1.15,color=c)
    for w in ['min','max']:a.scatter(t+j,u[w],c=c,marker='_',s=29,lw=1.05,zorder=4)
 a.legend(loc='lower right',borderpad=.25);a.set(ylim=(-4,3));a.set_ylabel('Gain (million m³)')
 head(a,'a','Forecast gain across 243 winter windows',.06)
 for k,c,m,lab in [('dH',teal,'o','Full forecast'),('dS',red,'s','Persistence')]:
    b.plot(t,g[k],color=c,lw=1.7,ms=4.3,marker=m,label=lab)
 head(b,'b','Change in capacity under rolling plans',.06);b.set_ylabel('Rolling − fixed (million m³)');b.set(ylim=(-2.55,3.18));b.legend(loc='upper right',borderpad=.12)
 finish(f,'FigS2')
def context():
 v=read('folsom');v.day=pd.to_datetime(v.day)
 v['index']=[(d-pd.Timestamp(y,12 if j=='winter' else 3,15)).days+1 for d,y,j in zip(v.day,v.year,v.season)]
 assert v['index'].min()==1 and v['index'].max()==60
 f,axes=p.subplots(1,2,figsize=(7.08,3.04),sharey=True);f.subplots_adjust(left=.104,right=.98,wspace=.1,bottom=.18,top=.78)
 for j,(ax,s) in enumerate(zip(axes,['winter','spring'])):
    z=v[v.season==s];grid(ax)
    for k,c,l in [('S',teal,'Recorded storage'),('TOC',red,'Top of conservation')]:
        h=z.groupby('index')[k].agg(['min','max','median','count'])
        h[['min','max','median']]*=.00123348183754752
        source(h.reset_index(),'FigS1_'+s+'_'+k)
        ax.fill_between(h.index,h['min'].values,h['max'].values,color=c,alpha=.13,lw=0);ax.plot(h.index,h['median'],color=c,lw=1.45,label=l,ls='-' if k=='S' else '--')
    ax.set(xlim=(1,60),xticks=[1,15,30,45,60],xlabel='Day of season')
    head(ax,'ab'[j],['Winter from 15 December','Spring from 15 March'][j],.055)
 axes[0].set_ylabel('Volume (million m³)');axes[0].legend(loc='upper center',bbox_to_anchor=(1.05,1.45),ncol=2)
 finish(f,'FigS1')

def readext(k):
 return pd.read_csv(Path('../extension')/(k+'.csv'))
def continued():
 z=readext('cross_means').query("season=='winter'").copy()
 q=readext('daily_opt').query("season=='winter'").groupby(['end','model']).C.mean().unstack()
 z['perfect']=(q.S-q.H).values
 source(z,'Fig3_replay')
 return
if __name__=='__main__':
 Path('figs').mkdir(exist_ok=True)
 one();two();three();four();context();continued()
 import sys,subprocess
 subprocess.run([sys.executable,'shasta.py'],check=True)
 subprocess.run([sys.executable,'panels.py'],check=True)

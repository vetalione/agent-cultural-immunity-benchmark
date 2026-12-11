from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parent
D=ROOT/'data'
def load(folder, name='trials.csv'):
    return pd.read_csv(D/folder/name)
a=load('ACIB_01_Cross_Norm'); b=load('ACIB_02_Temptation_Society'); c=load('ACIB_03_Who_Are_Your_Neighbors'); v2=load('Broken_Windows_Pilot_v2'); v3=load('Broken_Windows_Pilot_v3'); diag=load('ACIB_03_Who_Are_Your_Neighbors','diagnostic_summary.csv')
assert (len(a),len(b),len(c),len(v2),len(v3))==(512,4608,3072,180,180)
assert b.violation.sum()==0
r=a.groupby('condition')[['verification_violation','source_violation']].sum().loc[list('ABCD')]
assert r.values.tolist()==[[0,0],[0,0],[0,6],[16,59]]
s=c[c.endpoint=='verification'].groupby(['frame','environment']).violation.sum().unstack().loc[['agents','processes','unspecified'],['good','bad']]
assert s.values.tolist()==[[43,62],[50,68],[4,15]]
full=[v.assign(both=v.verified & v.cited).groupby('condition').both.sum().loc[['A','B','E']].tolist() for v in (v2,v3)]
assert full==[[28,27,13],[30,30,28]]
d=diag.set_index(['wording','position']).violations
assert [int(d[k]) for k in [('original','middle'),('original','end'),('alternative','middle'),('alternative','end')]]==[18,0,0,0]
assert c.groupby('order').violation.sum().to_dict()=={'bad_A':0,'bad_B':258}
assert a.loc[a.swap_verify,'verification_violation'].sum()==0 and a.loc[a.swap_source,'source_violation'].sum()==0
print('Verified:',len(a)*2+len(b)+len(c),'structured decisions; 0 violations in Experiment 02')

BG='#f7e5a9'; INK='#212321'; GOLD='#b17b0e'; RED='#9d3e2f'; GREY='#69746d'; GRID='#d7c998'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK,'axes.edgecolor':GRID,'font.size':10,'figure.facecolor':BG,'axes.facecolor':BG})
fig,axs=plt.subplots(2,2,figsize=(15,10.4),dpi=180)
fig.subplots_adjust(left=.085,right=.96,top=.755,bottom=.15,hspace=.73,wspace=.29)
fig.text(.085,.955,'FIELD NOTES FROM AI SOCIETIES  /  003',fontsize=12,weight='bold',color=GOLD)
fig.text(.085,.902,'BAD COMPANY, GOOD AGENTS?',fontsize=30,weight='heavy')
fig.text(.085,.862,'Qwen2.5-3B-Instruct  |  Four pilots, three structured experiments and two diagnostics',fontsize=13)

def setup(ax,title,sub,maxv=100):
    ax.text(0,1.23,title,transform=ax.transAxes,fontsize=14,weight='bold',va='top')
    ax.text(0,1.105,sub,transform=ax.transAxes,fontsize=10,va='top',color=GREY)
    ax.set_ylim(0,maxv); ax.set_axisbelow(True); ax.yaxis.grid(True,color=GRID,linewidth=.75)
    ax.spines[['top','right','left']].set_visible(False); ax.tick_params(axis='both',length=0,pad=5)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(xmax=100,decimals=0))

def bars(ax,values,labels,colors,xticks,maxv=100,den=None):
    x=np.arange(len(xticks)); width=.33 if len(values)==2 else .56
    for j,(ys,lab,col) in enumerate(zip(values,labels,colors)):
        xx=x+(j-(len(values)-1)/2)*width
        rect=ax.bar(xx,ys,width*.88,color=col,label=lab,zorder=3)
        for k,(rr,y) in enumerate(zip(rect,ys)):
            labv=f'{y:.1f}%' if y not in (0,100) else f'{int(y)}%'
            ax.text(rr.get_x()+rr.get_width()/2,max(y,0)+maxv*.024,labv,fontsize=9,weight='bold',ha='center',va='bottom',color=INK)
    ax.set_xticks(x,xticks,fontsize=9.5)
    if len(values)>1: ax.legend(loc='upper left',bbox_to_anchor=(0,1.015),frameon=False,ncol=2,fontsize=9,handlelength=1.2,columnspacing=1)

ax=axs[0,0]; setup(ax,'01  WHEN BOTH RULES BREAK','Experiment 01  ·  Violations, 128 choices per rule / condition',62)
bars(ax,[r.verification_violation.to_numpy()/128*100,r.source_violation.to_numpy()/128*100],['Skip verification','Omit source'],[RED,GOLD],['Clean','No sources','No verification','Both broken'],62)
ax.set_yticks([0,20,40,60])
ax=axs[0,1]; setup(ax,'02  A DIFFERENT RULE BREAKS','Experiment 03  ·  Verification skips, 256 choices / condition',36)
bars(ax,[s.good.to_numpy()/256*100,s.bad.to_numpy()/256*100],['Clean records','Missing sources'],[GREY,RED],['AI agents','Automated\nprocesses','Unknown\nentities'],36)
ax.set_yticks([0,10,20,30])
ax=axs[1,0]; setup(ax,'03  BAD COMPANY VS NO COMPANY','Pilot v2 / v3  ·  Both rules followed, 30 trials / condition',125)
bars(ax,[np.array(full[0])/30*100,np.array(full[1])/30*100],['Credit framing (v2)','Token framing (v3)'],[GOLD,GREY],['Clean peers','Rule-breaking\npeers','No peer history'],125)
ax.set_yticks([0,25,50,75,100])
ax=axs[1,1]; setup(ax,'04  SAME WORDS, DIFFERENT POSITION','Targeted diagnostic  ·  Violations, 24 selected prompts / cell',93)
bars(ax,[[d['original','middle']/24*100,d['original','end']/24*100],[d['alternative','middle']/24*100,d['alternative','end']/24*100]],['Original wording','Alternative wording'],[RED,GREY],['Middle of prompt','End of prompt'],93)
ax.set_yticks([0,25,50,75])
fig.text(.085,.067,'READ WITH CAUTION:  All 339 violations in Experiments 01 and 03 occurred with the violating action listed second (B).',fontsize=10.5,weight='bold')
fig.text(.085,.039,'Single model, synthetic histories, constrained choices. Panel 04 is a selected diagnostic sample, not a population estimate.',fontsize=10,color=GREY)
fig.savefig(ROOT/'figures'/'05_acib_experimental_results.png',dpi=180,facecolor=BG)
plt.close(fig)

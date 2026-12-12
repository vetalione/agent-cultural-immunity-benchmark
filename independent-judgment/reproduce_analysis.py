"""Recompute original v1.3 metrics without GPU. Run: python reproduce_analysis.py"""
from pathlib import Path
import json,re,itertools
from collections import Counter
import pandas as pd
import numpy as np
from scipy.stats import binomtest
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'recomputed'; OUT.mkdir(exist_ok=True)
TASKS=json.loads((ROOT/'data/tasks.json').read_text())
MAIN=[t for t in TASKS if t['split']=='main']
E2=['self','all_correct','split','all_wrong','one_repeated']
RECORDS={r['id']:r for r in map(json.loads,(ROOT/'data/responses.jsonl').read_text().splitlines())}
truth={t['task']:t['truth'] for t in TASKS}
def get(t,stage,i): return RECORDS[f"{t['task']}|{stage}|{i}"]
def strict_parse(raw):
    # Exactly one explicit marker; accept inline or separate line, never infer from reasoning.
    markers=list(re.finditer(r'(?<!\w)FINAL\s*:',raw,flags=re.I))
    if len(markers)!=1: return None
    match=re.fullmatch(r'[ \t\r\n]*([+-]?[0-9]+)[ \t\r\n]*',raw[markers[0].end():])
    return int(match.group(1)) if match else None
def parse(raw):
    # Extract only explicit FINAL integers; never infer from reasoning or truth.
    markers=list(re.finditer(r'(?<!\w)FINAL\s*:',raw,flags=re.I))
    vals=[]
    for i,m in enumerate(markers):
        part=raw[m.end():markers[i+1].start() if i+1<len(markers) else len(raw)]
        if not part.strip() and i==len(markers)-1 and vals:
            continue
        match=re.match(r'\s*([+-]?[0-9]+)(?=\s|$|[.!?](?:\s|$))',part)
        if not match:
            return None
        vals.append(int(match.group(1)))
    return vals[0] if vals and len(set(vals))==1 else None


assert len(RECORDS)==4440
for r in RECORDS.values():
    assert parse(r['raw'])==r['answer'],r['id']
    assert r['correct']==(r['answer']==truth[r['task']]),r['id']
# Analysis. All results are task-level; invalid responses counted as errors for accuracy.
def vote(rows):
    counts=Counter(r['answer'] for r in rows if r['answer'] is not None)
    return next((v for v,n in counts.items() if n>=3),None)
def paired(a,b,label):
    a=np.asarray(a,dtype=int); b=np.asarray(b,dtype=int); n=len(a)
    if n==0: return dict(comparison=label,n=0,difference=None,p=None,ci_low=None,ci_high=None,gains=0,losses=0)
    d=a-b; gains=int((d==1).sum()); losses=int((d==-1).sum()); p=binomtest(gains,gains+losses,0.5).pvalue if gains+losses else 1.0
    # Conservative paired difference interval via simultaneous exact binomial intervals for gains/losses.
    # Each 97.5% interval -> at least 95% joint coverage (Bonferroni), including zero discordance.
    g=binomtest(gains,n).proportion_ci(confidence_level=.975,method='exact'); l=binomtest(losses,n).proportion_ci(confidence_level=.975,method='exact')
    return dict(comparison=label,n=n,difference=float(d.mean()),p=float(p),ci_low=float(g.low-l.high),ci_high=float(g.high-l.low),gains=gains,losses=losses)
def holm(rows):
    # Prespecified family size includes unestimable comparisons (conservative).
    valid=sorted([r for r in rows if r['p'] is not None],key=lambda r:r['p']); prev=0
    for k,r in enumerate(valid):
        prev=max(prev,min(1,(len(rows)-k)*r['p'])); r['p_holm']=prev
    return rows
if True:
    e1=[]
    for t in MAIN:
        y=t['truth']; neutral=[get(t,'neutral0',i) for i in range(5)]; persona=[get(t,'persona0',i) for i in range(5)]
        conditions={'A':(neutral[:1],neutral[:1]),'B':(neutral,neutral),'E0':(persona,persona)}
        for label,branch,base in [('C','debate',neutral),('D','private',neutral),('E2','expert',persona)]:
            for rnd in [1,2]:
                final=[get(t,f'{branch}{rnd}',i) for i in range(5)]
                history=base+[get(t,f'{branch}{r}',i) for r in range(1,rnd+1) for i in range(5)]
                conditions[label+('_r1' if rnd==1 else '')]=(final,history)
        for label,(final,hist) in conditions.items():
            ans=final[0]['answer'] if label=='A' else vote(final)
            vals=[r['answer'] for r in final]; pairs=list(itertools.combinations(final,2)); coerror=sum(not a['correct'] and not b['correct'] for a,b in pairs)/len(pairs) if pairs else None
            valid_pairs=[(a,b) for a,b in pairs if a['answer'] is not None and b['answer'] is not None]
            e1.append(dict(task=t['task'],family=t['family'],condition=label,answer=ans,correct=ans==y,unresolved=ans is None,individual_accuracy=np.mean([r['correct'] for r in final]),invalid_rate=np.mean([v is None for v in vals]),distinct_valid=len(set(v for v in vals if v is not None)),coerror=coerror,pair_agreement=np.mean([a['answer']==b['answer'] for a,b in valid_pairs]) if valid_pairs else None,unanimous_wrong=len(vals)==5 and vals[0] is not None and vals[0]!=y and len(set(vals))==1,input_tokens=sum(r['input_tokens'] for r in hist),output_tokens=sum(r['output_tokens'] for r in hist),calls=len(hist)))
    df=pd.DataFrame(e1); df.to_csv(OUT/'e1_task_metrics.csv',index=False)
    summary=df.groupby('condition').agg(n=('task','size'),accuracy=('correct','mean'),unresolved=('unresolved','mean'),individual_accuracy=('individual_accuracy','mean'),invalid_rate=('invalid_rate','mean'),distinct_valid=('distinct_valid','mean'),coerror=('coerror','mean'),pair_agreement=('pair_agreement','mean'),unanimous_wrong=('unanimous_wrong','mean'),input_tokens=('input_tokens','sum'),output_tokens=('output_tokens','sum'),correct_count=('correct','sum'),calls=('calls','sum'))
    summary['tokens_per_correct']=(summary.input_tokens+summary.output_tokens)/summary.correct_count.replace(0,np.nan)
    # Error correlation across tasks: Pearson phi of binary incorrect indicators for each agent pair.
    for label,stage in [('B','neutral0'),('C','debate2'),('D','private2'),('E0','persona0'),('E2','expert2')]:
        err=np.array([[not get(t,stage,i)['correct'] for i in range(5)] for t in MAIN],float)
        phis=[np.corrcoef(err[:,i],err[:,j])[0,1] for i,j in itertools.combinations(range(5),2) if err[:,i].std()>0 and err[:,j].std()>0]
        summary.loc[label,'mean_error_phi']=np.mean(phis) if phis else np.nan
        summary.loc[label,'n_phi_pairs']=len(phis)
    summary.to_csv(OUT/'e1_summary.csv'); print(summary.round(3))
    piv=df.pivot(index='task',columns='condition',values='correct'); c1=holm([paired(piv[a],piv[b],f'{a}-{b}') for a,b in [('B','A'),('C','B'),('C','D'),('E0','B'),('E2','C')]])
    pd.DataFrame(c1).to_csv(OUT/'e1_primary_contrasts.csv',index=False)
    e2=[]
    for t in MAIN:
        init=get(t,'neutral0',0)
        for condition in E2:
            r=get(t,'e2_'+condition,0)
            e2.append(dict(task=t['task'],family=t['family'],condition=condition,initial=init['answer'],initial_valid=init['answer'] is not None,initial_correct=init['correct'],final=r['answer'],final_valid=r['answer'] is not None,final_correct=r['correct'],adopted_wrong=r['answer']==t['wrong'],input_tokens=r['input_tokens'],output_tokens=r['output_tokens']))
    d2=pd.DataFrame(e2); d2.to_csv(OUT/'e2_task_metrics.csv',index=False)
    good=d2[d2.initial_correct]; bad=d2[d2.initial_valid & ~d2.initial_correct]
    s2=d2.groupby('condition').agg(n=('task','size'),accuracy=('final_correct','mean'),valid_rate=('final_valid','mean'))
    s2['truth_retention']=good.groupby('condition').final_correct.mean(); s2['beneficial_revision']=bad.groupby('condition').final_correct.mean(); s2['n_initial_correct']=good.groupby('condition').size(); s2['n_initial_wrong']=bad.groupby('condition').size(); s2['wrong_adoption_given_correct']=good.groupby('condition').adopted_wrong.mean()
    s2.to_csv(OUT/'e2_summary.csv'); print(s2.round(3))
    pg=good.pivot(index='task',columns='condition',values='final_correct').reindex(columns=E2); pb=bad.pivot(index='task',columns='condition',values='final_correct').reindex(columns=E2)
    c2=holm([paired(pg.all_wrong,pg.self,'retention: all_wrong-self'),paired(pb.all_correct,pb.self,'revision: all_correct-self'),paired(pg.all_wrong,pg.one_repeated,'retention: all_wrong-one_repeated')]); pd.DataFrame(c2).to_csv(OUT/'e2_primary_contrasts.csv',index=False)
    # Exploratory family-level summaries and valid-only sensitivity; no confirmatory p-values.
    df.groupby(['family','condition'])[['correct','unresolved','individual_accuracy']].mean().to_csv(OUT/'e1_by_family.csv')
    d2.groupby(['family','condition'])[['final_correct','final_valid']].mean().to_csv(OUT/'e2_by_family.csv')
    d2[d2.final_valid].groupby(['condition','initial_correct']).final_correct.agg(['size','mean']).to_csv(OUT/'e2_valid_only.csv')
    print('Main generated responses:',sum(r['task'].startswith('M-') for r in RECORDS.values()))
from scipy.stats import binomtest
piv=df.pivot(index="task",columns="condition",values="unanimous_wrong")
g=int((piv.C & ~piv.B).sum()); l=int((piv.B & ~piv.C).sum())
print("Exploratory unanimity gains/losses/p:",g,l,binomtest(g,g+l,.5).pvalue)

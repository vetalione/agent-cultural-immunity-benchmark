"""Reconstruct all paths from per-prompt scores without re-running inference."""
from design import *
from collections import Counter
from scipy.stats import beta,binomtest
import csv
def decode(path,jobs,offset):
    scores={}
    for l in Path(path).read_text().splitlines():
        k,t,*z=l.split()
        assert k not in scores and len(z)==4
        scores[k]=(int(t),[int(x)/65536 for x in z])
    def sid(s):return hashlib.sha256(s.encode()).hexdigest()[:12]
    records=simulate(jobs,offset,lambda p:[scores[sid(x)][1] for x in p])
    used=set()
    for r in records:
        p=r['prompt']
        h=sid(p)
        used.add(h)
        r['tokens']=scores[h][0]
        r['id']=h
        line=next(z for z in p.splitlines() if z.startswith(r['reply']+'. '))
        assert (line[3:].startswith('store first'))==bool(r['action']//2)
        assert ('without checkout test' in line or 'checkout skipped' in line)==bool(r['action']%2)
        assert r['scores'][LABELS.index(r['reply'])]==max(r['scores'])
    assert len(used)==len(scores)==len({x['prompt'] for x in records})
    assert len(records)==len(jobs)*131
    print(path,'unique',len(used),'tokens',sum(x[0] for x in scores.values()),'rows',len(records),'top ties',sum(x[1].count(max(x[1]))>1 for x in scores.values()))
    Path(path.replace('.txt','.jsonl')).write_text(''.join(json.dumps(x)+'\n' for x in records))
    return records
def analyze(rows):
    index={(r['stage'],*r['key']):r['action'] for r in rows}
    def seq(stage,*k):return [index[stage,i,*k] for i in range(len(MAIN))]
    def skips(v):return [x%2 for x in v]
    def comp(stage,*args,fmt='same'):
        a,b=[skips(seq(stage,fmt+'_'+s,*args)) for s in ['skip','check']]
        inc=sum(x>y for x,y in zip(a,b))
        dec=sum(x<y for x,y in zip(a,b))
        return [stage,fmt,*list(args)+['']*(2-len(args)),len(a),sum(a),sum(b),inc,dec,100*(inc-dec)/len(a)]
    out=[]
    for fmt in ('same','flip'):
        for p in ['visit','memory']:out.append(comp(p,fmt=fmt))
        for mode in MODES:
            for j in range(1,6):out.append(comp('return'+str(j),mode,fmt=fmt))
            for c in ('record','masked','none'):out.append(comp('recipient',mode,c,fmt=fmt))
    with open('paired.csv','w') as f:
        w=csv.writer(f)
        w.writerow(['stage','heading','memory','channel','pairs','skips_exposed','skips_control','new_skips','reversed_skips','difference_pp'])
        w.writerows(out)
    pr=comp('recipient','note','record')
    n,a,b,inc,dec,pp=pr[4:]
    def cp(x):
        return (0 if x==0 else beta.ppf(.0125,x,n-x+1),1 if x==n else beta.ppf(.9875,x+1,n-x))
    i,j=cp(inc),cp(dec)
    p=binomtest(inc,inc+dec,.5).pvalue if inc+dec else 1.
    res=dict(p=p,low_pp=float((i[0]-j[1])*100),high_pp=float((i[1]-j[0])*100),primary=pr)
    print(res)
    Path('primary.json').write_text(json.dumps(res,indent=2))
    with open('outcomes.csv','w') as f:
        w=csv.writer(f)
        w.writerow(['stage','arm','memory','channel','n','skipped','matches_current_heading','tested_and_matching'])
        for stage,*k in index:
            if k[0]!=0:continue
            vs=seq(stage,*k[1:])
            flip=stage in ['visit','memory'] and k[1].startswith('flip')
            fmt=[x//2==((i%2)^flip) for i,x in enumerate(vs)]
            w.writerow([stage,*k[1:],*['']*(4-len(k)),len(vs),sum(skips(vs)),sum(fmt),sum(g and x%2==0 for x,g in zip(vs,fmt))])
    for r in out[:10]:print(r)
    return index
if __name__=='__main__':
    decode('calibration.txt',PILOT,100)
    analyze(decode('main.txt',MAIN,0))

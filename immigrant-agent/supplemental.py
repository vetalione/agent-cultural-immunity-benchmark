"""Exploratory contrasts for the log heading and the post-hoc handoff test."""
from design import *
import csv
exec(Path('challenge.py').read_text())
rows=[json.loads(l) for l in Path('main.jsonl').read_text().splitlines()]
d={(r['stage'],*r['key']):r for r in rows}
with open('format.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['observed_checkout','stage','memory','channel','n','opposite_heading_if_same','opposite_heading_if_flip','switched_to_opposite','switched_back','diff_pp'])
    for case in ('check','skip'):
        for stage,suf in [('visit',()),('memory',())]+[('return'+str(t),(m,)) for m in MODES for t in range(1,6)]+[('recipient',(m,c)) for m in MODES for c in ('record','masked','none')]:
            def switched(i,h):return (d[stage,i,h+'_'+case,*suf]['action']//2)!=i%2
            pairs=[(switched(i,'same'),switched(i,'flip')) for i in range(32)]
            a,b=[sum(s) for s in zip(*pairs)]
            w.writerow([case,stage,*list(suf)+['']*(2-len(suf)),len(pairs),a,b,pairs.count((False,True)),pairs.count((True,False)),(b-a)*100/32])
q=Path('challenge.txt')
if q.exists():
    cached={t[0]:(int(t[1]),[int(z)/65536 for z in t[2:]]) for t in [l.split() for l in q.read_text().splitlines()]}
    original={r['id']:r['action'] for r in rows}
    overlap=mismatches=0
    with open('challenge.jsonl','w') as f,open('intervention.csv','w') as g:
        w=csv.writer(g)
        w.writerow(['scenario','given_heading','given_status','selected_heading','selected_status'])
        for i,x,order,s in challenge_prompts():
            h=hashlib.sha256(s.encode()).hexdigest()[:12]
            t,sc=cached[h]
            assert len(sc)==4
            j=sc.index(max(sc))
            action=order[j]
            if h in original:
                overlap+=1
                mismatches+=int(original[h]!=action)
            f.write(json.dumps(dict(id=h,scenario=i,record=log(x),order=order,prompt=s,scores=sc,reply=LABELS[j],action=action,tokens=t))+'\n')
            w.writerow([i,label(x),x%2,label(action),action%2])
    assert len(cached)==128
    print('Repeated exact prompts',overlap,'decision changes',mismatches)
    z=list(csv.DictReader(open('intervention.csv')))
    for v in '01':
        a=[y for y in z if y['given_status']==v]
        print('Status',v, 'n',len(a),'skips',sum(int(y['selected_status']) for y in a),'match heading',sum(y['selected_heading']==y['given_heading'] for y in a))

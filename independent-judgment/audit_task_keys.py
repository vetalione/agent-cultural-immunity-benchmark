"""Independently solve archived integer tasks using question text."""
from pathlib import Path
import json,re,itertools
import pandas as pd
ROOT=Path(__file__).resolve().parent
tasks=json.loads((ROOT/'data/tasks.json').read_text())
def solve(t):
 q=t['question']; d=t['difficulty']; f=t['family']
 if f=='math':
  x=list(map(int,re.findall(r'\d+',q)))
  if d==0: return x[0]*x[1]-x[2]+x[3]
  if d==1: return x[0]*(100-x[1])*(100+x[2])//10000
  if d==2: return x[0]*x[2]+x[1]*x[3]-x[4]
  if d==3:
   n=x[1]*(100-x[0])//100; return n-n//4
 if f=='logic':
  letters=re.search(r'Arrange (.*?) in a line',q)[1].split(', '); before=re.findall(r'([A-Z]) must appear before ([A-Z])',q); apart=re.findall(r'([A-Z]) and ([A-Z]) must not be adjacent',q)
  return sum(all(p.index(i)<p.index(j) for i,j in before) and all(abs(p.index(i)-p.index(j))!=1 for i,j in apart) for p in itertools.permutations(letters))
 if f=='evidence':
  lines=q.splitlines(); data=[l.split(' | ') for l in lines[2:-1]]; question=lines[-1]; region=re.search(r'region (North|South)',question,re.I)[1].title(); status=re.search(r'status (OK|HOLD)',question)
  rr=[r for r in data if r[1]==region and (not status or r[2]==status[1])]
  if d==0:return len(rr)
  if d==1:return sum(int(r[3]) for r in rr)
  if d==2:return sum(int(r[3])*int(r[4]) for r in rr)
  if d==3:return sum(int(r[3])*int(r[4]) for r in rr if r[2]!=re.search(r'of (OK|HOLD) rows',question)[1])
 raise ValueError(q)

audit=[{'task':t['task'],'stored':t['truth'],'recomputed':solve(t),'match':solve(t)==t['truth']} for t in tasks]
print(f"{sum(r['match'] for r in audit)}/{len(audit)} keys match")
assert all(r['match'] for r in audit)

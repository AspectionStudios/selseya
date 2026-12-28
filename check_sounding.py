from listener import paths,marks
from cadence import connected
from speech import Dialogue
from copy import deepcopy
from itertools import product
import csv,json
from pathlib import Path
def check():
 n=0;old=[];new=[]
 for m,p in product(marks[:-1],paths):
  d=Dialogue()
  for k,w in [(m,'shen'),('U02','mey')]:
   d.turn('A','Mi{H02:L} nar{'+k+':'+p+'} '+w+'{H02:R}.')
  pair=['Ehi{'+k+':'+p+'} yer.' for k in (m,'U02')]
  assert [deepcopy(d).turn('B',t)['event']['source'] for t in pair]==['shen','mey']
  for clear,records in [(False,old),(True,new)]:
   if len({connected(t,clear=clear) for t in pair})==1:records.append((m,p))
  n+=1
 assert old==[('R08','L'),('R08','C')] and not new
 print(n,'paired reply contexts. Everyday mergers',old,'Distinct mergers',new)
 for name,size in [('everyday',1500),('distinct',1500),('raw_predictions',544),('holdout',10000)]:
  with open('audit/'+name+'.csv') as f:rows=list(csv.DictReader(f))
  assert len(rows)==size
  if name=='everyday':assert sum(r['unique_correct']=='True' for r in rows)==1486
  else:assert all(r[{'distinct':'unique_correct','holdout':'unique','raw_predictions':'correct'}[name]]=='True' for r in rows)
 for name in ['improvements','challenge','holdout']:print(json.loads(Path('audit/'+name+'.json').read_text()))
if __name__=='__main__':check()

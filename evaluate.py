from pathlib import Path
import csv,ast,random,itertools,json
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import make_pipeline
from listener import decode,marks,paths
from cadence import connected
from collections import Counter
audit=Path('audit')
def read(n):
 with (audit/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def write(n,header,rows):
 with (audit/(n+'.csv')).open('w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
def chars(text):
 # No Harbor tokens, noun identities, grammar flags, sign matches or gold fields.
 for i,turn in enumerate(text.split(' / ')):
  for n in (1,2):
   for j in range(len(turn)-n+1):yield str(i)+' '+turn[j:j+n]
def train():
 rng=random.Random(27271)
 for _ in range(5000):
  rng.sample(range(10),2);rng.randrange(6);rng.randrange(25);rng.randrange(17)
  for i in range(3):rng.randrange(2)
 rows=[];gold=[]
 for r,p,order,select in itertools.product(marks[:16],paths,range(2),range(2)):
  a,b=rng.sample('shen mey thena bana runa'.split(),2)
  keys=[r+':'+p,'U02:'+p][::1-2*order]
  ss=['Mi{H02:L} nar{'+k+'} '+w+'{H02:R}.' for w,k in zip([a,b],keys)]
  rows.append(' / '.join(ss+['Ehi{'+keys[select]+'} yer.']))
  gold.append(1 if keys[select].startswith('U02') else select)
 return make_pipeline(CountVectorizer(analyzer=chars,binary=True),DecisionTreeClassifier(random_state=0)).fit(rows,gold)
def run():
 results={}
 test=read('dialogue')
 clf=train()
 guess=clf.predict([' / '.join(r[k] for k in ('A1','A2','B')) for r in test])
 rows=[]
 for r,i in zip(test,guess):
  word=r[['A1','A2'][i]].split()[-1].split('{')[0]
  rows.append([r['A1'],r['A2'],r['B'],word,r['grammar_target'],word==r['grammar_target']])
 write('raw_predictions',['first','second','reply','predicted','expected','correct'],rows)
 results['raw_dialogue']=sum(r[-1] for r in rows)
 print(results,flush=True)
 for clear in [False,True]:
  rows=[];counts=Counter()
  for r in read('clauses'):
   ipa=connected(r['input'],clear=clear)
   if not clear:assert ipa==r['IPA_tokens']
   predictions=decode(ipa,clear)
   a,v,b,m,p,neg,ask=ast.literal_eval(r['gold'])
   target=('L' if r['input'].split()[0].endswith(':L}') else 'R',m,p)
   labels=sorted(set((side,g,h) for side,verb,g,h,x,y in predictions))
   gold=(target[0],v,m,p,*((a,b) if target[0]=='L' else (b,a)))
   counts['top1']+=int(bool(labels) and labels[0]==target)
   counts['unique_labels']+=int(labels==[target])
   counts['unique_lexical']+=int(predictions==[gold])
   counts['covered']+=int(gold in predictions)
   rows.append([ipa,labels,target,labels==[target],predictions,gold])
  name='distinct' if clear else 'everyday'
  results[name]=counts
  write(name,['IPA','labels','expected','unique_correct','analyses','expected_analysis'],rows)
  print(name,counts,flush=True)
 (audit/'improvements.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':run()

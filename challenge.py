from listener import paths,marks,decode,dictionaries
from cadence import connected
from language import LEXICON
from random import Random
from collections import Counter
from evaluate import write,train
from itertools import product
import json
rng=Random(217028)
def test():
 noun=[n for n,r in LEXICON.items() if r['class']=='N' and n not in ('S01','S02')]
 verb=[v for v,r in LEXICON.items() if r['class']=='V' and r['frame'].startswith('transitive')]
 results=dict(nouns=len(noun),verbs=len(verb))
 rows=[];scores=Counter()
 for i in range(5000):
  x,y=rng.sample(noun,2);v=rng.choice(verb);m=rng.choice(marks);p=rng.choice(paths)
  a,b=rng.choice(['LR','RL'])
  line=x+'{H02:'+a+'} '+rng.choice(['ne ',''])+v+'{'+m+':'+p+'} '+y+'{H02:'+b+'}'+rng.choice('.?')
  s=connected(line,clear=True);alts=decode(s,True)
  gold=(a,v,m,p,x,y)
  labels={(side,g,h) for side,w,g,h,f,l in alts}
  scores['covered']+=int(gold in alts)
  scores['labels']+=int(labels=={(a,m,p)})
  scores['lexical']+=int(alts==[gold])
  if alts!=[gold]:rows.append([line,s,alts])
 write('challenge_ambiguities',['text','IPA','alternatives'],rows)
 results['fresh5000']=scores
 stats=Counter()
 for v in verb+['ehi','senuy']:
  pattern='Mi{H02:L} '+v+'@ shen{H02:R}.' if v in verb else v+'@?'
  forms=[connected(pattern.replace('@','{'+g+':'+p+'}'),clear=True) for g,p in product(marks,paths)]
  stats['distinct']+=len(set(forms));stats['total']+=len(forms)
  stats['hosts_with_collisions']+=int(len(forms)!=len(set(forms)))
 results['fixed_host']=stats
 clf=train();ex=[]
 for r,p,order,select in product(marks[:-1],paths,range(2),range(2)):
  a,b=rng.sample(noun,2);v=rng.choice(verb)
  keys=[r+':'+p,'U02:'+p][::1-2*order]
  lines=['Ti{H02:L} '+v+'{'+k+'} '+w+'{H02:R}.' for w,k in zip([a,b],keys)]
  lines+=['Ehi{'+keys[select]+'} sum.']
  ex.append((' / '.join(lines),1 if keys[select].startswith('U02') else select))
 results['new_dialogue']=[sum(int(y==g) for y,(_,g) in zip(clf.predict([x for x,_ in ex]),ex)),len(ex)]
 print(results)
 open('audit/challenge.json','w').write(json.dumps(results,indent=2))
if __name__=='__main__':test()

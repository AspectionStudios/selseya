"""Additional holdout after development. Do not use this sample to tune the decoder."""
import random,hashlib,json
from language import LEXICON
from listener import marks,paths,analyses
from cadence import connected
from evaluate import write
from pathlib import Path
def check():
 seed=hashlib.sha256(Path('listener.py').read_bytes()).hexdigest()
 rng=random.Random(seed)
 nouns=[k for k,r in LEXICON.items() if r['class']=='N' and k not in ('S01','S02')]
 verbs=[k for k,r in LEXICON.items() if r['class']=='V' and r['frame'].startswith('transitive')]
 results=[]
 for _ in range(10000):
  a,b=rng.sample(nouns,2);v=rng.choice(verbs);m=rng.choice(marks);p=rng.choice(paths)
  neg=rng.choice([True,False]);q=rng.choice([True,False]);swap=rng.choice([True,False])
  x,y=a+'{H02:L}',b+'{H02:R}'
  if swap:x,y=y,x
  sentence=x+' '+('ne ' if neg else '')+v+'{'+m+':'+p+'} '+y+('?' if q else '.')
  ipa=connected(sentence,clear=True)
  preds=list(analyses(ipa,True))
  expected=dict(source=a,target=b,relation=v,sign=m,path=p,negative=neg,question=q,transcription=sentence)
  results.append([sentence,ipa,preds==[expected],expected in preds,len(preds)])
 write('holdout',['sentence','IPA','unique','included','candidate_count'],results)
 summary=dict(seed=seed,total=len(results),unique=sum(r[2] for r in results),included=sum(r[3] for r in results))
 print(summary)
 Path('audit/holdout.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':check()

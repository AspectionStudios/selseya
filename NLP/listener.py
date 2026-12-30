"""Inverse of connected pronunciation for two-place marked clauses.
No evaluation file, expected role, verb, participant or sign is given at inference."""
from collections import defaultdict
from language import LEXICON,pronunciation
from cadence import connected
from itertools import product
from functools import lru_cache
marks=['R%02d'%i for i in range(1,25)]+['U02']
paths='L R U D UL UR DL DR C U>L U>R D>L D>R L>U R>U L>D R>D'.split()
def variants(s):
 yield s
 if s.endswith('n'):yield s[:-1]+'m';yield s[:-1]+'ŋ'
 if s[-1] in 'ɪiuo':yield s+('j' if s[-1] in 'ɪi' else 'w')
@lru_cache(None)
def dictionaries(clear=False):
 nouns=defaultdict(set);verbs=defaultdict(set)
 for w,r in LEXICON.items():
  if r['class'] in ('N','PRO') and w not in ('S01','S02'):
   for side in 'LR':
    for val in variants(pronunciation(w+'{H02:'+side+'}',clear=clear)):
     nouns[val].add((w,side))
  if r['class']=='V' and r['frame'].startswith('transitive'):
   for m,p in product(marks,paths):
    s=w+'{'+m+':'+p+'}'
    for val in variants(pronunciation(s,clear=clear)):
     verbs[val].add((w,m,p))
 return nouns,verbs
def decode(ipa,clear=False):
 words=ipa.split()
 if len(words) not in (4,5) or words[-1] not in ('.','?'):return []
 nouns,verbs=dictionaries(clear)
 out=set()
 for v,m,p in verbs.get(words[-3],()):
  steps=p.replace('>','')
  pre=''.join({'R':'w','U':'j','C':'ʔ'}[x] for x in steps if x in 'RUC')
  post=''.join({'L':'w','D':'h','C':'ʔ'}[x] for x in steps[::-1] if x in 'LDC')
  left=words[0].removesuffix(pre) if len(words)==4 else words[0]
  right=words[-2].removeprefix(post)
  for (x,a),(y,b) in product(nouns.get(left,()),nouns.get(right,())):
   if a==b:continue
   s=x+'{H02:'+a+'} '+('ne ' if len(words)==5 else '')+v+'{'+m+':'+p+'} '+y+'{H02:'+b+'}'+words[-1]
   if connected(s,clear=clear)==ipa:out.add((a,v,m,p,x,y))
 return sorted(out)

def analyses(ipa,clear=False):
 """Return full word forms and labels from IPA alone, including all ties."""
 for a,v,m,p,x,y in decode(ipa,clear):
  b='R' if a=='L' else 'L'
  words=ipa.split()
  neg=len(words)==5
  q=words[-1]=='?'
  yield dict(source=x if a=='L' else y,target=y if a=='L' else x,relation=v,sign=m,path=p,negative=neg,question=q,
    transcription=x+'{H02:'+a+'} '+('ne ' if neg else '')+v+'{'+m+':'+p+'} '+y+'{H02:'+b+'}'+words[-1])
if __name__=='__main__':
 import sys,json,argparse
 parser=argparse.ArgumentParser(description='Read marked two-participant clauses from generated IPA, one per line.')
 parser.add_argument('--distinct',action='store_true')
 opt=parser.parse_args()
 for line in sys.stdin:
  print(json.dumps(list(analyses(line.strip(),opt.distinct)),ensure_ascii=False),flush=True)

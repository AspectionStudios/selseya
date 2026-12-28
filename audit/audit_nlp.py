"""Run with python audit_nlp.py ../Harbor. All labels precede parser calls."""
import os,sys,json,csv,random,re,itertools,collections
from pathlib import Path
from copy import deepcopy
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.pipeline import make_pipeline
out=Path(__file__).resolve().parent
os.chdir(sys.argv[1]);sys.path.insert(0,os.getcwd())
from speech import Dialogue
from cadence import connected
from language import HANDS,use_hand
from native_test import recover
rng=random.Random(27271)
paths='L R U D UL UR DL DR C U>L U>R D>L D>R L>U R>U L>D R>D'.split()
marks=['R%02d'%i for i in range(1,25)]+['U02']
def model():
 return make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(1,5),lowercase=False),LinearSVC(C=10,random_state=0,dual=True,max_iter=5000))
def data(n,nouns,verbs):
 batch=[]
 for _ in range(n):
  a,b=rng.sample(nouns.split(),2)
  v=rng.choice(verbs.split()); sign=rng.choice(marks);path=rng.choice(paths)
  neg,ask,swap=[rng.randrange(2) for i in range(3)]
  left=(a+'{H02:L}','source');right=(b+'{H02:R}','target')
  if swap:left,right=right,left
  tok=[left]+([('ne','negative')] if neg else [])+[(v+'{'+sign+':'+path+'}','verb'),right,('?' if ask else '.','question' if ask else 'statement')]
  text=' '.join(w for w,t in tok[:-1])+tok[-1][0]
  batch.append((text,[w for w,t in tok],[t for w,t in tok],(a,v,b,sign,path,neg,ask)))
 return batch
train=data(3500,'shen mey thena bana runa naya kora koram taran seluk','nar ler wim darim por tes')
test=data(1500,'taro siri belo moro rima lena saya tuma nali weru','beru reshu ser pam zek mos')
def encode(row,ipa):
 return connected(row[0]).split() if ipa else row[1]
def fit(ipa):
 xs=[];ys=[];vs=[];g=[];p=[]
 for row in train:
  t=encode(row,ipa);assert len(t)==len(row[2])
  xs.extend(t);ys.extend(row[2]);vs.append(t[row[2].index('verb')]);g.append(row[3][3]);p.append(row[3][4])
 return [model().fit(x,y) for x,y in [(xs,ys),(vs,g),(vs,p)]]
stats={'sklearn':sklearn.__version__,'train':len(train),'test':len(test)}
rows=[]
for ipa in (False,True):
 tag,sign,path=fit(ipa)
 xx=[encode(r,ipa) for r in test]
 tags=iter(tag.predict(sum(xx,[])))
 roles=[list(map(str,itertools.islice(tags,len(t)))) for t in xx]
 preds=[t[l.index('verb')] if 'verb' in l else '' for t,l in zip(xx,roles)]
 gs=sign.predict(preds);ps=path.predict(preds)
 scores=collections.Counter()
 for i,(text,t,labels,gold) in enumerate(test):
  l=roles[i]
  ok=l==labels
  sig=gs[i]==gold[3];way=ps[i]==gold[4]
  scores.update({'all_roles':int(ok),'sign':int(sig),'route':int(way),'all_labels':int(ok and sig and way)})
  if not ipa:
   try:
    r=Dialogue().turn('A',text);e=r['event'];d=r['perspective']['docks'][0]
    parsed=(e['source'],e['relation'],e['target'],d['sign'],d.get('joining',d['path']),int(r['negative']),int(r['force'].startswith('ask')))
   except Exception as ex:parsed=str(ex)
   rows.append([text,gold,parsed,parsed==gold])
  rows[i].extend([' '.join(xx[i]),l,gs[i],ps[i],bool(ok and sig and way)])
 stats['IPA' if ipa else 'written']=dict(scores)
stats['harbor_exact']=sum(r[3] for r in rows)
with (out/'clauses.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['input','gold','Harbor','exact']+[m+'_'+k for m in ['written','IPA'] for k in ['tokens','roles','sign','path','correct']]);w.writerows(rows)
print(stats,flush=True)
# Two facts, one followup. Compare a text learner with a literal matching rule.
def contexts(roots,nouns):
 result=[]
 for r,p in itertools.product(roots,paths):
  for order,select in itertools.product(range(2),repeat=2):
   a,b=rng.sample(nouns.split(),2)
   keys=[r+':'+p,'U02:'+p]
   if order:keys.reverse()
   ss=['Mi{H02:L} nar{'+k+'} '+w+'{H02:R}.' for w,k in zip([a,b],keys)]
   ss+=['Ehi{'+keys[select]+'} yer.']
   result.append((ss,select,[a,b]))
 return result
c1=contexts(marks[:16],'shen mey thena bana runa')
c2=contexts(marks[16:-1],'taro siri belo moro rima lena')
def raw(c):return ' / '.join(c[0])
clf=model().fit([raw(c) for c in c1],[c[1] for c in c1])
pred=clf.predict([raw(c) for c in c2])
from sklearn.tree import DecisionTreeClassifier
# Equal routes by construction. U02 retrieves the latest arrival, either sign.
def intended(c):
 return 1 if 'U02' in c[0][2] else c[1]
def features(c):
 keys=[re.findall(r'[{]([^}]+)[}]',t) for t in c[0]]
 key=keys[2][0]
 return [int(key in keys[0]),int(key in keys[1]),int(key.startswith('U02:'))]
tree=DecisionTreeClassifier(random_state=0).fit([features(c) for c in c1],[intended(c) for c in c1])
structured=tree.predict([features(c) for c in c2])
pred2=model().fit([raw(c) for c in c1],[intended(c) for c in c1]).predict([raw(c) for c in c2])
res=[]
for (ss,idx,names),guess in zip(c2,pred):
 d=Dialogue()
 for t in ss[:2]:d.turn('A',t)
 try:a=d.turn('B',ss[-1])['event']['source']
 except ValueError as ex:a=str(ex)
 k=re.search(r'\{([^}]+)\}',ss[2])[1]
 match=next(j for j in range(2) if '{'+k+'}' in ss[j])
 res.append(ss+[names[idx],a,names[guess],names[match]])
stats['dialogue']={'train':len(c1),'test':len(res),'Harbor':sum(t[3]==t[4] for t in res),'linear':sum(t[3]==t[5] for t in res),'matching':sum(t[3]==t[6] for t in res)}
for i,t in enumerate(res):
 names=c2[i][2]
 t.extend([names[intended(c2[i])],names[pred2[i]],names[structured[i]]])
stats['literal_tag_task']=stats.pop('dialogue')
stats['dialogue_by_grammar']={name:sum(t[7]==t[j] for t in res) for j,name in [(4,'Harbor'),(8,'linear'),(9,'tree'),(6,'matching')]}
stats['dialogue_by_grammar']['always_latest']=sum(intended(c)==1 for c in c2)
with (out/'dialogue.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['A1','A2','B','literal_tag_target','Harbor','linear_literal','matching','grammar_target','linear_grammar','tree_grammar']);w.writerows(res)
# Exhaust the specified two-fact choice task for 24 roots x 17 routes.
coll=[];drawings=0
for r,p in itertools.product(marks[:-1],paths):
 d=Dialogue();lines=[]
 for k,n in [(r,'shen'),('U02','mey')]:
  s='Mi{H02:L} nar{'+k+':'+p+'} '+n+'{H02:R}.'
  d.turn('A',s);lines.append(s)
 replies=['Ehi{'+k+':'+p+'} yer.' for k in [r,'U02']]
 targets=[deepcopy(d).turn('B',t)['event']['source'] for t in replies]
 assert targets==['shen','mey']
 for hand in HANDS:
  use_hand(hand)
  for t in replies:
   assert recover(t,hand).casefold()==t.casefold()
   drawings+=1
 x,y=map(connected,replies)
 if x==y:coll.append(lines+replies+[x])
stats['paired_choices']={'contexts':408,'written_replies':816,'svg_replies':drawings,'identical_IPA_pairs':len(coll),'balanced_IPA_max_correct':816-len(coll)}
with (out/'collisions.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['A1','A2','friend sings','child sings','shared IPA']);w.writerows(coll)
d=Dialogue()
for s in coll[0][:2]:d.turn('A',s)
fix=['Shen{H02:L} yer.','Mey{H02:L} yer.']
assert [deepcopy(d).turn('B',s)['event']['source'] for s in fix]==['shen','mey']
assert connected(fix[0])!=connected(fix[1])
# Hold everything except the spatial mark fixed. Compute exact class sizes.
frames=['Shen{H02:L} nar@ kora{H02:R}.','Thena{H02:L} ler@ mey{H02:R}.','Mi{H02:L} wim@ shen{H02:R}.','Ti{H02:L} darim@ bana{H02:R}?','Mey{H02:L} por@ seluk{H02:R}.','Bana{H02:L} ne tes@ seluk{H02:R}.']
summary=[]
with (out/'frames.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['frame','IPA','class_size','alternatives'])
 for frame in frames:
  classes=collections.defaultdict(list)
  for sign,path in itertools.product(marks,paths):
   s=frame.replace('@','{'+sign+':'+path+'}')
   Dialogue().turn('A',s)
   classes[connected(s)].append(s)
  for ipa,alts in classes.items():w.writerow([frame,ipa,len(alts),' | '.join(alts)])
  summary.append([frame,len(classes),sum(len(x)==1 for x in classes.values()),max(map(len,classes.values()))])
stats['fixed_frames_distinct_unique_largest']=summary
print(stats)
(out/'results.json').write_text(json.dumps(stats,indent=2))

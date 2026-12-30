"""Reproducible planning stress suite. Run from repository root."""
import random,json,csv,sys,unicodedata,math
from collections import Counter
from language import LEXICON,PUNCTUATION
from delivery import prepare,shape
from embed import conversation
from pathlib import Path
rng=random.Random(7351)
vocab=json.loads((Path(sys.argv[1])/'tokenizer.json').read_text())['model']['vocab']
totals=Counter()
errors=Counter()
def check(case,t,clear=True):
    try:
        groups=prepare(t,clear,speed=rng.choice([.7,.97]),depth=rng.choice([.55,1.45]))
        assert groups
        for g in groups:
            assert set(g['s'])<=set(vocab),set(g['s'])-set(vocab)
            assert len(g['s'])<=301
            frames=[rng.randint(1,10) for _ in range(len(g['s'])+2)]
            for h in g['holds']:frames[h]+=7
            r=shape(g,frames)
            assert len(r['cuts'])==len(g['parts'])-1
            assert all(0<a<b for a,b in zip(r['cuts'],r['cuts'][1:]+[sum(r['frames'])*600]))
            assert min(r['frames'])>=1
            assert all(g['s'][i-1]=='z' and r['frames'][i]>=8 for i in g['holds'])
            assert len(r['pitch'])==len(r['gain'])==2*sum(r['frames'])
            assert all(.4<x<2 for x in r['pitch']+r['gain'])
        totals[case]+=1
    except Exception as e:
        key=(case,type(e).__name__,str(e)[:55])
        if len(errors)<8 and not errors[key]:print(key,t[:130],flush=True)
        errors[key]+=1
words=list(LEXICON)
for clear in [True,False]:
    for w in words:check('lexicon',w,clear)
    for lines in conversation()[0].values():
        for _,t in lines:check('turn',t,clear)
    for row in csv.DictReader(open('pair-readings.tsv'),delimiter='\t'):check('joins',row['spelling'],clear)
    print(totals,flush=True)
for i in range(1500):
    clauses=[' '.join(rng.choices(words,k=rng.randint(1,7)))+rng.choice(list(PUNCTUATION)) for _ in range(rng.randint(1,5))]
    t='\n'.join(rng.choice(['A: ','B: '])+c for c in clauses)
    check('mixed',unicodedata.normalize('NFD',t) if i%2 else t,i%3!=0)
for mark in PUNCTUATION:
    for n in [1,2,6,12,24]:check('repeat',('Nei'+mark+' ')*n)
for t in ['a '*40,'A: Nei?\nB: Nei.\n'*55,'a.'+' '*898,'Ehi{U02:L} yer. '*24,'melu{R21:U>R}. '*24]:
    check('edge',t)
for bad in ['', 'A: ', 'B: ???', 'Mi{XX:Z}.','🎧','A: 42','C: Nei.','a'*901,'a '*41,'Nei. '*25,'Nei.'+' '*897]:
    try:prepare(bad)
    except ValueError:totals['invalid rejected']+=1
    else:errors['accepted '+bad[:10]]+=1
print(totals,'failed',sum(errors.values()),errors.most_common(5))
assert not errors

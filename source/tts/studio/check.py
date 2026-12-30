from delivery import prepare,shape
from embed import conversation
from language import LEXICON
import csv
def check(lines):
    count=0
    for text in lines:
        for g in prepare(text):
            assert len(g['s'])<=301
            assert all(g['s'][h-1]=='z' for h in g['holds'])
            f=[2]*(len(g['s'])+2)
            for h in g['holds']:f[h]+=7
            r=shape(g,f)
            assert min(r['frames'])>=1
            assert len(r['pitch'])==len(r['gain'])==2*sum(r['frames'])
            assert all(r['frames'][h]>=9 for h in g['holds'])
        count+=1
    print(count,flush=True)
check(LEXICON)
check(t for scene in conversation()[0].values() for _,t in scene)
check(r['spelling'] for r in csv.DictReader(open('pair-readings.tsv'),delimiter='\t'))

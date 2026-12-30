"""Conventional uses of the five work nouns."""
import csv
from pathlib import Path
from language import LEXICON
HEADS=['eri','oro','elu','uhe','iha']
with open(Path(__file__).with_name('families.tsv')) as f:
    WORDS={r[0]:dict(zip(HEADS,r[1:],strict=True)) for r in csv.reader(f,delimiter='\t')}
def gloss(base,head):
    if base in WORDS:return WORDS[base][head]
    act=LEXICON[base]['gloss'].split(',')[0]
    if LEXICON[base]['class']=='N':return LEXICON[head]['gloss']+' associated with '+act
    return {'eri':'someone trained to ','oro':'a place to ','elu':'a tool used to ','uhe':'what remains when people ','iha':'a group assembled to '}[head]+act
def smooth(t,s):
    if '+' not in t or '·' not in s:return s
    a,b=t.lower().split('+')
    if b.split('{')[0] not in HEADS:return s
    before,after=s.split('·',1)
    right=after.lstrip('ˈ')
    if before[-1] in 'aeɛɪiouə' and right[0] in 'aɛɪiouə':
        before+=('w' if before[-1] in 'ou' else 'j')
    if before.endswith('m') and right.startswith('l'):before=before[:-1]+'n'
    return before.replace('ˌ','')+after

"""Run python beginner/build.py from the repository root."""
import sys,json
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from lessons import lessons,readings
from language import ROOT_SIGNS,POSITIONS,PATHS,PUNCTUATION,HISTORICAL,render_lines,glyph,use_hand,LEXICON
from cadence import connected
from hands import STROKES
from pairing import sense,LENSES
from speech import Dialogue
from native_test import recover
use_hand('manuscript')
audio=json.loads((base/'audio.json').read_text())
words={}
def add(w):
    if w in words:return
    assert recover(w,'manuscript').casefold()==w.casefold(),w
    words[w]=[render_lines([w],'Selseya'),connected(w)]
for w in audio:add(w)
for lesson in lessons:
    for w,g in lesson[3]:
        add(w)
        if w.endswith('.'):
            d=Dialogue()
            if w.startswith('Ehi'):
                for t,_ in lessons[6][3][:2]:d.turn('A',t)
            d.turn('B',w)
for title,lines,q,ans in readings:
    d=Dialogue()
    for w,g in lines:
        add(w);r=d.turn('A',w)
    assert r['event']['source']=='shen'
names={v:k for k,v in ROOT_SIGNS.items()}
names.update({v:k for k,v in PUNCTUATION.items() if v})
names.update({v[1]:k for k,v in HISTORICAL.items()})
names.update(dict(H01='horizon',H02='participant',H03='availability',V01='apprehension',V02='discovery',V03='recollection',Q01='combined stance',Q02='change of stance',U01='axial change',U02='place',C01='intersection',C02='overlay',S01='nethara',S02='marrena'))
signs={k:[names[k],glyph(k,0,0),[[[round(a.real+(50-a.imag)*.08,2),int(a.imag)] for a in path] for _,path in instructions]] for k,instructions in STROKES.items()}
routes=['UL','U','UR','L','C','R','DL','D','DR','O',*PATHS]
pairs={}
for i in [21,8,17,18,20,19,12,14,2,4,10,9]:
    k='R%02d'%i
    pairs[k]={}
    for a in routes:
        w='melu{'+k+':'+a+'}'
        add(w)
        pairs[k][a]=[w,sense(k,a),render_lines(['m{'+k+':'+a+'}'],'Joint')]
assert sum(map(len,pairs.values()))==216
data=dict(meanings={w:LEXICON[w]['gloss'] for w in audio if w in LEXICON},lessons=lessons,readings=readings,words=words,pairs=pairs,signs=signs,routes=routes,audio=audio,lenses=LENSES)
(base/'start.html').write_text((base/'course.html.in').read_text().replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('</script','<\\/script')))

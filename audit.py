"""Run the extended discourse, recitation, and inscription checks."""
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree
from readings import cycle, regional, path
from language import render_lines, LEXICON, pronunciation, SACRED
from speech import Dialogue
from syntax import trajectory
import json
import csv

root = Path(__file__).parent
book = list(cycle())
assert len(book)==45
assert book[0]['meaning']['event']['target']['gap']=='source'
assert book[5]['meaning']['following']['event']['source']['owner']=='B'
assert book[6]['meaning']['first']['negative']
assert not book[6]['meaning']['following']['negative']
assert book[12]['meaning']['event']['source']=='yel'
assert book[33]['meaning']['force']=='ask content'
assert book[38]['movement']['orbit'] and book[38]['movement']['phase']=='resurrection'
assert book[38]['movement']['path']==('ascent','turn','death','orbit','resurrection')
assert book[-1]['meaning']['event']['adjuncts']=={'en':'malo'}
assert regional('Shalu{H02:L} sul.','upland') != regional('Shalu{H02:L} sul.')
assert regional('Hoyoyin.','upland')==regional('Hoyoyin.','court')
assert trajectory('sul{C01:C} tori{Q02:UL}').phase=='resistance'
assert trajectory('tori{Q02:UL} ettu resu').orbit is False
assert trajectory('mirem{V01:U} mirem{V01:D}').phase=='outward on both vertical arms'
assert path('mi{H02:L} ler nol{H02:R}')['visits']==[1,2,3,2]
assert path('hoyoyin lambu lous hoyoyin waggamashami thiel')['contacts'][-1]==0
state = Dialogue()
for line in ('Mi{H02:L} nar shalu{H02:R} rei ti{H02:L} yal.',
             'Mi{H02:L} nar shalu{H02:R} hei ti{H02:R} yal.'):
    event=state.turn('A',line)['event']
    assert event['target']['gap']==('source' if ' hei ' in line else 'target')
    assert event['target']['other']=='B'
for bad in ('Mi{H02:L} nar shalu{H02:R} rei ti{H02:R} yal.',
            'Mi{H02:L} nar shalu{H02:R} hei ti{H02:L} yal.',
            'Mi{H02:L} nar shalu{H02:R} hei ti{H02:R} sum.',
            'Waggamashami, da mi{H02:L} tes.',
            'Mi{H02:L} nar, sayi na{H02:L} sum.'):
    before = len(state.history)
    try:
        state.turn('A',bad)
    except ValueError:
        assert state.record is None and len(state.history)==before
    else:
        raise AssertionError(bad)
for row in book:
    ElementTree.fromstring(render_lines([row['text']],row['title'],2000))
    assert row['landing'] and row['court'] and row['upland']
with (root/'manuscript/analysis.json').open('w') as out:
    json.dump(book,out,ensure_ascii=False,indent=2)
print('45 lines, three registers, reference, scope, movement and error checks passed.')
for modifier in ('tolu','kuri','shalohe','bim','ser','sum','pem','nol','yel'):
    for head in ('hama','posh','han','sel'):
        word = modifier+'+'+head+'{H02:R}'
        assert pronunciation(word).endswith(pronunciation(head+'{H02:R}'))
        event = state.turn('A',f'Mi{{H02:L}} nar {word}.')['event']
        assert event['target']=={'head':head,'modifiers':[('compound',modifier)]}
        ElementTree.fromstring(render_lines([word],word))
print('36 new compounds passed pronunciation, role and rendering checks.')

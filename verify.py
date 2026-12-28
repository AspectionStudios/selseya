"""Contrast tests for the complete dialogue and regional edition."""
from settlements import Dialogue, family, bell, UPLAND
from language import LEXICON, render_lines
from history import change, comparisons
from xml.etree import ElementTree
from itertools import permutations
from copy import deepcopy

def rejected(d, line):
    prior = deepcopy(d)
    try:
        d.turn('A',line)
    except ValueError:
        assert d == prior
    else:
        raise AssertionError(line)


for start in ('Waggamashami ettu hoyoyin.', 'Hoyoyin.'):
    for pair in permutations(('Mãt.', 'Lous.')):
        d = Dialogue()
        d.turn('A',start)
        d.turn('B','Thiel nekū.')
        for speaker,line in zip('AB',pair):
            d.turn(speaker,line)
        d.turn('A','Asnakazé.')
        rejected(d,'Teluye mi{H02:L} sah.')
        result = d.turn('B','Teluye min{H02:L} melu yawi.')
        assert result['operations'] == (['narrow','action'] if pair[0]=='Mãt.' else ['action','narrow'])
        assert result['ground'] == ('orbit evoked by A' if start.startswith('W') else 'presupposed experience')
        assert result['value']['event']['binding'] == 'yawi'
        assert d.open_purpose is None
        rejected(d,'Teluye min{H02:L} melu yawi.')
        assert not d.active
for speaker in 'AB':
    other = 'B' if speaker=='A' else 'A'
    for negation in ('','ne '):
        for response in ('Ne.','Nei.'):
            d=Dialogue()
            q=d.turn(speaker,'Ti sai bana{H02:L} ettu '+negation+'sul?')
            answer=d.turn(other,response)
            assert answer['event']['source']['owner']==other
            assert answer['negative']==(bool(negation) != (response=='Ne.'))
            assert answer['event']==q['event']
            rejected(d,response)
d=Dialogue()
d.turn('A','Ti{H02:L} relu en mon?')
answer=d.turn('B','En rama.')
assert answer['event']['adjuncts']['en']=='rama' and answer['event']['source']=='B'
d.turn('A','Mi{H02:L} nar sui.')
assert d.commitments['A']['event']['target']=='A'
rejected(d,'Mi{H02:L} nar yawi.')
rejected(d,'Mi{H02:L} nar sui ti{H02:R}.')
assert d.turn('A','Naye mi{H02:L} nar ti{H02:R}.')['replaces']['target']=='A'
assert d.history[-2][2]['event']['target']=='A'
assert len(list(comparisons()))==54
assert change('syoru')==('shoru','shor')
assert change('kwori')==('wori','wor')
for stem,local in UPLAND.items():
    assert LEXICON[stem]['gloss']==LEXICON[local]['gloss']
    for side in ('L','R'):
        assert family(stem+'{H02:'+side+'}')['inscription']==local+'{H02:'+side+'}'
rows=list(bell())
assert len(rows)==96
assert rows[92]['analysis']['value']['event']['target']=='one another'
assert rows[92]['analysis']['operations']==['narrow','action']
assert rows[92]['analysis']['ground']=='orbit evoked by A'
dialect = Dialogue()
for row in rows:
    localized=row['local']['inscription']
    assert dialect.turn(row['speaker'],localized)['force']==row['analysis']['force']
    for line in (row['text'],localized):
        ElementTree.fromstring(render_lines([line],row['chapter'],2180))
print('96 turns in both varieties, 54 historical stems, 12 regional pairs and discourse contrasts passed.')
for question, answer, mode in [
    ('Ti{H02:L} nar kemu kora{H02:R}?','Ten.','count'),
    ('Mone ti{H02:L} rek?','Rau.','time'),
    ('Thiri ti{H02:L} dun?','Hiri.','manner'),
    ('Para ti{H02:L} rek?','Ban.','reason')]:
    d = Dialogue()
    assert d.turn('A',question)['unknown'] == mode
    result = d.turn('B',answer)
    assert result['unknown'] is None and result['event']['source']=='B'
    expected = answer[:-1].lower()
    if mode == 'count':
        assert result['event']['target']['modifiers']==[expected]
    else:
        assert result['event']['frame']==[expected]
print('Count, time, manner and reason answers retain the original references.')

"""End-to-end comparisons spanning lexical fusions, memory and completions."""
from speech import Dialogue
from copy import deepcopy
from language import pronunciation,render_lines,POSITIONS,PATHS
from trajectory import point
from living import play
from itertools import permutations
from embed import conversation
from pathlib import Path
from hashlib import sha256

def reject(d,s,l):
    snapshot=deepcopy(d)
    try:d.turn(s,l)
    except ValueError:assert snapshot==d
    else:raise AssertionError(l)

def run():
    scenes,_=conversation()
    for name,ts in scenes.items():
        report=play(dict(turns=ts,hand='manuscript'))
        assert not report.get('error'),(name,report.get('error'))
    opening=scenes['Remembering a friend'][1][1]
    n=0
    for a,b in [('A','B'),('B','A')]:
        for dest in [*POSITIONS,*PATHS]:
            for terms in permutations(['mi{H02:L}','melu{U02:'+dest+'}','shen{H02:R}']):
                d=Dialogue()
                first=d.turn(b,' '.join(terms)+'.')
                loc=(point(dest),)
                assert first['context']['movement']['places']==loc
                episode=d.turn(a,opening)
                assert episode['context']['other']['through']['departure']==loc
                assert episode['purpose_context']['ground']['departure']==loc
                assert episode['context']['orbit']['departure']==loc
                frozen=deepcopy(d.memory.motion)
                constraint=d.turn(a,'Mãt asnakazé.')
                assert constraint['required_places']==loc
                wrong='UL' if loc!=((-1,1),) else 'DR'
                reject(d,b,'Teluye mi{H02:L} melu{U02:'+wrong+'} shen{H02:R}.')
                right=d.turn(b,'Teluye mi{H02:L} nar~at'+dest+' shen{H02:R}.')
                assert not d.open_purpose and right['context']['proposed_motion']['places']==loc
                assert d.memory.motion==frozen
                n+=1
    print(n,'speaker, destination and word-order combinations preserved listener position through the original opening. Rejected and repaired across verbs.')
    for dest in ['UL','U>L','L>U']:
        d=Dialogue()
        d.turn('A','Nekū mãt melu{U02:'+dest+'}.')
        for other in ['UL','U>L','L>U']:
            if other!=dest:reject(d,'B','Teluye mi{H02:L} melu~at'+other+' shen{H02:R}.')
        d.turn('B','Teluye mi{H02:L} melu~at'+dest+' shen{H02:R}.')
    d=Dialogue()
    d.turn('B','Mi{H02:L} melu{U02:UL} shen{H02:R}.')
    d.turn('B','Naye mi{H02:L} melu{U02:DR} shen{H02:R}.')
    assert d.turn('A',opening)['context']['orbit']['departure']==((1,-1),)
    d=Dialogue()
    d.turn('A','Mi{H02:L} melu{U02:UL} shen{H02:R}{V02:D}.')
    q=d.turn('B','Asnakazé mey{H02:L}?')
    assert q['participant_views']['target']['interpretation']==['evidence']
    assert d.turn('A','Nei.')['context']['movement']['places']==((-1,1),)
    d=Dialogue()
    d.turn('A','Mi{H02:L} tori{Q02:UR}~leapL~resume.')
    assert d.memory.motion['"A"'].orbit
    assert d.turn('B','Ti{H02:L} resu~resume.')['context']['movement']['orbit']
    print('Ordered paths, perspective retention, cross-speaker continuation and correction passed.')
if __name__=='__main__':run()

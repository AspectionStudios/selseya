from language import *
from living import play
from speech import Dialogue,READINGS
from trajectory import point
from native import decode
from voice import chant,trial
from field import OPS
from copy import deepcopy
from collections import Counter
import csv,json,random
from usage import example
from embed import conversation

def invalid(d,sp,line):
    saved=deepcopy(d)
    try:d.turn(sp,line)
    except ValueError:assert d==saved;return
    raise AssertionError(line)

def attestation():
    mode=Counter()
    from voice import expansion
    with open('evidence/phonology.tsv') as f:
        for row in csv.DictReader(f,delimiter='\t'):
            kind=row['series'];x=row['item'];cue=row['creator_reading']
            if kind=='original':actual=pronunciation(x);class_='derived citation'
            elif kind in ('quadrant','path','fusion'):
                a,b=x.split(' ',1)
                axes=dict(zip('independent left right above below center upper-left upper-right lower-left lower-right'.split(),'I L R U D C UL UR DL DR'.split()))
                actual=trial(*a.split('+'),axes.get(b,'R>U' if b.startswith('right') else 'U>R'))
                class_='calibrated spatial'
            elif kind=='clarification':actual=chant(x);class_='cue'
            else:
                actual=chant(x);class_='measured grades and pairs'
            assert actual.casefold()==cue.replace('KZK','KEE-ZUCK-KZEE').casefold(),(x,actual,cue)
            mode[class_]+=1
    assert sum(mode.values())==68
    print('Sound record coverage, with capitalization normalized and KZK expanded',dict(mode))

def run():
    attestation()
    old=READINGS.copy()
    try:
        READINGS.clear()
        for speaker in ['A','B']:
            other='B' if speaker=='A' else 'A'
            for direction in [*POSITIONS,*PATHS]:
                p=point(direction)
                def one(word):return word+'{U02:'+direction+'}'
                d=Dialogue()
                d.turn(other,'Mi{H02:L} '+one('melu')+' shen{H02:R}.')
                for w in ('waggamashami','ettu','hoyoyin','thiel','nekū','mãt','lous','asnakazé','lambu','mazkad'):
                    r=d.turn(speaker,one(w)+'.')
                    assert r['context']['inflections'][0]['position']==(p,)
                    assert 'contacts' not in r
                assert d.memory.episodes[0]['return_to']['location']==(p,)
                assert d.open_purpose['required_places']==(p,)
                assert d.open_purpose['purpose_context']['ground']['episode']==1
                assert r['context']['other']['from_view']['position']==(p,)
                invalid(d,other,'Teluye mi{H02:L} hal.')
                r=d.turn(other,'Teluye mi{H02:L} '+one('nar')+' shen{H02:R}.')
                assert not d.open_purpose and not r['context']['proposed_motion']['adopted']
                d=Dialogue()
                d.turn(other,'Mi{H02:L} '+one('melu')+' shen{H02:R}.')
                opening=' '.join(map(one,'waggamashami ettu hoyoyin thiel nekū mãt lous asnakazé lambu mazkad'.split()))
                r=d.turn(speaker,opening)
                assert len(r['context']['inflections'])==10
                assert 'contacts' not in r and r['operations']==['narrow','action']
                assert d.turn(other,'Teluye mi{H02:L} nar~at'+direction+' shen{H02:R}.')['force']=='named purpose'
    finally:READINGS.update(old)
    print('Both speakers × 17 placements × ten inherited operators, independently and in one opening. Measurements removed during tests.')
    d=Dialogue()
    d.turn('B','Mi{H02:L} melu{U02:UL} shen{H02:R}.')
    d.turn('A','Waggamashami{U02:UR}.')
    invalid(d,'A','Ettu{U02:UR}.')
    d.turn('A','Ettu{U02:UL}.')
    d.turn('B','Mi{H02:L} nar{U02:D} shen{H02:R}.')
    d.turn('A','Waggamashami ettu.')
    assert d.turn('A','Asnakazé{U02:UL}.')['context']['appeal']['episode']==1
    invalid(d,'A','Asnakazé{U02:DR}.')
    assert d.turn('A','Nekū.')['purpose_context']['ground']['episode']==1
    d.turn('A','Mãt{U02:UL}.')
    invalid(d,'B','Teluye mi{H02:L} nar{U02:UR} shen{H02:R}.')
    d.turn('A','Mãt mãt mãt mãt mãt.')
    assert d.turn('B','Teluye mi{H02:L} nar{U02:UL} shen{H02:R}.')['cycles'][0]['held']['required_places']==((-1,1),)
    d=Dialogue()
    d.turn('A','Nekū mãt{U02:UL} lous?')
    assert not d.open_purpose
    d.turn('B','Ne.');assert not d.open_purpose
    d.turn('A','Nekū mãt{U02:UL} lous?')
    d.turn('B','Nei.');assert d.open_purpose['required_places']==((-1,1),)
    d=Dialogue()
    d.turn('A','Mi{H02:L} ler{H01:L} nol{H02:R}.')
    d.turn('B','Ti{H02:L} ne ler{H01:R} nol{H02:R}.')
    r=d.turn('A','Mi{H02:L} ler{C02:C} nol{H02:R}.')
    assert len(r['context']['center']['layers'])==2 and r['context']['support']['status']=='both'
    r=d.turn('B','Ti{H02:L} ler{C01:C} nol{H02:R}.')
    assert 'layers' not in r['context']['center'] and r['context']['center']['intersection']
    d=Dialogue()
    d.turn('A','Mi{H02:L} resu~resume, wan mi{H02:L} tori{Q02:UL}.')
    assert d.memory.motion['"A"'].orbit
    d.turn('A','Ettu ettu.')
    assert not d.memory.motion['"A"'].orbit
    print('Indexed recall, deliberate interruption, confirmation and rejection, recursion across turns, intersection vs overlay, and background-first clauses passed.')
    for i in range(3,6):
        s=' '.join('lambu mazkad asnakazé nekū mãt'.split()[:i])
        r=play(dict(turns=[['A',s]],hand='ancestral'))['rows'][0]
        assert [r['tour']['route'].count(x) for x in s.split()]==r['contacts']
    print('Documented contact traversals and inferred bounce agree with their counts.')
    # Contexts of unseen combinations exercise the same entry point used by the browser.
    rng=random.Random(4491)
    verbs=[w for w,v in LEXICON.items() if v['frame'].startswith('transitive')]
    nouns=[w for w,v in LEXICON.items() if v['class']=='N' and w not in SACRED]
    for i in range(250):
        x,y=rng.sample(verbs,2);noun=rng.choice(nouns)
        place=rng.choice([*POSITIONS,*PATHS]);sp=rng.choice(['A','B']);other='A' if sp=='B' else 'B'
        t=[[sp,'Mi{H02:L} '+x+'{U02:'+place+'} '+noun+'{H02:R}.'],
           [other,'Waggamashami ettu hoyoyin.'],[other,'Nekū lous mãt asnakazé.'],
           [sp,'Teluye mi{H02:L} '+y+'~at'+place+' '+noun+'{H02:R}.']]
        row=play(dict(turns=t,hand=HANDS[i%3]))
        assert 'error' not in row,(t,row.get('error'))
        assert not row['rows'][-1]['purpose']
        assert decode(row['rows'][0]['svg'])[1].lower()==t[0][1].lower()
    print('250 seeded cross-verb, noun and position combinations with four turns each passed. These are syntax trials, not judgments of naturalness.')
if __name__=='__main__':run()

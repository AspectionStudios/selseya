"""New utterances with manually specified role expectations and mutations."""
from speech import Dialogue
from test_integral import invalid
from language import *
from ellipsis import FORMS,options
from families import WORDS,HEADS
from native_test import recover
from living import play
from copy import deepcopy
from bridge import explain
from random import Random
from varieties import GRADES,BASE
def check():
    rng=Random(76193)
    trans=[w for w,r in LEXICON.items() if r['class']=='V' and r['frame']=='transitive' and w not in ('pu','we')]
    names=[w for w,r in LEXICON.items() if r['class']=='N' and w not in SACRED]
    n=0
    for i in range(240):
        sp,other=('A','B') if i%2 else ('B','A')
        w=rng.choice(trans);o=rng.choice(names)
        prior=Dialogue()
        negative=bool(i%3)
        prior.turn(sp,'Mi{H02:L} '+('ne ' if negative else '')+w+' '+o+'{H02:R}.')
        o=BASE.get(o,o)
        for line,s,t in [('Eha sum.',sp,None),('Ehi sum.',o,None),('Eho nar.',sp,o),('Ohe nar.',o,sp),('Ehe mi{H02:L} ler.',other,o),('Ehu mi{H02:L} ler.',other,sp),('Eya.',other,o),('Eyo.',other,o),('Eyi?',sp,o)]:
            d=deepcopy(prior)
            r=d.turn(other,line)
            assert (r['event']['source'],r['event'].get('target'))==(s,t),(line,r)
            if line.startswith(('Ey','ey')):
                assert r['negative']==(negative!=(line=='Eyo.'))
            if line=='Eyi?':
                assert len(d.memory.traces)==1
                a=d.turn(sp,'Nei.');assert a['event']==r['event']
            n+=1
    print(n,'role, reversal, response and speaker changes from 240 seeded contexts')
    for hand in HANDS:
        use_hand(hand)
        for b in WORDS:
            for h in HEADS:
                w=b+'+'+h
                line='Mi{H02:L} nar '+w+'{H02:R}.'
                d=Dialogue()
                r=d.turn('A',recover(line,hand))
                assert WORDS[b][h] in explain(r,'A'),(w,explain(r,'A'))
                q=d.turn('B','Ehi hal.')
                assert r['event']['target']==q['event']['source']
    print('100 conventional combinations in all three hands with target-to-source carry')
    for a in [*POSITIONS,*PATHS]:
        d=Dialogue();m='{R21:'+a+'}'
        d.turn('A','Mi{H02:L} melu'+m+' shen{H02:R}.')
        d.turn('B','Mi{H02:L} nar{U02:'+a+'} kora{H02:R}.')
        assert d.turn('A','Ehi'+m+' sum.')['event']['source']=='shen'
        assert d.turn('B','Ehi{U02:'+a+'} sum.')['event']['source']=='kora'
        invalid(d,'A','Ehi{R19:'+a+'} sum.')
    print('17 endpoint and route choices contrasted with older root-specific choices')
    d=Dialogue()
    d.turn('A','Mi{H02:L} nar{R21:UL} shen{H02:R}.')
    d.turn('A','Naye mi{H02:L} nar{R21:DR} kora{H02:R}.')
    invalid(d,'B','Ehi{R21:UL} sum.')
    assert d.turn('B','Ehi{R21:DR} sum.')['event']['source']=='kora'
    d=Dialogue()
    d.turn('A','Mi{H02:L} nar ti sai bana sai yel{H02:R}.')
    x=d.turn('B','Ehe mi{H02:L} melu.')
    assert x['event']['target']==dict(head='yel',owner=dict(head='bana',owner='B'))
    d.turn('B','Mi{H02:L} melu{R21:UL}~orbit shen{H02:R}.')
    assert d.turn('A','Eya.')['context']['movement']['orbit']
    d.turn('A','Nekū mãt lous.')
    d.turn('A','Mãt melu{R21:UL}.')
    invalid(d,'B','Teluye eho melu{R17:UL}.')
    assert d.turn('B','Teluye eho melu{R21:UL}.')['force']=='named purpose'
    print('Corrections, nested possessors, orbital echo, purpose restrictions and rollback passed')
    for k in FORMS:invalid(Dialogue(),'A',k+'.')
    d=Dialogue()
    d.turn('A','Mi{H02:L} nerish neru{H02:R}?')
    invalid(d,'B','Eya.')
    d=Dialogue()
    d.turn('A','Mi{H02:L} ne melu{R21:UL} shen{H02:R}.')
    invalid(d,'B','Ehi{U02:UL} sum.')
    assert d.turn('B','Ehi{R21:UL} sum.')['event']['source']=='shen'
    print('No antecedent from a question or an empty exchange')
if __name__=='__main__':check()

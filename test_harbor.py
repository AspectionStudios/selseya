"""Question repair. Expected facts come from a separate draw before the dialogue."""
from speech import Dialogue
from language import HANDS,POSITIONS,PATHS,use_hand
from native_test import recover
from test_integral import invalid
from random import Random
from copy import deepcopy
import csv

def check():
    rng=Random(34219)
    n=0
    for hand in HANDS:
        use_hand(hand)
        for pos in [*POSITIONS,*PATHS]:
            for sp,other in [('A','B'),('B','A')]:
                for yes in (False,True):
                    who=rng.choice(['shen','bana','mey','thena'])
                    obj=rng.choice(['kora','taran','seluk','ram','neru'])
                    mark='{R21:'+pos+'}'
                    plain='{U02:'+pos+'}'
                    d=Dialogue()
                    def say(s,t):return d.turn(s,recover(t,hand))
                    say(sp,'Ti{H02:L} melu'+mark+' shay{H02:R}?')
                    say(sp,'Rak{H02:L} yer'+plain+'?')
                    say(other,who+'{H02:L}.')
                    invalid(d,sp,'Senuy'+mark+'?')
                    invalid(d,other,'Senuy{R19:'+pos+'}?')
                    assert say(other,'Senuy'+mark+'?')['question_turn']==1
                    old=deepcopy(d.memory)
                    g=say(other,obj+'{H02:R}?')
                    assert d.memory==old and g['event']['target']==obj and g['event']['source']==other
                    invalid(d,other,'Senuy{H02:L}?')
                    say(sp,'Senuy.')
                    t=say(sp,'Nei.' if yes else 'Ne.')
                    assert t['negative']==(not yes) and t['event']==g['event']
                    if not yes:
                        assert d.pending['unknown']=='target'
                        a=say(other,'Mi sai bana sai yel{H02:R}.')
                        assert a['event']['target']==dict(head='yel',owner=dict(head='bana',owner=other))
                    assert not d.pending
                    assert say(other,'Senuy'+plain+'?')['question_turn']==2
                    assert say(other,'Mi{H02:L}.')['event']['source']==other
                    n+=1
    print(n,'interrupted conversations recovered from unlabeled drawings with speaker swap, acceptance, rejection, nested ownership and rollback')
    for question,guess,fix in [
        ('Ti{H02:L} nar kemu kora{H02:R}?','Ten?','Shal.'),
        ('Ti{H02:L} yoi dun mone?','Rauri?','Rauri.'),
        ('Mey{H02:L} sum en mon?','En koram?','En posh.'),
        ('Rak{H02:L} yer?','Mi sai bana{H02:L}?','Shen{H02:L}.')]:
        a,b=Dialogue(),Dialogue()
        for d in (a,b):d.turn('A',question)
        expected=a.turn('B',fix)
        b.turn('B',guess)
        b.turn('A','Ne.')
        actual=b.turn('B',fix)
        assert all(actual.get(k)==expected.get(k) for k in ['event','perspective','negative','force'])
    print('Four repaired answers match direct responses')
if __name__=='__main__':check()

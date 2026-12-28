from language import *
from native_test import recover
from pairing import LETTERS as ALPH,crossing
from living import play
from speech import Dialogue
from test_integral import invalid
from spatial import construe,stages
from voice import chant
import csv
def sweep():
    routes=[*POSITIONS,*PATHS,'O']
    n=0
    with open('pair-readings.tsv','w') as f:
        writer=csv.writer(f,delimiter='\t')
        writer.writerow(['host','guest','joining','spelling','citation','sense'])
        for a,host in ALPH.items():
            for b,guest in ALPH.items():
                forms={}
                for d in routes:
                    word=host+'{'+b+':'+d+'}'
                    v=construe(parse_word(word)[2])
                    assert stages(v,'melu')==[[('in','') if d in ('C','O') else ('at',d)]]
                    reading=pronunciation(word)
                    assert chant(word)==reading and reading not in forms,(word,reading,forms.get(reading))
                    forms[reading]=word
                    writer.writerow([host,guest,d,word,reading,v['interpretation'][0]])
                    n+=1
    print(n,'minimal pair forms with 18 distinct citation readings per ordered pair')
    for hand in HANDS:
        use_hand(hand)
        seen=set()
        for a,host in ALPH.items():
            for b in ALPH:
                for d in routes:
                    w=host+'{'+b+':'+d+'}'
                    assert recover(w,hand)==w
                    seen.add(re.sub(r' (?:aria-label|data-sign|class)="[^"]*"','',render_word(w,0,0)))
        assert len(seen)==n
        print(hand,len(seen),'distinct label-free vector groups recovered')
    for w in ['melu{R17:C}{R21:U@3}~orbit','mãt{R19:O@2}','melu{R01:UL}{R02:UR}{R03:DL}{R04:DR}{R05:U}{R06:D}{R07:L}{R08:R}{R09:C}']:
        assert parse_word(recover(w,hand))==parse_word(w)
    for mode in ['O','C','R>U','U>R','UL']:
        d=Dialogue()
        d.turn('A','Nekū mãt lous.')
        x='{R21:'+mode+'}'
        d.turn('A','Mãt melu'+x+'.')
        for wrong in [x.replace('R21','R19'),x.replace('}','@2}'),'{R21:'+('C' if mode=='O' else 'O')+'}']:
            invalid(d,'B','Teluye mi{H02:L} melu'+wrong+' shen{H02:R}.')
        d.turn('B','Teluye mi{H02:L} melu'+x+' shen{H02:R}.')
        assert not d.open_purpose
    d=Dialogue()
    d.turn('A','Mi{H02:L} ler{R21:L} nol{H02:R}.')
    d.turn('B','Ti{H02:L} ne ler{R21:R} nol{H02:R}.')
    r=d.turn('A','Mi{H02:L} ler{R21:O} nol{H02:R}.')
    assert len(r['context']['center']['layers'])==2
    assert d.turn('A','Mi{H02:L} ler{R21:C} nol{H02:R}.')['context']['center']['intersection']
    d=Dialogue()
    d.turn('A','Nekū mãt lous.')
    d.turn('A','Mãt shen{H02:R}{R21:UL@2}.')
    invalid(d,'B','Teluye mi{H02:L} melu{R21:UL@2} shen{H02:R}.')
    d.turn('B','Teluye mi{H02:L} melu shen{H02:R}{R21:UL@2}.')
    for bad in ('ma{R00:L}','ma{R25:R}','ma{R01:DD}','ma{R01:O}{R23:C}','ma{R12:R@4}','ma{U02:O}'):
        try:parse_word(bad)
        except ValueError:continue
        raise AssertionError(bad)
    print('Root-specific purpose, refusal and repair, overlay, intersection, all nine simultaneous seats and invalid forms passed')
if __name__=='__main__':sweep()

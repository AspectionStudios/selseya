"""Check a test set of meanings without using the renderer to generate expected answers."""
from varieties import *
from speech import Dialogue
from living import play
from embed import conversation
from native_test import recover
from test_integral import invalid
from language import use_hand,HANDS
from copy import deepcopy
def salient(r):
    return tuple(r.get(k) for k in ('event','force','negative','perspective','participant_views','value','required_roots','saying'))
def check():
    from bridge import compose
    for short,(full,english) in FAMILIAR.items():
        assert compose(english)==short
        for sp in 'AB':
            a,b=Dialogue(),Dialogue()
            r=a.turn(sp,short)
            assert salient(r)==salient(b.turn(sp,full))
            assert r['familiar']==english
    print('16 familiar responses from English and both speaker positions')
    print('Nouns and aspect grades')
    for w in NOUNS:
        for x in NOUNS[w].values():
            assert LEXICON[x]['gloss']==LEXICON[w]['gloss']
            d=Dialogue()
            d.turn('A','Mi{H02:L} nar '+x+'{H02:R}.')
            r=d.turn('B','Ti{H02:L} ne nar '+w+'{H02:R}.')
            assert r['context']['support']['status']=='both',(x,r)
    n=0
    for w in GRADES:
        for aspect,g in GRADES[w].items():
            for direction in ('L','U>R','O','D','DL'):
                for neg in ('','ne '):
                    suffix='{R21:'+direction+'}'+(' sel{H02:R}' if LEXICON[w]['frame'].startswith('transitive') else '')+'.'
                    line='Mi{H02:L} '+neg+g+suffix
                    r=Dialogue().turn('A',line)
                    e=r['event']
                    assert e['aspect']==aspect and e['relation']==w and r['negative']==bool(neg)
                    assert r['perspective']['docks'][0]['joining']==direction
                    n+=1
    print(n,'grade, polarity and geometry combinations')
    for v,w in SAYINGS:
        for src in ('mi','na','tin'):
            r=Dialogue().turn('A',src+'{H02:L} ne '+v+' '+w+'{H02:R}?')
            assert r['saying']['sense']==SAYINGS[v,w][0] and r['negative']
            literal=Dialogue().turn('A',src+'{H02:L} '+v+' se '+w+'{H02:R}.')
            assert 'saying' not in literal
    print('32 expressions with negation, 3 subjects and literal contrast')
    for bad in ('Mi{H02:L} nai dun.','Mi{H02:L} ne dun nai.','Mi{H02:L} tamu pom toma{H02:R}.','Mi{H02:L} pom nai nai toma{H02:R}.'):
        invalid(Dialogue(),'A',bad)
    counts=0
    for title,turns in conversation()[0].items():
        original=Dialogue()
        trial={z:Dialogue() for z in ('landing','heights','delta','court')}
        for who,line in turns:
            src=original.turn(who,line)
            for z,(out,sound) in readings(line).items():
                try:
                    r=trial[z].turn(who,out)
                    assert salient(r)==salient(src),(title,line,z,out,str(salient(r))[:200],str(salient(src))[:200])
                    assert sound
                except Exception:
                    print(title,who,line,z,out);raise
                counts+=1
    print(counts,'regional replay turns with matching force, event, polarity, perspectives and restrictions')
if __name__=='__main__':check()

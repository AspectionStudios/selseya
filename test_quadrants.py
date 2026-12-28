from language import *
from trajectory import *
from syntax import Motion
from speech import Dialogue
from xml.etree.ElementTree import fromstring
from copy import deepcopy
from itertools import product
import random

def reject(d,line):
    old=deepcopy(d)
    try:d.turn('A',line)
    except ValueError:assert d==old
    else:raise AssertionError(line)

def enact(d,stages,sp='A',who='Mi'):
    return d.turn(sp,who+'{H02:L} rimu'+stages+'.')['context']['movement']

def main():
    identity='~goU~turn~bendDL~orbit~leapL~resume'
    samples=['~outU&outD~in','~fromC~orbit','~fromUL~orbit~back',identity]
    for hand in HANDS:
        use_hand(hand)
        book=glyphbook()
        for code,c in inventory():
            stem='rimu'
            prefix='~goU' if code.startswith('&') and point(re.sub('^[&a-z]+','',code))!=(0,1) else '~goD' if code.startswith('&') else ''
            if 'swing' in code:prefix=prefix.replace('~go','~swing')
            doc=fromstring(render_lines([stem+prefix+code],''))
            g=doc.find('.//*[@class="trajectory"]')
            for e in g.iter():
                for key in ['data-sign','aria-label','class']:e.attrib.pop(key,None)
            assert decode(g,book)==prefix+code
        for line in samples:
            g=fromstring(render_lines(['rimu'+line],'')).find('.//*[@class="trajectory"]')
            assert decode(g,book)==line
    print(len(book),'distinct stage drawings per hand. All three hands decoded without sign names or Latin labels.')
    for sp in ('A','B'):
        d=Dialogue();m=enact(d,identity,sp)
        assert m['places']==((-1,0),) and m['orbit']
        assert [x[2] for x in m['frames']]==[False]*3+[True]*3
        assert enact(d,'~leapL','B' if sp=='A' else 'A','Ti')['orbit']
        assert not enact(Dialogue(),identity.replace('~leapL~resume','~cut~leapL'),sp)['orbit']
    d=Dialogue()
    for wrong in ('~stayU','~goC','~goU&outU','~resume','~goU~fromD','~atRR','~outU&in','~orbit~cut~resume'):
        reject(d,'Mi{H02:L} rimu'+wrong+'.')
    reject(d,'Mi~goU{H02:L} rimu.')
    assert enact(d,'~outU&outD')['places']==((0,1),(0,-1))
    assert enact(d,'~in')['phase']=='convergence'
    assert enact(d,'~stay')['phase']=='remain centered'
    assert enact(d,'~orbit')['recognized']
    d.turn('A','Naye mi{H02:L} rimu~atDL.')
    assert not d.memory.motion['"A"'].orbit
    reject(d,'Mi{H02:L} rimu~stay.')
    d=Dialogue()
    for line in ['Mi{H02:L} rimu~orbit?','Mi{H02:L} ne rimu~orbit.','Mi{H02:L} rimu~orbit tash.']:
        d.turn('A',line)
        assert not d.memory.motion
    d.turn('A','Mi{H02:L} rimu~orbit?')
    d.turn('B','Nei.')
    assert d.memory.motion['"A"'].orbit
    d.turn('B','Waggamashami ettu hoyoyin.')
    assert d.memory.motion['"A"'].orbit
    d.turn('B','Ettu.')
    assert not d.memory.motion['"A"'].orbit
    for start in POSITIONS:
        d=Dialogue();enact(d,'~at'+start,'B')
        d.turn('A','Waggamashami ettu hoyoyin.')
        e=d.memory.episodes[0]
        assert e['entry']==e['return_to'] and e['entry']['location']==(point(start),)
        assert e['entry']['excursion'][-1][1]==(point(start),)
    assert enact(Dialogue(),'~fromUL~orbit~back')['places']==((-1,1),)
    d=Dialogue();r=d.turn('A','Mi{H02:L} melu~fromDL~goUL shen{H02:R}.')
    q=d.turn('B','Asnakazé mey{H02:L}?')
    assert q['perspective']['chain']==r['perspective']['chain']
    assert d.turn('A','Nei.')['context']['movement']['subject']=='mey'
    print('Listener return from nine positions, repair, orbit interruption, questions, negative and hearsay, group carry and simultaneous arms passed.')
    count=0
    for w,row in LEXICON.items():
        if not row['frame'].startswith('transitive'):continue
        for h,v in product('LR','UD'):
            variants=[v+h,v+'>'+h,h+'>'+v]
            rs=[Dialogue().turn('A','Ti{H02:R} '+w+'~go'+t+' mi{H02:L}.') for t in variants]
            assert len({pronunciation(w+'~go'+t) for t in variants})==3
            assert all(r['event']==rs[0]['event'] for r in rs)
            assert len({r['context']['movement']['places'] for r in rs})==1
            assert len({r['context']['movement']['path'] for r in rs})==3
            count+=3
    rng=random.Random(3802)
    for _ in range(500):
        codes=rng.choices(['~goU','~bendDL','~cut','~leapL','~orbit','~near','~outU&outD','~in','~turn','~crossDR'],k=10)
        one=enact(Dialogue(),''.join(codes))
        d=Dialogue()
        for c in codes:many=enact(d,c)
        assert all(one[k]==many[k] for k in ('path','places','recognized','orbit','frames'))
    print(count,'same-event route readings and 500 seeded ten-stage chain vs separate-turn comparisons passed.')
if __name__=='__main__':main()

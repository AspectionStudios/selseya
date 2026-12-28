from speech import Dialogue,READINGS
from voice import trial,expansion,chant
from language import *
from cadence import flow,connected
import csv,itertools,copy,hashlib
from xml.etree import ElementTree as ET
def rows(key):
    return list(csv.reader(open('evidence/'+key+'.tsv'),delimiter='\t'))[1:]
def invalid(f):
    try:f()
    except ValueError:return
    raise AssertionError(f)
def run():
    if not Path('evidence/transcript.txt').exists():
        print('Private transcript absent. Skipping transcript hash only.')
    else:
        assert hashlib.sha256(Path('evidence/transcript.txt').read_bytes()).hexdigest()=='92d3740eff07352cccaba67e2acb742b7ba489dacea65de91c9c087493cba080'
    for name,_,sha,_ in rows('svg-register'):
        assert hashlib.sha256(Path('evidence',name).read_bytes()).hexdigest()==sha
    counts={}
    for t,x,y,_ in rows('phonology'):
        if t=='original':actual=expansion(x)[0]
        elif t in ('fusion','quadrant','path'):
            a,b=x.split(' ',1)
            d=dict(zip('independent left right above below center upper-left upper-right lower-left lower-right'.split(),'I L R U D C UL UR DL DR'.split()))
            actual=trial(*a.split('+'),d.get(b,'R>U' if b.startswith('right') else 'U>R'))
        elif t in ('increment','terminal','phrase'):actual=chant(x);y=y.replace('KZK','KEE-ZUCK-KZEE')
        else:continue
        assert actual.lower()==y.lower(),(x,actual,y)
        counts[t]=counts.get(t,0)+1
    print('Calibrated forms and stored alternants',counts)
    assert all('KZEE' not in chant(x) for x in ('nazka','bazka','mizka','makza','mazku','azkad'))
    for head in ('sa','ri','du','pe'):
        assert len({trial(head,'z',r) for r in ('UR','U>R','R>U')})==3
    assert pronunciation('melu{H01:L}')!=pronunciation('melu{H01:L@3}')
    a='mirem{V01:U}{V01:D}';b='mirem{V01:D}{V01:U}'
    assert pronunciation(a)==pronunciation(b)
    invalid(lambda:parse_word('melu{V01:U}{V02:U}'))
    assert connected('mi melu{V01:U} ti').split()[0].endswith('j')
    for hand in HANDS:
        use_hand(hand)
        assert render_lines([a],'a')==render_lines([b],'a').replace(b,a)
        for cell in range(1,6):
            for dest in PATHS:
                word='mirem{U02:'+dest+'@'+str(cell)+'}{C01:C}'
                assert pronunciation(word)
                ET.fromstring(render_lines([word],word))
    cases=rows('syntax-contacts')
    hits=total=exact=0
    with open('estimated-contacts.tsv','w') as f:
        writer=csv.writer(f,delimiter='\t')
        writer.writerow(['case','order','reported','model','matches','measured'])
        for name,line,contacts,_ in cases:
            values=flow(line)['visits']
            assert len(values)==len(contacts.split())
            pairs=[(int(i),j) for i,j in zip(contacts.split(),values) if i!='?']
            n=sum(i==j for i,j in pairs)
            hits+=n;total+=len(pairs);exact+=n==len(pairs)
            writer.writerow([name,line,contacts,' '.join(map(str,values)),n,len(pairs)])
    print('Contact fit on reported positions including inferred counts',hits,total,'all known entries in row matched',exact,len(cases))
    save=READINGS.copy()
    try:
        READINGS.clear()
        for _,line,*_ in cases:
            d=Dialogue();r=d.turn('A',line)
            if line.startswith('waggamashami ettu'):
                assert not d.active and d.record and 'action' in d.open_purpose['operations']
                assert 'contacts' not in r
                invalid(lambda:d.turn('B','Teluye mi{H02:L} hal.'))
                assert d.turn('B','Teluye mi{H02:L} melu ti{H02:R}.')['force']=='named purpose'
    finally:READINGS.update(save)
    for x,y in [('nekū','mãt'),('lambu','mazkad')]:
        assert sorted(Dialogue().turn('A',' '.join(p))['context']['arrangement'] for p in set(itertools.permutations([x,x,y,y])))==sorted(['nested','alternating','grouped']*2)
    assert Dialogue().turn('A','Nekū mi{H02:L} hal.')['force']=='named purpose'
    d=Dialogue()
    d.turn('A','Nekū mãt mi{H02:L}.')
    d.turn('A','Mãt shen{H02:R}.')
    saved=copy.deepcopy(d.__dict__)
    invalid(lambda:d.turn('B','Teluye mi{H02:L} melu shen{H02:R}.'))
    assert saved==d.__dict__
    d.turn('B','Teluye ti{H02:L} melu shen{H02:R}.')
    for interrupt in [True,False]:
        d=Dialogue()
        for w in ['rek ga neth','relu en neth','tori{Q02:UR}','mas','resu']:
            if interrupt and w=='resu':d.turn('B','Ettu.')
            move=d.turn('A','Mi{H02:L} '+w+'.')['context']['movement']
        assert move['orbit']!=interrupt
        assert len(d.turn('A','Mi{H02:L} '+a+'.')['perspective']['arms'])==2
    for pred in ('melu','wim'):
        for pos in ('R>U','U>R','UR','DL','L>D','D>L'):
            r=Dialogue().turn('A','Mi{H02:L}{V02:D} '+pred+'{U02:'+pos+'} ti{H02:R}.')
            assert r['participant_views']['source']['interpretation']==['evidence']
            assert r['perspective']['docks'][0]['path']==pos
    comparisons=0
    for w in LEXICON:
        if w in SACRED:
            invalid(lambda:pronunciation(w+'{U02:UR}'))
            continue
        for x,y in itertools.product('LR','UD'):
            left,right=[pronunciation(w+'{U02:'+p+'}') for p in (x+'>'+y,y+'>'+x)]
            assert left!=right,(w,x,y)
            comparisons+=1
    print(comparisons,'reverse-route comparisons on nonsacred dictionary entries distinguished')
    count=0
    for verb,row in LEXICON.items():
        if not row['frame'].startswith('transitive'):continue
        for x,y in itertools.product('LR','UD'):
            forms=[verb+'{U02:'+r+'}' for r in (x+'>'+y,y+'>'+x)]
            assert pronunciation(forms[0])!=pronunciation(forms[1]),forms
            for form in forms:
                text='Ti{H02:R} '+form+' mi{H02:L}{V02:U}.'
                r=Dialogue().turn('B',text)
                assert r['event']==dict(source='B',relation=verb,target='A',frame=[])
                assert r['participant_views']['source']['interpretation']==['discovery']
                count+=1
    print(count,'ordered predicate forms kept the same roles and contrasted with the reverse path')
    d=Dialogue()
    for direction in 'UD':
        last=d.turn('A','Mi{H02:L} mirem{V01:'+direction+'}.')
    assert last['context']['movement']['phase']=='outward down'
    print('Deletion, pairing, role restriction, rollback, motion, novel views and three-hand rendering passed.')
if __name__=='__main__':run()

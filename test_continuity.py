from speech import Dialogue,READINGS
from language import LEXICON,render_lines,pronunciation
from itertools import permutations
from bridge import compose,explain
from copy import deepcopy
from xml.etree import ElementTree as ET
import csv
from cadence import connected
from pathlib import Path

def bad(d,line,s='B'):
    snap=deepcopy(d)
    try:d.turn(s,line)
    except ValueError:assert snap==d
    else:raise AssertionError(line)
def evaluate():
    verbs=[k for k,r in LEXICON.items() if r['frame'].startswith('transitive')]
    cases=0
    for verb in verbs:
        for terms in permutations(('Mi{H02:L}',verb,'ti{H02:R}')):
            d=Dialogue()
            r=d.turn('A',' '.join(terms)+'.')
            assert r['event']==dict(source='A',relation=verb,target='B',frame=[])
            expected=dict(r['event'])
            if terms[0]==verb:
                answer='melu' if verb!='melu' else 'nar'
                wrong='mey{H02:L}'
                expected['relation']=answer
            elif terms[0].endswith(':L}'):
                expected['source']='mey'
                answer='mey{H02:L}';wrong='mey{H02:R}'
            else:
                expected['target']='mey'
                answer='mey{H02:R}';wrong='mey{H02:L}'
            bad(d,'Asnakazé '+wrong+'.')
            q=d.turn('B','Asnakazé '+answer+'?')
            assert q['event']==expected and len(d.memory.traces)==1
            assert d.turn('A','Nei.')['event']==expected
            cases+=1
    print(len(verbs),'transitive verbs,',cases,'ordered contexts, each with a rejected replacement, a valid question and uptake')
    for a,b in [('A','B'),('B','A')]:
        d=Dialogue()
        for l in ['Waggamashami, tale mi{H02:L} sul.','Nekū, shei lambu.','Lambu, gai mazkad.','Mi{H02:L} wal, sayi waggamashami.']:
            d.turn(a,l)
            assert not d.active and not d.memory.episodes and not d.open_purpose and not d.memory.recognition
        assert len(d.memory.traces)==1
        d.turn(a,'Waggamashami.')
        d.turn(a,'Mi{H02:L} melu ti{H02:R}.')
        d.turn(b,'Ti{H02:L} ne melu mi{H02:R}.')
        assert d.history[-1][2]['context']['alignment']=='disputed'
        r=d.turn(b,'Naye ti{H02:L} melu mi{H02:R}.')
        assert r['context']['alignment']=='shared' and d.memory.traces[2]['superseded']==4
        d.turn(b,'Ettu.')
        d.turn(a,'Thiel.')
        d.turn(a,'Mi{H02:L} dun.')
        r=d.turn(a,'Asnakazé se sai sel?')
        assert r['event']['source']==a and r['recovered']==4 and r['event']['target']==b
        d.turn(b,'Senuy.')
        assert d.turn(b,'Ne.')['negative']
        d.turn(b,'Waggamashami.')
        bad(d,'Asnakazé se sai sel?')
        assert d.turn(b,'Asnakazé ti sai sel?')['event']['relation']=='dun'
        bad(d,'Waggamashami, da mi{H02:L} melu.')
        bad(d,'Naye.')
        bad(d,'Ti{H02:L} nar ti{H02:R} hei.')
        bad(d,'Lambu. Ettu.')
        d=Dialogue()
        d.turn(a,'Waggamashami ettu hoyoyin.')
        d.turn(b,'Asnakazé.')
        d.turn(b,'Thiel.')
        d.turn(a,'Mãt.')
        d.turn(a,'Nekū.')
        d.turn(b,'Lous.')
        r=d.turn(b,'Teluye min{H02:L} wim yawi.')
        assert r['operations']==['narrow','action'] and r['purpose_context']['ground']['status']=='retained'
        assert not d.memory.traces and not d.open_purpose
        d=Dialogue()
        r=d.turn(a,'Waggamashami asnakazé mazkad hoyoyin lambu.')
        assert r['context']['self']['visited']==False and r['context']['other']['basis']=='implicit'
        assert d.turn(a,'Mazkad.')['context']['other']['basis']==1
        assert d.turn(b,'Mazkad.')['context']['other']['basis']=='implicit'
        d=Dialogue()
        for mark in ('U>R','UR','R>U'):d.turn(a,'Mi{H02:L} ler{U02:'+mark+'} nol{H02:R}.')
        assert len({t['perspective']['construal'] for t in d.memory.traces})==3
        assert len({t['perspective']['position'] for t in d.memory.traces})==1
    print('Both speaker orientations passed for attribution, dispute, correction, episodes, unanswered uptake, purpose, recognition and routes.')
    for line,r in READINGS.items():
        result=Dialogue().turn('A',line)
        assert result.get('reading',result)['contacts']==r['contacts']
        assert result['context']['unvisited']==[i for i,n in enumerate(r['contacts'],1) if n==0]
        assert result['context']['unmeasured']==[i for i,n in enumerate(r['contacts'],1) if n is None]
    print(len(READINGS),'recorded readings distinguish zero from missing.')
    prev=None;count=0
    for title,sp,line,meaning,note in csv.reader(open('lessons.tsv'),delimiter='\t'):
        if prev!=title:d=Dialogue();prev=title
        r=d.turn(sp,line)
        assert explain(r,sp) and connected(line) and meaning and note
        ET.fromstring(render_lines([line],title))
        count+=1
    print(count,'new authored turns parsed, pronounced and inscribed.')
    n=0
    for verb in verbs:
        for neg in ('','do not '):
            for subj,ref in [('I','A'),('you','B')]:
                s=compose(subj+' '+neg+'@'+verb+' the door')
                r=Dialogue().turn('A',s)
                assert r['event']==dict(source=ref,relation=verb,target={'head':'shel','modifiers':['se']},frame=[])
                assert r['negative']==bool(neg)
                n+=1
    print(n,'controlled input cases with explicit dictionary choices.')
    for english,want in [('I hear the train','ler'),('I love you','shir'),('are you gay?','zalika'),('Are you lesbian?','zalira'),('I want water','walu'),('I am calm','eshiri'),('The child sleeps','sum'),('I see your mother','nar'),('The phone is charged','lumila'),('We help each other','wim'),('I know that you love me','nemu'),('I can read the record','bim'),('Where do you sleep?','sum'),('I see a new door','nar'),('I understand','tharu'),('I give the ticket to you','pu')]:
        line=compose(english)
        r=Dialogue().turn('A',line)
        assert r.get('first',r)['event']['relation']==want and explain(r,'A')
    print('16 plain English prompts matched hand-specified predicates.')
if __name__=='__main__':evaluate()

def tension_trials():
    for positive,negative in [('Shel{H02:L} dur','Shel{H02:L} ne dur'),('Na{H02:L} ler nol{H02:R}','Na{H02:L} ne ler nol{H02:R}')]:
        for first,second in ((positive,negative),(negative,positive)):
            d=Dialogue()
            a=d.turn('A',first+' oren.')
            assert a['context']['prior_support']['status']=='neither'
            b=d.turn('B',second+' tash.')
            assert b['context']['support']['status']=='both'
            r=d.turn('B','Asnakazé '*4)
            assert r['context']['tension']['status']=='both'
            d.turn('A','Thiel.')
            topic=d.turn('A','Nekū mãt lous.')
            assert topic['purpose_context']['ground']['tension']['event']==a['event']
            filled=d.turn('B','Teluye min{H02:L} nethrami sel{H02:R}.')
            assert filled['purpose_context']==topic['purpose_context']
            assert d.memory.support(filled['value']['event'])['status']=='neither'
            changed=d.turn('B','Naye '+first+'.')
            assert changed['context']['support']['status']==('negative' if a['negative'] else 'positive')
            assert r['context']['tension']['status']=='both'
    for stem in ['Nekū','Mãt']:
        for n in range(2,8):
            d=Dialogue()
            d.turn('A',(stem+' ')*n)
            r=d.turn('B','Teluye mi{H02:L} rek.')
            assert r['cycles'][-1]['count']==n
    print('4 conflict histories, scoped withdrawal, unrelated unknowns and 12 repetition continuations passed.')
if __name__=='__main__':tension_trials()

def tally_trials():
    from tally import value,spell
    for n in range(10000):assert value(spell(n))==n
    for n in (0,1,10,11,15,23,100,110,207,999,1000,1010,1120):
        num=' '.join(spell(n));d=Dialogue()
        d.turn('A','Ti{H02:L} nar kemu kora{H02:R}?')
        ans=d.turn('B',num+'.')
        assert ans['event']['target']['modifiers']==[num]
        assert ans['event']==Dialogue().turn('B','Mi{H02:L} nar '+num+' kora{H02:R}.')['event']
    for form in ('kan ten','mu dez','dez shal dez'):
        bad(Dialogue(),'Mi{H02:L} nar '+form+' kora{H02:R}.')
    print('10,000 tally round trips, 13 answer equivalences and 3 bad counts passed.')
if __name__=='__main__':tally_trials()
if __name__=='__main__':
    for english in ['I see 23 boats','I see two children','Three friends come']:
        r=Dialogue().turn('A',compose(english))
        assert explain(r,'A')==english+'.',explain(r,'A')
    print('Counted English noun checks passed.')

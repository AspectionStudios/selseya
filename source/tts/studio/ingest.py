"""Run from the repository root with Studio's PYTHONPATH. Optional Studio JSON input."""
import ast,csv,json,sys
from pathlib import Path
from collections import Counter
from listener import analyses,decode
from speech import Dialogue
from delivery import prepare
def corpus():
    if Path("voice-scenes.json").exists():
        return json.loads(Path("voice-scenes.json").read_text())
    from embed import conversation
    return conversation()[0]
from plan import plan
from cadence import connected

def rows(name):
    with open('audit/'+name+'.csv',encoding='utf8') as f:
        yield from csv.DictReader(f)

def archive():
    for name,n in [('distinct',1500),('everyday',1500),('holdout',10000)]:
        clear=name!='everyday'
        counts=Counter()
        for row,ref in zip(rows(name),rows('clauses') if name!='holdout' else range(n+1)):
            t=row.get('sentence') or ref['input']
            p,=plan(t,clear)
            ipa=p['reading']
            counts['cases']+=1
            counts['matching_IPA']+=ipa==row['IPA']
            candidates=decode(ipa,clear)
            if name!='holdout':
                expected=ast.literal_eval(row['expected_analysis'])
                counts['same_candidates']+=set(candidates)==set(ast.literal_eval(row['analyses']))
                ok=expected in candidates
            else:
                ok=t in [a['transcription'] for a in analyses(ipa,clear)]
            counts['included']+=ok
            counts['unique_correct']+=ok and len(candidates)==1
        print(name,dict(counts),flush=True)
        assert counts['cases']==counts['matching_IPA']==counts['included']==n
        if name!='holdout':assert counts['same_candidates']==n
        assert counts['unique_correct']==(1483 if not clear else n)
    counts=Counter()
    for r in rows('dialogue'):
        d=Dialogue()
        parts=[p for g in prepare('A: '+r['A1']+'\nA: '+r['A2']+'\nB: '+r['B']) for p in g['parts']]
        assert len(parts)==3
        for p in parts:
            result=d.turn(p['speaker'],p['text'])
        counts['cases']+=1
        for key in ['grammar_target','tree_grammar','Harbor']:
            counts[key]+=result['event']['source']==r[key]
    print('dialogue',dict(counts),flush=True)
    assert counts['grammar_target']==counts['cases']==544

def scenes():
    counts=Counter()
    for name,scene in corpus().items():
        d=Dialogue()
        replay=[Dialogue(),Dialogue()]
        counts['scenes']+=1
        for who,t in scene:
            direct=d.turn(who,t)
            counts['turns']+=1
            counts['question_slots']+=bool(direct.get('unknown'))
            for clear in (True,False):
                parts=[]
                for g in prepare(who+': '+t,clear=clear):
                    assert len(g['holds'])==sum(p['reading'].count('zː') for p in g['parts'])
                    for p in g['parts']:
                        parts.append(p['text'])
                        assert p['speaker']==who and p['reading']==connected(p['text'],clear=clear)
                        counts['phrases']+=1
                        counts['cue_phrases']+=bool(p['cues'])
                actual=replay[int(clear)].turn(who,' '.join(parts))
                if actual!=direct:
                    print('difference',name,t,parts,[k for k in direct if direct[k]!=actual.get(k)])
                counts['same_parse']+=actual==direct
    print('scenes',dict(counts),flush=True)
    assert counts['same_parse']==2*counts['turns']

def inspect(data):
    assert data['register'] in ('distinct','everyday')
    clear=data['register']=='distinct'
    last=0
    dialogue=Dialogue()
    for p in data['phrases']:
        if not (p['speaker'] in ('A','B') and last<=p['start']<p['end']):raise ValueError('Invalid speaker or times')
        last=p['end']
        if plan(p['text'],clear)[0]['ipa']!=p['performance']:raise ValueError('Performance mismatch')
        if p['reading']!=connected(p['text'],clear=clear):raise ValueError('Text / reading mismatch')
        # Phrase grammar may need an earlier turn or a complete sentence.
        try:
            r=dialogue.turn(p['speaker'],p['text'])
            grammar={k:r[k] for k in ('force','event','negative','unknown','full_form') if k in r}
        except (KeyError,IndexError,ValueError) as error:
            grammar={'unresolved':str(error)}
        yield dict(grammar=grammar,text=p['text'],speaker=p['speaker'],matches=True,
                   marked_analyses=list(analyses(p['reading'],clear)))

if __name__=='__main__':
    if len(sys.argv)>1:
        for path in sys.argv[1:]:
            print(json.dumps(list(inspect(json.loads(Path(path).read_text()))),ensure_ascii=False))
    else:
        archive()
        scenes()

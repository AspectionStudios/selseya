"""Shared entry point for the single-file conversation reader and its tests."""
import json
from dataclasses import asdict
from language import LEXICON,parse_word,tokenize,render_lines,use_hand,PUNCTUATION
from cadence import connected
from speech import Dialogue
from varieties import lemma,readings as district_readings
from field import OPS
from bridge import compose,explain
from trajectory import MODES,meaning
from spatial import stages

def route_text(groups):
    return ' → '.join(' ∥ '.join(o+d for o,d in arms) for arms in groups)

from spatial import place

import csv
with open('evidence/syntax-contacts.tsv') as records:
    provenance={line:note for case,line,c,note in list(csv.reader(records,delimiter='\t'))[1:]}
provenance['waggamashami asnakazé mazkad']='Asnakazé and Mazkad felt close. The later correction leaves simultaneity open.'

def details(r):
    ctx=r.get('context',{})
    notes=[]
    if r.get('question_turn'):notes.append('Question '+str(r['question_turn'])+' from '+r['asked_by']+' · '+r['echo'])
    if r.get('resumed_slot'):notes.append('Try another '+r['resumed_slot']+' for the original question.')
    elif r.get('guess_at') and r['force'].startswith('ask'):notes.append('Tentative answer · Nei confirms. Ne leaves the question open.')
    if r.get('ellipsis'):
        ref=r['ellipsis']
        notes.append(ref['reading'].capitalize()+' · record '+str(ref['trace'])+' from '+ref['speaker'])
    if r.get('saying'):
        notes.extend(['Idiom · '+r['saying']['sense'],r['saying']['usage']])
    if r.get('full_form'):notes.append('Full form · '+r['full_form'])
    if 'proposed' in r:return ['Awaiting confirmation.']+details(r['proposed'])
    if ctx.get('group'):notes.append('Grouped words · '+' and '.join(map(str,ctx['group'])))
    if r.get('emphasis'):notes.append('Emphasis · '+r['emphasis']+' on '+r['focus'])
    if ctx.get('arrangement'):notes.append('Arrangement · '+ctx['arrangement'])
    if ctx.get('cycle'):notes.append('Cycle · '+ctx['cycle']['stage'])
    if r.get('reading') and isinstance(r['reading'],str):notes.append(r['reading'])
    if ctx.get('other',{}).get('unit'):
        unit=ctx['other']['unit']
        notes.append('Triplet of self-recognition'+(' → outward return' if unit['return'] else '')+(' → observation' if unit['observer'] else ''))
    if 'accepted_by' in r:notes.append('Accepted by '+r['accepted_by'])
    for layer in ctx.get('inflections',[])+ctx.get('introduction',{}).get('inflections',[]):
        if layer.get('sense'):notes.extend(layer['sense'])
        notes.append(layer['root']+' · '+route_text(layer['route'])+' · '+(place(layer['position']) or 'no fixed point'))
    if 'center' in ctx:
        center=ctx['center']
        notes.append(('Shared event · ' if center['intersection'] else 'Overlay · ')+center['testimony']['status']+' before this turn')
        for t in center.get('layers',[]):
            vv=t.get('view') or {}
            notes.append(t['speaker']+(' denied' if t['negative'] else ' affirmed')+' · '+(' → '.join(vv.get('construal',())) or 'plain'))
    if 'first' in r:
        return details(r['first'])+details(r['following'])
    v=r.get('value',r)
    view=v.get('perspective') or {}
    root=v.get('event',{}).get('relation')
    if any('joining' in d for d in view.get('docks',[])):notes.extend(view['interpretation'])
    for role,joins in r.get('participant_roots',{}).items():
        from pairing import sense
        notes.extend('Required on '+role+' cell '+str(h)+' · '+sense(m,d) for m,d,h in joins)
    if r.get('required_roots'):
        from pairing import sense
        notes.extend('Required on cell '+str(h)+' · '+sense(m,d) for m,d,h in r['required_roots'])
    if root:
        seq=stages(view,root)
        if seq:notes.append(' → '.join(' ∥ '.join(meaning(root,o,d) for o,d in group) for group in seq))
        elif view.get('interpretation'):notes.append(', '.join(view['interpretation']))
    for role,p in v.get('participant_views',{}).items():
        notes.append(role.capitalize()+' · '+', '.join(p['interpretation']))
    if r.get('requires'):
        notes.append('Restriction · '+', '.join(k+' = '+str(v) for k,v in r['requires'].items()))
    if r.get('required_places'):notes.append('Position required · '+place(r['required_places']))
    if r.get('required_route'):notes.append('Required path · '+route_text(r['required_route']))
    for k in ('orbit','appeal'):
        e=ctx.get(k,{})
        if e.get('episode'):
            loc=place(e['departure']) or 'unspecified position'
            notes.append(('Listener '+e['listener']+' · '+loc+' → orbit → '+loc if k=='orbit' else 'Recall from '+loc)+' · episode '+str(e['episode']))
    if ctx.get('self',{}).get('visited')==False:notes.append('Lambu still establishes self-knowledge at zero visits.')
    if ctx.get('other'):
        other=ctx['other']
        notes.append('Recognition reaches '+other['listener']+'.')
        if other.get('from_view'):notes.append('Through self-knowledge at '+place(other['from_view']['position']))
        if other.get('to_view'):notes.append('Listener addressed at '+place(other['to_view']['position']))
    if r.get('open_slot'):notes.append('A short reply can replace the '+r['open_slot']+'.')
    if ctx.get('withdraws'):notes.append('Replaces trace '+str(ctx['withdraws']))
    if r.get('operations'):notes.append('Purpose · '+('filled' if 'value' in r else 'open')+' · '+' → '.join(r['operations']))
    m=ctx.get('movement') or ctx.get('proposed_motion')
    if m:notes.append(('Adopted' if m['adopted'] else 'Considered only')+' · '+(place(m['places']) or 'no fixed point')+(' · orbit continues' if m['orbit'] else ''))
    return notes

def roots(line):
    found=[]
    for i,t in enumerate(tokenize(line)):
        if t in PUNCTUATION:continue
        w=lemma(parse_word(t)[0][0])
        if LEXICON.get(w,{}).get('class') in ('V','ADJ') or w in OPS or LEXICON.get(w,{}).get('class')=='REF' or any(x[0]=='H02' for x in parse_word(t)[2]):found.append([i,w])
    found.sort(key=lambda pair:0 if LEXICON.get(pair[1],{}).get('class') in ('V','ADJ') and pair[1]!='nekū' else 1)
    return found

def reading(r,speaker):
    if r.get('question_turn'):return 'Back to your question · '+r['echo']
    if 'proposed' in r:return 'Shall we accept this reading? '+reading(r['proposed'],speaker)
    if r.get('force')=='decline proposal':return 'No. Leave it as it was.'
    if r.get('force')=='named purpose':
        return 'Purpose supplied · '+reading(r['value'],speaker)
    if r.get('force')=='open purpose' and r.get('required_places'):
        return 'Let the purpose return to that same position.'
    if r.get('stopped') and r.get('purpose'):
        return 'Welcome back. There is something to live for.' if 'action' not in r['operations'] else 'Welcome back. There is something we must live to do.'
    base=explain(r,speaker)
    if r.get('saying'):
        return explain(dict(r,idiomatic=r['saying']['sense']),speaker)+'  /  Literal · '+base
    e=r.get('event',{})
    if not isinstance(e,dict) or not e.get('relation'):return base
    seq=stages(r.get('perspective') or {},e['relation'])
    if e.get('target')=='shen':
        base=base.replace(' friend.', ' a friend.').replace(' friend?', ' a friend?').replace('recognize by sound a friend','recognize a friend by sound')
    if e.get('target')=='nol':base=base.replace(' voice.', ' a voice.').replace(' voice?', ' a voice?')
    if e.get('target')=='han':base=base.replace(' person.', ' someone.').replace(' person?', ' someone?')
    view=r.get('perspective') or {}
    if len(view.get('docks',[]))==1 and not view.get('chain'):
        from pairing import IDIOMS
        dock=view['docks'][0]
        cue=IDIOMS.get((e['relation'],dock['sign'],dock.get('joining'),dock['cell']))
        if cue and base[-1:] in ('.','?'):return base[:-1]+cue+base[-1]
    if seq and e['relation']=='melu' and len(seq[0])==1 and seq[0][0][0]=='at':
        cue={'UL':'in the wake of loss','UR':'as once imagined','U':'in a moment of discovery','D':'as a distant witness','L':'after a return','R':'as yet unknown','DL':'at the moment of loss','DR':'at birth','C':'from a place of certainty'}.get(seq[0][0][1])
        if cue:base=base[:-1]+', '+cue+base[-1]
    return base

def play(data):
    from ellipsis import options
    d=Dialogue();rows=[]
    use_hand(data['hand'])
    for i,(speaker,raw) in enumerate(data['turns']):
        draft=None
        try:
            text=compose(raw[1:].strip()) if raw.startswith('>') else raw
            spelling=render_lines([text],'Turn '+str(i+1),2480)
            spoken=connected(text)
            draft=dict(line=text,tokens=tokenize(text),roots=roots(text),svg=spelling,sound=spoken)
            r=d.turn(speaker,text)
            state={json.loads(k) if k in ('"A"','"B"') else k:dict(loc=place(m.places),places=m.places,orbit=m.orbit,known=m.recognized,phase=m.phase) for k,m in d.memory.motion.items()}
            from voice import chant
            from readings import regional
            trace=contact_trace(text,r)
            rows.append(dict(distinct=connected(text,clear=True),records=options(d.memory),varieties=district_readings(text),tour=trace,careful=regional(text,'court'),upland=regional(text,'upland'),expanded=chant(text),line=text,tokens=tokenize(text),roots=roots(text),svg=spelling,sound=spoken,
                 sense=reading(r,speaker),notes=details(r)+([provenance[k]] if 'contacts' in r and (k:=' '.join(t.lower() for t in tokenize(text) if t not in PUNCTUATION)) in provenance else []),contacts=r.get('contacts'),estimate=r['estimate']['visits'],
                 people=state,force=r['force'],purpose=d.open_purpose is not None,analysis=r))
        except (ValueError,KeyError,IndexError,TypeError,RecursionError) as e:
            return dict(rows=rows,draft=draft,error=str(e) or 'Could not read this turn',index=i)
    return dict(rows=rows)
def contact_trace(text,r):
    if 'contacts' not in r:return None
    keys=[w.lower() for w in tokenize(text) if w not in PUNCTUATION]
    if keys!=['lambu','mazkad','asnakazé','nekū','mãt'][:len(keys)]:return None
    tour={3:'ABCCB',4:'ABCDBCBCB',5:'ABCDEDCBAC'}.get(len(keys))
    if not tour:return None
    return dict(route=[keys[ord(c)-65] for c in tour],status='Possible reconstruction of the bounce' if len(keys)==4 else 'Recorded traversal')

def browser(payload):
    return json.dumps(play(json.loads(payload)),ensure_ascii=False)

def manuscript(raw,hand):
    """Vectors are parsed as data only. Imported markup never enters the page."""
    try:
        from native import decode
        hand,line=decode(raw)
        return json.dumps(dict(transcription=line,script=hand))
    except Exception as error:return json.dumps(dict(problem=str(error)))

def draft_reading(text,hand):
    try:
        from voice import chant
        use_hand(hand)
        return json.dumps(dict(writing=render_lines([text],'Draft',2200),reading=connected(text),long=chant(text)))
    except Exception as error:return json.dumps(dict(problem=str(error)))

def compare_links(payload):
    from pairing import sense
    from language import pronunciation,ROOT_SIGNS,HISTORICAL,segment
    req=json.loads(payload)
    use_hand(req['hand'])
    rows=[]
    for d,token in req['words']:
        try:
            pieces,letters,ops=parse_word(token)
            slot=req['host']-1
            if '+' in token:slot+=len(segment(token.split('+')[0].lower()))
            host=letters[slot]
            base=HISTORICAL.get(host,(host,))[0]
            word=base+'{'+req['guest']+':'+d+'}'
            rows.append([d,render_lines([word],'Join'),pronunciation(token),sense(req['guest'],d),host])
        except (ValueError,IndexError,KeyError) as err:
            rows.append([d,None,str(err),'',''])
    return json.dumps(rows)

def reply_preview(payload):
    req=json.loads(payload)
    data=play(req)
    if 'error' in data:return json.dumps(dict(error=data['error']))
    last=data['rows'][-1]
    a=last['analysis']
    return json.dumps(dict(ink=last['svg'],reading=last['sound'],meaning=last['sense'],
                           question=a.get('question_turn'),full=a.get('full_form',''),ref=a.get('ellipsis',{})),ensure_ascii=False)

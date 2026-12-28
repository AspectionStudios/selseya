"""Interpret a visible inscription without erasing its spatial history."""
from copy import deepcopy
from language import parse_word,POSITIONS,LEXICON
from dataclasses import asdict
from syntax import Motion
import json

AXIAL={'H01':{'L':'already borne','R':'possible'},'H02':{'L':'source','R':'consequence'},
       'H03':{'L':'privation','R':'affordance'},'V01':{'U':'apprehension','D':'manifestation'},
       'V02':{'U':'discovery','D':'evidence'},'V03':{'U':'recollection','D':'inscription'}}
DIRECTION=dict(L='inherited',R='prospective',U='experienced',D='manifest')
CENTER={'C01':'assert-common-ground','C02':'overlay-perspectives','U02':'return-to-center'}

def construe(ops):
    steps=[];positions=[];interpretation=[];docks=[]
    for mark,route,dest,seat in ops:
        docks.append(dict(sign=mark,path=route,cell=seat+1))
        if mark.startswith('R'):
            from pairing import sense
            docks[-1]['path']= 'C' if route=='O' else route
            docks[-1]['joining']=route
            steps.append(mark+':'+route)
            interpretation.append(sense(mark,route))
            if dest=='C':
                docks[-1]['center']='C01' if route=='C' else 'C02'
                steps.append(CENTER[docks[-1]['center']])
        elif dest=='C':
            steps.append(CENTER[mark]);interpretation.append(CENTER[mark])
        else:
            for part in route.split('>'):
                steps.append(mark+':'+part)
                if mark in AXIAL:interpretation.append(AXIAL[mark][part])
                else:
                    mode=dict(Q01='joint',Q02='turn',U01='shift',U02='view')[mark]
                    interpretation.append(mode+' ('+' + '.join(DIRECTION[c] for c in part)+')')
        x,y=POSITIONS[dest]
        positions.append((x,-y))
    # Two contrary arms coexist. Do not add coordinates and report a false origin.
    return dict(construal=tuple(steps),position=positions[-1] if positions else (0,0),
                arms=positions,interpretation=interpretation,docks=docks)

def attach(tokens,result):
    if result.get('force')=='named purpose' and 'value' in result:
        attach(tokens,result['value'])
        return
    for token in tokens:
        if '{' not in token and '~' not in token:continue
        if '~' in token and token.split('~')[0].split('{')[0].lower()!=result.get('event',{}).get('relation'):
            raise ValueError('A trajectory needs its own main clause')
        parts,_,ops=parse_word(token)
        kind=LEXICON.get(parts[0],{}).get('class')
        if kind in ('N','PRO','WH'):
            roles=[x for x in ops if x[0]=='H02']
            if len(roles)>1:raise ValueError('A participant cannot take both roles')
            extra=[x for x in ops if x[0]!='H02']
            if extra:
                if not roles:raise ValueError('A participant view requires a role')
                role='source' if roles[0][1]=='L' else 'target'
                result.setdefault('participant_views',{})[role]=construe(extra)
        elif kind in ('V','ADJ') and parts[0]==result.get('event',{}).get('relation'):
            result['perspective']=dict(proposition=parts[0],**construe(ops))
            if any(m[0]=='H02' for m in ops):
                raise ValueError('Use H02 on the participants, not the predicate')
            if ops:
                import trajectory
                for j,(mark,route,dest,host) in enumerate(ops):
                    if mark in ('U02','Q01','Q02'):
                        result['perspective'].setdefault('readings',[]).append(trajectory.meaning(parts[0],'at',route))
            if '~' in token:
                import trajectory
                trajectory.install(token,result['perspective'])

def stages(view,root):
    """Read bound signs by host. Independent signs precede any long ending."""
    by_seat={}
    for dock in view.get('docks',[]):
        mark=dock['sign']
        if mark!='H02':
            operation={'U01':'go','Q02':'bend'}.get(mark,'at')
            if root=='mirem':operation='out'
            if root=='rimu' and dock['path']!='C':operation='go'
            if dock['path']=='C':operation='in'
            by_seat.setdefault(dock['cell'],[]).append((operation,dock['path'] if operation!='in' else ''))
    fields=[]
    for group in by_seat.values():
        if ('in','') in group:fields.append([('in','')])
        arms=[a for a in group if a[0]!='in']
        if arms:fields.append(arms)
    if root=='tori' and any(x['sign']=='Q02' for x in view.get('docks',[])):
        fields.append([('orbit','')])
    return view.get('preparation',[])+fields+view.get('chain',[])

def walk(old,claim):
    event=claim['event'];root=event['relation']
    v=claim.get('perspective') or {}
    seq=stages(v,root)
    if seq:
        import trajectory
        from dataclasses import replace
        current=trajectory.run(old,root,seq)
        if not v.get('chain'):
            if root=='mirem':
                label={((0,1),):'outward up',((0,-1),):'outward down',((0,1),(0,-1)):'outward on both vertical arms'}.get(current.places)
                if label:current=replace(current,phase=label)
            if root=='tori' and current.orbit:
                current=replace(current,phase='resistance' if current.recognized else 'orbit')
        return current
    arms=v.get('arms',[])
    ops=v.get('docks',[])
    path=[]
    if any(o['sign']=='U02' and o['path']=='C' for o in ops):path.append('center')
    if root in ('sul','rek') and any(o['path']=='C' for o in ops) and not path:path.append('center')
    if root=='mirem' and (0,1) in arms and (0,-1) in arms:path+=['outward up','outward down']
    elif root=='mirem' and arms:path+=['outward up' if y>0 else 'outward down' for x,y in arms if y]
    elif root=='rimu':
        for o in ops:
            for part in o['path'].split('>'):
                if part!='C':path.append({'U':'ascent','D':'descent','L':'withdraw','R':'approach'}.get(part,'turn'))
    elif root=='tori':
        path.append('orbit' if any(o['sign']=='Q02' for o in ops) else 'turn')
    elif root in ('mas','resu','ken'):path.append({'mas':'death','resu':'resurrection','ken':'birth'}[root])
    elif root in ('sul','rek','dun','relu') and not path:
        adj=event.get('adjuncts',{})
        if root=='relu' and adj.get('en')=='neth':path.append('remain centered')
        elif root=='rek' and adj.get('ga')=='neth':path.append('center')
        elif root=='dun' and adj.get('do')=='neth':path.append('withdraw')
        elif root=='sul' and adj.get('ga')=='neth':path.append('approach')
    if not path:return None
    if path==['outward up','outward down']:
        from dataclasses import replace
        places=((0,1),(0,-1))
        return replace(old,phase='outward on both vertical arms',orbit=False,places=places,path=old.path+tuple(path),
                       frames=old.frames+(('outU&outD',places,False,old.recognized),))
    state=old
    for step in path:state=state.advance(step)
    if state.phase=='outward on both vertical arms' and not {'outward up','outward down'}<=set(path):
        from dataclasses import replace
        state=replace(state,phase=path[-1])
    return state

def preview(mem,claim):
    person=json.dumps(claim['event']['source'],sort_keys=True,ensure_ascii=False)
    prior=mem.motion.get(person,Motion())
    updated=walk(prior,claim)
    if updated is None:return None
    return dict(subject=claim['event']['source'],before=prior.phase,**asdict(updated),adopted=False)

def advance(mem,claim):
    person=json.dumps(claim['event']['source'],sort_keys=True,ensure_ascii=False)
    prior=mem.motion.get(person,Motion())
    updated=walk(prior,claim)
    if updated is None:return
    frame=dict(subject=claim['event']['source'],before=prior.phase,**asdict(updated))
    hypothetical=claim['negative'] or claim['event'].get('mode') or claim.get('evidence')=='tash'
    if not hypothetical:
        mem.motion[person]=updated
        if 'id' in claim and stages(claim.get('perspective') or {},claim['event']['relation']):
            claim['arrival']=updated.places
    frame['adopted']=not hypothetical
    return frame

def replay(mem):
    mem.motion={}
    i=0
    while i<len(mem.traces):
        t=mem.traces[i]
        if t['id'] in mem.last_stop:stop(mem)
        if t.get('after_background') and i+1<len(mem.traces):
            background=mem.traces[i+1]
            if not background.get('superseded'):advance(mem,background)
            i+=1
        if not t.get('superseded'):advance(mem,t)
        i+=1
    if len(mem.traces)+1 in mem.last_stop:stop(mem)

def stop(mem):
    for who,state in list(mem.motion.items()):
        if state.orbit:mem.motion[who]=state.advance('stop')

def place(points):
    return ' ∥ '.join(('center' if not x and not y else ('upper ' if y>0 else 'lower ' if y<0 else '')+('left' if x<0 else 'right' if x>0 else 'axis')).strip() for x,y in points)


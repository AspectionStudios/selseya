"""Inflection of experience, recognition and purpose. The same marks feed spatial.stages."""
import json
from copy import deepcopy
from language import parse_word
from syntax import Motion
from spatial import construe,stages,place
from trajectory import run,install

def stem(token):
    return token.split('{')[0].split('~')[0].lower()

def bind_place(target,loc):
    if not loc:raise ValueError('An endpoint restriction needs a position')
    if target.get('required_places') and set(target['required_places'])!=set(loc):
        raise ValueError('The existing purpose has a different position')
    target['required_places']=loc

def selector(memory,loc):
    for e in reversed(memory.episodes):
        if set(e['entry']['location'])==set(loc) and loc:
            return memory.episode(e['number'])
    raise ValueError('No experience began at '+(place(loc) or 'that point'))

def inflect(d,speaker,token):
    root=stem(token)
    _,_,ops=parse_word(token)
    if any(x[0]=='H02' for x in ops):raise ValueError('Participant roles need a participant')
    view=dict(proposition=root,**construe(ops))
    if '~' in token:install(token,view)
    seq=stages(view,root)
    if not seq:raise ValueError('Supply a viewpoint or movement')
    other='A' if speaker=='B' else 'B'
    participant=other if root in ('waggamashami','ettu','hoyoyin','mazkad') else speaker
    prior=d.memory.motion.get(json.dumps(participant),Motion())
    destination=run(prior,root,seq)
    loc=destination.places
    if root=='asnakazé':appeal=selector(d.memory,loc)
    if root=='ettu':
        if not d.active or not d.memory.episodes:raise ValueError('A directed stop needs a live experience')
        entry=d.memory.episodes[-1]['entry']
        if set(entry['location'])!=set(loc):raise ValueError('End at the original departure')
    if root=='nekū' and d.open_purpose:
        r=deepcopy(d.open_purpose)
        r['context']={}
    else:
        r=d.turn(speaker,root)
        d.history.pop()
    mem=d.memory;ctx=r['context']
    layer=dict(root=root,holder=participant,route=seq,position=loc,orbit=destination.orbit,
               frames=destination.frames[len(prior.frames):],sense=view['interpretation'])
    if root=='waggamashami':
        # The excursion is temporary. Its exit is the actual listener's entry.
        entry=mem.episodes[-1]['entry']
        temp=run(destination,root,[[('near','')],[('orbit','')]])
        entry['excursion']=temp.frames[len(prior.frames):]+(('back',prior.places,prior.orbit,prior.recognized),)
        entry['waypoint']=loc
        ctx['orbit']=mem.episode()
    elif root=='asnakazé':
        ctx['appeal']=appeal
        r['ground']='episode '+str(appeal['episode'])
        if d.open_purpose:
            for holder in (d.open_purpose,r):
                holder.setdefault('purpose_context',{})['ground']=deepcopy(appeal)
                holder['ground']=r['ground']
        else:mem.next_ground=appeal
    elif root in ('mãt','nekū','lous'):
        if d.open_purpose:
            for value in (r,d.open_purpose):bind_place(value,loc)
        else:bind_place(mem.awaiting,loc)
    elif root=='thiel':
        mem.next_view=deepcopy(seq)
    elif root in ('lambu','hoyoyin','mazkad'):
        mem.address[participant]=deepcopy(layer)
        if root=='mazkad':
            ctx['other']['from_view']=deepcopy(mem.address.get(speaker))
    ctx.setdefault('inflections',[]).append(layer)
    return r

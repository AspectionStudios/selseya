"""Discourse effects in the living edition. Recorded judgments remain in speech.READINGS."""
from dataclasses import dataclass,field
from copy import deepcopy
from language import tokenize,PUNCTUATION,split_word,LEXICON
from syntax import LINKS
import spatial

def words(line):
    return [w for w in tokenize(line) if w not in PUNCTUATION]

def claims(result):
    # Only events advanced by the speaker enter the common discussion.
    f=result['force']
    if f in ('assert','answer','correction') and 'relation' in result.get('event',{}):
        yield result
    elif f in ('sequence','contrast','reason','during','before','after','concession'):
        yield from claims(result['first'])
        yield from claims(result['following'])
    elif f=='content' and result['first'].get('event',{}).get('relation')!='ketu':
        # Store the act of saying separately from the truth of the reported clause.
        a=deepcopy(result['first'])
        a['event']['target']={'content':result['following']}
        yield a

def same_event(a,b):
    return a['event']==b['event']

def opposite(person):
    return 'B' if person=='A' else 'A'

@dataclass
class Memory:
    episodes:list=field(default_factory=list)
    traces:list=field(default_factory=list)
    recognition:dict=field(default_factory=dict)
    shift:int=0
    motion:dict=field(default_factory=dict)
    last_stop:list=field(default_factory=list)
    next_ground:dict|None=None
    waiting:list=field(default_factory=list)
    awaiting:dict=field(default_factory=dict)
    next_view:list=field(default_factory=list)
    address:dict=field(default_factory=dict)

    def support(self,event):
        """Classify recorded testimony to this event. Never infer truth from a conflict."""
        yes,no=[],[]
        for r in self.traces:
            if r['event']==event and not r.get('superseded'):
                (no if r['negative'] else yes).append(r['id'])
        status=('both' if no else 'positive') if yes else ('negative' if no else 'neither')
        return dict(status=status,positive=yes,negative=no)

    def tension(self):
        for t in reversed(self.traces):
            if t.get('superseded'):continue
            support=self.support(t['event'])
            if support['status']=='both':return dict(event=deepcopy(t['event']),**support)
        return dict(status='unresolved',positive=[],negative=[])

    def fork(self):
        from copy import copy
        m=copy(self)
        m.traces=[dict(t) for t in self.traces]
        m.episodes=[dict(e) for e in self.episodes]
        m.recognition=self.recognition.copy()
        m.waiting=list(self.waiting)
        m.motion=self.motion.copy()
        m.last_stop=self.last_stop.copy()
        return m

    def retrieve(self,person=None,episode=None):
        candidates=[t for t in self.traces if (person is None or t['speaker']==person)
                    and (episode is None or t['episode']==episode) and not t.get('superseded')]
        if not candidates:raise ValueError('No matching assertion to recover')
        return candidates[-1]

    def episode(self,number=None):
        if not self.episodes:return {'source':'presupposed'}
        e=self.episodes[-1] if number is None else self.episodes[number-1]
        return dict(source='induced',episode=e['number'],by=e['speaker'],listener=e['listener'],
                    status='retained' if e.get('end') else 'live',
                    departure=e['entry'].get('location',()),orbit=e['entry'].get('continuing_orbit',False),
                    excursion=e['entry'].get('excursion',()),waypoint=e['entry'].get('waypoint',()))

    def update(self,d,speaker,line,result,before):
        tokens=words(line)
        names=[w.lower() for w in tokens]
        if result.get('source')=='reported limit':names=[]
        turn=len(d.history)+1
        effects={}
        spatial.attach(tokens,result)
        scoped=result['value'] if result.get('force')=='named purpose' else result
        if self.next_view and 'relation' in scoped.get('event',{}):
            v=scoped['perspective']
            v['preparation']=deepcopy(self.next_view)
            effects['prepared']=deepcopy(self.next_view)
            if not result['force'].startswith('ask'):self.next_view=[]

        if result.get('force')=='named purpose':
            from field import fits
            fits(result,result['value'])
            effects['proposed_motion']=spatial.preview(self,result['value'])
            if result.get('required_places'):
                given=(effects['proposed_motion'] or {}).get('places',())
                if set(given)!=set(result['required_places']):
                    from spatial import place
                    reason=('Mãt asnakazé recalls '+place(result['required_places'])+' from episode '+str(result['place_episode']) if result.get('place_episode') else 'The purpose requires '+place(result['required_places']))
                    raise ValueError(reason+'. The proposed action gives '+(place(given) or 'no position')+'.')
        if result.get('participant_views'):effects['participant_views']=result['participant_views']
        if result.get('stopped') and not result['force'].startswith('ask') and not before['active'] and not result.get('experience'):
            self.last_stop.append(len(self.traces)+1)
            spatial.stop(self)
        f=result['force']
        if f.startswith('ask') or f in ('condition','unless','alternative','content'):
            # No field change inside an unadopted proposition.
            for k,v in before.items():setattr(d,k,v)
            if f.startswith('ask'):d.pending=deepcopy(result)
            else:d.pending=None
        if f in ('condition','unless','alternative','content') or f.startswith('ask '):
            names=[]
        eligible=list(claims(result))
        if f.startswith('ask') and 'relation' in result.get('event',{}):
            effects['proposed_motion']=spatial.preview(self,result)
        if f in LINKS.values():
            # Clause parsing already applied the local state changes in order.
            names=[]
        evidence=result.get('reading',result)
        if 'contacts' in evidence:
            effects['unvisited']=[i for i,c in enumerate(evidence['contacts'],1) if c==0]
            effects['unmeasured']=[i for i,c in enumerate(evidence['contacts'],1) if c is None]
            if len(tokens)==3:effects['group']=[2,3]
        if result.get('experience') and not f.startswith('ask'):
            if self.episodes and not self.episodes[-1].get('end'):
                self.episodes[-1]['end']=turn
                self.episodes[-1]['return_to']=deepcopy(self.episodes[-1]['entry'])
            entry=dict(field=self.shift,last_trace=self.traces[-1]['id'] if self.traces else None,
                       recognition=self.recognition.get(opposite(speaker)),purpose=deepcopy(d.open_purpose and d.open_purpose['operations']))
            import json
            from syntax import Motion
            from trajectory import run
            listener=self.motion.get(json.dumps(opposite(speaker)),Motion())
            temporary=run(listener,'waggamashami',[[('near','')],[('orbit','')],[('back','')]])
            entry['location']=listener.places
            entry['continuing_orbit']=listener.orbit
            entry['excursion']=temporary.frames[-3:]
            self.episodes.append(dict(entry=entry,number=len(self.episodes)+1,speaker=speaker,listener=opposite(speaker),start=turn))
            self.next_ground=None
        if result.get('stopped') and not f.startswith('ask') and self.episodes and not self.episodes[-1].get('end'):
            self.episodes[-1]['end']=turn
            self.episodes[-1]['return_to']=deepcopy(self.episodes[-1]['entry'])
        if (result.get('experience') or result.get('stopped')) and not f.startswith('ask'):effects['orbit']=self.episode()
        if 'thiel' in names and not f.startswith('ask'):
            self.shift+=1
            effects['shift']=self.shift
        if ('lambu' in names or 'mazkad' in names) and not f.startswith('ask'):
            known=self.recognition.get(speaker)
            for i,name in enumerate(names,1):
                if name=='lambu':
                    known=turn
                    self.recognition[speaker]=turn
                    self.address.pop(speaker,None)
                    effects['self']={'speaker':speaker,'position':i,'visited':i not in effects.get('unvisited',[])}
                elif name=='mazkad':
                    effects['other']={'listener':opposite(speaker),'basis':known or 'implicit','position':i}
                    if speaker in self.address:
                        effects['other']['from_view']=deepcopy(self.address[speaker])
                    if opposite(speaker) in self.address:
                        effects['other']['to_view']=deepcopy(self.address[opposite(speaker)])
                    if self.episodes and self.episodes[-1]['listener']==opposite(speaker):
                        effects['other']['through']=self.episode()
        if 'asnakazé' in names:
            effects['appeal']=self.episode()
            if before['pending'] and 'event' in before['pending']:
                effects['appeal']={'source':'question','turn':turn-1}
            if f=='preduction':self.next_ground=effects['appeal']
        if f in ('open purpose','named purpose'):
            topic=result.get('purpose_context') or {}
            if 'asnakazé' in names or self.next_ground:
                topic['ground']=effects.get('appeal') or self.next_ground
                result.setdefault('ground',d.record or 'presupposed experience')
                result.setdefault('scope','prospective')
                self.next_ground=None
            if self.awaiting:
                from binding import bind_place
                bind_place(result,self.awaiting['required_places'])
                self.awaiting={}
            if self.waiting:
                result['operations']=self.waiting+result['operations']
                self.waiting=[]
            topic['layers']=[]
            domain='possible purposes'
            for op in result['operations']:
                domain={'action':'actions within','narrow':'subset of','bound':'boundary of'}[op]+' ('+domain+')'
                topic['layers'].append(domain)
            result['purpose_context']=topic
            if f=='open purpose':d.open_purpose=deepcopy(result)
        if eligible and self.next_ground:
            effects.setdefault('appeal',self.next_ground)
            self.next_ground=None
        if 'perspective' in result:
            view=result['perspective']
            effects['route']=list(view['construal'])
            effects['endpoint']=view['position']
            for k in ('arms','interpretation','docks'):
                if k in view:effects[k]=view[k]
        if 'relation' in result.get('event',{}):
            effects['prior_support']=self.support(result['event'])
        for claim in eligible:
            idx=len(self.traces)+1
            if claim['force']=='correction':
                try:prior=self.retrieve(speaker)
                except ValueError:prior=None
                if prior:
                    prior['superseded']=idx
                    effects['withdraws']=prior['id']
            other=next((r for r in reversed(self.traces) if r['speaker']!=speaker and
                        not r.get('superseded') and same_event(r,claim)),None)
            if other:
                effects['alignment']='disputed' if other['negative']!=claim['negative'] else 'shared'
                effects['compared_with']=other['id']
            r=dict(id=idx,turn=turn,speaker=speaker,field=self.shift,
                   episode=len(self.episodes) if d.active else None,
                   event=deepcopy(claim['event']),negative=claim['negative'],
                   participant_views=deepcopy(claim.get('participant_views',{})),
                   evidence=claim.get('evidence'),perspective=deepcopy(claim.get('perspective')))
            if claim.get('open_slot'):
                r.update(open_slot=claim['open_slot'],pair=claim['retained'])
            if claim['force']=='correction':spatial.replay(self)
            # Compare the same event across views without erasing its polarity.
            signs=[o.get('center',o['sign']) for o in (r.get('perspective') or {}).get('docks',[])]
            if 'C01' in signs or 'C02' in signs:
                earlier=[t for t in self.traces if not t.get('superseded') and same_event(t,r)]
                center=dict(event=deepcopy(r['event']),testimony=self.support(r['event']),intersection='C01' in signs)
                if 'C02' in signs:
                    center['layers']=[dict(trace=t['id'],speaker=t['speaker'],negative=t['negative'],
                                          view=deepcopy(t.get('perspective'))) for t in earlier]
                effects['center']=center
            motion=spatial.advance(self,r)
            if motion:
                effects['movement']=motion
                if spatial.stages(claim.get('perspective') or {},claim['event']['relation']):
                    places=motion['places']
                    effects['arms']=list(places)
                    effects['endpoint']=places[0] if len(places)==1 else None
                    claim['perspective'].update(position=effects['endpoint'],arms=list(places))
            self.traces.append(r)
            effects['support']=self.support(r['event'])
            effects.setdefault('traces',[]).append(idx)
            d.commitments[speaker]=claim
        result['context']=effects

def carry_pair(d,speaker,tokens,edge):
    """An editorial extension of the medial-final pairing. Refill the unpaired slot."""
    from discourse import View,fuse_view
    from dataclasses import asdict
    prior=d.memory.retrieve()
    slot=prior.get('open_slot')
    if not slot:raise ValueError('The last claim leaves no two-word group to carry')
    parts,_,(mark,route,_,_)=split_word(tokens[1])
    word=parts[0]
    cls=LEXICON.get(word,{}).get('class')
    if len(parts)!=1 or edge not in ('','.','?'):raise ValueError('Use one plain replacement')
    event=deepcopy(prior['event'])
    view=deepcopy(prior['perspective'])
    if slot=='relation':
        if cls!='V' or not LEXICON[word]['frame'].startswith('transitive'):
            raise ValueError('Both participants remain. Supply a two-place relation')
        event[slot]=word
        view=asdict(fuse_view(View(word),mark,route) if mark else View(word))
    else:
        if cls not in ('N','PRO') or mark!='H02' or route!=('L' if slot=='source' else 'R'):
            raise ValueError('The retained group leaves the '+slot+' position open')
        event[slot]={'mi':speaker,'ti':opposite(speaker)}.get(word,word)
    result=dict(force='ask confirmation' if edge=='?' else 'assert',event=event,
                negative=False,evidence=None,unknown=None,state=False,perspective=view,
                recovered=prior['id'],retained=prior['pair'],open_slot=slot)
    result['participant_views']={k:deepcopy(v) for k,v in prior.get('participant_views',{}).items() if k!=slot}
    d.pending=deepcopy(result) if edge=='?' else None
    return result

def grouping(tokens,claim):
    if len(tokens)!=3 or claim.get('force')!='assert':return
    slots=[]
    for w in tokens:
        parts,_,(mark,route,_,_)=split_word(w)
        if len(parts)!=1:return
        info=LEXICON.get(parts[0],{})
        if info.get('class') in ('PRO','N') and mark=='H02':
            slots.append('source' if route=='L' else 'target')
        elif info.get('frame','').startswith('transitive'):slots.append('relation')
        else:return
    if set(slots)=={'source','target','relation'}:
        claim['open_slot']=slots[0]
        claim['retained']=slots[1:]

def apply(d,speaker,line):
    """Called on a private transaction. Failed parses leave the conversation untouched."""
    from speech import FORMULAS
    if speaker not in ('A','B'):raise ValueError('Use A or B')
    tokens=tokenize(line)
    if not tokens:raise ValueError('Empty turn')
    if ',' in tokens:
        return linked(d,speaker,tokens)
    edge=tokens[-1] if tokens[-1] in PUNCTUATION else ''
    names=[w.lower() for w in words(line)]
    phrase=' '.join(names)
    mem=d.memory
    before={k:deepcopy(getattr(d,k)) for k in ('pending','active','record','recalls','open_purpose','commitments')}
    from field import compose_field,OPS
    from binding import stem
    if d.pending and d.pending.get('proposal') and phrase in ('nei','ne') and edge!='?':
        author,source=d.pending['proposal']
        d.pending=None
        if phrase=='ne':return dict(force='decline proposal',context={},declined=source)
        accepted=d.turn(author,source)
        d.history.pop()
        accepted['accepted_by']=speaker
        return accepted
    if edge=='?' and stem(tokens[0]) in OPS and ('nekū' in [stem(t) for t in tokens] or any('{' in t or '~' in t for t in tokens if stem(t) in OPS)):
        source=' '.join(tokens[:-1])
        hypothetical=deepcopy(d).turn(speaker,source)
        result=dict(force='ask confirmation',proposal=(speaker,source),proposed=hypothetical,context={})
        d.pending=deepcopy(result)
        return result
    if len(tokens)!=len(names)+bool(edge):raise ValueError('Use punctuation only at the end')
    framed=compose_field(d,speaker,tokens,edge)
    if framed is not None:return framed
    # Resolve a named trace, without shifting mi or ti inside its stored proposition.
    if len(tokens)!=len(names)+bool(edge):raise ValueError('Use punctuation only at the end')
    if len(names)==2 and names[0]=='asnakazé' and names[1]!='asnakazé' and ('~' in names[1] or '{' in names[1] or LEXICON.get(names[1],{}).get('frame','').startswith('transitive')):
        result=carry_pair(d,speaker,tokens,edge)
    elif len(names)>=4 and names[0]=='asnakazé' and names[1] in ('mi','ti','se') and names[2:4]==['sai','sel']:
        if names[4:] not in ([],['ne']):raise ValueError('Only ne may follow a recovered trace')
        if edge not in ('','.','?'):raise ValueError('A trace takes a statement or inquiry')
        who={'mi':speaker,'ti':opposite(speaker),'se':None}[names[1]]
        if who is None and not mem.episodes:raise ValueError('No induced episode')
        item=mem.retrieve(who,len(mem.episodes) if who is None else None)
        result=dict(force='ask confirmation' if edge=='?' else 'assert',event=deepcopy(item['event']),
                    negative=item['negative'] ^ (len(names)==5),evidence=None,unknown=None,
                    participant_views=deepcopy(item.get('participant_views',{})),perspective=deepcopy(item['perspective']),recovered=item['id'],group=None,
                    state=LEXICON[item['event']['relation']]['class']=='ADJ')
        d.pending=result if edge=='?' else None
    elif names and all(n in ('mãt','lous') for n in names) and not d.open_purpose and len(names)==1 and not d.pending:
        mem.waiting.append('narrow' if names[0]=='mãt' else 'action')
        result=dict(force='await purpose',operations=list(mem.waiting))
    else:
        if not names or len(tokens)!=len(names)+bool(edge):raise ValueError('Supply one complete utterance')
        if names[0]=='naye' and len(names)==1:raise ValueError('Name the replacement')
        try:result=d._turn(speaker,line)
        except (IndexError,KeyError) as exc:raise ValueError('Incomplete or unknown expression') from exc
        d.history.pop()
        if edge in ('‽','…','†'):
            result['delivery']={'‽':'disclosure','…':'lament','†':'ritual'}[edge]
        if 'contacts' in result and phrase in FORMULAS:
            result.update(d.parse(speaker,words(line)))
        if phrase=='nekū nekū' and result['force']=='repetition':
            result.update(force='open purpose',operations=['bound'],cycles=[dict(word='nekū',count=2,stage='bound openness',layers=[2])])

        if result.get('purpose'):
            d.open_purpose=deepcopy(result['purpose'])
    if result.get('force')=='answer':
        result.pop('recovered',None)
        result.pop('introduction',None)
    # The force of a bounded run applies once. At saturation there is no new act.
    if result['force']=='repetition' and result.get('source')!='reported limit':
        if names[0]=='ettu':result['stopped']=True
        if names[0]=='waggamashami':
            result['experience']=d.record='orbit evoked by '+speaker
            d.active=True
            d.recalls.append((len(d.history),speaker,d.record))
    grouping(words(line),result)
    if 'recovered' in result and edge=='?':
        d.pending=deepcopy(result)
    mem.update(d,speaker,line,result,before)
    if len(set(names))==1 and len(names)>1 and result.get('source')!='reported limit':
        from field import recursion
        result['context']['recursion']=recursion(names[0],len(names),mem)
    if result['force']=='request repetition':d.pending=before['pending']
    if result['force'].startswith('ask') and 'event' in result:d.pending=deepcopy(result)
    if result['force']=='recorded reading' and 'asnakazé' in names:
        mem.next_ground=result['context'].get('appeal')
    if result['force']=='repetition' and names[0]=='asnakazé' and result.get('effect') and result.get('source')!='reported limit':
        result['context']['appeal']=mem.episode()
        mem.next_ground=mem.episode()
    if result.get('force')=='repetition' and names[0]=='ettu' and result.get('source')!='reported limit':
        d.active=False
        if mem.episodes:mem.episodes[-1].setdefault('end',len(d.history)+1)
    if result.get('force')=='answer' and not result.get('event',{}).get('relation'):
        d.commitments=before['commitments']
    if result.get('force')=='repetition' and result.get('effect') and result.get('source')!='reported limit':
        n=len(names)
        if names[0] in ('nekū','mãt'):
            cycle={'word':names[0],'count':n,'stage':result['effect'],
                   'layers':{2:[2],3:[3],4:[3,2],5:[1,2],6:[3,4],7:[3,4,7]}[n]}
            r=deepcopy(d.open_purpose) if d.open_purpose else {'force':'open purpose','operations':[]}
            r.setdefault('cycles',[]).append(cycle)
            if names[0]=='mãt':r['operations'].append('narrow')
            if mem.waiting:
                r['operations']=mem.waiting+r['operations']
                mem.waiting=[]
            if mem.awaiting:
                from binding import bind_place
                bind_place(r,mem.awaiting['required_places'])
                mem.awaiting={}
            # Recurrence can return to an earlier bound without discarding it.
            cycle['held']=deepcopy({k:v for k,v in r.items() if k in ('requires','required_route','required_places','required_roots','participant_roots')})
            d.open_purpose=r
            result['context']['cycle']=cycle
        elif names[0]=='mazkad' and n in (3,6,7):
            result['context']['other']['unit']={'self_triplet':True,'return':n>=6,'observer':n==7}
            if n>=6:mem.recognition[speaker]=len(d.history)+1
        elif names[0]=='lous':
            if d.open_purpose:
                from field import action
                relation=d.open_purpose.get('requires',{}).get('relation')
                if relation and not action(relation):raise ValueError('Lous conflicts with the chosen state')
                d.open_purpose['operations'].extend(['action','narrow'])
                d.open_purpose['sequential_return']=n==3
            else:mem.waiting.extend(['action','narrow'])
        elif names[0]=='asnakazé':
            if n in (4,5,6):
                result['context']['tension']=mem.tension()
                mem.next_ground=dict(mem.episode(),tension=mem.tension(),depth=n,
                                     composition=result['context']['recursion'])
                if d.open_purpose:
                    d.open_purpose.setdefault('purpose_context',{})['ground']=mem.next_ground
                    d.open_purpose['scope']='retrospective'
                    mem.next_ground=None
            if n==7:
                mem.next_ground=None
                if d.open_purpose:d.open_purpose['appeal_closed']=True
    if result.get('recovered'):
        result['context']['appeal']={'source':'trace','id':result['recovered']}
    return result

def linked(d,speaker,tokens):
    i=tokens.index(',')
    if i<1 or len(tokens)<i+3 or tokens[i+1].lower() not in LINKS:raise ValueError('Incomplete clause link')
    link=tokens[i+1].lower()
    first=tokens[:i]
    if link=='sayi':
        if split_word(first[-1])[0][0] not in ('wal','nemu','shem','walu','ketu'):raise ValueError('Invalid content head')
        first=first+['lu{H02:R}']
    branch=deepcopy(d)
    f=LINKS[link]
    # A background or an earlier event supplies the state for the main clause.
    reverse=link in ('wan','dori') and ',' not in tokens[i+2:] and tokens[-1]!='?' and not any(t.lower()=='ettu' for t in tokens)
    if reverse:
        right=branch.turn(speaker,' '.join(tokens[i+2:]))
        branch.history.pop()
        left=branch.turn(speaker,' '.join(first))
    else:
        left=branch.turn(speaker,' '.join(first))
        branch.history.pop()
        right=branch.turn(speaker,' '.join(tokens[i+2:]))
    if link=='sayi':
        left['event']['target']='following clause'
    if left['force'].startswith('ask'):f='ask '+f
    result=dict(force=f,first=left,following=right,continues=link=='wan' and not right.get('stopped',False))
    if not reverse and f=='during' and left.get('event') and right.get('event') and len(branch.memory.traces)==len(d.memory.traces)+2:
        branch.memory.motion=d.memory.motion.copy()
        branch.memory.traces[-2]['after_background']=True
        for part in (right,left):
            move=spatial.advance(branch.memory,part)
            if move:part['context']['movement']=move
    if f.startswith('ask'):
        d.pending=dict(force=f,event={'first':left,'following':right},negative=False)
    elif f in ('condition','unless','alternative'):
        d.pending=None
    elif f=='content':
        d.pending=None
        d.memory.update(d,speaker,'',result,{k:deepcopy(getattr(d,k)) for k in ('pending','active','record','recalls','open_purpose','commitments')})
    else:
        for k in ('memory','active','record','open_purpose','recalls','pending','commitments'):
            setattr(d,k,getattr(branch,k))
    return result

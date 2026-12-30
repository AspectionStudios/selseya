"""Shared-reference forms in Tide. All expanded clauses reenter the ordinary parser."""
from language import parse_word,tokenize,PUNCTUATION,LEXICON,PATHS
from varieties import head,line_of
from trajectory import point
FORMS={'eha':'same source','ehe':'same target','ehi':'target becomes source',
       'ehu':'source becomes target','eho':'keep both roles','ohe':'exchange roles',
       'eya':'speaker too','eyo':'contrast the speaker','eyi':'ask the listener'}
PAIRS={'eha':'s','ehe':'_t','ehi':'t','ehu':'_s','eho':'st','ohe':'ts'}
def person(x,sp):
    if x in ('A','B'):return 'mi' if x==sp else 'ti'
    return x
def select(d,t):
    pieces,_,ops=parse_word(t)
    if '~' in t or len(ops)>1:raise ValueError('Use one place or root to select a record')
    if ops:
        m,way,dest,i=ops[0]
        if m!='U02' and not m.startswith('R'):raise ValueError('Recall by position with U02 or supply a root')
    for tr in reversed(d.memory.traces):
        if tr.get('superseded'):continue
        if not ops:return tr
        v=tr.get('perspective') or {}
        if m=='U02':
            if '>' in way and tr.get('arrival'):
                if any(a['path']==way for a in v.get('docks',[])):return tr
            elif '>' not in way and point(dest) in tr.get('arrival',()):return tr
        elif any(a['sign']==m and a.get('joining')==way for a in v.get('docks',[])):return tr
    raise ValueError('No surviving assertion at that place or with that root')
def marks(v):
    return ''.join('{'+d['sign']+':'+d.get('joining',d['path'])+('@'+str(d['cell']) if d['cell']!=1 else '')+'}' for d in v.get('docks',[]))
def noun(x,sp,role,v):
    if x is None:raise ValueError('The selected clause had no target')
    prefix=[];end=[];compound=''
    while isinstance(x,dict):
        if not set(x)<={'head','owner','quality','modifiers'} or not 'head' in x:
            raise ValueError('Repeat the full relative or quoted participant')
        if 'owner' in x:prefix.extend(possessor(x['owner'],sp))
        if 'quality' in x:end=['hei',x['quality']]
        for m in x.get('modifiers',[]):
            if isinstance(m,(list,tuple)):compound=m[1]+'+'
            else:prefix.append(m)
        x=x['head']
    x=person(x,sp)
    if x not in LEXICON:raise ValueError('Repeat a reciprocal or bound object in full')
    # A viewpoint stays on its letter. Move only the role if the new side is occupied.
    used={(d['cell'],d['path']) for d in v.get('docks',[])}
    seat=1
    if (1,role) in used:
        seat=next((k for k in range(2,len(parse_word(x)[1])+1) if (k,role) not in used),0)
        if not seat or compound:raise ValueError('No free cell for the changed role')
    return prefix+[compound+x+'{H02:'+role+('@'+str(seat) if seat!=1 else '')+'}'+marks(v)]+end
def expand(d,sp,line):
    ts=tokenize(line)
    if not ts:return line,None
    start=0
    if head(ts[0]) in ('naye','teluye'):start=1
    if start>=len(ts) or head(ts[start]) not in FORMS:return line,None
    marker=ts[start];mode=head(marker)
    if any(x in PUNCTUATION for x in ts[:-1]):raise ValueError('Start a fresh turn for a shared reference')
    tr=select(d,marker);e=tr['event'];views=tr.get('participant_views',{})
    info=dict(trace=tr['id'],reading=FORMS[mode],speaker=tr['speaker'])
    def arg(slot,side):return noun(e.get(slot),sp,side,views.get(slot,{}))
    tail=ts[start+1:]
    if mode in PAIRS:
        body=ts[:start]
        for code,side in zip(PAIRS[mode],'LR'):
            if code!='_':body+=arg('source' if code=='s' else 'target',side)
        if not any(LEXICON.get(head(t),{}).get('class') in ('V','ADJ') for t in tail):
            raise ValueError('Supply the new predicate after the shared reference')
        body+=tail
    else:
        if start or tail not in ([],['.'],['?']):raise ValueError('A short echo is a turn by itself')
        if mode=='eyi' and tail!=['?']:raise ValueError('Eyi asks about the listener. End it with ?')
        if e.get('binding') or any(isinstance(a,dict) for a in e.get('adjuncts',{}).values()):
            raise ValueError('Use an explicit clause for binding or a complex adjunct')
        body=['ti{H02:L}' if mode=='eyi' else 'mi{H02:L}']
        if bool(tr['negative']) != (mode=='eyo'):body.append('ne')
        for k in ('mode','aspect'):
            if k in e:body.append(e[k])
        v=tr['perspective'] or {}
        stem=e['relation']+marks(v)
        for group in v.get('chain',[]):
            stem+='~'+'&'.join(op+route for op,route in group)
        body.append(stem)
        if 'target' in e:body+=arg('target','R')
        for k,x in e.get('adjuncts',{}).items():body.extend([k,person(x,sp)])
        body.extend(e.get('frame',[]))
        body+=tail
    return line_of(body),info

def possessor(x,sp):
    if isinstance(x,dict):
        if set(x)!={'head','owner'}:raise ValueError('Spell out this possessor')
        return possessor(x['owner'],sp)+[person(x['head'],sp),'sai']
    return [person(x,sp),'sai']

def fragment(d,sp,ts):
    # A noun phrase can settle a question without supplying the verb again.
    from copy import deepcopy
    if not d.pending or d.pending.get('unknown') not in ('source','target') or len(ts)<2:return
    role=d.pending['unknown']
    side='L' if role=='source' else 'R'
    w=ts[-1];parts,_,ops=parse_word(w)
    if LEXICON.get(parts[0],{}).get('class') not in ('N','PRO') or not any(a[:2]==('H02',side) for a in ops):return
    owner=None;mod=[];used=set();i=0
    while i<len(ts)-1:
        word=ts[i].lower()
        kind=LEXICON.get(word,{}).get('class')
        if kind in ('N','PRO') and ts[i+1].lower()=='sai':
            p={'mi':sp,'ti':'AB'[sp=='A']}.get(word,word)
            owner=p if owner is None else dict(head=p,owner=owner)
            i+=2
        elif kind in ('NUM','DET') and kind not in used:
            mod.append(word);used.add(kind);i+=1
        else:return
    if i!=len(ts)-1:return
    value={'mi':sp,'ti':'AB'[sp=='A']}.get(parts[0],parts[0])
    if owner:value=dict(head=value,owner=owner)
    if '+' in w:mod.append(('compound',parts[1]))
    if mod:value=dict(head=value,modifiers=mod)
    answer=deepcopy(d.pending)
    answer['event'][role]=value
    answer.update(force='answer',unknown=None,group=None)
    return answer

def options(memory):
    from language import POSITIONS
    found={}
    for tr in reversed(memory.traces):
        if tr.get('superseded'):continue
        label='  ·  '+str(tr['id'])+'  '+tr['speaker']+'  '+tr['event']['relation']
        found.setdefault('','Latest'+label)
        for p in tr.get('arrival',()):
            for dest in POSITIONS:
                if point(dest)==p:found.setdefault('{U02:'+dest+'}',dest+label)
        for dock in (tr.get('perspective') or {}).get('docks',[]):
            key=dock.get('joining',dock['path'])
            if '>' in key and tr.get('arrival'):found.setdefault('{U02:'+key+'}',key+label)
            if 'joining' in dock:
                sign=dock['sign']
                found.setdefault('{'+sign+':'+key+'}',sign+' '+key+label)
    return list(found.items())

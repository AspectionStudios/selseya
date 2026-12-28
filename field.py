"""Compose inherited operators before attaching any recorded measurements."""
from copy import deepcopy
from itertools import groupby
from language import PUNCTUATION,tokenize
from cadence import predict
from binding import stem,inflect
OPS=set('waggamashami ettu hoyoyin thiel nekū mãt lous asnakazé lambu mazkad'.split())

def arrangement(seq):
    if len(seq)!=4 or len(set(seq))!=2 or seq.count(seq[0])!=2:return None
    return ('grouped' if seq[0]==seq[1] else 'nested' if seq[0]==seq[-1] else 'alternating')

def bind(d,speaker,line,seq):
    from speech import READINGS
    r=READINGS.get(' '.join(seq))
    if r is None:return
    report=deepcopy(r)
    line.update(report)
    ctx=line['context']
    ctx['unvisited']=[i for i,v in enumerate(report['contacts'],1) if v==0]
    ctx['unmeasured']=[i for i,v in enumerate(report['contacts'],1) if v is None]
    if 'self' in ctx:ctx['self']['visited']=ctx['self']['position'] not in ctx['unvisited']
    if len(seq)==3:ctx['group']=[2,3]

def fold(d,speaker,seq):
    """Each component runs on the evolving state. No measurements enter this pass."""
    from speech import FORMULAS,pattern
    raw=seq;seq=[stem(x) for x in raw]
    trace=[];ctx={};seen=set();layout=arrangement(seq)
    opening=None
    steps=[]
    for w,items in groupby(raw):
        count=len(list(items))
        # Balanced pairs operate on an earlier pair. They are not isolated chants.
        if layout or stem(w)!=w:steps.extend([(w,1)]*count)
        else:steps.append((w,count))
    start=1
    for spelling,n in steps:
        word=stem(spelling)
        if spelling!=word:
            step=inflect(d,speaker,spelling)
        elif word=='nekū' and word in seen and d.open_purpose:
            p=d.open_purpose
            p.setdefault('returns',[]).append({'at':start,'scope':list(p['operations'])})
            step={'force':'return to purpose','context':{}}
        else:
            step=d.turn(speaker,' '.join([word]*n))
            d.history.pop()
        if word=='nekū' and opening is None:opening=start
        if word=='asnakazé' and d.open_purpose:
            d.open_purpose['scope']='retrospective'
        if word=='thiel' and d.open_purpose:d.open_purpose['transition']=True
        local=deepcopy(step['context'])
        for k in ('other','self'):
            if k in local:local[k]['position']+=start-1
        if 'inflections' in local:
            for inflection in local['inflections']:inflection['at']=start
            local['inflections']=ctx.get('inflections',[])+local['inflections']
        ctx.update(local)
        entry=dict(at=start,word=word,count=n,force=step['force'],effects=local)
        if d.open_purpose:entry['scope']=list(d.open_purpose['operations'])
        if 'effect' in step:entry['effect']=step['effect']
        trace.append(entry)
        seen.add(word);start+=n
    phrase=' '.join(seq)
    if d.open_purpose and seq[-2:]==['mãt','asnakazé']:
        appeal=ctx.get('appeal') or {}
        if appeal.get('departure') and appeal.get('status')=='retained':
            old=d.open_purpose.get('required_places')
            if old and set(old)!=set(appeal['departure']):
                raise ValueError('The two recalled positions do not match')
            d.open_purpose['required_places']=appeal['departure']
            d.open_purpose['place_episode']=appeal['episode']
    if d.open_purpose and opening:
        p=d.open_purpose
        if 'thiel' in seq:p['transition']=True
        if layout:
            p['arrangement']=layout
            p['scope_tree']=structure(seq,layout)
            if set(seq)=={'nekū','mãt'}:
                p['reading']={'alternating':'reconsider the first choice under a second restriction',
                              'grouped':'hold two openings to the same double restriction',
                              'nested':'carry the inner pair into the outer return'}[layout]
                p['binding']={'alternating':[[1,2],[3,4]],'grouped':[[1,2,3,4]],'nested':[[2,3],[1,4]]}[layout]
        if 'mazkad' in seq:p['recognition']=ctx.get('other')
    if d.open_purpose and any(w in seq for w in ('nekū','mãt','lous')):
        result=deepcopy(d.open_purpose)
    else:result={'force':'composed field'}
    if 'hoyoyin' in seq and seq.index('hoyoyin')>0 and seq[0]=='waggamashami':
        if 'operations' in result:result['purpose']=deepcopy(d.open_purpose)
        result.update(force='greet after return' if not d.active else 'greeting',experience=d.record,stopped=not d.active)
    if phrase in FORMULAS:result['force']=FORMULAS[phrase]
    if layout:ctx.update(arrangement=layout,tree=structure(seq,layout))
    if len(seq)==3 and len(set(seq))==2:
        e=pattern(seq)
        if e and 'emphasis' in e:result.update(e)
    if len(seq)==3:ctx['group']=[2,3]
    if layout and set(seq)=={'lambu','mazkad'}:
        ctx['reading']=result['force']
    if 'other' in ctx:
        ctx['other']['inherits']=list(range(1,ctx['other']['position']))
    result.update(context=ctx,steps=trace,forecast=predict(phrase))
    if seq==raw:bind(d,speaker,result,seq)
    return result

def structure(s,layout):
    if layout=='nested':return [s[0],[s[1],s[2]],s[3]]
    return [s[:2],s[2:]]

def compose_field(d,speaker,tokens,edge):
    from speech import FORMULAS
    body=tokens[:-1] if edge else tokens
    n=0
    while n<len(body) and stem(body[n]) in OPS:n+=1
    if not n:return None
    seq=[stem(w) for w in body[:n]]
    raw=[w if w.lower()!=stem(w) else stem(w) for w in body[:n]]
    marked=raw!=seq
    if n==len(body):
        if not marked and len(set(seq))==1:return None
        if not marked and seq in (['hoyoyin','ettu','waggamashami'],['hoyoyin','waggamashami']):return None
        if edge=='?':
            trial=deepcopy(d)
        else:trial=d
        result=inflect(trial,speaker,raw[0]) if len(raw)==1 else fold(trial,speaker,raw)
        if edge=='?':
            result['force']='ask confirmation'
            d.pending=deepcopy(result)
        if edge in ('‽','…','†'):result['delivery']={'‽':'disclosure','…':'lament','†':'ritual'}[edge]
        return result
    if n==1 and seq[0]=='asnakazé' and not marked:return None
    if seq[-1]=='mãt' and len(body)==n+1 and edge in ('','.'):
        if raw[-1]!=seq[-1]:
            d.turn(speaker,' '.join(raw))
            d.history.pop()
        elif n>1:
            d.turn(speaker,' '.join(raw[:-1]))
            d.history.pop()
        return restrict(d,speaker,body[n],raw[-1]!=seq[-1])
    if n==1 and seq[0]=='ettu':raise ValueError('Place the question break after the point of departure')
    if n==1 and seq[0]=='nekū' and d.open_purpose and not marked:
        intro={'force':'resume purpose','context':{}}
    else:
        intro=d.turn(speaker,' '.join(raw))
        d.history.pop()
    if ('nekū' in seq or (d.open_purpose and seq[-1] in ('mãt','lous'))) and stem(tokens[n])!='teluye':
        if edge in ('?','!'):raise ValueError('Name the purpose as a proposition')
        tail=['teluye',*tokens[n:]]
    else:tail=tokens[n:]
    result=d.turn(speaker,' '.join(tail))
    d.history.pop()
    result['introduction']=' '.join(raw)
    result['context']['introduction']=intro['context']
    for key in ('orbit','appeal','self','other'):
        if key in intro['context']:result['context'].setdefault(key,deepcopy(intro['context'][key]))
    result['steps']=intro.get('steps',[])
    return result

def restrict(d,speaker,token,bound=False):
    from language import LEXICON,parse_word
    if not d.open_purpose:raise ValueError('Open a purpose before naming its restriction')
    pieces,_,ops=parse_word(token)
    w=pieces[0]
    kind=LEXICON.get(w,{}).get('class')
    if len(pieces)!=1:raise ValueError('Use one word to restrict one role')
    roles=[o for o in ops if o[0]=='H02']
    if kind in ('N','PRO') and len(roles)==1 and all(o[0]=='H02' or o[0].startswith('R') for o in ops):
        key='source' if roles[0][1]=='L' else 'target'
        val={'mi':speaker,'ti':'B' if speaker=='A' else 'A'}.get(w,w)
    elif kind in ('ADJ','V'):key,val='relation',w
    else:raise ValueError('Supply a participant with a role or a bare relation')
    p=deepcopy(d.open_purpose)
    conditions=p.setdefault('requires',{})
    if key in conditions and conditions[key]!=val:raise ValueError('The existing restriction excludes this value')
    if key=='relation' and 'action' in p['operations'] and not action(w):
        raise ValueError('That relation cannot satisfy Lous')
    if key in ('source','target') and len(ops)>1:
        required=p.setdefault('participant_roots',{}).setdefault(key,[])
        for m,way,_,h in ops:
            if m=='H02':continue
            cell=(m,way,h+1)
            from language import PATHS
            def site(direction):return 'C' if direction=='O' else PATHS.get(direction,direction)
            if any(pos==h+1 and site(loc)==site(way) and (s,loc,pos)!=cell for s,loc,pos in required):
                raise ValueError('Incompatible participant views')
            if cell not in required:required.append(cell)
    if key=='relation' and (ops or '~' in token):
        import spatial
        focus={'event':{'relation':w}}
        spatial.attach([token],focus)
        stages=spatial.stages(focus['perspective'],w)
        if not stages:raise ValueError('Choose a directional predicate restriction')
        joins=p.setdefault('required_roots',[])
        for mark,route,_,host in ops:
            if mark.startswith('R'):
                joint=(mark,route,host+1)
                if any(h==host+1 and ('C' if d=='O' else d)==('C' if route=='O' else route) and joint!=(m,d,h) for m,d,h in joins):
                    raise ValueError('That place already requires another root')
                if joint not in joins:joins.append(joint)
        old=p.get('required_route',[])
        if old[:len(stages)]!=stages and stages[:len(old)]!=old:
            raise ValueError('The requested route conflicts with the previous restriction')
        p['required_route']=max([old,stages],key=len)
    conditions[key]=val
    d.open_purpose=p
    if bound:return deepcopy(p)
    result=d.turn(speaker,'Mãt.')
    d.history.pop()
    return result

def action(w):
    from language import LEXICON
    return LEXICON[w]['class']=='V' and w not in {'we','hal','he','relu'}

def fits(p,content):
    if content['force']!='assert':raise ValueError('A question cannot fill a purpose')
    event=content['event']
    if 'action' in p['operations'] and not action(event['relation']):raise ValueError('Lous requires an action')
    for role,joins in p.get('participant_roots',{}).items():
        docks=content.get('participant_views',{}).get(role,{}).get('docks',[])
        if any(not any((o['sign'],o.get('joining'),o['cell'])==tuple(key) for o in docks) for key in joins):
            raise ValueError('Mãt requires the same root on the '+role)
    for key in p.get('required_roots',[]):
        docks=content.get('perspective',{}).get('docks',[])
        if not any((d['sign'],d.get('joining'),d['cell'])==tuple(key) for d in docks):
            raise ValueError('Mãt requires the same root, placement and host')
    if p.get('required_route'):
        import spatial
        wanted=p['required_route']
        given=spatial.stages(content.get('perspective',{}),event['relation'])
        if given[:len(wanted)]!=wanted:raise ValueError('That path does not meet the spatial restriction set by Mãt')
    for key,expected in p.get('requires',{}).items():
        value=event.get(key)
        while isinstance(value,dict) and 'head' in value:value=value['head']
        if value!=expected:raise ValueError('The '+key+' is outside the Mãt restriction')

def recursion(word,n,mem):
    """Compose over earlier results. References to one-based stages keep the graph acyclic."""
    graph=[]
    for i in range(1,n+1):
        refs=[i-1] if i>1 else []
        mode='apply'
        if word in ('nekū','mãt') and i>=4:
            refs={4:[3,2],5:[1,2],6:[3,4],7:[6,3,4]}[i];mode='co-present'
        if word=='mazkad':
            if i==3:mode='inherit Lambu triplet'
            if i in (4,5):mode='unassigned'
            if i==6:mode='return in two triplets';refs=[[1,2,3],[4,5,'current']]
            if i==7:mode='observe';refs=[6]
        if word=='asnakazé':
            if i==4:mode='hold disagreement'
            if i==5:mode='form clause';refs=[[1,2],4]
            if i==6:mode='apply to clause';refs=[5]
            if i==7:mode='close clause'
        if word=='lous' and i==3:mode='return in sequence';refs=[2,1]
        graph.append(dict(stage=i,operation=mode,inputs=refs))
    return graph

"""Trajectory morphology. The spellings and connecting rules are editorial."""
from dataclasses import replace
import re
from language import POSITIONS,PATHS,LEXICON,ROOT_SIGNS
# marker, permitted domain, English operator gloss
MODES={
 'at':('p','place','at'), 'from':('b','place','begin after'),
 'go':('t','move','move toward'), 'bend':('d','move','curve toward'),
 'leap':('k','move','jump to'), 'out':('g','move','diverge toward'),
 'in':('s','none','converge at center'), 'stay':('z','none','stay at center'),
 'near':('sh','none','approach without arrival'), 'orbit':('th','none','bounded orbit'),
 'turn':('h','none','twist'), 'cut':('y','none','break continuity'),
 'back':('m','none','restore point of entry'), 'swing':('n','move','oscillate toward'),
 'resume':('l','none','continue the current orbit'), 'halt':('r','none','arrest motion'),
 'cross':('w','move','pass through center toward')}
NAMES={'C':'center','L':'left','R':'right','U':'above','D':'below','UL':'upper left','UR':'upper right','DL':'lower left','DR':'lower right'}
# Lexical associations are kept local. Unlisted combinations retain a descriptive relation.
SENSE={
'mas':{'DL':'death of a person','D':'death witnessed at a distance','UL':'the deceased in remembrance'},
'ken':{'DR':'birth of a person','UR':'a life imagined ahead of the newborn'},
'resu':{'L':'resurrection'},
'melu':{'UL':'hold someone or something lost in memory','UR':'recall what was imagined'},
'nar':{'D':'witness without involvement','U':'come to see'},
'nemu':{'U':'discover','R':'truth beyond present knowledge','C':'recognize as true'},
'hal':{'R':'exist undiscovered'},
'thar':{'U':'newly discovered','C':'recognized'},
'rimu':{'U':'rise','DL':'loss of the former self','L':'resurgence of self','DR':'birth','UL':'remembrance','UR':'imagined future'}}
ANALOGY={'UL':'remembered after loss','UR':'imagined in prospect','DL':'passing out of embodied existence',
'DR':'coming into embodied existence','L':'returning from what was lost','R':'present beyond awareness',
'U':'coming into awareness','D':'witnessed at a distance','C':'at the shared center'}
def point(d):
    x,y=POSITIONS[PATHS.get(d,d)]
    return x,-y

def parse(token):
    base,*frames=token.split('~')
    if not frames:return []
    root=base.split('{')[0].lower()
    from varieties import lemma
    if LEXICON.get(lemma(root),{}).get('class') not in ('V','ADJ','DISC'):
        raise ValueError('Attach a trajectory to the main predicate')
    seq=[]
    for i,frame in enumerate(frames):
        items=[]
        for part in frame.split('&'):
            match=re.fullmatch('([a-z]+)([UDLRC>]*?)',part)
            if not match or match[1] not in MODES:raise ValueError('Unknown trajectory stage '+part)
            op,d=match.groups()
            kind=MODES[op][1]
            dest=PATHS.get(d,d)
            if (kind=='none' and d) or (kind!='none' and dest not in POSITIONS) or (kind=='move' and dest=='C'):
                raise ValueError('Check the direction on '+part)
            if op=='from' and i:raise ValueError('The starting phase must come first')
            items.append((op,d))
        if len(items)>1:
            if any(o not in ('out','go','bend','leap','at','swing') for o,d in items):
                raise ValueError('Only directional arms can share an instant')
            if (any(x=='swing' for x,y in items) and not all(x=='swing' for x,y in items)):
                raise ValueError('Oscillating arms need their own stage')
            if len({point(d) for o,d in items})!=len(items):raise ValueError('Overlapping destinations')
        seq.append(items)
    return seq

def carrier(op,d,parallel=False):
    # Vowel grade binds a further arm to the current beat.
    return MODES[op][0]+('e' if parallel else 'a')+'{C02:C}'+('{U02:'+d+'@2}' if d else '')

def cells(token):
    return [carrier(op,d,j>0) for group in parse(token) for j,(op,d) in enumerate(group)]

def sound(token,regular,clear=False):
    from language import pronunciation
    # Stressed stem followed by reduced stage feet. A simultaneous arm has /ɛ/.
    # Direct corners contract. Ordered axes have two audible beats.
    cue=dict(U='i',D='u',L='o',R='a',C='ə',UL='il',UR='ir',DL='ul',DR='ur')
    parts=[pronunciation(token.split('~')[0],regular,clear)]
    for items in parse(token):
        for j,(op,d) in enumerate(items):
            c={'sh':'ʃ','th':'θ','y':'j'}.get(MODES[op][0],MODES[op][0])
            parts.append(c+('ɛ' if j else 'a')+'m'+('z'+'z'.join(cue[x] for x in d.split('>')) if d else ''))
    return '·'.join(parts)

def meaning(root,op,d):
    if not d:return MODES[op][2]
    dest=PATHS.get(d,d)
    gloss=SENSE.get(root,{}).get(dest,ANALOGY[dest])
    if op=='from':
        gloss=dict(C='recognition',DL='loss',DR='birth',U='discovery',UL='remembrance',UR='anticipation',L='resurrection',R='latency',D='witnessing')[dest]
    if '>' in d:
        a,b=d.split('>')
        gloss=ANALOGY[b]+' applied to ['+ANALOGY[a]+']'
    return MODES[op][2]+' '+NAMES[dest]+' · '+gloss

def install(token,view):
    seq=parse(token)
    root=view['proposition']
    view['chain']=seq
    for group in seq:
        view['interpretation'].append(' ∥ '.join(meaning(root,o,d) for o,d in group))
        view['construal']+=(' & '.join(o+d for o,d in group),)
    # Absolute destinations only. An orbit and a relative return require context.
    end=seq[-1]
    arms=[point(d) for o,d in end if d and o!='swing']
    if end[0][0] in ('in','stay'):arms=[(0,0)]
    view['arms']=arms
    view['position']=arms[0] if len(arms)==1 else None

def run(old,root,seq):
    state=entry=old
    for items in seq:
        op,d=items[0]
        places=tuple(point(y) for x,y in items if y)
        orbit,known=state.orbit,state.recognized
        phase=' ∥ '.join(meaning(root,x,y) for x,y in items)
        previous=state.places
        if not places:places=previous
        if op=='from':
            orbit=False
            known=d=='C'
        if op in ('stay','in'):
            if op=='stay' and (orbit or previous and previous!=((0,0),)):raise ValueError('Arrive before remaining at center')
            phase='remain centered' if op=='stay' else 'convergence' if len(previous)>1 else 'arrival'
            orbit=False;known=True;places=((0,0),)
        elif op=='orbit':
            orbit=True;places=()
            phase='orbit after recognition' if known else 'bounded orbit'
        elif op=='resume':
            if not orbit:raise ValueError('No continuing orbit')
        elif op in ('cut','halt'):
            orbit=False
        elif op=='back':
            places=entry.places;orbit=entry.orbit;known=entry.recognized
        elif op=='near':
            places=();orbit=False
        elif op=='swing':
            places=previous
        elif op=='cross':
            known=True;orbit=False
        elif op=='out' and len(items)>1:
            phase='simultaneous divergence'
        if op=='at' and len(items)==1 and d=='C':
            orbit=False;known=True
        if op=='turn' and previous:
            places=tuple((y,-x) for x,y in previous)
        code='&'.join(x+y for x,y in items)
        frame=(code,places,orbit,known)
        state=replace(state,phase=phase,orbit=orbit,recognized=known,places=places,
                      path=state.path+(code,),frames=state.frames+(frame,))
        if op=='from':entry=state
    return state

def inventory():
    for op,(_,kind,_) in MODES.items():
        for d in ([''] if kind=='none' else [*POSITIONS,*PATHS]):
            if d=='C' and kind=='move':continue
            for parallel in ([False,True] if op in ('out','go','bend','leap','at','swing') else [False]):
                yield ('&' if parallel else '~')+op+d,carrier(op,d,parallel)

def signature(group):
    """Read only the path shapes and glyph placements inside one carrier."""
    return tuple((e.get('transform'),e.get('d')) for e in group.iter() if e.get('transform') or e.get('d'))

def glyphbook():
    from xml.etree.ElementTree import fromstring
    from language import render_word
    book={}
    for code,c in inventory():
        key=signature(fromstring(render_word(c,0,0)))
        if key in book:raise ValueError('Ambiguous carrier '+code+' '+book[key])
        book[key]=code
    return book

def decode(group,book):
    """For an exported predicate group, consume its translated stage groups right to left."""
    stages=[]
    for item in group:
        transform=item.get('transform','')
        if not transform.startswith('translate('):continue
        x=float(transform.split('(')[1].split()[0])
        code=book.get(signature(item[0]))
        if not code:raise ValueError('Unrecognized stage drawing')
        stages.append((x,code))
    return ''.join(code for x,code in sorted(stages,reverse=True))

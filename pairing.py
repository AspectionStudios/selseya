"""Productive letter-to-letter construction. Proposed extensions of spatial morphology."""
from functools import lru_cache
from hands import STROKES,FAST
from language import ROOT_SIGNS,SIGN_SOUNDS,VOWELS,VOWEL_MAP
LETTERS={v:k for k,v in ROOT_SIGNS.items()}
LENSES=dict(zip(LETTERS,[
 'the first impulse','the body','a boundary','a trace left behind','a break','a source',
 'a passing detail','a change','an absence','a promise','the breath','an intention',
 'the event as a whole','a difference','a single detail','a sustained impression',
 'someone remembered','a witness','a bond','a return','a voice','an uncertainty','the surroundings','a continuation']))
RELATION={'U':'notice','D':'witness','L':'recall','R':'anticipate','C':'share','O':'compare accounts of'}
def sense(mark,route):
    def unit(part):
        return ' and '.join(RELATION[c] for c in part)
    return ' then '.join(map(unit,route.split('>')))+' '+LENSES[mark]

def speak(sounds,ops,long_z=False):
    # Keep ordinary inherited morphology intact. Root echoes wrap its result.
    from language import unfold
    old=[o for o in ops if o[0] not in LETTERS]
    if not any(s in VOWELS for s in sounds):sounds=[*sounds,'ə']
    body=unfold(sounds,old) if old else sounds
    nuclei=[i for i,s in enumerate(sounds) if s in VOWELS]
    left=[];right=[]
    for mark,route,dest,host in ops:
        if mark not in LETTERS:continue
        key=LETTERS[mark]
        c="zː" if long_z and mark=="R08" else SIGN_SOUNDS.get(key,key)
        i=min(nuclei,key=lambda j:(abs(j-host),j<host))
        v=sounds[i]
        # Vowels take a glide and keep their quality. Consonants borrow a nucleus.
        def echo(a):
            return ['j',c,a] if c in VOWELS else [c,a]
        if route=='C':
            left+=echo('ə');right+=echo(v)
            if c=='l' and v=='ɛ':right+=['ə']
        elif route=='O':
            right+=echo(v)+['h','ə',v]
        else:
            for step in route.replace('>',''):v=VOWEL_MAP[step][v]
            if len(route)==1:
                tail=[]
                if route in 'UD' and v==VOWEL_MAP[{'U':'L','D':'R'}[route]][sounds[i]]:
                    tail=['j' if route=='U' else 'h','ɪ']
                (left if route in 'LU' else right).extend(echo(v)+tail)
            elif '>' in route:
                lead=route[0]
                release={'U':'j','D':'h','R':'w','L':'l'}[lead]
                (left if lead in 'UL' else right).extend(echo(v)+[release,{'U':'i','D':'u','L':'ɛ','R':'a'}[route[-1]]])
            else:
                left+=echo(VOWEL_MAP[route[0]][sounds[i]])
                right+=['w' if route[1]=='R' else 'l',VOWEL_MAP[route[1]][sounds[i]]]
    return left+body+right

@lru_cache(None)
def segments(hand,sign):
    strokes=STROKES[sign]
    if hand=='everyday' and sign in FAST:
        strokes=[(False,[complex(int(p[:2]),int(p[2:])) for p in line.split()]) for line in FAST[sign].split(' / ')]
    slant={'ancestral':0,'manuscript':.08,'everyday':.19}[hand]
    edges=[]
    for optional,pts in strokes:
        if optional and hand=='everyday':continue
        pts=[p+(50-p.imag)*slant for p in pts]
        edges.extend((p,q-p) for p,q in zip(pts,pts[1:]) if abs(q-p)>7)
    return edges

@lru_cache(None)
def crossing(hand,base,guest):
    # Align two surviving straight runs. Prefer a square crossing inside both
    # strokes, near the center, with little displacement of the reduced letter.
    best=None
    for p,a in segments(hand,base):
        for q,b in segments(hand,guest):
            angle=abs((a/b).imag)/abs(a/b)
            if angle<.36:continue
            for i in (.37,.5,.63):
                for j in (.37,.5,.63):
                    point=p+i*a
                    shift=point-.74*(q+j*b)
                    score=abs(shift-13-13j)+.22*abs(point-50-50j)-9*angle-.08*min(abs(a),abs(b))
                    if best is None or score<best[0]:best=(score,shift,point)
    if best is None:raise ValueError('No crossing found')
    return best[1],best[2]

def center(sign,x,y,mark,route):
    import language as l
    from hands import design,HANDS
    hand=next(h for h in HANDS if l.CONTOURS is design(h)[0])
    if route=='C':
        delta,_=crossing(hand,sign,mark)
        return l.glyph(mark,x+delta.real,y+delta.imag,.74)
    # Raised, smaller form with a fine reserve and a lower tie.
    reserve=f'<path transform="translate({x+25:g} {y+12:g}) scale(.56)" d="{l.CONTOURS[mark]}" stroke="#f5edda" stroke-width="4"/>'
    ink=reserve+l.glyph(mark,x+25,y+12,.56)
    return ink+f'<path d="M{x+29:g} {y+70:g}q22 12 44 -2" stroke-width="3.1"/>'

# Conventionalized readings for frequent verb, guest, route and host combinations.
IDIOMS={
 ('melu','R21','UL',1):' by the sound of their voice',
 ('melu','R21','D',1):' from a recording',
 ('melu','R21','UR',1):' as imagined in the future',
 ('melu','R17','UR',1):' as once imagined',
 ('melu','R17','U>R',1):', first recalling them and then imagining what comes next',
 ('melu','R17','R>U',1):', first imagining them and then recognizing them',
 ('ler','R21','L',1):' again',
 ('ler','R21','R',1):', in anticipation',
 ('ler','R21','O',1):', though the accounts differ',
 ('ler','R21','C',1):' as we both understand it',
 ('weel','R21','U',2):' coming into earshot',
 ('reelu','R17','UL',2):' from long ago'}

"""Surface spellings and shared referents of three river communities."""
from pathlib import Path
import csv,re
from language import tokenize,parse_word,segment,LEXICON,pronunciation,PUNCTUATION,render_lines
HERE=Path(__file__).parent
NOUNS={};GRADES={};BASE={};ANALYSIS={}
for line in (HERE/'local-forms.tsv').read_text().splitlines():
    if line.startswith('#'):continue
    w,*xs=line.split()
    if len(xs)==2:
        NOUNS[w]=dict(zip(['heights','delta'],xs))
        for x in xs:BASE[x]=w
    else:
        GRADES[w]=dict(zip(['tamu','ori','rue'],xs))
        for a,x in GRADES[w].items():
            assert x not in LEXICON and x not in ANALYSIS
            ANALYSIS[x]=(a,w)
with open(HERE/'sayings.tsv') as data:
    SAYINGS={(v,n):(meaning,use) for v,n,meaning,use in list(csv.reader(data,delimiter='\t'))[1:]}
def head(t):return re.split('[{~]',t)[0].lower()
def lemma(w):return ANALYSIS[w][1] if w in ANALYSIS else BASE.get(w,w)
def line_of(ts):return re.sub(r' ([.?!…,†‽])',r'\1',' '.join(ts))
def replace(t,new):
    old=head(t)
    if t.startswith('S0') or '+' in old:return t
    if old==new:return t
    if any(int(x)>len(segment(new)) for x in re.findall(r'@(\d+)',t)):
        return t
    return (new.capitalize() if t[0].isupper() else new)+t[len(old):]
def canonical(line):
    ts=tokenize(line)
    short=SHORT.get(line_of(ts).casefold())
    if short:return short[0]
    if not any(head(t) in BASE or head(t) in ANALYSIS or head(t)=='nai' for t in ts):return line
    out=[]
    for t in ts:
        old=head(t)
        if old=='nai':
            if not out or t.lower()!='nai' or LEXICON.get(head(out[-1]),{}).get('class') not in ('V','ADJ'):
                raise ValueError('Delta nai follows its predicate immediately')
            k=len(out)-1
            while k and head(out[k-1]) in ('ori','tamu','rue','bai','wora','yoi'):k-=1
            out.insert(k,'ne')
        elif old in ANALYSIS:
            aspect,v=ANALYSIS[old]
            form=replace(t,v)
            if head(form)==old:raise ValueError('Use the full verb for a position outside its stem')
            out.extend([aspect,form])
        elif old in BASE:
            out.append(replace(t,BASE[old]))
        else:out.append(t)
    return line_of(out)
def district(line,place):
    # Expand a grade before reselecting one for a different community.
    ts=tokenize(canonical(line))
    if place=='court':return line_of(ts)
    out=[]
    for t in ts:
        w=head(t)
        if w in NOUNS and place in ('heights','delta'):
            alt=replace(t,NOUNS[w][place])
            if head(alt)!=w and head(replace(alt,w))==w:t=alt
        if w in GRADES and out:
            aspect=head(out[-1])
            if (place,aspect) in (('landing','tamu'),('heights','rue'),('delta','ori')):
                shorter=replace(t,GRADES[w][aspect])
                if head(shorter)!=w:
                    out.pop();t=shorter
        if place=='delta' and LEXICON.get(w,{}).get('class') in ('V','ADJ') and w!='nekū':
            k=len(out)
            while k and head(out[k-1]) in ('tamu','ori','rue','bai','wora','yoi'):k-=1
            if k and out[k-1].lower()=='ne':
                out.pop(k-1);out.extend([t,'nai']);continue
        out.append(t)
    return line_of(out)
def readings(line):
    from readings import regional
    from cadence import connected
    rows={}
    for place in ('landing','heights','delta','court'):
        variant=district(line,place)
        sa=regional(variant,{'heights':'upland','court':'court'}.get(place,'landing'))
        if place=='delta':
            sa=' '.join((x.replace('θ','s').replace('ɛw','ow').replace('ɪj','ij') if x==x.lower() else x) for x in sa.split())
        rows[place]=[variant,sa]
    return rows
def idiom(r):
    e=r.get('event') or {}
    target=e.get('target')
    if not isinstance(target,str):return None
    key=e.get('relation'),target
    if key not in SAYINGS:return None
    meaning,context=SAYINGS[key]
    return dict(sense=meaning,usage=context,expression=' '.join(key))
def add(r):
    if not isinstance(r,dict):return
    s=idiom(r)
    if s:r['saying']=s
    for k in ('value','first','following','proposed'):
        if k in r:add(r[k])

# Independent familiar turns. Each opens the same discourse state as its full clause.
FAMILIAR={
 'Zemiha.':('Mi{H02:L} zemiha ti{H02:R}.','Thank you.'),
 'Lorish.':('Mi{H02:L} lorish.','Thanks for having me.'),
 'Berum.':('Mi{H02:L} berum.','I’m sorry.'),
 'Beru lawo!':('Ti{H02:L} beru mi{H02:R} lawo!','Please forgive me.'),
 'Beru.':('Mi{H02:L} beru ti{H02:R}.','I forgive you.'),
 'Lorim.':('Mi{H02:L} lorim ti{H02:R}.','Welcome back.'),
 'Shelim lawo!':('Ti{H02:L} shelim lawo!','Come in, please.'),
 'Rek suli!':('Ti{H02:L} rek suli!','Get home safely.'),
 'Dun suli!':('Ti{H02:L} dun suli!','Safe travels.'),
 'Wim lawo!':('Ti{H02:L} wim mi{H02:R} lawo!','Please help me.'),
 'Wun lawo!':('Ti{H02:L} wun lawo!','Please wait.'),
 'Mur.':('Mi{H02:L} mur ti{H02:R}.','I miss you.'),
 'Shir.':('Mi{H02:L} shir ti{H02:R}.','I love you.'),
 'Sah?':('Ti{H02:L} ettu sah?','Are you all right?'),
 'Sah.':('Mi{H02:L} sah.','I’m all right.'),
 'Rek tara?':('Ti{H02:L} rek tara?','Are you coming back soon?')}
SHORT={w.casefold():p for w,p in FAMILIAR.items()}
DRAFT={g.rstrip('.!?').lower().replace('’','\'').replace("i'm ","i am "):k for k,(_,g) in FAMILIAR.items()}
DRAFT.update({'thanks':'Zemiha.','sorry':'Berum.','goodbye':'Dun suli!','please come in':'Shelim lawo!'})

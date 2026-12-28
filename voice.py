"""A reconstructed expanded register. Cue spelling follows the creator, not IPA.
Recorded grades and pairs are retained alongside productive rules.
"""
from language import segment,parse_word,FUSION,SIGN_SOUNDS,VOWELS,PUNCTUATION,tokenize
V={'a':'AH','e':'EH','i':'EE','ee':'EE','o':'OH','u':'OO','uh':'UH','â':'AH-HA'}
C={'y':'Y','g':'G','sh':'SH','th':'TH'}
from functools import lru_cache
@lru_cache(None)
def isolation_cues():
    import csv
    from pathlib import Path
    with (Path(__file__).parent/'evidence/phonology.tsv').open() as f:
        return {r['item']:r['creator_reading'] for r in csv.DictReader(f,delimiter='\t') if r['series'] in ('new forms','cluster','conditioning')}
def expansion(form,isolated=False):
    letters=segment(form.lower())
    # The smaller elicitation series have a single reading per item. Keep
    # their measured isolation grades distinct from the compositional default.
    if isolated:
        cue=isolation_cues().get(form.lower())
        if cue:return cue,[(form,'isolation cue from experimental record',cue)]
    if isolated and letters[:2]==['m','a']:
        tail=''.join(letters[2:])
        # Measured stem grades. KZK is one recursive release in the source.
        grades={'z':'MAH-AH-ZAH','zk':'MAH-ZAH-ZUH-KZK','zka':'MA-ZAH-ZEE-KZK-KAH',
                'zkad':'MAY-ZAH-KAH-KZK-DUH','zke':'MAH-ZEE-KAH-EH','zki':'MAE-ZEE-KEEZ-EEH',
                'zko':'MAH-ZEEK-OH','zku':'MAH-ZEEK-KOO-OH-UH'}
        if tail in grades:
            cue=grades[tail].replace('KZK','KEE-ZUCK-KZEE')
            return cue,[(form,'isolated stem grade',cue)]
    out=[]
    def take(n,rule,cue):
        out.append((''.join(letters[i:i+n]),rule,cue))
        return i+n
    i=0
    while i<len(letters):
        l=letters[i];tail=letters[i:]
        f=lambda *p:tail[:len(p)]==list(p)
        last=len(tail)==1
        if isolated and i and letters[i-1]=='a' and i>=2 and letters[i-2]=='m' and f('z','k') and (len(tail)==2 or tail[2]=='a'):
            i=take(2,'echo after open nasal syllable','ZAH-ZUH-KEE-ZUCK-KZEE')
        elif f('th','i','e','l'):i=take(4,'dental glide and buried nasal','Thy-KNEE-EEL')
        elif f('o','y','o','y','i','n'):i=take(6,'glide breaking','OY-OH-YEE-IN')
        elif f('o','u','s'):i=take(3,'rounded breath and final hiss','O-WAH-HAH-OW-ASS')
        elif f('t','t','u'):i=take(3,'double stop splits around vowel','TOO-TAH')
        elif f('e','t','t'):i=take(1,'raising before double stop','AYE')
        elif f('g','g','a'):i=take(3,'geminate weakening','GEE-HAH')
        elif f('k','ū'):i=take(2,'lost fricatives around long vowel','ZUH-KUH-OO-USS')
        elif f('n','a','k'):i=take(2,'nasal release before velar','NAH-EEH')
        elif f('z','é'):i=take(2,'anticipatory lift','AYE-ZEH')
        elif f('m','b','u'):i=take(3,'labial unstacking','MAH-BAH-HOO')
        elif f('z','k'):i=take(1,'sibilant release','ZUH-AH')
        elif f('sh','a','m','i'):i=take(4,'palatal echo and breath','SHEE-MAH-HEE-ME')
        elif l in ('h','l') and (tail[1:6]==['o','y','o','y','i'] or tail[1:4]==['o','u','s']):
            i=take(1,'carry onset',l.upper()+'~')
        elif len(tail)>1 and tail[1]=='ã':i=take(2,'open trace',l.upper()+'AH-EH-OH-AH')
        elif l in V:i=take(1,'open vowel',V[l])
        elif l in ('ã','ū','é'):i=take(1,'historical vowel',{'ã':'AH-EH-OH-AH','ū':'OO-USS','é':'AYE-EH'}[l])
        elif len(tail)>1 and tail[1] in V:i=take(2,'ordinary syllable',C.get(l,l.upper())+V[tail[1]])
        else:i=take(1,'released closure',C.get(l,l.upper())+('EE' if last and l=='d' else 'UH'))
    return '-'.join(x[2] for x in out).replace('~-',''),out

def trial(base,cons,route):
    """Inflect an open CV foot as in the controlled Ma/Ne trials."""
    letters=segment(base.lower())
    if len(letters)!=2 or letters[1] not in V or letters[0] in V:raise ValueError('Use one open CV foot')
    c,v=letters[0].upper(),letters[1]
    z=cons.upper()
    stop=z in ('P','B','T','D','K','G')
    front=v in ('e','i','ee')
    foot=c+V[v]
    if front:
        table={'I':c+'EH-'+z+'OH','L':z+'EH-'+c+'OH','R':c+'AH-'+z+'AH-EH','U':z+'AH-EH-'+c+'OH',
               'D':c+'AH-'+z+'N-UH','C':z+'OH-'+c+'EH-'+z+'AH'} if stop else {
               'I':c+'AY-'+z+'E'+z,'L':z+'E'+z+'-'+foot,'R':z+'EH-'+foot+'-'+z+'EE',
               'U':z+'OH-'+c+'OH','D':z+'EE-'+c+'UH','C':z+'EH-'+c+'UN-EH-'+z+'U'}
    else:
        table={'I':foot+'-'+z+'N','L':foot+'-'+z+'U','R':foot+'-'+z+'AH','U':foot+'-'+z+'OH',
               'D':foot+'-'+z+'AY','C':z+'N-'+foot+'-'+z+'OEH'} if stop else {
               'I':foot+'-'+z+'EE','L':foot+'-'+z+'OH','R':foot+'-'+z+'AH',
               'U':foot+'-'+z+'UH','D':foot+'-'+z+'N','C':z+'N-'+foot+'-'+z+'EE'+z}
    if route in table:return table[route]
    if route in ('UL','UR','DL','DR'):
        if route=='UR':return foot+'-'+foot+'-'+z+'OW'+z
        if route=='UL':return z+'OW'+z+'-'+foot+'-'+c+'EH'
        return z+'UH-'+c+('EH-'+c+'OW' if route=='DL' else 'OO-'+c+'EE')
    a,b=route.split('>')
    return (z+('AH' if a=='R' else 'OH')+'-'+c+('OO' if b=='U' else 'UH')+z if a in 'LR'
            else c+('OO' if a=='U' else 'UH')+z+'-'+z+'EH-EH-'+z+('OW' if b=='R' else 'OH'))

def expanded(word,isolated=False):
    if word in PUNCTUATION:return word
    from language import pronunciation,SACRED
    if '~' in word:return pronunciation(word,True)
    pieces,roots,ops=parse_word(word)
    if len(ops)==1 and ops[0][0] in FUSION and len(roots)==2 and roots[1] in V and roots[0] not in V and ops[0][3]==0:
        sign,route,_,_=ops[0]
        return trial(''.join(roots),FUSION[sign][1].replace('ʃ','sh'),route)
    if ops:return pronunciation(word,True)
    return '·'.join(expansion(SACRED.get(p,p),isolated)[0] for p in (pieces[::-1] if '+' in word else pieces))

def chant(line):
    if line.strip().lower()=="kzk":return "KEE-ZUCK-KZEE"
    items=tokenize(line)
    bare=[x for x in items if x not in PUNCTUATION]
    if len(bare)==2 and any(w.lower()=='mazka' for w in bare):
        from cadence import recital
        if all(w.lower() in ('mazka','ettu','nekū') for w in bare):return recital(line)
    return ' '.join(expanded(t,len(bare)==1) for t in items)

def resonance(tokens,sounds):
    """Spread a fused predicate's viewpoint across adjacent unstressed timing slots."""
    lines=list(sounds)
    for i,token in enumerate(tokens):
        if '{' not in token:continue
        from language import LEXICON
        pieces,_,ops=parse_word(token)
        from varieties import lemma
        if LEXICON.get(lemma(pieces[0]),{}).get('class') not in ('V','ADJ','DISC'):continue
        for mark,route,dest,host in ops:
            for step in route.replace('>','').replace('O','C'):
                for offset in ((-1,1) if step=='C' else (-1,) if step in 'RU' else (1,)):
                    j=i+offset
                    if not 0<=j<len(tokens) or tokens[j] in PUNCTUATION:continue
                    if lines[j].lower()!=lines[j]:continue
                    glide={'R':'w','L':'w','U':'j','D':'h','C':'ʔ'}[step]
                    lines[j]=(lines[j]+glide if offset==-1 else glide+lines[j])
    return lines

"""Controlled English input and a literal reading of the parsed event. No network or model."""
import re
import tally
from collections import defaultdict
from language import LEXICON,SACRED
from syntax import LINKS

def gloss(w):
    if isinstance(w,str) and ' ' in w and set(w.split())<=tally.NUM:return str(tally.value(w.split()))
    return LEXICON[w]['gloss'].split(',')[0].split(' or ')[0] if w in LEXICON else str(w)

def third(s):
    a,_,tail=s.partition(' ')
    a={'be':'is','have':'has','go':'goes','do':'does'}.get(a,
        a[:-1]+'ies' if re.search('[^aeiou]y$',a) else a+('es' if re.search('(s|sh|ch|x|z)$',a) else 's'))
    return (a+' '+tail).strip()

table=defaultdict(lambda:defaultdict(list))
for w,r in LEXICON.items():
    if w in SACRED or w=='nekū':continue
    for t in {gloss(w),r['gloss'],*r['gloss'].split(', ')}:
        table[r['class']][t.lower()].append(w)
        if r['class']=='V':table['V'][third(t.lower())].append(w)
def alias(kind,**kwargs):
    for text,w in kwargs.items():table[kind][text.replace('_',' ')]=[w]
alias('PRO',i='mi',me='mi',you='ti',we='min',us='min',they='nan',them='nan',it='lu',he='na',she='na',him='na',her='na')
from varieties import BASE
for forms in table['N'].values():
    forms[:]=[w for w in forms if w not in BASE]
from settlements import UPLAND
for standard,regional in UPLAND.items():
    for key,forms in table['N'].items():
        if standard in forms and regional in forms:
            table['N'][key]=[v for v in forms if v!=regional]
alias('N',mother='bana',father='taro',phone='nolir',record='sel',message='wiri',door='shel',house='res',name='yel',home='res',person='han')
alias('DET',a='pa',an='pa',the='se',this='ya',that='yo')
alias('ADP',to='ga',at='en',**{'in':'en','from':'do','with':'wep','without':'male'})
alias('WH',who='rak',what='shay',where='mon')
alias('V',tell='wal',say='wal',give='pu',open='tes',close='dam',love='shir',live='nen',**{'return':'rek'})
alias('ADJ',open='dur',closed='koh',ready='laru')
FORM={'hello':'Hoyoyin.','who are you':'Hoyoyin ettu waggamashami?','i know myself':'Lambu.',
      'i recognize you':'Lambu mazkad.','i know what you mean':'Hoyoyin waggamashami.',
      'stop':'Ettu.','yes':'Nei.','no':'Ne.','say that again':'Senuy.',
      'how are you':'Ti{H02:L} ettu sah?','i am well':'Mi{H02:L} sah.',
      'what i said':'Asnakazé mi sai sel.','what you said':'Asnakazé ti sai sel.',
      'what happened then':'Asnakazé se sai sel?'}
FRAMES={'imagine':'waggamashami','recall':'asnakazé','instead':'naye','turn':'thiel','recognize':'mazkad',
        'purpose':'nekū','resume':'teluye'}
LINK={'and':'da','but':'go','because':'rey','if':'tale','unless':'shei','when':'wan','before':'wari',
      'after':'dori','although':'lashi','or':'gai','that':'sayi'}
OWN={'my':'mi','your':'ti','their':'nan','our':'min','his':'na','her':'na'}
MOD={'can':'bai','must':'wora','will':'yoi'}
EVID={'reportedly':'tash','apparently':'hiru','personally':'oren'}
def take(ws,kinds,required=True):
    if ws and ws[0].startswith('@'):
        w=ws[0][1:]
        if LEXICON.get(w,{}).get('class') in kinds:
            ws.pop(0);return w
    for n in range(min(8,len(ws)),0,-1):
        t=' '.join(ws[:n])
        for k in kinds:
            found=sorted(set(table[k].get(t,[])))
            if len(found)>1:raise ValueError('Ambiguous '+t+'. Choose '+' or '.join('@'+w for w in found))
            if found:del ws[:n];return found[0]
    if required:raise ValueError('Expected '+ '/'.join(kinds)+' near '+(' '.join(ws) or 'end of line'))
def pop(ws,opts):
    if ws and ws[0] in opts:return ws.pop(0)
def noun(ws,side):
    out=[]
    if len(ws)>1 and ws[0] in OWN and ws[1] not in ('can','must','will'):
        out.extend([OWN[ws.pop(0)],'sai'])
    det=take(ws,['DET'],False)
    if det:out.append(det)
    num=' '.join(tally.spell(int(ws.pop(0)))) if ws and ws[0].isdigit() else take(ws,['NUM'],False)
    if num:
        out.append(num)
        if ws:
            # Counted nouns use a bare lexical head in the inscription.
            plural=ws[0]
            base={'children':'child','people':'person','men':'man','women':'woman','feet':'foot','teeth':'tooth'}.get(plural)
            if not base and plural not in table['N']:
                choices=[plural[:-3]+'y'] if plural.endswith('ies') else []
                if plural.endswith('es'):choices.append(plural[:-2])
                if plural.endswith('s'):choices.append(plural[:-1])
                base=next((x for x in choices if x in table['N']),None)
            if base:ws[0]=base
    # Prefer a lexicalized noun such as "private code" over a quality.
    save=ws[:]
    head=take(ws,['PRO','WH','N'],False)
    adj=None
    if head is None:
        ws[:]=save
        adj=take(ws,['ADJ'])
        head=take(ws,['N'])
    out.append(head+('{H02:'+side+'}' if side else ''))
    if adj:out+=['hei',adj]
    return out

def compose(text):
    t=text.lower().strip().replace("’","'").replace("don't","do not").replace("doesn't","does not").replace("i'm ","i am ").replace("you're ","you are ").replace("can't ","can not ")
    t=re.sub(r'(?<=\w) (that) (?=\w)',lambda m:', that ' if t[:m.start()].split()[-1] in ('say','says','promise','know','ask','want') else m.group(),t)
    if not t:raise ValueError('Enter a line')
    end=t[-1] if t[-1] in '.!?' else '.'
    t=t.rstrip('?! .')
    from varieties import DRAFT
    if t in FORM:return FORM[t]
    if t in DRAFT:return DRAFT[t]
    t=re.sub(r'^(i|you|we|they) (?:cannot|can not) ',r'\1 can not ',t)
    if ',' in t:
        a,b=t.split(',',1)
        link,_,rest=b.strip().partition(' ')
        if link not in LINK:raise ValueError('Use a linker after the comma')
        return compose(a).rstrip('.?!')+', '+LINK[link]+' '+compose(rest+end)
    prefix=''
    if ':' in t:
        k,t=t.split(':',1)
        if k not in FRAMES:raise ValueError('Unknown frame '+k)
        prefix=FRAMES[k]+' '
    ws=t.split()
    aux=pop(ws,['do','does','is','are','am','can','will','must'])
    asked=bool(aux) or end=='?'
    q=None
    if ws and ws[0] in ('where','why','when','how','who','what') and len(ws)>1 and ws[1] in ('do','does','can','will','must','is','are'):
        q=ws.pop(0);aux=ws.pop(0);asked=True
    unit=noun(ws,'L')
    cop=aux in ('am','is','are') or bool(pop(ws,('am','is','are')))
    modal=aux if aux in MOD else pop(ws,MOD)
    if asked and not q and not any(w.startswith(('rak{','shay{')) for w in unit):unit.append('ettu')
    if len(ws)>1 and ws[0] in ('do','does') and ws[1]=='not':ws.pop(0)
    if pop(ws,('not',)):unit.append('ne')
    if modal:unit.append(MOD[modal])
    if q in ('why','when','how'):unit.append({'why':'para','when':'mone','how':'thiri'}[q])
    evidence=EVID.get(ws[-1]) if ws else None
    if evidence:ws.pop()
    if cop:
        verb=take(ws,['ADJ'],False) or ('relu' if q=='where' or (ws and ws[0] in ('in','at')) else 'we')
    else:verb=take(ws,['V'])
    unit.append(verb)
    if q in ('who','what'):unit.append(('rak' if q=='who' else 'shay')+'{H02:R}')
    elif ws and (LEXICON[verb]['frame'].startswith('transitive') or verb in ('pu','we')):
        if ws[0] in ('myself','yourself','ourselves','themselves'):unit.append('sui');ws.pop(0)
        elif ws[:2]==['each','other']:unit.append('yawi');del ws[:2]
        else:unit+=noun(ws,'R')
    if q=='where':unit+=['en','mon']
    while ws:
        adv=take(ws,['ADV'],False)
        if adv:unit.append(adv);continue
        prep=take(ws,['ADP'])
        unit.append(prep);unit+=noun(ws,'')
    if evidence:unit.append(evidence)
    line=prefix+' '.join(unit)
    return line[0].upper()+line[1:]+('?' if asked or 'rak{' in line or 'shay{' in line else end)

def nominal(x,sp,obj=False,own=False):
    if isinstance(x,dict):
        if 'content' in x:return 'that '+explain(x['content'],sp).rstrip('.')
        value=nominal(x['head'],sp,obj)
        if 'owner' in x:value=nominal(x['owner'],sp,own=True)+' '+value
        if 'quality' in x:value=value+' that is '+gloss(x['quality'])
        if 'relative' in x:
            other=nominal(x['other'],sp,x['gap']=='source')
            value+=' who '+(third(gloss(x['relative']))+' '+other if x['gap']=='source' else other+' '+gloss(x['relative']))
        for m in reversed(x.get('modifiers',[])):
            if isinstance(m,(list,tuple)) and m[0]=='compound':
                from families import HEADS,gloss as derived
                base=x['head']
                while isinstance(base,dict):base=base['head']
                if base in HEADS:
                    value=value.removesuffix(gloss(base))+derived(m[1],base)
                    continue
            if isinstance(m,str) and set(m.split())<=tally.NUM and tally.value(m.split())!=1 and ' ' not in value:
                value={'child':'children','person':'people','man':'men','woman':'women','foot':'feet','tooth':'teeth'}.get(value,third(value))
            value=(gloss(m[1]) if isinstance(m,(list,tuple)) else {'pa':'a'}.get(m,gloss(m)))+' '+value
        return value+('’s' if own else '')
    if x in ('A','B'):
        return (('my','your') if own else ('me','you') if obj else ('I','you'))[x!=sp]
    people={'min':('we','us','our'),'mir':('we (excluding you)','us (excluding you)','our (excluding you)'),
            'nan':('they','them','their'),'na':('that person','that person','their'),'lu':('it','it','its'),
            'tin':('you all','you all','your'),'rak':('who','whom','whose'),'shay':('what','what','whose')}
    if x in people:return people[x][2 if own else int(obj)]
    return gloss(x)+('’s' if own else '')

def explain(r,sp):
    f=r['force']
    if r.get('familiar'):return r['familiar']
    if 'first' in r:
        join=next((k for k,v in LINK.items() if LINKS[v]==f.removeprefix('ask ')),f)
        left=explain(r['first'],sp).rstrip('.?').replace(' following clause','')
        right=explain(r['following'],sp)
        return left+(' ' if join=='that' else ', ')+join+' '+(right if right.startswith('I ') else right[:1].lower()+right[1:])
    if r.get('stopped') and r.get('purpose'):
        return "After the experience ends, I greet you. "+explain(r['purpose'],sp)
    if f in ('open purpose' ,'named purpose','await purpose'):
        tag='Live for' if f!='await purpose' else 'Pending restriction'
        for op in r['operations']:tag+=' / '+{'narrow':'narrow further','action':'an action','bound':'bound the opening'}[op]
        return tag+(' / '+explain(r['value'],sp) if 'value' in r else ' …')
    if 'first' in r.get('event',{}):
        e=r['event']
        return ('No. ' if r.get('negative') else 'Yes. ')+explain(e['first'],sp).replace(' following clause','')+' '+explain(e['following'],sp)
    if 'event' not in r or 'relation' not in r['event']:
        return r.get('effect') or {'induce':'Enter the experience.','transition':'Turn to a new field.','recognition with implied self-knowledge':'I recognize you.','acknowledge shared knowledge':'We both know.','ask identity':'Who are you?','greeting':'Hello.',
               'greet after return':'Hello again.','self-recognition':'I know what I am.',
               'recognize the other through self-recognition':'I recognize you through knowing myself.',
               'request repetition':'Please say that again.','stop':'Stop.','preduction':'Bring that experience back to mind.'}.get(f,r.get('evidence') or f)
    e=r['event'];s=nominal(e['source'],sp)
    single=s not in ('I','you','we','they','you all','we (excluding you)')
    if isinstance(e['source'],dict):
        for m in e['source'].get('modifiers',[]):
            if isinstance(m,str) and set(m.split())<=tally.NUM and tally.value(m.split())!=1:single=False
    v=r.get('idiomatic',gloss(e['relation']));neg=r['negative']
    pred='be '+v if r.get('state') else v
    if e.get('mode'):
        if e['mode']=='yoi':
            aux=('does not intend to' if single else 'do not intend to') if neg else ('intends to' if single else 'intend to')
            pred=aux+' '+pred
        else:pred={'bai':'can','wora':'must'}[e['mode']]+(' not ' if neg else ' ')+pred
    elif pred=='be' or pred.startswith('be '):
        pred=('am' if s=='I' else 'is' if single else 'are')+(' not' if neg else '')+pred[2:]
    elif neg:pred=('does' if single else 'do')+' not '+pred
    elif single:pred=third(pred)
    terms=[s,pred]
    if e.get('binding')=='sui':
        terms.append({'I':'myself','you':'yourself','they':'themselves','we':'ourselves','it':'itself'}.get(s,'self'))
    elif 'target' in e and 'idiomatic' not in r:terms.append(nominal(e['target'],sp,True))
    for k,x in e.get('adjuncts',{}).items():terms+=['where'] if x=='mon' else [{'ga':'to','en':'at'}.get(k,gloss(k)),nominal(x,sp,True)]
    terms+=list(map(gloss,e['frame']))
    if 'aspect' in e:terms.append('['+gloss(e['aspect'])+']')
    if r.get('evidence'):terms.append('['+gloss(r['evidence'])+']')
    if r.get('recovered'):terms.insert(0,'[trace '+str(r['recovered'])+']')
    if f=='correction':terms.insert(0,'Correction —')
    phrase=' '.join(terms)
    return phrase[0].upper()+phrase[1:]+('?' if f.startswith('ask') else '!' if f=='directive' else '.')

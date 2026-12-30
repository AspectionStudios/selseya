import math,json,re,unicodedata
from cadence import flow
from plan import plan
from language import LEXICON

class Line:
    @staticmethod
    def sequence(parts):
        """Return phonemes, preserved holds, boundaries and prominence."""
        s=''
        holds=[]
        bounds=[]
        scores=[]
        repeated=[]
        starts=[p['text'].casefold().rstrip('.,!?†‽…').split() for p in parts]
        for i,p in enumerate(parts):
            m=p['model'].translate(str.maketrans('ɑɔɹ','aoɾ'))
            visits=flow(p['text'])['visits']
            scores.append(visits)
            words=m[:-1].split()
            if len(words)!=len(visits):raise ValueError('Word alignment failed')
            shared=0
            if i:
                for a,b in zip(starts[i-1],starts[i]):
                    if a!=b:break
                    shared+=1
            shared=min(shared,len(words)-1)
            repeated.append(shared)
            # Track the original token indices so a held z survives stress edits.
            if s:s+=' '
            k=0
            for j,word in enumerate(words):
                if j:s+=' '
                light=visits[j]==0 or (j<shared and visits[j]<2)
                for c in word:
                    k+=1
                    if light and c=='ˈ':continue
                    s+=c
                    if k in p['hold']:holds.append(len(s))
                k+=1
            # Only link the start of a run. Leave room before its resolution.
            link=(i+2<len(parts) and len(words)>2 and m.endswith('.') and
                  starts[i][:2]==starts[i+1][:2]==starts[i+2][:2] and shared<2)
            # A schwa proxy after a final tap can sound like an extra syllable.
            if s.endswith('ɾ') and i<len(parts)-1:s=s[:-1]+'r'
            s+=',' if link else {'†':'.','‽':'!','…':'.'}.get(m[-1],m[-1])
            bounds.append(len(s))
        assert all(s[i-1]=='z' for i in holds)
        return s,holds,bounds,scores,repeated

def prepare(text,clear=True,voice="am_fenrir",speed=.85,depth=1.0,delivery="warm",reply="same"):
    if not isinstance(text,str):raise ValueError("Enter text.")
    text=unicodedata.normalize('NFC',text)
    if len(text)>900:raise ValueError("Use up to 900 characters.")
    if voice not in ('af_heart','am_fenrir'):raise ValueError("Unknown voice.")
    if not (.65<=speed<=1.10 and 0<=depth<=1.6):raise ValueError("Invalid tempo or expression.")
    if delivery not in ('warm','bright','classic') or reply not in ('same','warm','bright','classic'):raise ValueError('Unknown delivery.')
    turns=[]
    for row in text.strip().splitlines():
        if not row.strip():continue
        tag=re.match(r'^\s*([AB]):\s*',row)
        who=tag[1] if tag else 'A'
        body=(row[tag.end():] if tag else row).strip()
        cue=re.match(r'^\[([^\]]+)\]\s*',body)
        intent=cue[1].casefold() if cue else ''
        if cue:
            if intent not in ('hesitant','urgent','gentle','relieved'):
                raise ValueError('Use [hesitant], [urgent], [gentle] or [relieved] before the line.')
            body=body[cue.end():]
        if not body.strip():raise ValueError("Add text after the speaker label.")
        if turns and turns[-1][0]==who and not (intent or turns[-1][2]):
            if turns[-1][1][-1] not in '.?!‽…†,':turns[-1][1]+='.'
            turns[-1][1]+=' '+body
        else:turns.append([who,body,intent])
    if not turns:raise ValueError("Enter a sentence.")
    groups=[]
    prev=''
    recent=set()
    echoes={}
    prior=[]
    tension=0.
    memory={}
    prior_kind=None
    prior_phones=[]
    old_holds=[]
    def root(word):
        return re.split(r'[~{=]',word)[0]
    lead=delivery
    # A one-word lead-in belongs to the same breath as its continuation.
    linked=[]
    for who,body,note in turns:
        if (linked and linked[-1][0]==who and len(linked[-1][1])==1
            and len(linked[-1][1][0]['text'].split())==1
            and linked[-1][1][0]['text'].endswith('.')
            and len(linked[-1][1][0]['model'])<=12):
            parts=plan(body,clear)
            if len(parts[0]['text'].split())>1 and len(parts[0]['model'])<96:
                for part in parts:part['intent']=note
                linked[-1][1].extend(parts)
                continue
        parts=plan(body,clear)
        for part in parts:part['intent']=note
        linked.append((who,parts))
    for who,parts in linked:
        delivery=lead if who=='A' or reply=='same' else reply
        other='af_heart' if voice=='am_fenrir' else 'am_fenrir'
        person=voice if who=='A' else other
        fast=person=='af_heart'
        for p in parts:p['speaker']=who
        # Keep related phrases together. Split long runs at punctuation.
        chunks=[[]]
        for p in parts:
            current=chunks[-1]
            if current:
                last=current[-1]
                short_repeat=(len(p['model'])<=12 and p['model'][:-1]==last['model'][:-1])
                force=last['text'][-1] in '†‽…' or p['text'][-1] in '†‽…'
                if force or short_repeat or len(current)>=5 or sum(len(q['model'])+2 for q in current)+len(p['model'])>128:
                    chunks.append([])
            chunks[-1].append(p)
        for chunk in chunks:
            intents=[p['intent'] for p in chunk]
            intent=intents[0]
            s,holds,bounds,weights,shared=Line.sequence(chunk)
            words=[p['text'].lower().rstrip('.,!?†‽…').split() for p in chunk]
            familiar=[]
            for line in words:
                familiar.append([w in recent for w in line])
                recent=set(line)
            forces=[p['text'][-1] if p['text'][-1] in '.?!‽…†,' else '.' for p in chunk]
            question=prev.endswith('?')
            kinds=[]
            interrogatives=[]
            for line,force in zip(words,forces):
                wh=next((j for j,w in enumerate(line) if LEXICON.get(root(w),{}).get('class')=='WH'),None)
                interrogatives.append(wh)
                kinds.append('wh' if force=='?' and wh is not None else 'polar' if force=='?' else 'other')
            key=(who,s)
            echo=echoes.get(key,0)
            echoes[key]=echo+1
            short=len(s)<24
            short_reply=question and short
            gap=0 if not groups else (110 if short_reply else 202 if question else 285 if short else 184)
            if groups and groups[-1]['who']==who:gap=245
            tempo=speed*(1.035 if fast else .985)*(1.035 if len(s)>68 else .96 if short else 1)
            # A returning line gets a slight reset, then settles on further repeats.
            phase=1+(echo-1)%4 if echo else 0
            tempo*=(1,1.06,.974,1.025,.95)[phase]
            if len(forces)==1:tempo*={'†':.9,'…':.91,'!':1.035}.get(forces[0],1)
            if prev.endswith(('…','†')):gap=360
            if echo and groups and groups[-1]['who']==who:gap=145
            if echo:gap=max(85,gap+(0,-46,26,-28,71)[phase])
            # Recognize the shape of the exchange rather than a fixed script.
            start=root(words[0][0])
            acknowledgment=question and (start=='nei' or (len(words[0])==1 and (prior_kind!='wh' or delivery=='classic')))
            focus=[]
            contrasts=[]
            for line,weights1,part in zip(words,weights,chunk):
                phones=[w.replace('ˈ','') for w in part['model'][:-1].split()]
                # Compare two readings of the same stem. Find the first audible
                # divergence, even if a different word was inserted before it.
                lengths=[]
                for sound in part['ipa'].replace('ˌ','').replace('ˈ','').replace('·','').split():
                    lengths.append({k-1-sound[:k].count('ː') for k,c in enumerate(sound) if c=='ː'})
                diff={}
                for j,w in enumerate(line):
                    if w in prior or not any(c in w for c in '{~'):continue
                    matches=[k for k,v in enumerate(prior) if root(v)==root(w)]
                    if len(matches)!=1:continue
                    old,new=prior_phones[matches[0]],phones[j]
                    if old==new:
                        # A long z uses the same decoder token as a short one.
                        # Recover the difference from the duration instruction.
                        if old_holds[matches[0]]==lengths[j]:continue
                        diff[j]=min(old_holds[matches[0]] ^ lengths[j])
                        continue
                    offset=next((k for k,(a,b) in enumerate(zip(old,new)) if a!=b),min(len(old),len(new)))
                    diff[j]=min(offset,len(new)-1)
                contrasts.append([diff.get(j,-1) for j in range(len(line))])
                old_holds=lengths
                prior_phones=phones
                changed=[i for i,(u,v) in enumerate(zip(prior,line)) if u!=v]
                if diff and delivery!='classic':
                    focus.append(max(diff,key=lambda j:weights1[j]))
                elif len(prior)==len(line) and len(changed)==1:
                    focus.append(changed[0])
                elif root(line[0]) in ('naye','ne','nei'):focus.append(0)
                else:focus.append(weights1.index(max(weights1)))
                prior=line
            bright=delivery=='bright'
            warm=delivery=='warm'
            mix=.22 if fast else .51
            lean=0.
            energy=1.
            if delivery!='classic':
                lean=.32 if warm else -.15
                if fast:lean*=.75
                if gap:
                    if acknowledgment:gap=347 if warm else 89
                    elif question:gap=250 if warm else 125
                    elif forces[0]=='?':gap=210 if warm else 98
                    elif warm:gap+=52
                    elif prev[-1:] not in ('…','†'):gap=max(75,gap-55)
                if warm:
                    tempo*=.94 if not question else .90
                    mix=.14 if fast else .38
                    energy=.81 if acknowledgment else .91 if question else 1.
                if bright:
                    tempo*=1.035 if not acknowledgment else .965
                    mix=.34 if fast else .60
                    energy=1.09 if acknowledgment else 1.
            # A considered answer and an interruption need different amounts of room.
            handoff=bool(groups and groups[-1]['who']!=who)
            if handoff and (warm or bright):
                last=groups[-1]
                carried=sum(familiar[0])/len(words[0])
                load=min(1.,len(last['s'])/45.)
                if acknowledgment:
                    gap=round(285+325*load if warm else 62+75*load)
                elif start in ('ne','naye'):
                    gap=128 if warm else 48
                elif prev[-1:] not in ('…','†'):
                    gap=max(48,round(gap+95*load-100*carried))
                if last['delivery']=='bright' and warm and question:
                    gap+=48
                if not acknowledgment:
                    tempo*=1+.025*(last['delivery']=='bright')-.018*(last['delivery']=='warm')
            # Carry energy between speakers, never their acoustic identity.
            # Preserve the original preset on Classic, including its timing.
            drive=0.
            continuation=0.
            if (warm or bright) and handoff:
                drive=.70*tension+.30*memory.get(who,0.)
                if not intent:
                    gap=max(54,round(gap-86*drive))
                    tempo*=1+.056*drive
                    energy*=10**(.98*drive/20)
                    if prior_kind=='wh' and len(words[0])==1:
                        gap=round(166-35*drive)
                        # Give a factual one-word answer a clean, prompt release.
                        tempo=speed*1.035
                        lean=.02
                        energy*=1.12
                    elif question and not acknowledgment and any(familiar[0]):
                        gap=max(90,gap-51)
                        tempo*=1.055
                else:drive*=.4
                if forces[0]=='?' and len(groups)>1 and not intent:
                    # A follow-up can pick up faster than the opening question.
                    continuation=memory.get(who,0.)
                    tempo*=1+.045*continuation
            for j,(kind,force,note) in enumerate(zip(kinds,forces,intents)):
                if kind=='wh' and delivery!='classic':focus[j]=interrogatives[j]
                impulse={'urgent':1.,'gentle':-.76,'relieved':-.62,'hesitant':-.32}.get(note,
                    {'!':.93,'?':.46,'…':-.7,'†':-.42,'‽':.65}.get(force,-.32 if acknowledgment else -.08))
                tension=.42*tension+.58*impulse
                memory[who]=.24*memory.get(who,0.)+.76*impulse
            prior_kind=kinds[-1]
            # Acting notes live outside the language. Preserve the same phones
            # and speaker while the performance changes within a turn.
            if intent=='hesitant':
                tempo*=.95
                lean=.36
                energy*=.88
                if gap:gap=max(395,gap)
            elif intent=='urgent':
                tempo*=1.12
                lean=-.18
                energy*=1.17
                if gap:gap=min(76,gap)
            elif intent=='gentle':
                tempo*=.94
                lean=.25
                energy*=.77
                if gap:gap=max(194,gap)
            elif intent=='relieved':
                lean=.20
                energy*=.94
                if gap:gap=max(270,gap)
            if intent:tempo=max(.62,min(1.22,tempo))
            # Isolated /ɛɪ/ can pick up a spurious stop in a drawn-out
            # release. Keep the diphthong intact, with a neutral style anchor.
            if (warm or bright) and len(chunk)==1 and s[:-1]=='nˈɛɪ' and forces[0] in ('.','?'):
                lean=.02
                tempo=max(.86,min(1.05,.89+.65*(speed-.85)+.018*phase))
            # Interpolate only within this speaker's decoder style table.
            # The first half is distinct from the existing timing/style controls.
            timbre={'gentle':.46,'urgent':-.14,'relieved':.24,'hesitant':.29}.get(intent,.18 if warm else -.06 if bright else 0)
            pauses=[]
            if warm or bright:
                s,holds,bounds,pauses=phrasing(chunk,s,holds,bounds)
            groups.append(dict(drive=drive,continuation=continuation,kinds=kinds,pauses=pauses,timbre=timbre*min(depth,1.2),intents=intents,contrasts=contrasts,delivery=delivery,focus=focus,lean=lean,energy=energy,ack=acknowledgment,forces=forces,phase=phase,parts=chunk,who=who,voice=person,s=s,holds=holds,bounds=bounds,
                weights=weights,shared=shared,familiar=familiar,answer=question,gap=gap,
                speed=round(tempo,4),depth=depth,mix=mix))
            prev=chunk[-1]['text']
    return groups

def phrasing(parts,s,holds,bounds):
    """Use acoustic commas at low-cost breaks, preserving the source and scores."""
    after=[]
    start=0
    for p,b in zip(parts,bounds):
        words=s[start:b-1].split()
        for j in breath_groups(p,words):
            after.append(start+len(' '.join(words[:j])))
        start=b+1
    # Stay within the model token budget, including the extra release on r.
    if len(s)+len(after)>301:
        capacity=max(0,301-len(s))
        after=[after[(j+1)*len(after)//(capacity+1)] for j in range(capacity)]
    if not after:return s,holds,bounds,[]
    def shift(i):
        return i+sum(k<i for k in after)
    for i in reversed(after):s=s[:i]+','+s[i:]
    return s,[shift(h) for h in holds],[shift(b) for b in bounds],[shift(k)+1 for k in after]

def breath_groups(part,words):
    if len(words)<5:return []
    links=flow(part['text'])
    edges=links['dependencies']
    spans=[0]
    for w in words:spans.append(spans[-1]+3*(len(w)+1))
    if spans[-1]<172:return []
    # Dynamic program over candidate foot boundaries, units of 25 ms.
    best={0:(0,[])}
    for j in range(2,len(words)+1):
        options=[]
        for i,(cost,cuts) in best.items():
            if j-i<2:continue
            length=spans[j]-spans[i]
            penalty=((length-115)/60)**2
            if j<len(words):
                penalty+=.32+1.6*sum(min(x,y)<=j<max(x,y) for x,y in edges)
                if links['group'] and min(links['group'])<=j<max(links['group']):penalty+=3
            options.append((cost+penalty,cuts+[j]))
        best[j]=min(options)
    return best[len(words)][1][:-1]

def rebalance(word,pos,n,f,weight):
    """Move a frame from a long weak syllable to a short stressed one."""
    if 'ˈ' not in word or weight==0 or f[n]>=5:return
    weak=[pos+k for k,c in enumerate(word) if c in 'aɛɪiəou'
          and abs(pos+k-n)>1 and 4<=f[pos+k]<=7]
    if weak:
        donor=max(weak,key=lambda i:f[i])
        f[donor]-=1
        f[n]+=1

def shape(g,frames):
    s=g['s']
    f=list(map(int,frames))
    # Excess initial padding leaked a hiss into hesitant /l/ onsets.
    if s.startswith(("l","n")) and (g["delivery"]!="classic" or g["intents"][0]=="hesitant"):
        f[0]=min(f[0],15)
    warm=g['delivery']=='warm'
    bright=g['delivery']=='bright'
    start=1
    peaks=[]
    breaths=g['pauses']
    for i,b in enumerate(g['bounds']):
        intent=g['intents'][i]
        if i+1<len(g['bounds']):
            target=4 if s[b-1]==',' else 11 if s[b-1]=='?' else 7 if g['shared'][i+1] else 9
            if g['ack'] and i==0 and (warm or bright):target=10 if warm else 5
            elif warm and s[b-1]!=',':target+=2
            elif bright:target=max(3,target-2)
            if g['intents'][i+1]!=intent:
                target=13 if g['intents'][i+1]=='gentle' else 8
            f[b]=max(1,target-f[b+1],min(f[b],target))
        pos=start
        marks=[]
        words=s[start-1:b-1].split()
        for j,w in enumerate(words):
            a=g['weights'][i][j]
            known=g['familiar'][i][j] or j<g['shared'][i]
            inventory='aɛɪiəoueæʊ' if warm or bright else 'aɛɪiəou'
            vowels=[pos+k for k,c in enumerate(w) if c in inventory]
            n=pos+w.find('ˈ')+1
            if n not in vowels:
                n=next((v for v in vowels if v>=n and (warm or bright)),vowels[0] if vowels else pos)
            # Keep separate vowel targets audible in inherited cue sequences.
            if (warm or bright) and a and g['parts'][i]['cues']:
                for left,right in zip(vowels,vowels[1:]):
                    if right-left>2 or w[left-pos:right-pos+1] in ('eɪ','aɪ','oɪ','aʊ'):continue
                    if w[left-pos+1:right-pos] not in ('','ˈ'):continue
                    for v in (left,right):
                        if f[v]<3 and v!=n:f[v]+=1
            if vowels and (warm or bright) and g['focus'][i]!=j:rebalance(w,pos,n,f,a)
            if vowels and a>=3 and f[n]<5 and not known:f[n]+=1
            if vowels and known and a<3 and f[n]>2:f[n]-=1
            if vowels and (warm or bright) and g['focus'][i]==j and f[n]<8:
                f[n]+=2 if warm else 1
            # Give the contrast a little space without moving lexical stress.
            delta=g['contrasts'][i][j]
            if delta>=0 and vowels and (warm or bright):
                target=pos+[k for k,c in enumerate(w) if c!='ˈ'][delta]
                nucleus=min(vowels,key=lambda k:(abs(k-target),k<target))
                if f[nucleus]<7:f[nucleus]+=1
                if w[target-pos] in 'wj' and f[target]<4:f[target]+=1
                n=nucleus
            if intent=='hesitant' and not j and vowels:
                f[n]+=2
                if len(g['weights'][i])>1:f[pos+len(w)]+=4
            elif intent=='urgent' and j and vowels and f[n]>3 and a<3:
                f[n]-=1
            elif intent=='relieved' and vowels and j==len(g['weights'][i])-1:
                f[vowels[-1]]+=2
            marks.append((n,a,known))
            if j==len(g['weights'][i])-1 and vowels and g['forces'][i] in '…†‽':
                f[vowels[-1]]+=2 if g['forces'][i]=='…' else 1
            pos+=len(w)+1
        peaks.append(marks)
        start=b+2
    edge=[0]
    for k in f:edge.append(edge[-1]+2*k)
    pitch=[0.]*edge[-1]
    level=pitch.copy()
    shade=pitch.copy()
    start=1
    for i,b in enumerate(g['bounds']):
        intent=g['intents'][i]
        lo,hi=edge[start],edge[b]
        # Kokoro folds quiet padding into boundary-token durations.
        # Keep phrase contours on speech, especially for a one-word question.
        if i==0:lo=max(0,lo-min(11,f[0]))
        if b==len(s):
            hi-=min(max(0,f[b-1]-4)*2, (hi-lo)//2)
        length=max(1,hi-lo-1)
        force=g['forces'][i]
        question=force=='?'
        end=1.95 if question else .65 if s[b-1]==',' else -1.45 if b==len(s) else -.62
        for k in range(lo,hi):
            t=(k-lo)/length
            onset=.82 if g['answer'] and not i else -.32 if g['shared'][i] else .4
            pitch[k]=onset*(1-t)+end*t**3
            # The displayed sign stays intact even when the voice needs a proxy.
            if question:
                u=max(0,min(1,(t-.54)/.42))
                pitch[k]=-.45-1.45*math.sin(math.pi*t)+4.65*u*u*(3-2*u)
            if force=='‽':pitch[k]=-.65+2.45*math.sin(math.pi*t)-.7*t*t
            elif force=='†':pitch[k]=-.45+.35*math.sin(math.pi*t)-1.55*t**2
            elif force=='…':pitch[k]=-.3-2.2*t+.65*math.sin(2*math.pi*t)
            elif force=='!':pitch[k]+=1.3-2.2*t
            pitch[k]+=(0,.78,-.6,.36,-.94)[g['phase']]*(1-.45*t)
            level[k]=-.95*t**3-(1.25*(1-t)**3 if g['shared'][i] else 0)
            if force=='…':level[k]-=3.65*t**2
            if force=='!':level[k]+=1.1*(1-t)
            # Let the first word of a reply settle before the new thought.
            if warm:
                pitch[k]+=-1.0-.55*t+.32*math.sin(math.pi*t)
                level[k]-=.85*t+1.35*t**4
                if g['ack'] and i==0:
                    pitch[k]+=-.94+1.1*math.sin(math.pi*t)
                    level[k]-=2.25
                if g['ack'] and i>0:
                    pitch[k]+=.98-1.62*t
                    level[k]+=.55-1.1*t
            elif bright:
                pitch[k]+=.82+1.05*math.sin(math.pi*(t+.10))-.84*t
                if g['answer'] and i==0:pitch[k]+=1.15*math.cos(math.pi*t)
                level[k]+=.55*math.sin(math.pi*t)
            if warm or bright:
                if question and g['kinds'][i]=='wh':
                    pitch[k]+=1.65*math.exp(-((t-.24)/.23)**2)-4.5*u*u*(3-2*u)
                if not i:
                    pickup=g['drive']*math.exp(-3.1*t)
                    pitch[k]+=2.2*pickup+.8*g['continuation']*(1-t)
                    level[k]+=1.85*pickup
                if len(g['bounds'])>1 and g['answer'] and not g['ack'] and not intent:
                    pitch[k]+=(.8-i*.52)*(1-.45*t)
                    level[k]-=.52*i*t
            # The second line of a linked reply can soften independently.
            tone=.25 if warm else -.12 if bright else 0.
            if intent=='gentle':tone=.52+.38*t
            elif intent=='urgent':tone=-.44+.26*t
            elif intent=='hesitant':tone=.55-.42*t
            elif intent=='relieved':tone=-.14+.80*t*t
            shade[k]=tone*min(g['depth'],1.15)
            # Follow the thought through the line. Do not double a question rise.
            if intent=='hesitant':
                pitch[k]+=1.65*math.sin(math.pi*2*t)-.6+2.05*t*t
                level[k]+=-2.2*(1-t)-1.45*math.exp(-((t-.36)/.13)**2)
            elif intent=='urgent':
                pitch[k]+=2.35*(1-t)+1.15*math.sin(math.pi*t)
                level[k]+=1.25*(1-t)
            elif intent=='gentle':
                pitch[k]=.76*pitch[k]-.88-.65*t
                level[k]-=1.5*t**2
            elif intent=='relieved':
                pitch[k]+=2.3*math.sin(math.pi*min(t*1.35,1))-(.5 if question else 1.55)*t
                level[k]+=1.3*math.sin(math.pi*t)-2.8*t**2
        for j,(n,a,known) in enumerate(peaks[i]):
            mid=(edge[n]+edge[n+1])/2
            if (warm or bright) and j==g['focus'][i]:
                mid=min(mid,lo+.78*length)
            width=max(5,min(13,edge[n+1]-edge[n]+2))
            for k in range(lo,hi):
                u=(k-mid)/width
                strength=(-.36,.04,.54,1.36,1.65)[a]*(.56 if known else 1)
                if (warm or bright) and g['focus'][i]==j:
                    # Approach the focused vowel from below and let go slowly.
                    accent=.65 if warm else 1.8
                    if g["contrasts"][i][j]>=0:accent+=.85
                    pitch[k]+=accent*(math.exp(-((u-.15)**2))-.68*math.exp(-((u+1.2)**2)))
                    level[k]+=(.8 if warm else 1.45)*math.exp(-((u-.2)**2))
                pitch[k]+=strength*math.exp(-((u+.23)**2))-.24*strength*math.exp(-((u-1.12)**2))
                level[k]+=(strength*.95-(.85 if known else 0))*math.exp(-u*u)
        start=b+2
    for pos in breaths:
        center=(edge[pos]+edge[pos+2])/2
        for k in range(max(0,int(center)-28),min(len(level),int(center)+32)):
            t=(k-center)/10
            pitch[k]+=1.1*math.exp(-(t-1.05)**2)-.55*math.exp(-(t+1.25)**2)
            level[k]-=2.2*math.exp(-t*t)
    def smooth(x):
        padded=[0]*3+x+[0]*3
        return [sum(w*y for w,y in zip((1,2,3,4,3,2,1),padded[i:i+7]))/16 for i in range(len(x))]
    return dict(breaks=breaths,shade=smooth(shade),extra=[a-b for a,b in zip(f,frames)],frames=f,pitch=[max(.73,min(1.38,2**(g['depth']*v/12))) for v in smooth(pitch)],
                gain=[max(.45,min(1.65,10**(g['depth']*v/20))) for v in smooth(level)],cuts=[edge[b+1]*300 for b in g['bounds'][:-1]])

def sustain(samples,speed):
    """Extend onset frication by overlapping short grains within the z.
    Long duration tokens can cause the decoder to restart the next syllable.
    Operates on a 24 kHz prefix after trimming, in both runtimes.
    """
    if len(samples)<1200:return samples
    high=[(c-2*b+a)**2 for a,b,c in zip(samples,samples[1:],samples[2:])]
    at=max(range(480,min(len(high)-480,10080),60),
           key=lambda i:sum(high[i-240:i+240]))
    fade=144
    out=samples[:at]
    for k in range(round(4.2/speed)):
        width=(553,504,621,536,592,515,578)[k%7]
        start=at-width//2-fade
        grain=samples[start:start+width+fade]
        for j in range(fade):
            u=(1-math.cos(math.pi*j/fade))/2
            out[j-fade]=out[j-fade]*(1-u)+grain[j]*u
        out.extend(grain[fade:])
    for j in range(fade):
        u=(1-math.cos(math.pi*j/fade))/2
        out[j-fade]=out[j-fade]*(1-u)+samples[at+j-fade]*u
    return out+samples[at:]

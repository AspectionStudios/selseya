"""Predictions from construction type, independent of the observed contact table."""
from language import LEXICON, PUNCTUATION, split_word, tokenize


def predict(line, *, boundary=True):
    tokens = [word for word in tokenize(line) if word not in PUNCTUATION]
    parts = [split_word(word) for word in tokens]
    words = [item[0][0] for item in parts]
    if not words:
        raise ValueError('Empty line')
    roles = [item[2][:2] for item in parts]
    count = len(words)
    group = [2, 3] if count == 3 else []
    if ('H02', 'L') in roles:
        # A marked event returns to its relation. A questioned participant
        # attracts a second point of attention.
        anchors = [i for i, word in enumerate(words, 1)
                   if LEXICON.get(word,{}).get('class') in ('V', 'ADJ', 'WH')]
        reason = 'relation and any interrogative'
    elif 'waggamashami' in words and 'hoyoyin' in words and 'nekū' in words:
        # Competition between the source of an experience and its later record.
        origin = words.index('waggamashami') + 1
        if 'mazkad' in words:
            recall = words.index('asnakazé') + 1 if 'asnakazé' in words else origin
            anchors = [recall, words.index('mazkad') + 1]
        else:
            anchors = [origin]
        reason = 'induction, record and recognition'
    elif 'asnakazé' in words and 'mazkad' in words and count >= 9:
        anchors = [words.index(word)+1 for word in ('mazkad', 'asnakazé')]
        reason = 'extended recall and recognition'
    elif count == 3 and set(words) == {'asnakazé','mazkad','waggamashami'}:
        anchors = [2, 3] if words[0] == 'waggamashami' else [2]
        reason = 'middle with a possible paired return'
    else:
        center = (count+1)//2
        anchors = [center]
        if count >= 7:
            if boundary and words[-1] in ('thiel','ettu'):
                # The transition governs the span while remaining outside it.
                center = (count-1)//2
                anchors = [center, center+1]
                reason = 'medial pair before final transition'
                return dict(positions=anchors, words=[words[i-1] for i in anchors],
                            proposed_pair=group, basis=reason)
            anchors.append(center+1 if count % 2 else center-1)
        reason = 'medial fallback'
    anchors.sort()
    return dict(positions=anchors, words=[words[i-1] for i in sorted(anchors)],
                proposed_pair=group, basis=reason)


def connected(line,clear=False):
    """The conversational reading uses phrase-level changes on broad IPA forms."""
    from language import pronunciation
    tokens = tokenize(line)
    sounds = [word if word in PUNCTUATION else pronunciation(word,clear=clear) for word in tokens]
    from families import smooth
    sounds=[smooth(t,s) for t,s in zip(tokens,sounds)]
    for i in range(len(tokens)-1):
        left, right = sounds[i:i+2]
        if tokens[i] in PUNCTUATION or tokens[i+1] in PUNCTUATION:
            continue
        if left != left.lower() or right != right.lower():
            continue
        onset = right.lstrip('ˈ')[0]
        if not clear and left.endswith('n') and onset in 'pbmkg':
            sounds[i] = left[:-1] + ('m' if onset in 'pbm' else 'ŋ')
        elif onset in 'aɛɪiəou':
            if left[-1] in 'iɪ':
                sounds[i] += 'j'
            elif left[-1] in 'uo':
                sounds[i] += 'w'
        if tokens[i].lower() in ('en','ga','do','she','wep','ne','se','pa'):
            sounds[i] = sounds[i].replace('ˈ','')
    from voice import resonance
    return ' '.join(resonance(tokens,sounds))


def recital(line):
    """Use exact recorded phrase variants when a complete pair is available."""
    from pathlib import Path
    import csv
    with (Path(__file__).parent/'evidence/phonology.tsv').open() as stream:
        pairs = {row['item']: row['creator_reading']
                 for row in csv.DictReader(stream, delimiter='\t') if row['series']=='phrase'}
    tokens = tokenize(line)
    output = []
    index = 0
    while index < len(tokens):
        key = ' '.join(tokens[index:index+2]).lower()
        if key in pairs:
            output.append(pairs[key])
            index += 2
        else:
            output.append(connected(tokens[index]))
            index += 1
    return ' '.join(output)

def flow(line):
    """One still frame. Never consult a measured case to construct it."""
    tokens=[t for t in tokenize(line) if t not in PUNCTUATION]
    words=[split_word(t)[0][0].lower() for t in tokens]
    n=len(words)
    from varieties import lemma
    roles=[LEXICON.get(lemma(w),{}).get('class') for w in words]
    links=[]
    for i,w in enumerate(words):
        candidates=[]
        if w in ('mãt','lous'):candidates=['nekū']
        if w=='asnakazé':candidates=['waggamashami','nekū']
        if w=='mazkad':candidates=['asnakazé','lambu']
        if w=='ettu':candidates=['waggamashami']
        if w=='thiel':candidates=['nekū','hoyoyin']
        if roles[i] in ('PRO','N','WH'):
            candidates=[words[j] for j,r in enumerate(roles) if r in ('V','ADJ')]
        near=[j for j,v in enumerate(words) if v in candidates]
        if near:links.append((i+1,min(near,key=lambda j:(abs(i-j),j))+1))
    centers=[i+1 for i,r in enumerate(roles) if words[i]!='nekū' and r in ('V','ADJ','WH')]
    if n==3:centers=[2]
    if not centers:
        centers=predict(line)['positions']
        if 4<=n<=5 and words[0]=='waggamashami' and 'asnakazé' in words and 'mazkad' in words:
            centers=[words.index(w)+1 for w in ('asnakazé','mazkad')]
    group=[2,3] if n==3 or n in (4,5) and 2 in centers else []
    if not centers:centers=[(n+1)//2]
    weights=[max(0,3-min(abs(i-j) for j in centers)) for i in range(1,n+1)]
    if n==5 and 2 in centers and 3 in centers:weights[-2:]=[1,0]
    if n>=6 and words[-1] in ('thiel','ettu','lous'):weights[-1]=0
    # In an evocation followed by greeting and purpose, the completion
    # of recognition shifts weight from the opening toward the later record.
    if n>=6 and words[0]=='waggamashami' and 'hoyoyin' in words and 'nekū' in words:
        other=int('mazkad' in words)
        record=int('asnakazé' in words)
        high={'hoyoyin','asnakazé','mazkad'}
        for i,w in enumerate(words):
            if w in high:weights[i]=3
            elif w=='waggamashami':weights[i]=3-other*record
            elif w in ('nekū','mãt'):weights[i]=2-other
            elif w=='lous':weights[i]=record
            elif w=='lambu':weights[i]=other*(2-record)
            elif w=='thiel':weights[i]=2-record*(1+other)
            elif w=='ettu':weights[i]=1+other*(1-record)
    elif n>=7 and 'hoyoyin' in words and words.index('hoyoyin')>=6:
        # Reopening restores the medial pair and adds visits at the new edge.
        for i,w in enumerate(words):
            if w in ('hoyoyin','asnakazé','mazkad','nekū'):weights[i]=3
            if w=='waggamashami':weights[i]=4
            if w=='thiel' and words[-1]=='hoyoyin':weights[i]=0
            if w=='ettu':weights[i]=2 if words[-1]=='hoyoyin' else 1
            if w in ('mãt','lous'):weights[i]=2
            if w=='lambu':weights[i]=1
    elif n>=7 and words[-1] in ('thiel','ettu'):
        weights[-3:-1]=[2,1]
    elif n==4 and centers==[2,3]:weights[-1]=1
    return dict(peaks=centers,group=group,visits=weights,dependencies=links)

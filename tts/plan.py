"""Turn Selseya spelling into display text and a model-ready sound sequence."""
import json,re,unicodedata
from language import tokenize,PUNCTUATION,render_lines,LEXICON,use_hand
from cadence import connected
# Approximate expansions of the ten inherited cues. These are editable performance choices.
cues=dict(waggamashami='waɡihamaˈʃimahimi',ettu='eɪˈtuta',hoyoyin='hɔɪoˈjiɪn',thiel='ðaɪˈniil',
          nekū='nɛzəkəˈuəs',mãt='maɛoˈatə',lous='lowaˈhaʊæs',asnakazé='asənaikaˈeɪzɛ',
          lambu='lamaˈbahu',mazkad='mazəaˈkadi')
def phones(s):
    # Place the stress cue at the vowel for the English acoustic model.
    s=re.sub('ˈ([ptkbdɡgθʃshzŻmlnrwj])',r'\1ˈ',s)
    return s.replace('zː','z').replace('ˌ','').translate(str.maketrans({'r':'ɹ','a':'ɑ','o':'ɔ','g':'ɡ','·':'','‽':'?','†':'.'}))
def plan(text,clear=True):
    text=unicodedata.normalize('NFC',text.strip())
    if len(text)>900:raise ValueError('Use up to 900 characters in one reading.')
    text=re.sub(r'(?i)\bselseya\b','sel+seya',text)
    use_hand('manuscript')
    parts=[];line=[]
    def finish(end):
        if not line:return
        if len(line)>40:raise ValueError('Put a pause after at most 40 words.')
        body=' '.join(line)
        ipa=connected(body,clear=clear).split()
        reading=" ".join(ipa+[end] if end else ipa)
        expanded=[]
        for i,w in enumerate(line):
            if w.lower() in cues:
                expanded.append([w,ipa[i]])
                ipa[i]=cues[w.lower()]
        ipa=' '.join(ipa)
        model=phones(ipa)+(end or '.')
        if len(model)>300:raise ValueError('Split this long phrase with a comma or a full stop.')
        held=re.sub('ˈ([ptkbdɡgθʃshzŻmlnrwj])',r'\1ˈ',ipa.replace('zː','Ż')).replace('ˌ','').replace('·','')
        hold=[i+1 for i,x in enumerate(held) if x=='Ż']
        assert all(model[i-1]=='z' for i in hold)
        parts.append(dict(reading=reading,hold=hold,text=body+end,ipa=ipa,model=model,cues=expanded,ink=render_lines([body+end],'Manuscript',2100)))
        line.clear()
    for w in tokenize(text):
        if w in PUNCTUATION:finish(w)
        else:line.append(w)
    finish('')
    if not parts:raise ValueError('Type a word or a sentence.')
    if len(parts)>24:raise ValueError('Use up to 24 phrases.')
    return parts
def request(raw):
    try:return json.dumps(dict(parts=plan(**json.loads(raw))))
    except (ValueError,IndexError,KeyError,TypeError) as e:return json.dumps(dict(error=str(e)))

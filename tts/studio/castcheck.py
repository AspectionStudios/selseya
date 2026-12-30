"""Regression tests for casting through multiple turns, questions and shared settings."""
from delivery import prepare
from itertools import product
moods=('warm','bright','classic')
voices=('am_fenrir','af_heart')
count=0
for lead,reply,voice,first in product(moods,('same',*moods),voices,'AB'):
    roles=first+('B' if first=='A' else 'A')
    groups=prepare('\n'.join(role+': '+text for role,text in zip(roles*3,['Nei?','Nei.','Hoyoyin.','Mãt asnakazé.','Selseya?','Nei.'])),voice=voice,delivery=lead,reply=reply)
    assert len(groups)==6
    for role,g in zip(roles*3,groups):
        assert g['delivery']==(lead if role=='A' or reply=='same' else reply)
        assert g['voice']==(voice if role=='A' else voices[1-voices.index(voice)])
        count+=1
print(count,'speaker turns passed')
from delivery import shape
for note,setting,voice in product(('urgent','hesitant','gentle','relieved'),moods,voices):
    cue=f'B: [{note}] Nei.\nB: [gentle] Seela{{H02:L}} seeli{{R22:D}}.'
    lines=prepare(cue,voice=voice,delivery='classic',reply=setting)
    assert len(lines)==1 and lines[0]['intents']==[note,'gentle']
    assert '[' not in lines[0]['s']
    for n in (1,4,18):
        r=shape(lines[0],[n]*(len(lines[0]['s'])+2))
        assert min(r['frames'])>=1 and len(r['cuts'])==1
        assert all(.4<x<2 for x in r['gain']+r['pitch'])
for t in ['A: [urgent]','A: [loud] Nei.']:
    try:prepare(t)
    except ValueError:pass
    else:raise AssertionError(t)
g=prepare('melu{R21:UR}. melu{R21:U>R}. melu{R21:R>U}.')[0]
assert g['contrasts']==[[-1],[2],[0]]
print('Directed replies and spatial comparisons passed')

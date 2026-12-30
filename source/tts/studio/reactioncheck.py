"""Check that force, answer type, explicit direction and prior turns affect the right speaker."""
from delivery import prepare,shape
from language import LEXICON
from itertools import product
def check(text,**settings):
    groups=prepare(text,**settings)
    for g in groups:
        r=shape(g,[3]*(len(g['s'])+2))
        assert min(r['frames'])>=1
        assert all(.4<x<2 for x in r['pitch']+r['gain'])
        assert len(r['pitch'])==len(r['shade'])==sum(r['frames'])*2
    return groups

for mode,voice in product(['bright','warm'],['af_heart','am_fenrir']):
    cfg=dict(delivery=mode,voice=voice)
    for word in (w for w in LEXICON if LEXICON[w]['class']=='WH'):
        q,reply=check(f'A: Ti {word}?\nB: Bana.',**cfg)
        assert q['kinds']==['wh'] and q['focus']==[1]
        assert not reply['ack']
    q,reply=check('A: Sah?\nB: Nei.',**cfg)
    assert q['kinds']==['polar'] and reply['ack']
    hot=check('A: [urgent] Mi nar shen!\nB: Mi nar shen.',**cfg)
    calm=check('A: [gentle] Mi nar shen.\nB: Mi nar shen.',**cfg)
    assert hot[1]['drive']>0>calm[1]['drive']
    assert hot[1]['speed']>calm[1]['speed']
    assert hot[1]['energy']>calm[1]['energy']
    assert hot[1]['voice']==calm[1]['voice']!=hot[0]['voice']
    assert hot[1]['s']==calm[1]['s']
    assert check('B: Mi nar shen.',**cfg)[0]['drive']==0
print('Question and reaction checks passed')
for voice,mode,speed in product(['af_heart','am_fenrir'],['warm','bright'],[.7,.85,.97]):
    pair=check('A: Nei?\nB: Nei.',voice=voice,delivery=mode,speed=speed)
    assert [g['s'] for g in pair]==['nˈɛɪ?','nˈɛɪ.']
    assert all(.86<=g['speed']<=1.05 and g['lean']==.02 for g in pair)
print('Isolated diphthong tests passed')

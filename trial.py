from language import *
from speech import Dialogue
from varieties import SAYINGS
from embed import conversation
from native_test import recover
import json
free=[
 ('A neighbor comes to your door in the rain. Offer hospitality with a cup idiom, then offer tea literally.','Mi{H02:L} tes hama{H02:R}. / Mi{H02:L} pu neru{H02:R} ga ti.'),
 ('Use a Delta sentence to deny drinking tea in progress. Give the same account to a court clerk.','Mi{H02:L} den nai lenu{H02:R}. / Mi{H02:L} ne ori din neru{H02:R}.'),
 ('Ask whether your friend has returned. Answer as the other speaker.','Shen{H02:L} rok? / Nei.'),
 ('Tell someone you remember your mother by her voice. Move the voice onto the mother and explain the difference.','Mi{H02:L} melu{R21:UL} bana{H02:R}. / Mi{H02:L} melu bana{H02:R}{R21:UL@2}. The second identifies a participant through the voice.'),
 ('Make an action a purpose. Require the act of hearing with an overlay. Supply a matching reply.','Nekū mãt lous. / Mãt ler{R21:O}. / Teluye mi{H02:L} ler{R21:O} nol{H02:R}.'),
 ('Write a short scene with a remembered departure, an invitation and a return to that departure. Explain what the second speaker can recall.','Mi{H02:L} melu{U02:UL} shen{H02:R}. / Waggamashami ettu hoyoyin. / Asnakazé{U02:UL}. The invitation begins at the listener’s remembered upper left position.')]
def make():
    corpus={line.lower() for turns in conversation()[0].values() for s,line in turns}
    items=[]
    for i,line in enumerate(Path('trials.txt').read_text().splitlines()):
        area,q,w,goal,*choices=line.split('|')
        assert w.lower() not in corpus,w
        src,v,t,aspect,sign,*mark=goal.split()
        h=HANDS[i%3] if i!=23 else 'everyday'
        use_hand(h)
        decoded=recover(w,h)
        r=Dialogue().turn('A',decoded)
        e=r['event']
        assert (e['source'],e['relation'],e.get('target','-'),e.get('aspect','-'),r['negative'])==(src,v,t,aspect,sign=='-'),(w,e)
        if area=='Idioms':assert r['saying']['expression']==v+' '+t
        if mark:
            d=r['perspective']['docks'][0]
            assert mark==[d['sign']+':'+d['joining']]
        if ' ga ' in w:assert e['adjuncts']['ga']=='rama'
        h=HANDS[i%3] if i!=23 else 'everyday'
        use_hand(h)
        items.append([area,q,render_lines([w],''),' ' if area=='Script' else w,choices])
    for q,answer in free:items.append(['Production',q,'','',[answer]])
    source=Path('trial-template.html').read_text()
    Path('assessment.html').write_text(source.replace('/*DATA*/',json.dumps(items,ensure_ascii=False)))
    print(len(items)-len(free),'held-out clause analyses matched manually written expectations after native decoding,',len(free),'open tasks for human evaluation')
if __name__=='__main__':make()

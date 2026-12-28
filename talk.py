"""Use python talk.py or python talk.py example.txt. No imports outside the standard library."""
from pathlib import Path
import sys,json
from speech import Dialogue
from bridge import compose,explain
from language import LEXICON,render_lines,use_hand,HANDS,read_line
from cadence import connected

def describe(r):
    ctx=r.get('context',{})
    out=[]
    if r.get('full_form'):out.append('Full form · '+r['full_form'])
    if r.get('saying'):out.append('Idiom · '+r['saying']['sense']+' · '+r['saying']['usage'])
    if r.get("perspective"):out.append("View · "+", ".join(r["perspective"].get("interpretation",[])))
    for role,v in r.get("participant_views",{}).items():out.append(role+" · "+", ".join(v["interpretation"]))
    m=ctx.get("movement")
    if m:
        out.append("Motion · "+m["before"]+" → "+m["phase"]+" · "+("orbit continues" if m["orbit"] else "no active orbit")+(" · unadopted" if not m["adopted"] else ""))
    if r.get('value') and isinstance(r['value'],dict):out.extend(describe(r['value']))
    if r.get("requires"):out.append("Requires · "+str(r["requires"]))
    if r.get("steps"):out.append("Sequence · "+" → ".join(t["force"] for t in r["steps"]))
    if 'introduction' in r:out.append('Introduction · '+r['introduction'])
    if r.get('delivery'):out.append('Delivery · '+r['delivery'])
    if r.get('open_slot'):out.append('Keep '+' + '.join(r['retained'])+'. Replace '+r['open_slot']+'.')
    if r.get('purpose_context'):
        topic=r['purpose_context']
        if topic['layers']:out.append(topic['layers'][-1])
        if topic.get('ground'):out.append('Ground · '+str(topic['ground']))
    if ctx.get('alignment'):out.append(ctx['alignment']+' with trace '+str(ctx['compared_with']))
    if ctx.get('withdraws'):out.append('Replaces trace '+str(ctx['withdraws']))
    if ctx.get('route'):
        loc=' ∥ '.join(map(str,ctx.get('arms',[]))) or 'no fixed coordinate'
        out.append(' → '.join(ctx['route'])+' · '+loc)
    if ctx.get('tension'):out.append('Tension · '+str(ctx['tension']))
    if ctx.get('cycle'):out.append('Cycle · '+str(ctx['cycle']))
    if ctx.get('support'):out.append('Testimony · '+ctx['support']['status'])
    if ctx.get('unvisited'):out.append('Zero visits · '+str(ctx['unvisited']))
    if ctx.get('unmeasured'):out.append('Unknown visits · '+str(ctx['unmeasured']))
    for key in ('orbit','appeal','self','other'):
        if key in ctx:out.append(key+' · '+str(ctx[key]))
    if 'first' in r:
        for k in ('first','following'):out.extend(describe(r[k]))
    return out

def run(stream):
    d=Dialogue()
    for raw in stream:
        raw=raw.strip()
        if not raw or raw.startswith('#'):continue
        try:
            if raw=='/quit':break
            if raw=='/reset':d=Dialogue();continue
            if raw=='/show':
                print(json.dumps(d.history[-1][2] if d.history else {},ensure_ascii=False,indent=2));continue
            if raw=='/memory':
                from dataclasses import asdict
                print(json.dumps(asdict(d.memory),ensure_ascii=False,indent=2));continue
            if raw.startswith('/find '):
                term=raw[6:].lower()
                for k,v in LEXICON.items():
                    if term in (k+' '+v['gloss']).lower():print(k,v['class'],v['gloss'],v['frame'],sep=' · ')
                continue
            if raw.startswith('/write '):
                hand=raw[7:].strip()
                if hand not in HANDS:raise ValueError('Choose ancestral, manuscript or everyday')
                use_hand(hand)
                path=Path('conversation-'+hand+'.svg')
                path.write_text(render_lines([t for _,t,_ in d.history],'Conversation',2400))
                print(path.resolve());continue
            speaker,_,text=raw.partition(' ')
            if speaker not in ('A','B') or not text:raise ValueError('Start with A or B. Use A > I hear you for English input.')
            if text.startswith('>'):text=compose(text[1:])
            reading=connected(text)
            result=d.turn(speaker,text)
            print(speaker,text,'\n ',reading,'\n ',explain(result,speaker))
            for item in describe(result):print(' ',item)
        except ValueError as e:
            if stream is not sys.stdin:raise
            print('Please rephrase ·',e)
if __name__=='__main__':
    if len(sys.argv)>1:
        with open(sys.argv[1]) as f:run(f)
    else:
        print('Enter A or B and a line. Try A > I hear you or B Asnakazé mey{H02:L}.')
        print('/find word   /show   /memory   /write manuscript   /reset   /quit')
        run(sys.stdin)

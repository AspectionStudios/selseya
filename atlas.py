from trajectory import *
from language import *
from speech import Dialogue
from html import escape
from pathlib import Path
import json
# The line numbers identify judgments, never these newly composed spellings.
CASES=[
('The life I no longer recognize','rimu','~goU~turn~bendDL~orbit~leapL~resume',4224,'I rise, twist and curve into the loss of who I was. I emerge again, still circling reality.'),
('Same leap after a break','rimu','~goU~turn~bendDL~orbit~cut~leapL',0,'The former orbit ends before I emerge. The endpoint is the same.'),
('A belief everyone shares','mirem','~fromC~outU&outD',3957,'Both arms leave the center in a single instant. Nothing has cancelled.'),
('Recognizing a shared mistake','mirem','~fromC~outU&outD~in',3977,'The two arms converge together.'),
('Denying what is true','rimu','~near~orbit',3995,'The radius rises and falls. There is no arrival at the center.'),
('I wish it were otherwise','rimu','~in~orbit',4025,'I arrive at the truth first. The orbit begins after recognition.'),
('A listener returns','rimu','~fromUL~near~orbit~back',4491,'A paraphrase of the excursion in Waggamashami. Here the listener began in remembrance.'),
('The person dies','mas','~atDL',3835,'Death occupies the lower left.'),
('The person is born','ken','~atDR',3860,'Birth occupies the lower right.'),
('Remembering the dead','melu','~atUL',3875,'I remember my friend. The upper left supplies the perspective of loss.'),
('Imagining a newborn’s future','ken','~atUR',3915,'A birth viewed through the life imagined ahead.'),
('Resurrection','resu','~atL',3893,'Rising again lies directly left. It need not take the subject to center.'),
('Detached witness','nar','~atD',3903,'I see the person from a distance. The original situation was a stranger’s death.'),
('Discovery','nemu','~atU',3932,'The fact comes into awareness.'),
('Still undiscovered','hal','~atR',3942,'It exists beyond awareness. No future tense is implied.'),
('Single joint','rimu','~goUR',0,'Both components are taken as one upper-right movement.'),
('Right before up','rimu','~goR>U',0,'Awareness applies to something already beyond present knowledge.'),
('Up before right','rimu','~goU>R',0,'The outer operation places the first discovery beyond present knowledge.'),
('A held approach','rimu','~near~halt',0,'The approach stops short of the center.'),
('Staying after arrival','rimu','~in~stay',0,'Recognition is followed by persistence.'),
('Witness to a turn','nar','~fromD~crossUL~swingDR',0,'From detached witnessing I pass through recognition into memory and oscillate toward birth.')]
def context(root):
    return {'mas':('Na',''),'ken':('Na',''),'resu':('Na',''),'hal':('Lu',''),'melu':('Mi',' shen{H02:R}'),'nar':('Mi',' han{H02:R}'),'nemu':('Mi',' neth{H02:R}'),'mirem':('Min','')}.get(root,('Mi',''))
def sentence(root,code):
    p,s=context(root)
    return p+'{H02:L} '+root+code+s+'.'
def build():
    data=dict(examples=CASES,modes=MODES,stages={},hands={},roots={},coords={d:point(d) for d in [*POSITIONS,*PATHS]})
    roots=list(dict.fromkeys([r for _,r,*_ in CASES]+['bora','tori','relu']))
    for r in roots:
        data['roots'][r]=[LEXICON[r]['gloss'],sentence(r,'#'),pronunciation(r)]
    for code,c in inventory():
        o,d=re.fullmatch('([a-z]+)(.*)',code[1:]).groups()
        stub='rimu'+('~goD' if code[0]=='&' and d=='U' else '~goU' if code[0]=='&' else '')+code
        if o=='swing':stub=stub.replace('~go','~swing')
        data['stages'][code]=[o,d,sound(stub,True).split('·')[-1],{r:meaning(r,o,d) for r in data['roots']}]
    for hand in HANDS:
        use_hand(hand)
        def tile(c):return [word_cells(c),render_word(c,0,0)]
        data['hands'][hand]={key:tile(c) for key,c in inventory()}
        data['hands'][hand].update({r:tile(r) for r in roots})
    Path('Quadrants.html').write_text(Path('atlas.template').read_text().replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':'))))
    use_hand('manuscript')
    parts=['<!doctype html><meta charset=utf-8><style>@page{size:A4;margin:16mm 18mm}body{font:11pt/1.45 Georgia,serif;color:#162e31}section+section{break-before:page}article{break-inside:avoid;border-top:1px solid #9baba2;padding:10pt 0}h1,h2{font-weight:400;margin:6pt 0}h2{font-size:18pt}small,b,em,div{font:9pt/1.5 DejaVu Sans;color:#20635f}small{letter-spacing:1pt}em{color:#994627}svg{display:block;width:100%;height:83pt;background:#f5edda;margin:6pt 0}p{margin:4pt 0}</style>']
    results=[]
    for i,(title,root,code,n,desc) in enumerate(CASES):
        line=sentence(root,code)
        r=Dialogue().turn('A',line)
        results.append([line,r])
        if i%3==0:parts.append('<section><small>QUADRANTS　 /　 PLATE %02d　 /　 READ FROM THE RIGHT</small>'%(i//3+1))
        m=r['context']['movement']
        parts.append('<article><h2>'+title+'</h2><b>'+escape(line)+'</b>'+render_lines([line],title)+'<div>'+read_line(line)+'</div><p>'+desc+'</p><em>'+('Judgment at line '+str(n) if n else 'New comparison')+'　 ·　 '+('Orbit retained' if m['orbit'] else 'No active orbit')+'　 ·　 '+(' '.join(map(str,m['places'])) or 'No fixed point')+'</em></article>')
        if i%3==2:parts.append('</section>')
    Path('manuscript/quadrants.html').write_text(''.join(parts))
    Path('manuscript/quadrants.json').write_text(json.dumps(results,indent=2,ensure_ascii=False))
    Path('manuscript/quadrants.txt').write_text(''.join('A '+line+'\n/reset\n' for line,r in results))
if __name__=='__main__':build()

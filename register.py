from language import render_lines,use_hand
from speech import Dialogue
from voice import expansion
from cadence import connected
from pathlib import Path
import csv,json
from html import escape as h
from friend_text import story
css="""@page{size:A4;margin:16mm 17mm 17mm}body{font:11pt/1.36 'DejaVu Serif';color:#252622;margin:auto;max-width:176mm}section+section{break-before:page}header,small,th,b,figcaption{font:600 9pt/1.4 'DejaVu Sans';color:#146660}header{border-top:2pt solid #146660;padding-top:8pt;letter-spacing:1.6pt}h1{font:normal 24pt 'DejaVu Serif';margin:11pt 0 12pt}article,figure,tr{break-inside:avoid}article{border-top:.6pt solid #b5aaa0;padding:9pt 0}svg{display:block;width:100%;height:83pt;margin:5pt auto}figure{margin:9pt 0}figure svg{height:268pt}figure.tri svg{height:170pt}table{border-collapse:collapse;width:100%;font:9pt/1.35 'DejaVu Sans'}td,th{text-align:left;padding:5pt;vertical-align:top;border-bottom:.5pt solid #b5aaa0;overflow-wrap:anywhere}td:first-child{color:#146660}tr:nth-child(even){background:#f5f2ea}p{margin:5pt 0 10pt}article p{margin:3pt 0;font-size:13pt}em{font:9pt 'DejaVu Sans';color:#715138}small{font-weight:400}div{font:10pt 'DejaVu Sans';padding-top:2pt}article svg{background:#f5edda}.path th,.path td:first-child,.path td:last-child{white-space:nowrap}.path td:nth-child(2){width:37%}.path td:nth-child(3){width:15%}"""
def start():return ['<!doctype html><meta charset=utf-8><title>The Friend Who Returned · Field register</title><style>'+css+'</style>']
def page(k,title,lead=''):
    if len(doc)>1:doc.append('</section>')
    doc.append('<section><header>HORRIFYING SORRYS　 /　 '+k+'</header><h1>'+title+'</h1>'+('<p>'+lead+'</p>' if lead else ''))
def table(head,data):
    doc.append(('<table class="path">' if 'Orbit' in head else '<table>')+'<thead><tr>'+''.join('<th>'+h(c)+'</th>' for c in head)+'</tr></thead><tbody>')
    for r in data:doc.append('<tr>'+''.join('<td>'+h(str(c))+'</td>' for c in r)+'</tr>')
    doc.append('</tbody></table>')
def read(name):return list(csv.reader(open('evidence/'+name+'.tsv'),delimiter='\t'))
def save(name):Path('manuscript/'+name+'.html').write_text(''.join(doc)+'</section>')
doc=start();d=Dialogue();use_hand('manuscript')
lines=[]
for i,line in enumerate(story.splitlines()):
    turn,sense,note=line.split('|');lines.append(turn)
    who,text=turn[0],turn[2:]
    result=d.turn(who,text)
    if i%3==0:page('THE FRIEND WHO RETURNED   /   0'+str(i//3+1),['The Friend Who Returned','A purpose for B','At the center','The unbroken turn','Reunion'][i//3])
    doc.append('<article><b>'+who+'　 '+h(text)+'</b>'+render_lines([text],text,2500)+'<em>'+h(connected(text))+'</em><p>'+sense+'</p><div>'+note+'</div></article>')
save('friend')
Path('manuscript/friend.txt').write_text('\n'.join(lines)+'\n')
Path('manuscript/friend.json').write_text(json.dumps(d.history,ensure_ascii=False,indent=2))
doc=start()
for j in range(2):
    page('I   /   PROPOSED HISTORY','The ten inherited readings' if not j else 'The second span','Read each line from left to right in the analytic spelling. Each arrow gives an editorial sound development. The resulting whole-word cues come from the opening.')
    for _,w,cue,_ in read('phonology')[1+5*j:6+5*j]:
        actual,parts=expansion(w)
        assert actual==cue
        doc.append('<article><b>'+w.upper()+'</b><p>'+cue+'</p>'+''.join('<div>'+t+' → '+c+'　 <small>'+rule+'</small></div>' for t,rule,c in parts)+'</article>')
page('II   /   THREE ROUTES','One corner, three readings','The right edge begins the word. All three marks reach the upper right. The joining stroke retains how the reader got there. The recorded Ma + Z contrast is shown here in the manuscript hand.')
from voice import chant
for route,note in [('UR','Joint perspective'),('R>U','Prospect first'),('U>R','Experience first')]:
    w='ma{U02:'+route+'}'
    doc.append('<article><b>'+note+'</b>'+render_lines([w],w)+'<p>'+h(w)+'　 '+chant(w)+'</p></article>')
page('II   /   TWO ARMS','What persists across a turn','A person’s path is the ordered sequence of adopted changes. Below, A is still the subject when B speaks. The final event has two spatial arms in one frame.')
table(['Voice','Inscription','Prior state','Result','Orbit'],[(a,b,r['context']['movement']['before'],r['context']['movement']['phase'],('Yes' if r['context']['movement']['orbit'] else 'No')) for a,b,r in d.history if 'movement' in r['context']])
for hand in ('ancestral','manuscript','everyday'):
    use_hand(hand);doc.append('<article style="padding:4pt 0"><b>'+hand.upper()+'</b>'+render_lines([lines[11][2:]],hand).replace('<svg ','<svg style="height:58pt" ')+'</article>')
for k,name,desc,lead,groups in [
 ('III','phonology','Sound trials','The cues retain the source transcription. The five new forms had retrospective pairings. KZK abbreviates an internal reading unpacked at the end of the table.',[15,16,16,21]),
 ('IV','graphemics','Written trials','The last column points to a surviving figure. A dash leaves the geometry unknown. G04 has a reading but no preserved drawing.',[10,11,12]),
 ('V','syntax-contacts','Visits and grouping','These are the recorded judgments, including earlier descriptions later qualified. A question mark is unmeasured. Grouping alone does not establish simultaneity.',[6,6,6,6])]:
    head,*data=read(name)
    offset=0
    for length in groups:
        page(k+'   /   RECORD',desc+'　'+str(offset+1)+'–'+str(offset+length),lead)
        table(head,data[offset:offset+length]);offset+=length
    assert offset==len(data)
head,*data=list(csv.reader(open('estimated-contacts.tsv'),delimiter='\t'))
for i in [0,12]:
    page('VI   /   FITTED ESTIMATES','Comparing visits','Numerals include inferred values. Unknowns are omitted from the score. This is a fit to the same evidence used to design the profiles. The model misses eight positions across five rows.')
    table(head,data[i:i+12])
figs=read('svg-register')[1:]
offset=0
for count in [2,2,3,3,2,2,2,3]:
    page('VII   /   SOURCE ART','Figures %02d–%02d'%(offset+1,offset+count))
    for name,num,sha,caption in figs[offset:offset+count]:
        doc.append('<figure class="'+('tri' if count==3 else '')+'"><figcaption>'+name[-6:-4]+'　'+h(caption)+'　 /　 line '+num+'</figcaption>'+Path('evidence',name).read_text()+'</figure>')
    offset+=count
assert offset==len(figs)
save('register')

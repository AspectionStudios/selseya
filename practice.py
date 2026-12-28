"""Build the standalone practice book."""
from pathlib import Path
import csv,json,random
from language import render_lines,use_hand,HANDS
from cadence import connected
from speech import Dialogue
from bridge import explain
from html import escape as esc

def rows(name):
    with open(name+'.tsv') as stream:yield from csv.reader(stream,delimiter='\t')
themes=list(dict.fromkeys(row[0] for row in rows('lessons')))
randomizer=random.Random(154)
doc=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>After the signal · Horrifying Sorrys of Reality</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#faf6ea;color:#2b231b;font:19px/1.52 Georgia,serif}header,main,footer{width:min(900px,92%);margin:auto}
header{padding:38px 0 18px}h1{font-weight:400;font-size:clamp(46px,8vw,82px);line-height:1.05;letter-spacing:-.04em;margin:.26em 0}h2{font-size:35px;font-weight:400;line-height:1.2}h3{font-size:23px}small,label,button,select,summary,.spelling,.say,aside,footer{font:15px/1.5 system-ui,sans-serif}small{color:#953b25;font-weight:bold;letter-spacing:.1em}
nav{position:sticky;top:0;background:#faf6eaf7;border-block:1px solid #cab897;z-index:1}nav>div{width:min(900px,92%);margin:auto;display:flex;gap:10px;align-items:center;padding:12px 0;flex-wrap:wrap}button,select{border:1px solid #af987b;border-radius:6px;background:#fffdf6;color:#452f23;padding:7px 12px;cursor:pointer;max-width:100%}button:hover{background:#f0dfc1}label{cursor:pointer}article{border-top:1px solid #d4c6af;padding:22px 0;break-inside:avoid}.ink{background:#f5edda;padding:8px 2px;margin:10px 0;text-align:right}.ink svg{max-width:100%;height:auto;display:inline-block;vertical-align:middle}.spelling{color:#5f5042;overflow-wrap:anywhere}.say{color:#146052;margin-top:5px;overflow-wrap:anywhere}.sense{font-size:22px;margin:10px 0}summary{color:#8a3423;cursor:pointer}aside{background:#efe8d9;padding:15px;margin-top:7px}.hide .sense,.blind .spelling,.blind .say,.ink>div{display:none}body[data-hand="manuscript"] .manuscript,body[data-hand="ancestral"] .ancestral,body[data-hand="everyday"] .everyday{display:block}fieldset{margin:20px 0;border:1px solid #bdae93;padding:18px;min-width:0}legend{padding:0 8px}fieldset button{display:block;margin:8px 0;text-align:left}button.good{background:#205948;color:white}button.bad{background:#963f27;color:white}output{display:block;margin-top:10px}footer{padding:40px 0}.next{background:#2e433c;color:white}.next:hover{background:#805437} @media print{nav,button,footer{display:none}section[hidden]{display:block}section{break-before:page}fieldset{display:none}article{padding:6px 0}h2{font-size:24px}}
</style><body data-hand="manuscript"><header><small>HORRIFYING SORRYS OF REALITY &nbsp; / &nbsp; PRACTICE BOOK</small><h1>After the signal</h1>
Nine conversations about who said what, which memories survive, and how a single change of order changes the reply. Read the signs from right to left.</header>
<nav><div><select id="chapter" aria-label="Scene">''']
for i,title in enumerate(themes):doc.append(f'<option value="{i}">{i+1} · {title}</option>')
doc.append('''</select><select id="hand" aria-label="Writing hand"><option value="manuscript">Manuscript</option><option value="ancestral">Ancestral</option><option value="everyday">Everyday</option></select><label><input type="checkbox" id="hide"> Hide English</label><label><input type="checkbox" id="blind"> Signs only</label></div></nav><main>''')
for i,t in enumerate(themes):
 d=Dialogue()
 doc.append('<section '+('hidden' if i else '')+'><h2>'+esc(t)+'</h2>')
 for j,(_,s,line,meaning,note) in enumerate(r for r in rows('lessons') if r[0]==t):
    result=d.turn(s,line)
    doc.append(f'<article><small>{j+1:02} &nbsp; SPEAKER {s}</small><div class="ink">')
    for h in HANDS:
        use_hand(h)
        svg=render_lines([line],line,1700)
        w=int(svg.split('width="')[1].split('"')[0])
        doc.append(f'<div class="{h}">'+svg.replace('<svg ',f'<svg style="width:{w*.39}px" ')+'</div>')
    doc.append(f'''</div><div class="spelling">{esc(line)}</div><div class="say">{esc(connected(line))}</div>
    <p class="sense">{esc(meaning)}</p><details><summary>Reading note</summary><aside>{esc(note)}<br><br>{esc(line)}<br>{esc(meaning)}</aside></details></article>''')
 doc.append('<h3>Check your reading</h3>')
 for _,q,yes,no,other,why in rows('prompts'):
    if _!=t:continue
    doc.append('<fieldset><legend>'+esc(q)+'</legend>')
    opts=[yes,no,other];randomizer.shuffle(opts)
    for v in opts:doc.append('<button data-ok="'+str(int(v==yes))+'">'+esc(v)+'</button>')
    doc.append('<output aria-live="polite" data-note="'+esc(why)+'"></output></fieldset>')
 doc.append('<button class="next">'+('Next conversation' if i<7 else 'Back to the beginning')+'</button></section>')
doc.append('''</main><footer>Tap a reading note for the translation. The spoken line combines inherited syllable cues with broad IPA. Answers stay on this page and reset when you reload.</footer>
<script>const get=id=>document.getElementById(id), sections=[...document.querySelectorAll('section')];
function go(n){get('chapter').value=n;sections.forEach((s,i)=>s.hidden=i!==n);window.scrollTo(0,0)}
get('chapter').onchange=e=>go(+e.target.value);
get('hand').onchange=e=>document.body.dataset.hand=e.target.value;
function update(){document.body.classList.toggle('hide',get('hide').checked||get('blind').checked);document.body.classList.toggle('blind',get('blind').checked)}
get('blind').onchange=get('hide').onchange=update;
document.querySelectorAll('.next').forEach((b,i)=>b.onclick=()=>go((i+1)%sections.length));
document.querySelectorAll('fieldset button').forEach(b=>b.onclick=()=>{
const msg=b.parentElement.querySelector('output'),correct=b.dataset.ok==='1';
b.className=correct?'good':'bad';msg.textContent=correct?'Correct. '+msg.dataset.note:'Try again. Check the wording of the reply.';
if(correct)b.parentElement.querySelectorAll('button').forEach(x=>x.disabled=true)});
</script></body></html>''')
Path('practice.html').write_text(''.join(doc))

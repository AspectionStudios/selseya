"""Offline controls generated from the live parser."""
from html import escape as h
from language import render_lines,use_hand
from speech import Dialogue
from voice import chant
from cadence import connected
from pathlib import Path
import json

def workshop():
    use_hand('manuscript')
    data=[]
    for mask in range(8):
        line='waggamashami ettu hoyoyin thiel nekū mãt'+(' lous' if mask&4 else '')+(' asnakazé' if mask&2 else '')+' lambu'+(' mazkad' if mask&1 else '')
        d=Dialogue()
        result=d.turn('A',line)
        known=result.get('contacts')
        rows=['<div class="meter">']
        for idx,(word,predicted) in enumerate(zip(line.split(),result['estimate']['visits'])):
            visits=known[idx] if known else None
            rows.append(f'<span><span>{word}</span><b>{visits if visits is not None else "·"}</b><em>{predicted}</em></span>')
        rows.append('</div>')
        for reply in ('Teluye ti{H02:L} hal.','Teluye ti{H02:L} melu shen{H02:R}.'):
            test=Dialogue();test.turn('A',line)
            try:
                assert test.turn('B',reply)['force']=='named purpose'
                accepted='Accepted'
            except ValueError as e:accepted=str(e)
            rows.append('<div><strong>'+h(reply)+'</strong>　'+h(accepted)+'</div>')
        note='The experience has closed. '
        note+=('The record grounds the purpose. ' if mask&2 else 'The record remains available. ')
        note+=('Recognition reaches the listener.' if mask&1 else 'The speaker affirms their own identity.')
        data.append(render_lines([line],line,2450)+'<p>'+note+'</p>'+''.join(rows))
    routes=[]
    for path,view in [('UR','Both together'),('R>U','Right, then up'),('U>R','Up, then right')]:
        word='ma{U02:'+path+'}'
        line='Mi{H02:L} melu{U02:'+path+'} ti{H02:R}.'
        reading=Dialogue().turn('A',line)['perspective']
        routes.append('<div><b>'+view+'</b>'+render_lines([word],word)+'<strong>'+chant(word)+'</strong><p>'+h(line)+'</p><div class="say">'+h(connected(line))+'</div><small>'+h(' → '.join(reading['interpretation']))+'</small></div>')
    return """<style>
#lab{font:16px/1.6 system-ui}#lab h2{font:2rem Georgia,serif}#lab fieldset{border:1px solid #998368}#lab input[type=checkbox]{width:1.15em;height:1.15em;vertical-align:middle;accent-color:#35594d}#lab label{white-space:nowrap;margin-right:1em}#lab svg{max-height:210px}#lab strong{color:#35594d}.meter,.routes{display:flex;flex-wrap:wrap;gap:.6em;margin:1em 0}.meter span{display:grid;grid-template-columns:1fr 1fr;text-align:center;font-size:14px;flex:auto;min-width:5em;background:#fff8e9;padding:.4em .6em}.meter span span{display:block;grid-column:span 2;padding:0}.meter b,.meter em{font-size:19px}.meter em{color:#35594d}.routes>div{flex:1 1 200px;border-top:1px solid #998368;padding-top:.8em;overflow-wrap:anywhere}.routes svg{height:130px}#friend p{overflow-wrap:anywhere}</style>
<section id="lab"><h2>What survives a missing word?</h2>
<p>Change the opening. The second speaker tries two answers, first to exist and then to remember a friend. Each answer starts from the same opening.</p>
<fieldset><legend>Keep these words</legend><label><input type=checkbox checked>Mazkad</label><label><input type=checkbox checked>Asnakazé</label><label><input type=checkbox checked>Lous</label></fieldset>
<p>Read the script from the right. The counts underneath follow speaking order from the left. <b>Bold</b> gives a reported visit count. A dot means unmeasured. <em>Italic</em> gives the model estimate.</p><div id="state" aria-live="polite"></div>
<h2>Three ways to reach one corner</h2><p>Ma with Z gives the measured sound in each column. The sentence below it extends the same route to “I remember you.”</p>
<div class="routes">"""+''.join(routes)+"""</div></section>
<script>(()=>{const frames="""+json.dumps(data,ensure_ascii=False)+""";const boxes=[...document.querySelectorAll('#lab input')];function draw(){document.querySelector('#state').innerHTML=frames[boxes.reduce((n,b,i)=>n+(b.checked?(1<<i):0),0)]}boxes.forEach(b=>b.onchange=draw);draw()})();</script>"""

def friend():
    from friend_text import story
    use_hand('manuscript')
    result=['<section id="friend"><h2>The Friend Who Returned</h2>']
    for row in story.splitlines():
        line,sense,note=row.split('|')
        result.append('<article><small>Speaker '+line[0]+'</small>'+render_lines([line[2:]],line[2:],2400)+'<p class="say">'+h(connected(line[2:]))+'</p><p>'+sense+'</p><details><summary>Written form and use</summary><b>'+h(line[2:])+'</b><p>'+note+'</p></details></article>')
    return ''.join(result)+'</section>'

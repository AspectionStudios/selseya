"""Typeset a continuous two-voice text with optional readings."""
from html import escape
from settlements import bell
import re
from language import render_lines
from pathlib import Path

def inscription(line):
    svg = render_lines([line],line,2600)
    width = int(re.search(r'width="(\d+)"',svg)[1])
    return svg.replace('<svg ',f'<svg style="width:{width*.28}px" ')

def chapter_text():
    lines=list(bell())
    titles=list(dict.fromkeys(r['chapter'] for r in lines))
    index = ' '.join(f'<a href="#chapter{i}">{escape(title)}</a>' for i,title in enumerate(titles))
    yield f"""<section id="bell"><header><small>HORRIFYING SORRYS OF REALITY</small>
<h1>The bell with no tongue</h1>
<p>A keeper and a passenger stand under the bell at the landing. Between them lies a roll bearing the names of everyone who went out on the water.</p>
<nav>{index}</nav>
<p class="legend">The keeper speaks first. Read the inscription from the right. The green line gives the landing pronunciation. The English follows the sense of the passage.</p>
</header>"""
    prev=''
    for r in lines:
        if prev!=r['chapter']:
            prev=r['chapter']
            yield f'<h2 id="chapter{titles.index(prev)}">{escape(prev)}</h2>'
        who='Keeper' if r['speaker']=='A' else 'Passenger'
        line=escape(r['text'])
        local=escape(r['local']['inscription'])
        yield f"""<article class="speech"><small>{who}</small>{inscription(r['text'])}
<p class="rendering">{escape(r['translation'])}</p>
<p class="say">{escape(r['reading'])}</p><div class="original">{line}</div>
<details><summary>Upland reading</summary><b>{local}</b>
<p>{escape(r['local']['reading'])}</p></details></article>"""
    yield '</section>'

if __name__=='__main__':
    body=''.join(chapter_text())
    Path(__file__).with_name('manuscript').joinpath('bell.html').write_text('''<!doctype html>
<html lang="en"><meta charset="utf-8"><title>The bell with no tongue</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{max-width:820px;margin:auto;padding:3vw 5%;font:20px/1.45 Georgia,serif;color:#2b251e;background:#f5edda}
h1,h2{font-weight:normal;line-height:1.08}h1{font-size:clamp(2.5rem,8vw,5rem)}
h2{font-size:2.5rem;margin-top:2em}article{border-top:1px solid #c9bb9e;padding:1rem 0}
small,nav,details,.original,.say,.legend{font:15px/1.45 system-ui;overflow-wrap:anywhere}
a,summary,small{color:#823718}nav{display:flex;flex-wrap:wrap;gap:14px}summary{cursor:pointer}
svg{display:block;margin:0 0 0 auto;max-width:100%;height:auto}p{margin:.3em 0}
.say{color:#225749}header p{margin:1.4rem 0}
@media print{
body{padding:0;margin:0;font-size:12pt}header{padding-top:22%}
h1{font-size:48pt}h2{font-size:25pt;break-before:page;margin:0 0 .6em}
article{break-inside:avoid;padding:6pt 0}details{display:none}
small,.say,.original{font-size:9pt}svg{max-height:63pt}nav{font-size:11pt}}
</style>''' + body + '</html>')

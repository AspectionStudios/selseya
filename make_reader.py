"""Build the offline reading and dictionary companion from the same text as the tests."""
from html import escape
from usage import example
from families import WORDS,HEADS,gloss as derived
from varieties import NOUNS,GRADES,BASE,SAYINGS,FAMILIAR
import json
from pathlib import Path
from bell_book import chapter_text
from fieldwork import trials
from readings import cycle
from language import LEXICON, pronunciation, render_lines, SACRED
import re
from language import use_hand

def plate(text):
    drawing = render_lines([text], text, 2180)
    width = int(re.search(r'width="(\d+)"',drawing)[1])
    return drawing.replace('<svg ',f'<svg style="width:{width*.32}px" ')

book = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Horrifying Sorrys • Horrifying Sorrys</title>
<style>
body{margin:auto;padding:0 5% 5rem;max-width:800px;background:#f5edda;color:#29241d;font:19px/1.5 Georgia,serif}
h1,h2{line-height:1.12;font-weight:normal;letter-spacing:-.02em}h1{font-size:clamp(2.4rem,6vw,4.2rem);margin:1em 0 .3em}
h2{font-size:2.3rem;margin-top:1.6em}nav,details,input,button,small,.say{font:16px/1.55 system-ui}
nav{display:flex;gap:12px;flex-wrap:wrap}a,small,summary{color:#7d3216}small{font-weight:bold}
svg{display:block;max-width:100%;height:auto;margin:.2em 0 .4em auto}
article{padding:1.2rem 0;border-top:1px solid #c9bb9e;break-inside:avoid}
p{margin:.35em 0}.say{color:#35594d}summary{cursor:pointer}details{overflow-wrap:anywhere}
input{width:100%;box-sizing:border-box;padding:.65rem;background:#fffaf0;border:1px solid #967859}
#entries article{padding:.75rem 0}.word{font-size:1.4rem}.original{font:15px/1.5 system-ui;overflow-wrap:anywhere}section[hidden]{display:none}
</style><h1>Horrifying Sorrys</h1>
<p>Read each inscription from right to left. The green line gives the spoken form. Capitalized syllables preserve the original reading cues.</p>
<nav><a href="#live">Conversation</a><a href="#lab">Change the opening</a><a href="#friend">The Friend Who Returned</a><a href="#s1">Crossing</a><a href="#s2">Market</a><a href="#s3">Fever</a><a href="#s4">Reunion</a><a href="#stories">Four stories</a><a href="#bell">The bell with no tongue</a><a href="#dictionary">Dictionary</a></nav>''']
from workshop import workshop,friend
from embed import conversation
book.extend([conversation()[1],workshop(),friend()])
rows, _ = trials()
previous = ''
number = 0
use_hand('everyday')
for row in rows:
    if previous != row['scene']:
        number += 1
        previous = row['scene']
        book.append(f'<h2 id="s{number}">{escape(previous)}</h2>')
    line = row['text']
    book.append(f"""<article><small>Speaker {row['speaker']}</small>{plate(line)}
    <p class="say">{escape(row['connected'])}</p><p>{escape(row['translation'])}</p>
    <details><summary>Written form and use</summary><b>{escape(line)}</b>
    <p>{escape(row['note'])}</p></details></article>""")
use_hand('manuscript')
book.append('<h1 id="stories">Stories from the river</h1><p>Four stories from the river settlements. Each story begins a fresh exchange. The translations follow the sense of the conversation.</p>')
book.append('<nav><a href="#oar">Oar</a><a href="#last">Crossing</a><a href="#copy">Copyist</a><a href="#back">Return</a></nav>')
sections = iter(['oar','last','copy','back'])
for row in cycle():
    if row['title'] != previous:
        previous = row['title']
        book.append(f'<h2 id="{next(sections)}">{escape(previous)}</h2>')
    line = row['text']
    book.append(f"""<article><small>Speaker {row['speaker']}</small>{plate(line)}
    <p class="say">{escape(row['landing'])}</p><p>{escape(row['translation'])}</p>
    <details><summary>Spelling and regional readings</summary><b>{escape(line)}</b>
    <p>Court · {escape(row['court'])}</p><p>Upland · {escape(row['upland'])}</p></details></article>""")
book.extend(chapter_text())
book.append('''<h2 id="dictionary">Dictionary</h2><p>Search by spelling, irregular form, region, idiom, subject area or English meaning. Each participant entry includes its spoken source and target forms.</p>
<input type="search" id="lookup" aria-label="Search dictionary" placeholder="Try memory, boat, or melu"><p id="matches" aria-live="polite"></p><div id="entries">''')
for word, row in sorted(LEXICON.items()):
    reading=pronunciation(word)
    forms=''
    if row['class'] in ('N','PRO','WH') and word not in SACRED:
        forms = ' · '.join(label+' '+pronunciation(f'{word}{{H02:{side}}}')
                           for label,side in [('Source','L'),('Target','R')])
    use=escape(json.dumps(example(word),ensure_ascii=False),quote=True)
    more=[k+'　'+g for k,(_,g) in FAMILIAR.items() if k.rstrip('!.?').lower().split()[0]==word]
    if word in BASE:more.append('Shared headword · '+BASE[word])
    if word in NOUNS:more.append('Heights · '+NOUNS[word]['heights']+'　 Delta · '+NOUNS[word]['delta'])
    if word in GRADES:
        more.extend(label+' · '+GRADES[word][a]+' · '+pronunciation(GRADES[word][a]) for a,label in [('tamu','Completed'),('ori','In progress'),('rue','Habitual')])
    more.extend(v+' '+n+' · '+sense+' — '+usecase for (v,n),(sense,usecase) in SAYINGS.items() if word in (v,n))
    if word in WORDS:more.extend(word+'+'+k+' · '+derived(word,k) for k in HEADS)
    attrs=escape(word+' '+row['gloss']+' '+row['provenance']+' '+' '.join(more),quote=True)
    extras=''.join('<p>'+escape(x)+'</p>' for x in more)
    book.append(f'''<article data-label="{attrs}"><span class="word">{word}</span> <button data-insert="{word}">Insert</button> · {escape(row['gloss'])}
    <div class="say">{escape(reading)}</div><details><summary>Sign and grammar</summary><button data-use="{use}">Try a sentence</button>
    {plate(word)}{escape(forms)}{extras}<p>{row['class']} · {escape(row['frame'])} · {row['provenance']}</p></details></article>''')
book.append(r'''</div><script>
const input=document.querySelector('#lookup');
const rows=[...document.querySelectorAll('#entries article')];
const fold=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
function filter(){
 const query=fold(input.value.trim());
 let visible=0;
 for(const row of rows){
   row.hidden=!fold(row.dataset.label).includes(query);
   if(!row.hidden) visible++;
 }
 document.querySelector('#matches').textContent=visible+' of '+rows.length+' entries';
}
input.addEventListener('input',filter);
filter();
</script></html>''')
Path(__file__).with_name('reader.html').write_text(''.join(book))

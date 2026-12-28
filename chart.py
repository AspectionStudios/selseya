from pathlib import Path
from xml.etree import ElementTree as ET
import subprocess,os
import language as l
from hands import HANDS
from html import escape
root=Path(__file__).resolve().parent
out=root/'script'/'all-48'
a=['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="420mm" viewBox="0 0 1680 2376"><rect width="1680" height="2376" fill="#f9f3e5"/>']
rust='#963f27'
def text(x,y,s,n=24,color='#2f241b',font='DejaVu Sans',align='start',bold='normal'):
 a.append(f'<text x="{x}" y="{y}" font-size="{n}" text-anchor="{align}" font-family="{font}" fill="{color}" font-weight="{bold}">{escape(s)}</text>')
def rule(x,y,w,c='#daccb3',t=1.4):
 a.append(f'<path d="M{x} {y}h{w}" stroke="{c}" stroke-width="{t}"/>')
text(65,72,'HORRIFYING SORRYS OF REALITY     /     REVISED ALPHABET',23,rust,bold='bold')
text(64,161,'Forty-eight signs in three hands',76,font='DejaVu Serif')
text(66,213,'Compare each sign across its row. In running text, read from right to left.',28)
rule(65,248,1550,rust,3)
labels={v:k for k,v in l.ROOT_SIGNS.items()}
labels.update({k:'fusion  '+('sh' if s=='ʃ' else s) for k,(_,s) in l.FUSION.items()})
labels.update({f'F{i+1:02}':s for i,s in enumerate(['statement','disclosure','lament','command','inquiry','ritual'])})
labels.update({s:'trace  '+t for t,(_,s) in l.HISTORICAL.items()})
labels.update(l.SACRED)
for j,x in enumerate([65,871]):
 text(x,307,['ROOTS','OTHER SIGNS'][j],23,rust,bold='bold')
 for k,h in enumerate(HANDS):text(x+313+k*170,307,h.title(),23,align='middle')
 rule(x,332,745,'#886e4d',2)
 for i,(s,label) in enumerate(list(labels.items())[j*24:j*24+24]):
  y=332+80*i
  if i%2==0:a.append(f'<rect x="{x}" y="{y}" width="745" height="80" fill="#f1e7d4"/>')
  text(x+10,y+49,s,23,rust,bold='bold')
  text(x+102,y+49,label,30 if not j else 23,font='DejaVu Serif')
  for k,h in enumerate(HANDS):
   l.use_hand(h)
   a.append(f'<g id="{h}-{s}">'+l.glyph(s,x+268+170*k,y-5,.90)+'</g>')
  rule(x,y+80,745,'#a48863' if (i+1)%4==0 and not j or j and i in (11,17,21,23) else '#dacdb8')
text(66,2319,'H   Horizontal     V   Vertical     Q   Quadrant     U   Universal     C   Center',22,rust)
text(1615,2319,'F   Clause     HST   Historical     S   Sacred',22,rust,align='end')
a.append('</svg>')
svg=out.with_suffix('.svg');svg.write_text(''.join(a))
nodes=ET.parse(svg).getroot()
assert len(nodes.findall(".//*[@data-sign]"))==144
for h in HANDS:
 for s in labels:
  folder=root/'script'/('' if h=='manuscript' else h)
  ref=ET.parse(folder/'glyphs'/(s+'.svg')).getroot()
  def paths(g):return [p.get('d') for p in g.iter() if p.get('d')]
  assert paths(ref)==paths(nodes.find(f".//*[@id='{h}-{s}']"))
for ext in ('pdf','png'):
 subprocess.run(['inkscape',str(svg),'--export-filename='+str(out.with_suffix('.'+ext))]+(['--export-width=3508'] if ext=='png' else ['--export-text-to-path']),capture_output=True,check=True)

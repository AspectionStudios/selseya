import sys,os,subprocess,io,re,collections,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent.resolve()))
import language as l
from hands import HANDS
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from fontTools.ttLib import TTFont
from scipy.ndimage import gaussian_filter
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
out=Path('qa')
ids=list(l.CONTOURS)
imgs={}
def render(svg):
 r=subprocess.run(['inkscape','--pipe','--export-type=png','--export-filename=-'],input=svg.encode(),capture_output=True,check=True)
 return Image.open(io.BytesIO(r.stdout)).convert('RGBA').getchannel('A')
for h in HANDS:
 l.use_hand(h)
 sheet=render(l.svg_document(''.join(l.glyph(s,120*(i%8)+10,120*(i//8)+10) for i,s in enumerate(ids)),960,720,'Proof',False))
 for i,s in enumerate(ids):
  x,y=i%8*120,i//8*120
  imgs[h,s]=sheet.crop((x,y,x+120,y+120))
refs={}
for name in ['Runic','OldTurkic','OldHungarian','Phoenician','OldItalic','Carian','Lycian','Tifinagh','CanadianAboriginal','Ogham','Mongolian','Gothic','Latin','Greek','Cyrillic']:
 f='/usr/share/fonts/truetype/noto/NotoSans'+('' if name in ['Latin','Greek','Cyrillic'] else name)+'-Regular.ttf'
 font=ImageFont.truetype(f,105)
 import unicodedata as u
 for cp in TTFont(f).getBestCmap():
  c=chr(cp)
  if not u.category(c).startswith('L') or not u.name(c,'').replace(' ','').startswith('CANADIANSYLLABICS' if name=='CanadianAboriginal' else name.upper()) or (name=='Latin' and cp>127) or (name=='Greek' and cp>1023) or (name=='Cyrillic' and cp>1279):continue
  a=Image.new('L',(350,350));ImageDraw.Draw(a).text((175,175),c,255,font,anchor='mm')
  if a.getbbox():refs[name,cp]=a.crop(a.getbbox())
def norm(a,n=32):
 a=a.crop(a.getbbox());a=a.resize(tuple(max(1,round(k*n/max(a.size))) for k in a.size),Image.Resampling.LANCZOS)
 b=Image.new('L',(n+8,n+8));b.paste(a,((n+8-a.width)//2,(n+8-a.height)//2))
 return b
def feature(a,n):
 a=gaussian_filter(np.array(norm(a,n),float),n*.053).flatten()
 return a/np.linalg.norm(a)
print(len(refs),collections.Counter(k[0] for k in refs))
hits=[];pairs=[]
for n in (16,32):
 A=np.stack([feature(a,n) for a in imgs.values()])
 B=np.stack([feature(b,n) for b in refs.values()])
 sim=A@B.T
 for i,k in enumerate(imgs):
  j=sim[i].argmax()
  hits.append((float(sim[i,j]),k,list(refs)[j],n))
 for t,h in enumerate(HANDS):
  sub=A[t*48:t*48+48]
  m=sub@sub.T
  for i,j in zip(*np.triu_indices(48,1)):pairs.append((float(m[i,j]),(h,ids[i]),(h,ids[j]),n))
def measure(a):
 a=a.crop(a.getbbox())
 y,x=np.gradient(gaussian_filter(np.pad(np.asarray(a,float),8),1.5))
 weight=np.hypot(x,y)
 theta=np.degrees(np.arctan2(abs(y),abs(x)))
 return a.height/a.width,(weight*(theta<=20)).sum()/weight.sum(),(weight*(theta>=70)).sum()/weight.sum()
stats={}
for h in HANDS:
 l.use_hand(h)
 lines=[line.split('\t')[2] for f in (['scenes'] if h=='everyday' else ['manuscript/crossing','manuscript/bell']) for line in Path(''+f+'.tsv').read_text().splitlines()]
 freq=collections.Counter(re.findall('data-sign="(R..)"',l.render_lines(lines,'corpus')))
 roots=[s for s in ids if s.startswith('R')]
 print(h,freq.most_common(6),sum(freq.values()))
 stats[h]=np.average([measure(imgs[h,s]) for s in roots],axis=0,weights=[freq[s] for s in roots])
 print(stats[h],np.mean([measure(imgs[h,s]) for s in roots],axis=0))
import previous
old={}
for h in HANDS:
 l.CONTOURS,l.DOCKS=previous.design(h)
 sheet=render(l.svg_document(''.join(l.glyph(s,120*(i%8)+10,120*(i//8)+10) for i,s in enumerate(ids)),960,720,'Proof',False))
 for i,s in enumerate(ids):
  x,y=i%8*120,i//8*120
  old[h,s]=sheet.crop((x,y,x+120,y+120))
changed=[s for s in ids if any(imgs[h,s].tobytes()!=old[h,s].tobytes() for h in HANDS)]
def score(src,a,b,n=16):
 return max(feature(src[h,a],n)@feature(src[h,b],n) for h in HANDS)
for a,b in [('R02','R04'),('H01','Q02'),('R17','R20'),('F05','HST3'),('F06','HST4')]:
 print(a,b,[(round(score(old,a,b,n),3),round(score(imgs,a,b,n),3)) for n in (16,32)])
for s in changed:
 print(s,max((round(v,3),a[0],b) for v,a,b,n in hits if a[1]==s),max((round(v,3),a[0],b[1] if s==a[1] else a[1]) for v,a,b,n in pairs if s in (a[1],b[1])))
for h in HANDS:
 l.use_hand(h)
 m=np.asarray(render(l.svg_document(l.glyph('C01',18,18,.84),120,120,'cross',False)))>96
 print('min overlap',h,min((int((m & (np.asarray(imgs[h,s])>96)).sum()),s) for s in roots))
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as PdfFont
for key,file in [("Body","Sans"),("Heavy","Sans-Bold"),("Title","Serif")]:pdfmetrics.registerFont(PdfFont(key,"/usr/share/fonts/truetype/dejavu/DejaVu"+file+".ttf"))
p=Canvas(str(out/'proof.pdf'),pagesize=(640,840))
def label(x,y,t,size=11,color='#342620',face='Helvetica'):
 p.setFillColor(HexColor(color));p.setFont({'Helvetica':'Body','Helvetica-Bold':'Heavy','Times-Roman':'Title'}[face],size*.86);p.drawString(x,840-y,t)
def stamp(a,x,y,sz):
 b=norm(a,84)
 ink=Image.new('RGB',b.size,'#2a2019');ink.putalpha(b)
 p.drawImage(ImageReader(ink),x,840-y-sz,sz,sz,mask='auto')
def start(page,title,sub):
 p.setFillColor(HexColor('#faf6eb'));p.rect(0,0,640,840,fill=1,stroke=0)
 label(36,38,f'THREE HANDS     /     VISUAL REVIEW                                         {page}    /    03',11,'#92402c','Helvetica-Bold')
 label(35,82,title,28,face='Times-Roman')
 label(36,109,sub)
def rule(y):
 p.setStrokeColor(HexColor('#d5c6af'));p.line(35,840-y,605,840-y)
start(1,'Ten signs redrawn','Read each pair from left to right. The old outline comes first, followed by its replacement.')
for j,h in enumerate(HANDS):
 x=124+j*163
 label(x,146,h.upper(),12,'#92402c','Helvetica-Bold')
 for i,s in enumerate(changed):
  y=163+61*i
  if not j:
   rule(y);label(35,y+35,s,13,face='Helvetica-Bold')
  stamp(old[h,s],x,y+8,43);stamp(imgs[h,s],x+69,y+8,43)
  label(x+50,y+33,'/',11,'#b1957c')
label(36,805,'The other 38 signs keep their original outlines. Sound values and placement rules are unchanged.')
p.showPage()
start(2,'Small forms and close pairs','The highest similarity across the three hands is shown at each size. Lower values mean less overlap.')
for i,(a,b) in enumerate([('R02','R04'),('H01','Q02'),('R17','R20'),('F05','HST3'),('F06','HST4')]):
 y=136+i*94;rule(y);label(36,y+26,a+'   /   '+b,12,'#92402c','Helvetica-Bold')
 for j,h in enumerate(HANDS):
  for k,s in enumerate((a,b)):stamp(imgs[h,s],36+j*88+k*33,y+37,29)
 for j,n in enumerate((16,32)):
  x=318+j*146;label(x,y+26,str(n)+' px',12,face='Helvetica-Bold')
  v,w=[score(src,a,b,n) for src in (old,imgs)]
  assert w<v
  label(x,y+56,'%.3f   to   %.3f'%(v,w),13)
rule(606)
label(36,636,'The three pairs in each row show the revised ancestral, manuscript and everyday hands.',12)
for i,line in enumerate(['Each sign was cropped to ink bounds and scaled proportionally. The comparison uses cosine',
 'similarity of blurred pixel masks, so a shared outline can score highly even when details differ.',
 'The values describe shape overlap. They do not estimate how often people misread a sign.',
 'H01 and Q02 also occupy different positions. R17 and R20 both occur as full-size roots.',
 'A blind reading test with fluent readers would be needed to measure actual error rates.']):
 label(36,676+23*i,line)
p.showPage()
start(3,'The line as a whole','Hoyoyin ettu waggamashami?     /     Who are you?     Read each inscription from the right.')
for j,h in enumerate(HANDS):
 y=135+j*128;rule(y)
 v,w=[np.mean([measure(src[h,s])[1] for s in roots]) for src in (old,imgs)]
 label(36,y+23,h.upper(),12,'#92402c','Helvetica-Bold')
 label(281,y+23,'Near-vertical edges     %.1f%%   to   %.1f%%'%(100*v,100*w),12)
 for t,source in enumerate((previous,None)):
  if source:l.CONTOURS,l.DOCKS=previous.design(h)
  else:l.use_hand(h)
  svg=l.render_lines(['Hoyoyin ettu waggamashami?'],'Reading')
  a=render(re.sub('<rect [^>]+/>','',svg));a=a.crop(a.getbbox())
  ink=Image.new('RGB',a.size,'#342620');ink.putalpha(a)
  label(36,y+55+39*t,('Old','New')[t])
  p.drawImage(ImageReader(ink),84,840-y-62-39*t,520,520*a.height/a.width,mask='auto')
rule(524)
label(36,556,'Cross-script comparisons',14,face='Helvetica-Bold')
for j,s in enumerate(['R01','C01','F04','Q02']):
 v,(h,_),(name,cp),n=max(row for row in hits if row[1][1]==s)
 x=36+j*144
 label(x,584,s+'   '+h,10,'#92402c')
 stamp(imgs[h,s],x,598,39);stamp(refs[name,cp],x+55,598,39)
 label(x,659,name+'  %04X'%cp,9)
for i,line in enumerate(['Above, each revised sign is paired with its highest-scoring reference across both sizes and all hands.',
 'The screen covered 144 outlines and 1,752 letters from 15 scripts in Noto Sans fonts. Similarities',
 'remain in individual strokes. The sample cannot establish uniqueness across every writing system.',
 'The percentages above average the 24 roots equally. They measure the share of edge strength',
 'within 20 degrees of vertical, excluding attached marks.']):
 label(36,700+i*21,line)
p.showPage();p.save()

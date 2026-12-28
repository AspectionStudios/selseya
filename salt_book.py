"""A reading copy and a rehearsal script for two performers."""
from language import *
from speech import Dialogue
from cadence import connected
from families import HEADS,WORDS
from collections import defaultdict
import fitz,math
ink=(.13,.19,.19);sea=(.04,.35,.35);clay=(.61,.25,.13);muted=(.30,.38,.37);paper=(.983,.972,.94);gold=(.87,.74,.53)
fonts={f:'/usr/share/fonts/truetype/dejavu/DejaVu'+f+'.ttf' for f in ['Sans','Serif','Serif-Italic']}
metrics={f:fitz.Font(fontfile=path) for f,path in fonts.items()}
def txt(x,y,s,size=10,c=ink,font='Sans',limit=566):
    w=metrics[font].text_length(s,fontsize=size)
    if w>limit:size*=limit/w
    assert size>=7,(size,s)
    page.insert_text((x,y),s,fontname=font.replace('-',''),fontfile=fonts[font],fontsize=size,color=c)
def new():
    global page
    page=book.new_page(width=650,height=840)
    page.draw_rect(page.rect,color=None,fill=paper)
def line(x,y,x2,y2,c=gold,width=.5):
    page.draw_line((x,y),(x2,y2),color=c,width=width)
def header(label,title):
    new()
    txt(41,39,label.upper(),10,sea)
    txt(579,39,'%02d'%len(book),10,clay)
    txt(41,79,title,25,ink,'Serif')
    line(41,98,608,98,sea)
def picture(t,box):
    svg=render_lines([t],'').replace('<rect width="100%" height="100%" fill="#f5edda"/>','')
    with fitz.open(stream=svg.encode(),filetype='svg') as v,fitz.open(stream=v.convert_to_pdf(),filetype='pdf') as pdf:
        page.show_pdf_page(fitz.Rect(box),pdf,0)
def save(n,toc):
    book.set_toc(toc);book.subset_fonts()
    book.save('manuscript/'+n+'.pdf',garbage=4,deflate=True)
    with fitz.open('manuscript/'+n+'.pdf') as check:
        for p in check:
            assert len(p.get_text())>30
            if p.number in (0,1,2,12):p.get_pixmap(matrix=fitz.Matrix(.68,.68)).save('/tmp/'+n+str(p.number)+'.png')
    print(n,len(book))
scenes=defaultdict(list);d=Dialogue()
for l in Path('salt.txt').read_text().splitlines():
    if l.startswith('# '):title=l[2:];continue
    s,english=l.split('|');a=s[0];t=s[2:]
    r=d.turn(a,t)
    scenes[title].append((a,t,english,r))
assert len(scenes)==9 and all(len(v)==10 for v in scenes.values())
book=fitz.open()
book.set_metadata({'title':'The Salt Ledger • A chamber play in the language of Horrifying Sorrys'})
new()
txt(46,56,'HORRIFYING SORRYS     /     TIDE',11,sea)
txt(46,157,'The Salt Ledger',48,ink,'Serif')
txt(49,199,'A chamber play for two voices',17,clay,'Serif-Italic')
use_hand('ancestral')
picture('Zaliha+seluk.',(57,252,595,372))
for j in range(18):
    points=[]
    for i in range(521):
        x=64+i;y=457+9*j+13*math.sin(i/43+j*.18)+6*math.sin(i/17-j*.27)
        points.append((x,y))
    page.draw_polyline(points,color=sea,width=.7)
for x,y in [(202,494),(450,574)]:
    page.draw_circle((x,y),15,color=None,fill=clay)
    page.draw_circle((x,y),7,color=None,fill=paper)
txt(47,724,'One room. Two mats. Three names in a wet book.',18,ink,'Serif')
txt(47,778,'NINE MOVEMENTS     /     READING COPY & PERFORMANCE NOTES',10,sea)
header('Before the reading','At the registry')
for i,(label,lines) in enumerate([
 ('A    /    THE CLERK',['The clerk keeps the register of births in one drawer and the register of','deaths in another. The empty mat used to belong to the clerk’s mother.']),
 ('B    /    THE VISITOR',['The visitor has crossed from an island with a logbook wrapped in cloth.','At first the clerk takes the visitor for someone settling an estate.']),
 ('PLAYING THE ROOM',['One table will do. Keep the book shut until the visitor mentions a finger.','When the clerk asks for the song again, leave a full breath before the reply.','The visitor adds a line to the song near the end. Let the other person hear it.']),
 ('READING THE PAGE',['Begin each line at the right. Teal marks the clerk and rust the visitor.','Both parts use the manuscript hand. The smaller type follows speaking order.','The English is a performance translation. Kinship, certainty and emphasis','can emerge from the action rather than from an individual word.']),
 ('TRY A SECOND READING',['In reader.html choose The Salt Ledger. Each chapter shares the same past.','Change the witness position in movement four. At movement six inspect the','short question. Its subject depends on which sighting the speaker can recall.'])
 ]):
    y=147+i*128;txt(41,y,label,10,sea)
    for j,s in enumerate(lines):txt(41,y+25+19*j,s,12,ink,'Serif')
toc=[[1,'At the registry',2]]
use_hand('manuscript')
for i,(title,rows) in enumerate(scenes.items()):
    toc.append([1,title,3+2*i])
    for half in range(2):
        header('The Salt Ledger     /     '+str(i+1).zfill(2)+'      '+('I' if half==0 else 'II'),title)
        for j,(s,t,g,r) in enumerate(rows[half*5:half*5+5]):
            y=122+j*137
            txt(41,y+7,s,13,sea if s=='A' else clay)
            txt(40,y+26,'%02d'%(i*10+half*5+j+1),8,muted)
            picture(t,(74,y-9,603,y+51))
            txt(74,y+66,t,10,ink,limit=531)
            txt(74,y+84,connected(t),9.5,sea,limit=531)
            txt(74,y+109,g,13.5,ink,'Serif-Italic',531)
            line(41,y+121,608,y+121)
        txt(41,818,'ZALIHA + SELUK     /     MANUSCRIPT HAND',8,muted)
header('After the reading','Who is remembered?')
toc.append([1,'Who is remembered?',21])
for i,(n,lines) in enumerate([
 ('15     /     A REQUEST WITHOUT A NAME',['Eha carries the clerk forward from the act of opening the book. A new','speaker takes the floor. The person asked to wait is still the clerk.']),
 ('24     /     DISAGREEMENT WITHOUT ANOTHER LIST',['Eyo disputes a claim of three entries. The following line narrows the count','to two. The clerk then withdraws the earlier count.']),
 ('37     /     A MOTHER SHARED IN SPEECH',['Eya keeps the original mother as the person remembered. Changed speakers','turn “my mother” into “your mother.” The story has yet to explain why.']),
 ('53     /     THE VIEW FROM THE BANK',['Eha at D returns to the witness record, passing over the singing and the','later memory. The episode recalled with Asnakazé and the assertion picked','by Eha have separate histories.']),
 ('64     /     WHAT THE WITNESS SAW',['A statement about a hand is easier to defend than a statement about the','bank. The visitor answers with a correction. The first sighting remains.']),
 ('88     /     THE LAST WORDS OF THE SONG',['The two hands have carried a child. Now they write two names. Read the','earlier refrain again and decide whose hands they were.'])
 ]):
    y=139+i*111;txt(41,y,n,10,clay)
    for j,s in enumerate(lines):txt(41,y+27+j*18,s,12,ink,'Serif')
save('salt',toc)
book=fitz.open()
book.set_metadata({'title':'Tide · Words for the crossing'})
toc=[]
for i in (0,10):
    header('Making words     /     '+str(1+i//10),'One activity, five related nouns')
    toc.append([1,'Word families '+str(i//10+1),len(book)])
    txt(41,127,'Read across. Join a verb to a noun with +. Only the noun takes the participant role.',11,muted)
    for j,(b,forms) in enumerate(list(WORDS.items())[i:i+10]):
        y=182+j*60
        if j==0:
            for x,k in zip([41,124,224,332,432,527],['Verb']+HEADS):txt(x,y-24,k,10,sea)
        for x,k,w in zip([41,124,224,332,432,527],[b]+list(forms.values()),[70,94,95,90,89,82]):
            txt(x,y,k,9.5,ink if k!=b else clay,limit=w)
        txt(41,y+18,LEXICON[b]['gloss'],9,muted)
        line(41,y+32,608,y+32)
    txt(41,797,'The head controls the role of the entire word. The common readings here are conventional.',10,sea)
entries=defaultdict(list)
for k,r in list(LEXICON.items())[1600:]:entries[r['provenance']].append((k,r))
for label,items in entries.items():
    toc.append([1,label,len(book)+1])
    size=(len(items)+1)//2 if len(items)>33 else len(items)
    for a in range(0,len(items),size):
        header('Tide     /     vocabulary',label)
        for j,(w,r) in enumerate(items[a:a+size]):
            y=152+j*19.5
            if j==0:
                for x,k in zip([41,162,296,366],['Form','Citation','Class','Sense']):txt(x,y-23,k,10,sea)
            if j%2==0:page.draw_rect((36,y-13,614,y+5),fill=(.945,.93,.88),color=None)
            txt(41,y,w,10,sea)
            txt(162,y,pronunciation(w),10,ink)
            txt(296,y,{'transitive':'vt','intransitive':'vi'}.get(r['frame'],r['class']),9,clay)
            txt(366,y,r['gloss'],10,ink,limit=238)
        txt(41,810,'vt takes an object    /    vi stands alone    /    REF recovers a role or event from conversation',9,muted)
save('tide',toc)

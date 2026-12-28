"""Print directly from the same contours and spoken forms as the reader."""
import fitz
from language import *
from pairing import LETTERS as ALPH,LENSES
from embed import conversation
from cadence import connected
from functools import lru_cache
book=fitz.open()
ink=(.13,.16,.15);teal=(.05,.37,.33);rust=(.57,.25,.12);paper=(.972,.956,.91)
fonts={s:'/usr/share/fonts/truetype/dejavu/DejaVu'+s+'.ttf' for s in ['Sans','Serif']}
widths={s:fitz.Font(fontfile=f) for s,f in fonts.items()}
def text(x,y,label,size=10,c=ink,center=False,face='Sans',limit=600):
    w=widths[face].text_length(label,fontsize=size)
    if w>limit:size*=limit/w;w=limit
    p.insert_text((x-w/2 if center else x,y),label,fontname=face,fontfile=fonts[face],fontsize=size,color=c)
def page(title,note):
    global p
    p=book.new_page(width=680,height=850)
    text(32,34,'HORRIFYING SORRYS     /     THE PAIRED ROOTS',10,teal)
    text(620,34,'%02d'%len(book),10,rust)
    text(32,71,title,25,ink,False,'Serif')
    text(32,94,note,10,teal,limit=615)
    p.draw_line((32,109),(648,109),color=teal,width=.8)
def picture(svg,rect):
    with fitz.open(stream=svg.encode(),filetype='svg') as src,fitz.open(stream=src.convert_to_pdf(),filetype='pdf') as pic:
        p.show_pdf_page(fitz.Rect(rect),pic,0)
def tile(w,x,y,width,height):
    picture(svg_document(render_word(w,0,40),word_cells(w),184,'',False),(x,y,x+width,y+height))
use_hand('manuscript')
page('One pair, eighteen readings','The m of melu carries w, the voice. Each drawing isolates the pair. Each pronunciation gives the full verb.')
for i,d in enumerate('UL U UR L C R DL D DR O U>L L>U U>R R>U D>L L>D D>R R>D'.split()):
    x=32+(i%3)*207;y=121+(i//3)*114
    p.draw_rect((x,y,x+201,y+108),fill=paper,color=None)
    text(x+10,y+17,{'C':'C   Intersection','O':'O   Overlay'}.get(d,d.replace('>',' then ')),10,teal)
    tile('m{R21:'+d+'}',x+47,y+9,108,77)
    text(x+101,y+98,pronunciation('melu{R21:'+d+'}'),12,ink,True)
text(32,823,'Read each bent route in the order given. The same destination can be heard three ways.',10,rust)
scenes=conversation()[0]
def scene(name,translations):
    turns=next(v for k,v in scenes.items() if k.startswith(name+' · root pairs'))
    assert len(turns)==len(translations)
    page(name,'Read the script from the right. The English supplies a possible context for these two speakers.')
    for i,((speaker,line),eng) in enumerate(zip(turns,translations)):
        y=126+i*136
        text(32,y+14,speaker,13,teal)
        text(63,y+14,line,11,ink)
        picture(render_lines([line],''),(63,y+24,648,y+90))
        text(63,y+102,connected(line),10,teal,limit=580)
        text(63,y+123,eng,13,ink,False,'Serif',570)
        p.draw_line((32,y+131),(648,y+131),color=(.8,.76,.68),width=.5)
scene('When the sound fades',['I’m listening for a voice.','Did you recognize your friend by the sound?','I did.','I can still hear the echo, just barely.'])
scene('A voice in the doorway',['I hear the voice again.','You can’t hear it yet.','I hear it, even if we disagree.','Can we agree that you hear it?','Yes.'])
scene('Keep her voice',['There’s something you have to live to do.','Remember. Keep the sound of her voice.','Then I’ll remember my friend by her voice.'])
for hand in ['manuscript','everyday','ancestral']:
    use_hand(hand)
    for mode in 'CO':
        page(('Intersection' if mode=='C' else 'Overlay')+'   /   '+hand,'Choose the host on the left and the second letter above. Headers use the final two digits of each root number.')
        for j,b in enumerate(ALPH):
            text(83+24*j,135,b[1:],8,teal,True)
            text(83+24*j,150,ALPH[b],8,rust,True)
        grid=[]
        for i,a in enumerate(ALPH):
            y=159+i*26
            if i%2==0:p.draw_rect((32,y,647,y+26),fill=paper,color=None)
            text(35,y+16,a[1:],8,teal)
            text(57,y+16,ALPH[a],8,rust,True)
            for j,b in enumerate(ALPH):
                x=71+24*j
                grid.append(f'<g transform="translate({x} {y+1}) scale(.24)">'+fused(a,0,0,b,mode,'C')+'</g>')
        picture(svg_document(''.join(grid),680,850,'',False),(0,0,680,850))
        text(32,815,'The diagonal repeats the host. Swap row and column to reverse a pair. Enlarge the page to inspect the strokes.',9,teal)
book.set_metadata({'title':'Paired roots · Horrifying Sorrys'})
book.subset_fonts()
book.save('manuscript/joins.pdf',deflate=True,garbage=4)
for i in [0,1,4]:
    book[i].get_pixmap(matrix=fitz.Matrix(.72,.72)).save('/tmp/plate'+str(i)+'.png')

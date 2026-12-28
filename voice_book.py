"""Typeset the river conversations and working lexicon directly from the reader."""
from varieties import *
from language import use_hand,HANDS
from cadence import connected
from speech import Dialogue
from collections import defaultdict
import fitz
book=fitz.open()
ink=(.15,.19,.17);teal=(.07,.35,.31);brown=(.55,.25,.11);pale=(.934,.918,.87)
fonts={f:'/usr/share/fonts/truetype/dejavu/DejaVu'+f+'.ttf' for f in ['Sans','Serif']}
metrics={f:fitz.Font(fontfile=path) for f,path in fonts.items()}
def txt(x,y,s,size=10,c=ink,font='Sans',limit=569):
    w=metrics[font].text_length(s,fontsize=size)
    if w>limit:size*=limit/w
    assert size>7,(size,s)
    page.insert_text((x,y),s,fontname=font,fontfile=fonts[font],fontsize=size,color=c)
def new(section,title,sub):
    global page
    page=book.new_page(width=650,height=840)
    txt(36,38,'HORRIFYING SORRYS    /    '+section.upper(),10,teal)
    txt(583,38,'%02d'%len(book),10,brown)
    txt(36,77,title,24,ink,'Serif')
    txt(36,102,sub,10,teal)
    page.draw_line((36,118),(614,118),color=teal,width=.8)
    page.draw_line((36,790),(614,790),color=teal,width=.5)
    txt(36,812,'VOICES     /     THE RIVER COMMUNITIES',9,teal)
def art(line,y):
    with fitz.open(stream=render_lines([line],'').encode(),filetype='svg') as sv,fitz.open(stream=sv.convert_to_pdf(),filetype='pdf') as pdf:
        page.show_pdf_page(fitz.Rect(65,y,614,y+55),pdf,0)
notes=[
 'An empty cup is room for another guest. An invitation can take the form of opening it.',
 'The ordinary word for steeping tea is nerish. The stockpot padur gives its name to boiling over.',
 'Mim and dol refer to the same rain. Nai denies the hearing, even when it follows the verb.',
 'A short answer keeps the child as its subject. No new name or pronoun is needed.',
 'Kora, kowa and kura all identify the boat. A change of region leaves the earlier claim available.',
 'Se singles out the actual rope in the final reply. The line before it can carry a second meaning.',
 'A return fare is rekal. The opening question uses the full completed construction.',
 'In the market, buying wind answers the accusation of selling it. The buyer has trusted a promise.',
 'A work contract is dorer. The more general word garzan can cover other agreements.',
 'Senuy requests a repetition. It gives the speaker another chance to spell the name.',
 'The missed call is nolunir. Yoi keeps the promised return call in the future.',
 'An ember can stand for the small grievance that survives after an argument ends.',
 'To carry the night is to sit with someone whose grief keeps them awake.',
 'The Heights habitual dina corresponds to rue din. Doma is bread and to is water.',
 'Opening an ear offers a hearing. Hiding a name protects the person who spoke.',
 'The shortened verb rok keeps the leftward mark. Molu can carry another root in the same way.',
 'A Delta form can supply a purpose restricted by a speaker using the shared full verb.',
 'Rauri answers only the missing time. The person going remains the same across the reply.']
scenes=defaultdict(list)
for n,s,l,g in csv.reader(open('river.tsv'),delimiter='\t'):scenes[n].append((s,l,g))
for i,(n,ts) in enumerate(scenes.items()):
    hand=['manuscript','everyday','ancestral'][i%3]
    use_hand(hand);d=Dialogue()
    new('Along the river',n,'Read from the right   /   '+hand+' hand   /   spoken cues beneath each inscription')
    for j,(s,l,g) in enumerate(ts):
        r=d.turn(s,l);y=143+j*(117 if len(ts)==5 else 140)
        txt(36,y,s,12,brown);txt(65,y,l,11,teal)
        art(l,y+7)
        sound=connected(l)
        if any(lemma(head(t))!=head(t) for t in tokenize(l)) or ' nai' in l:
            for region in ('delta','heights','landing'):
                form,cue=readings(l)[region]
                if l.casefold()==form.casefold():sound=cue;break
        txt(65,y+77,sound,10,teal,limit=545)
        txt(65,y+99,g,13,ink,'Serif',546)
    page.draw_rect((36,738,614,778),fill=pale,color=None)
    txt(45,762,notes[i],10,brown,limit=557)
def row(y,vals,positions,first=False):
    for x,end,s in zip(positions,positions[1:],vals):
        txt(x,y,s,10,teal if first or x==positions[0] else ink,limit=end-x-7)
new('Speech communities','Three words for the same thing','A speaker can change the noun without changing the referent. Shorter words need a valid cell for each join.')
cols=[36,192,317,453,620]
row(144,['Common meaning','Landing','Heights','Delta'],cols,True)
for i,(k,vs) in enumerate(NOUNS.items()):
    y=170+i*24
    if not i%2:page.draw_rect((34,y-15,614,y+6),fill=pale,color=None)
    row(y,[LEXICON[k]['gloss'].split(',')[0],k,vs['heights'],vs['delta']],cols)
new('Speech communities','Short forms of frequent verbs','A short form carries its own aspect. Use one form, or a separate aspect word with the ordinary stem.')
cols=[36,174,272,389,507,620]
row(150,['Meaning','Stem','Completed','In progress','Habitual'],cols,True)
for i,(k,vs) in enumerate(GRADES.items()):
    y=183+i*29
    if not i%2:page.draw_rect((34,y-16,614,y+7),fill=pale,color=None)
    row(y,[LEXICON[k]['gloss'].split(',')[0],k,*vs.values()],cols)
txt(36,555,'One denial, four ways',19,ink,'Serif')
for i,(k,(l,s)) in enumerate(readings('Mi{H02:L} ne ori din neru{H02:R}.').items()):
    txt(36,593+i*48,k.title(),11,brown)
    txt(144,593+i*48,l,11)
    txt(144,610+i*48,s,10,teal)
for i in range(0,len(SAYINGS),8):
    new('Conversation','Expressions in use   /   '+str(1+i//8),'A bare object allows the customary meaning. To foreground the physical object, use se before it.')
    for j,((v,n),(g,u)) in enumerate(list(SAYINGS.items())[i:i+8]):
        y=150+j*80
        txt(36,y,v+' '+n+'{H02:R}',12,teal)
        txt(242,y,g,13,ink,'Serif',359)
        txt(36,y+21,'Literal   /   '+LEXICON[v]['gloss'].split(',')[0]+' '+LEXICON[n]['gloss'].split(',')[0],10,brown)
        txt(36,y+40,u,10)
        page.draw_line((36,y+56),(614,y+56),color=pale)
areas=defaultdict(list)
for k,r in list(LEXICON.items())[1200:1600]:
    if r['provenance'] not in ('Heights','Delta'):areas[r['provenance']].append((k,r))
for domain,entries in areas.items():
    for start in range(0,len(entries),35):
        new('Words in use',domain,'Base spelling   /   citation   /   class   /   meaning                                   vt takes an object, vi stands alone')
        for i,(k,r) in enumerate(entries[start:start+35]):
            y=145+18.2*i
            if not i%2:page.draw_rect((34,y-12,614,y+4),fill=pale,color=None)
            kind={'transitive':'vt','intransitive':'vi'}.get(r['frame'],r['class'])
            row(y,[k,pronunciation(k),kind,r['gloss']],[36,158,301,359,619])
book.set_toc([[1,'Along the river',1],*[ [2,n,i+1] for i,n in enumerate(scenes) ],[1,'Regional words and short verbs',19],[1,'Expressions in use',21],[1,'New vocabulary',25]])
book.set_metadata({'title':'Voices · Along the river'})
book.subset_fonts()
book.save('manuscript/voices.pdf',deflate=True,garbage=4)
for i in [0,4,18,19,20,24]:
    book[i].get_pixmap(matrix=fitz.Matrix(.66,.66)).save('/tmp/vb'+str(i)+'.png')
print(len(book),'pages')

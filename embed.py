from pathlib import Path
import base64,json,io,zipfile
def encode(b):return base64.b64encode(b).decode()
def runtime():
    files={p.name:encode(p.read_bytes()) for p in sorted(Path('runtime').glob('py*'))}
    buf=io.BytesIO()
    modules='speech syntax continuity field language cadence spatial trajectory discourse hands voice tally bridge readings settlements living binding native pairing varieties ellipsis families'.split()
    with zipfile.ZipFile(buf,'w') as z:
        for name in [w+'.py' for w in modules]+['lexicon.tsv','families.tsv','sayings.tsv','local-forms.tsv','script/strokes.txt','evidence/syntax-contacts.tsv','evidence/phonology.tsv']:
            z.writestr(zipfile.ZipInfo(name),Path(name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    return """const worker=new Worker(URL.createObjectURL(new Blob([%s],{type:'text/javascript'})))
    worker.postMessage(%s)
    """%(json.dumps(Path('worker.js').read_text()),json.dumps(dict(files=files,sources=encode(buf.getvalue()))))
if __name__=='__main__':
    Path('/tmp/offline.html').write_text('<meta charset=utf-8><body><script>'+runtime()+"""worker.onmessage=({data})=>{if(data.ready)worker.postMessage({turns:[['A','Hoyoyin.']],hand:'manuscript'});else document.body.textContent=JSON.stringify(data).slice(0,350)};worker.onerror=e=>document.body.textContent=e.message</script>""")

def conversation():
    import csv
    from families import WORDS
    from ellipsis import FORMS
    from trajectory import MODES
    from language import POSITIONS,PATHS,ROOT_SIGNS,FUSION,HISTORICAL,SACRED,PUNCTUATION,HANDS,use_hand,svg_document,glyph
    keys={}
    for cat,pairs in [('Root signs',ROOT_SIGNS.items()),('Fusion signs',[(k,k) for k in FUSION]),('Historical vowels',[(k,v[1]) for k,v in HISTORICAL.items()]),('Force',[(k,v) for k,v in PUNCTUATION.items() if v]),('Sacred forms',[(k,k) for k in SACRED])]:
        keys[cat]=[]
        for key,id in pairs:
            drawings={}
            for hand in HANDS:
                use_hand(hand)
                drawings[hand]=svg_document(glyph(id,10,10),120,120,id,False)
            allowed=[d for d in [*POSITIONS,*PATHS] if id in FUSION and PATHS.get(d,d) in FUSION[id][0]]
            keys[cat].append([id,key,drawings,allowed])
    use_hand('manuscript')
    from atlas import CASES,sentence
    opening='Waggamashami ettu hoyoyin thiel nekū mãt lous asnakazé lambu mazkad.'
    scenes={
    'Remembering a friend':[['B','Mi{H02:L} melu{U02:UL} shen{H02:R}.'],['A',opening],['A','Mãt asnakazé.'],['B','Teluye mi{H02:L} melu{U02:UL} shen{H02:R}.']],
    'A change of speaker':[['A','Mi{H02:L} rek ga neth.'],['A','Mi{H02:L} tori{Q02:UR}.'],['B','Ti{H02:L} mas.'],['B','Ti{H02:L} resu~resume.'],['B','Waggamashami ettu hoyoyin.'],['A','Asnakazé.']],
    'Two arms, one moment':[['A','Min{H02:L} mirem{V01:U}{V01:D}.'],['B','Min{H02:L} rimu~in.']],
    'A question and a correction':[['A','Mi{H02:L} melu{U02:UL} shen{H02:R}.'],['B','Asnakazé mey{H02:L}?'],['A','Nei.'],['A','Naye mey{H02:L} melu{U02:UR} shen{H02:R}.']],
    'The Friend Who Returned':[x.split(' ',1) for x in Path('manuscript/friend.txt').read_text().splitlines()]}
    scenes.update({
        'Which experience do you mean?':[['B','Mi{H02:L} melu{U02:UL} shen{H02:R}.'],['A','Waggamashami{U02:DR} ettu hoyoyin.'],['B','Mi{H02:L} nar{U02:D} han{H02:R}.'],['A','Waggamashami ettu.'],['A','Nekū mãt asnakazé{U02:UL}.'],['B','Teluye mi{H02:L} melu{U02:UL} shen{H02:R}.']],
        'Two accounts of a voice':[['A','Mi{H02:L} ler{H01:L} nol{H02:R}.'],['B','Ti{H02:L} ne ler{H01:R} nol{H02:R}.'],['B','Ti{H02:L} ler{C02:C} nol{H02:R}?'],['A','Nei.'],['A','Ti{H02:L} ler{C01:C} nol{H02:R}.']],
        'Speaking through another person':[['A','Lambu{U02:UL} mazkad.'],['B','Hoyoyin{U02:UR}.'],['A','Mazkad.'],['B','Thiel{U02:U} mi{H02:L} melu{U02:UL} shen{H02:R}.']],
        'Can we agree on the purpose?':[['A','Nekū mãt{U02:DR} lous?'],['B','Nei.'],['B','Teluye mi{H02:L} melu{U02:DR} shen{H02:R}.']],
        'Two ways of holding on':[['A','Mi{H02:L} resu~resume, wan mi{H02:L} tori{Q02:UL}.'],['B','Ti{H02:L} rimu~cut.'],['A','Mi{H02:L} resu.']]
    })
    scenes.update({
      'Whose voice matters · root pairs':[
       ['A','Nekū mãt lous.'],['A','Mãt shen{H02:R}{R21:UL@2}.'],
       ['B','Teluye mi{H02:L} melu shen{H02:R}{R21:UL@2}.']],
      'When the sound fades · root pairs':[
       ['A','Mi{H02:L} weel{R21:U@2} nol{H02:R}.'],
       ['B','Ti{H02:L} reelu{R17:UL@2} shen{H02:R}?'],
       ['A','Nei.'],['A','Seela{H02:L} seeli{R22:D}.']],
      'A voice in the doorway · root pairs':[
       ['A','Mi{H02:L} ler{R21:L} nol{H02:R}.'],
       ['B','Ti{H02:L} ne ler{R21:R} nol{H02:R}.'],
       ['A','Mi{H02:L} ler{R21:O} nol{H02:R}.'],
       ['B','Ti{H02:L} ler{R21:C} nol{H02:R}?'],
       ['A','Nei.']],
      'Keep her voice · root pairs':[
       ['A','Nekū mãt lous.'],['A','Mãt melu{R21:UL}.'],
       ['B','Teluye mi{H02:L} melu{R21:UL} shen{H02:R}.']],
      'Two paths to the same friend · root pairs':[
       ['B','Mi{H02:L} melu{R17:U>R} shen{H02:R}.'],
       ['A','Waggamashami{R17:R>U} ettu hoyoyin.'],
       ['B','Mi{H02:L} melu{R17:UR} shen{H02:R}.'],
       ['A','Asnakazé{R17:UR}.']],
      'A witness and a promise · root pairs':[
       ['A','Mi{H02:L} nar{R18:U}{R10:D} han{H02:R}.'],
       ['B','Ti{H02:L} nar{R18:U}{R10:D@2} han{H02:R}?'],['A','Nei.']],
      'Within a name · root pairs':[
       ['A','Mi{H02:L} melu{R17:C}{R21:U@3}~orbit shen{H02:R}{R19:DL@2}.'],
       ['B','Ti{H02:L} resu~leapL~resume.']]
    })
    from varieties import SAYINGS
    scenes.update({
     'At the door · familiar speech':[['A','Lorim.'],['B','Zemiha.'],['A','Shelim lawo!'],['B','Lorish.']],
     'After an argument · familiar speech':[['A','Berum.'],['A','Beru lawo!'],['B','Beru.'],['B','Mur.'],['A','Shir.']],
     'On the steps · familiar speech':[['A','Sah?'],['B','Sah.'],['A','Wun lawo!'],['B','Wim lawo!']],
     'At the ferry · familiar speech':[['A','Rek tara?'],['B','Nei.'],['A','Dun suli!'],['B','Rek suli!']]})
    for code,word in [('R08','friend'),('U02','child')]:
        scenes['Who sings? · '+word]=[['A','Mi{H02:L} nar{R08:L} shen{H02:R}.'],['A','Mi{H02:L} nar{U02:L} mey{H02:R}.'],['B','Ehi{'+code+':L} yer.']]
    name='The Salt Ledger'
    chapters={}
    literary={name:[]}
    scenes[name]=[]
    for line in Path('salt.txt').read_text().splitlines():
        if line.startswith('# '):chapters[len(scenes[name])]=line[2:];continue
        text,english=line.split('|')
        scenes[name].append([text[0],text[2:]])
        literary[name].append(english)
    scenes.update({
     'Two witnesses · shared references':[['A','Mi{H02:L} nar{U02:D} shen{H02:R}.'],['B','Eya.'],['A','Eyi?'],['B','Ne.'],['A','Ehi sul.'],['B','Eha{U02:D} rek.']],
     'The same voice · shared references':[['A','Mi{H02:L} melu{R21:UL} shen{H02:R}.'],['B','Mi{H02:L} nar{U02:UL} kora{H02:R}.'],['A','Ehi{R21:UL} yer.'],['B','Ehi{U02:UL} thomim.']],
     'Trading places · shared references':[['A','Mi{H02:L} wim shen{H02:R}.'],['B','Ohe darim.'],['A','Eho riy.'],['B','Ehu mi{H02:L} wim.']],
     'Working hands · word families':[['A','Ser+eri{H02:L} ser yel{H02:R} en ser+oro.'],['B','Eha reshu ser+elu{H02:R}.'],['A','Ser+iha{H02:L} neyu ser+uhe{H02:R}.'],['B','Ehi wura.']],
     'Changing the subject · shared references':[['A','Mi{H02:L} nar ti sai bana{H02:R}.'],['B','Ehe mi{H02:L} melu.'],['A','Eyo.']],
     'The baby’s name · ownership':[['A','Ti{H02:L} ser shay{H02:R}?'],['B','Mi sai bana sai yel{H02:R}.'],['A','Ehi bari?'],['B','Nei.']]})

    for n,s,line,meaning in csv.reader(open('harbor.tsv'),delimiter='\t'):
        scenes.setdefault(n,[]).append([s,line])
        literary.setdefault(n,[]).append(meaning)
    for n,s,line,meaning in csv.reader(open('river.tsv'),delimiter='\t'):
        scenes.setdefault(n,[]).append([s,line])
        literary.setdefault(n,[]).append(meaning)
    for (v,n),(sense,usage) in SAYINGS.items():
        scenes['Idiom · '+sense]=[['A','Mi{H02:L} '+v+' '+n+'{H02:R}.'],['A','Mi{H02:L} '+v+' se '+n+'{H02:R}.']]
    for fname in ('lessons','scenes'):
        for n,s,line,*_ in csv.reader(open(fname+'.tsv'),delimiter='\t'):scenes.setdefault(n,[]).append([s,line])
    with open('evidence/syntax-contacts.tsv') as data:
        for i,(case,line,_,note) in enumerate(list(csv.reader(data,delimiter='\t'))[1:],1):
            scenes[f'Contact {i:02} · '+(line if case=='continuation' else case)]=[['A',line+'.']]
    for name,r,c,*_ in CASES:scenes['Spatial reading · '+name]=[['A',sentence(r,c)]]
    return scenes,Path('conversation.html').read_text().replace('<!--PANEL-->',Path('reply-ui.html').read_text()).replace('<!--PARTS-->',Path('tide-ui.html').read_text()).replace('/*CARRY*/',Path('tide-ui.js').read_text()).replace('/*TYPEJS*/',Path('keyboard.js').read_text()).replace('/*SCENES*/',json.dumps(dict(scenes=scenes,literary=literary,chapters=chapters,families=WORDS,refs=FORMS,keys=keys,modes=MODES,axes=[*POSITIONS,*PATHS]),ensure_ascii=False)).replace('/*ENGINE*/',runtime())

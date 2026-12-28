fill('part',Object.entries(chapters).map(([n,t])=>[n,(Number(n)/10+1)+' · '+t]))
$('part').onchange=()=>select(Number($('part').value))
$('earlier').onclick=()=>select(Math.max(0,at-1))
$('later').onclick=()=>select(Math.min(turns.length-1,at+1))
fill('kind',Object.entries(refs))
fill('baseverb',Object.keys(families).map(b=>[b,b]))
fill('rolehead',[['eri','Practitioner'],['oro','Workplace'],['elu','Implement'],['uhe','Result'],['iha','Group']])
function family(){
 const base=$('baseverb').value,head=$('rolehead').value
 $('familygloss').textContent=base+'+'+head+'  ·  '+families[base][head]
 return base+'+'+head
}
$('baseverb').onchange=$('rolehead').onchange=family;family()
$('workexample').onclick=()=>{
 remember();turns=[['A','Mi{H02:L} nar '+family()+'{H02:R}.'],['B','Ehe mi{H02:L} melu.']];at=0;run()
}
let proposal=0,reply=null
function discard(){
 proposal++;reply=null;$('proposal').replaceChildren();$('commitreply').disabled=true
 $('finishlabel').hidden=['eya','eyo','eyi'].includes($('kind').value)
}
function setTail(){
 const mode=$('kind').value
 $('finish').value=({eha:'rek.',ehi:'sul.',ehe:'mi{H02:L} melu.',ehu:'mi{H02:L} nar.',eho:'melu.',ohe:'nar.'})[mode]||''
 discard()
}
$('kind').onchange=setTail
function questions(){
 const opts=new Map()
 for(let i=at;i>=0;i--){
  let a=items[i]?.analysis
  if(!a?.force.startsWith('ask')||!a.event?.relation||a.guess_at||turns[i][0]===$('respond').value)continue
  let label=' · '+(i+1)+' · '+a.event.relation
  if(!opts.size)opts.set('','Latest'+label)
  for(let dock of a.perspective?.docks||[]){
   if(dock.sign!=='U02'&&!dock.sign.startsWith('R'))continue
   let mark='{'+dock.sign+':'+(dock.joining||dock.path)+'}'
   if(!opts.has(mark))opts.set(mark,mark+label)
  }
 }
 fill('whichask',[...opts]);$('askagain').hidden=!opts.size
}
$('respond').onchange=()=>{discard();questions()}
$('whichask').onchange=$('backref').onchange=$('finish').oninput=discard
$('tryask').onclick=()=>{
 discard()
 if(!items[at]||pending||$('askagain').hidden)return
 reply=[$('respond').value,'Senuy'+$('whichask').value+'?']
 worker.postMessage({reply:proposal,turns:[...turns.slice(0,at+1),reply],hand:$('hand').value})
}
$('inspectreply').onclick=()=>{
 discard()
 if(!items[at]||pending)return
 if(!$('backref').options.length){$('proposal').textContent='An assertion has to come first.';return}
 let mode=$('kind').value
 let tail=$('finishlabel').hidden?(mode==='eyi'?'?':'.'):' '+$('finish').value.trim()
 let s=mode[0].toUpperCase()+mode.slice(1)+$('backref').value+tail
 reply=[$('respond').value,s]
 $('proposal').textContent='Checking…'
 worker.postMessage({reply:proposal,turns:[...turns.slice(0,at+1),reply],hand:$('hand').value})
}
$('commitreply').onclick=()=>{
 if(!reply||pending)return
 remember();turns.splice(++at,0,reply);discard();run()
}
function showReply(data){
 if(data.reply!==proposal||!reply)return
 const box=$('proposal');box.replaceChildren()
 if(data.error){box.textContent=data.error;return}
 box.innerHTML=data.ink
 for(let s of [reply[1],data.reading,data.meaning,data.question?'Question '+data.question:'From record '+data.ref.trace+' · '+data.full]){
  let el=document.createElement('p');el.textContent=s;box.append(el)
 }
 $('commitreply').disabled=false
}

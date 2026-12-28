function keyboard(){
 const box=$('keys');box.replaceChildren()
 for(const [category,entries] of Object.entries(keys)){
   const label=document.createElement('small');label.textContent=category;box.append(label)
   const group=document.createElement('div');group.className='rack';box.append(group)
   for(const [id,key,drawings,allowed] of entries){
      const guest=id.startsWith('R')&&$('asRoot').checked
      const b=button('',()=>write(id,key,guest?[...axes,'O']:allowed))
      b.innerHTML=drawings[$('hand').value]+'<span>'+esc(key)+'</span>'
      b.dataset.key=id;b.title=allowed.length?id+' · '+allowed.join(' '):key
      b.disabled=allowed.length>0&&!allowed.includes($('keydir').value)
      group.append(b)
   }
 }
}
fill('keydir',[...axes,'O'].map(a=>[a,a==='O'?'O · overlay':a==='C'?'C · center':a]))
$('asRoot').onchange=keyboard
$('keydir').onchange=keyboard
function write(id,key,allowed){
 const t=$('utterance')
 let start=t.selectionStart,end=t.selectionEnd,add=key
 if(allowed.length){
   const n=+$('seat').value
   if(!Number.isInteger(n)||n<1)return
   const prefix=t.value.slice(0,start),word=prefix.split(/[\s.?!,†‽…]/).at(-1)
   if(!word)return
   start-=word.length-word.split('~')[0].length
   end=start
   add='{'+id+':'+$('keydir').value+(n===1?'':'@'+n)+'}'
 }else if(id.startsWith('HST')){
   const base={'ã':'a','â':'a','é':'e','ū':'u'}[key]
   if(t.value[start-1]?.toLowerCase()===base)start--
 }
 t.setRangeText(add,start,end,'end');previewSigns()
}
function previewSigns(){
 if(!ready)return
 const text=$('utterance').value
 $('draftink').textContent=''
 if(text.trim())worker.postMessage({draft:text,hand:$('hand').value})
}
$('writer').ontoggle=()=>{if($('writer').open){keyboard();previewSigns()}}
$('preview').onclick=previewSigns
$('space').onclick=()=>{write('',' ',[]);$('seat').value=1}
$('comma').onclick=()=>write('',', ',[])
$('erase').onclick=()=>{
 const t=$('utterance'),s=t.selectionStart,e=t.selectionEnd
 const last=t.value.slice(0,s).match(/(?:\{[^{}]+\}|[~&][a-zA-Z>]+|S0[12]|sh|th|uh|ee|[\s\S])$/i)
 t.setRangeText('',s===e?s-(last?.[0].length||0):s,e,'end');previewSigns()
}
$('blank').onclick=()=>{$('utterance').value='';previewSigns()}
$('readerfile').onchange=async function(){
 const file=this.files[0];if(!file||!ready)return
 this.value=''
 if(file.size>4000000){$('notice').textContent='Choose a file under 4 MB.';return}
 const raw=await file.text()
 if(file.name.toLowerCase().endsWith('.svg'))worker.postMessage({svg:raw,hand:$('hand').value})
 else{
  const lines=raw.trim().split(/\r?\n/).filter(x=>x.trim())
  if(!lines.length||lines.some(x=>!/^([AB]) .+/.test(x))){$('notice').textContent='Use a saved conversation. Each line begins with A or B.';return}
  remember();turns=lines.map(x=>[x[0],x.slice(2)]);at=0;run();$('notice').textContent='Conversation restored.'
 }
}

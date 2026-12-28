let py
self.onmessage=async ({data})=>{
 try{
 if(data.files){
  const bytes=v=>{const s=atob(v),b=new Uint8Array(s.length);for(let i=0;i<s.length;i++)b[i]=s.charCodeAt(i);return b}
  const url=v=>URL.createObjectURL(new Blob([bytes(v)],{type:'text/javascript'}))
  self.fetch=async input=>{
    const name=String(input).split('/').pop()
    if(!Object.hasOwn(data.files,name))throw Error('Missing embedded component '+name)
    return new Response(bytes(data.files[name]),{headers:{'Content-Type':name.endsWith('wasm')?'application/wasm':'application/octet-stream'}})
  }
  importScripts(url(data.files['pyodide.js']),url(data.files['pyodide.asm.js']))
  py=await loadPyodide({indexURL:'https://embedded.invalid/'})
  py.unpackArchive(bytes(data.sources),'zip')
  py.runPython('from living import browser,manuscript,draft_reading,compare_links,reply_preview')
  postMessage({ready:true})
 }else if('reply' in data){
  py.globals.set('req',JSON.stringify(data))
  postMessage({operation:'reply',reply:data.reply,...JSON.parse(py.runPython('reply_preview(req)'))})
 }else if(data.compare){
  py.globals.set('pairrequest',JSON.stringify(data))
  postMessage({operation:'pairs',seq:data.seq,rows:JSON.parse(py.runPython('compare_links(pairrequest)'))})
 }else if('svg' in data||'draft' in data){
  py.globals.set('raw',data.svg??data.draft)
  py.globals.set('hand',data.hand)
  postMessage({...JSON.parse(py.runPython('svg' in data?'manuscript(raw,hand)':'draft_reading(raw,hand)')),operation:'svg' in data?'import':'draft',original:data.draft})
 }else{
  py.globals.set('payload',JSON.stringify(data))
  postMessage({...JSON.parse(py.runPython('browser(payload)')),version:data.version})
 }
 }catch(e){postMessage({failed:String(e)})}
}

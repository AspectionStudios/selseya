// Self-contained worker. Both WebAssembly runtimes use local bytes.
let py,ort,session,voices,vocab
const jsurl=(s,mime='text/javascript')=>URL.createObjectURL(new Blob([s],{type:mime}))
async function init(files){
 const wasmURL=jsurl(files.wasm,"application/wasm")
 self.fetch=async input=>{
  if(String(input)===wasmURL)return new Response(files.wasm,{headers:{"Content-Type":"application/wasm"}})
  let name=String(input).split('/').pop()
  if(!Object.hasOwn(files,name))throw Error('Missing local resource '+name)
  return new Response(files[name],{headers:{'Content-Type':name.endsWith('.wasm')?'application/wasm':'application/octet-stream'}})
 }
 importScripts(jsurl(files['pyodide.js']),jsurl(files['pyodide.asm.js']))
 py=await loadPyodide({indexURL:'https://embedded.invalid/'})
 py.unpackArchive(files.sources,'zip')
 py.runPython('from plan import request')
 postMessage({status:'Loading the voices…'})
 ort=await import(jsurl(files.module))
 ort.env.wasm.numThreads=1
 ort.env.wasm.wasmPaths={mjs:jsurl(files.glue),wasm:wasmURL}
 session=await ort.InferenceSession.create(files.model,{executionProviders:['wasm']})
 vocab=JSON.parse(new TextDecoder().decode(files.vocab)).model.vocab
 voices=files
 postMessage({ready:true})
}
async function phrase(part,voice,speed){
 let ids=Array.from(part.model,c=>{
   if(!Object.hasOwn(vocab,c))throw Error('Unknown sound '+c)
   return BigInt(vocab[c])
 })
 let shape=[1,ids.length+2],style=new Float32Array(voices[voice].buffer,1024*(ids.length-1),256)
 let extra=new Float32Array(shape[1])
 for(let i of part.hold)extra[i]=Math.round(6/speed)
 let out=await session.run({
  input_ids:new ort.Tensor('int64',BigInt64Array.from([0n,...ids,0n]),shape),
  style:new ort.Tensor('float32',style,[1,256]),speed:new ort.Tensor('float32',Float32Array.of(speed),[1]),
  extra:new ort.Tensor('float32',extra,shape)
 })
 let x=out.waveform.data
 let a=x.findIndex(s=>Math.abs(s)>.004),b=x.length-1
 if(a<0)throw Error('The voice returned silence. Try a shorter phrase.')
 while(b>a&&Math.abs(x[b])<=.004)b--
 return x.slice(Math.max(0,a-2200),b+3500)
}
self.onmessage=async({data:d})=>{
 try{
  if(d.files)return await init(d.files)
  py.globals.set('raw',JSON.stringify({text:d.text,clear:d.clear}))
  let {parts,error}=JSON.parse(py.runPython('request(raw)'))
  if(error)throw Error(error)
  postMessage({parts})
  for(let i=0;i<parts.length;i++){
   postMessage({status:'Speaking phrase '+(i+1)+' of '+parts.length+'…'})
   let pcm=await phrase(parts[i],d.voice,d.speed)
   postMessage({pcm,i},[pcm.buffer])
  }
  postMessage({done:true})
 }catch(e){postMessage({error:String(e)})}
}

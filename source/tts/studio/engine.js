// Self-contained worker. Both WebAssembly runtimes use local bytes.
let timer,py,ort,session,voices,vocab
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
 py.runPython('from delivery import prepare,shape,json,sustain')
 postMessage({status:'Loading the voices…'})
 ort=await import(jsurl(files.module))
 ort.env.wasm.numThreads=1
 ort.env.wasm.wasmPaths={mjs:jsurl(files.glue),wasm:wasmURL}
 session=await ort.InferenceSession.create(files.model,{executionProviders:['wasm']})
 timer=await ort.InferenceSession.create(files.timer,{executionProviders:['wasm']})
 vocab=JSON.parse(new TextDecoder().decode(files.vocab)).model.vocab
 voices=files
 postMessage({ready:true})
}
async function perform(g){
 const ids=Array.from(g.s,c=>BigInt(vocab[c])),size=ids.length+2
 const vec=name=>new Float32Array(voices[name].buffer,1024*(ids.length-1),256)
 const style=vec(g.voice).slice(),other=vec(g.voice==='af_heart'?'am_fenrir':'af_heart')
 for(let i=128;i<256;i++)style[i]+=g.mix*(other[i]-style[i])
 const longStyle=new Float32Array(voices[g.voice].buffer,120*1024,256)
 for(let i=128;i<256;i++)style[i]+=g.lean*(longStyle[i]-style[i])
 for(let i=0;i<128;i++)style[i]+=g.timbre*(longStyle[i]-style[i])
 const extra=new Float32Array(size)
 for(let i of g.holds)if(i!==1)extra[i]=Math.round(6/g.speed)
 const feed={input_ids:new ort.Tensor('int64',BigInt64Array.from([0n,...ids,0n]),[1,size]),
  style:new ort.Tensor('float32',style,[1,256]),speed:new ort.Tensor('float32',Float32Array.of(g.speed),[1]),
  extra:new ort.Tensor('float32',extra,[1,size])}
 const duration='/encoder/Clip_output_0'
 const frames=Array.from((await timer.run(feed))[duration].data)
 py.globals.set('params',JSON.stringify([g,frames]))
 const r=JSON.parse(py.runPython('json.dumps(shape(*json.loads(params)))'))
 for(let i=0;i<size;i++)extra[i]+=r.extra[i]
 feed.extra=new ort.Tensor('float32',extra,[1,size])
 feed.curve=new ort.Tensor('float32',Float32Array.from(r.pitch),[1,1,r.pitch.length])
 const out=await session.run(feed)
 if(!out[duration].data.every((x,i)=>x===r.frames[i]))throw Error('Duration mismatch')
 const x=out.waveform.data
 let peak=0,low=0,dark=0,bass=0,energy=0
 for(let i=0;i<x.length;i++){
  const j=Math.floor(i/300),a=r.gain[j]??1
  const z=x[i], k=r.shade[j]??0, tone=k+((r.shade[j+1]??k)-k)*(i%300)/300
  low+=.15*(z-low); dark+=.5*(z-dark)
  bass+=.006*(low*low-bass); energy+=.006*(z*z-energy)
  const voiced=Math.min(1,Math.max(0,(bass/(energy+.00001)-.06)*2.3))
  x[i]+=tone*voiced*(.69*(dark-z)+.75*low)
  x[i]*=a+((r.gain[j+1]??a)-a)*(i%300)/300
  peak=Math.max(peak,Math.abs(x[i]))
 }
 if(!Number.isFinite(peak)||!(peak>.001))throw Error('Voice returned silence.')
 let first=x.length,last=0
 for(let i=0;i+120<=x.length;i+=120){
  let e=0
  for(let j=i;j<i+120;j++)e+=x[j]*x[j]
  if(e>120*Math.max(.0002,peak*.006)**2){first=Math.min(first,i);last=i+120}
 }
 first=Math.max(0,first-960);last=Math.min(x.length,last+1320)
 let pcm=x.slice(first,last)
 if(g.holds.includes(1)){
  const n=Math.min(12000,pcm.length)
  py.globals.set('prefix',JSON.stringify([Array.from(pcm.subarray(0,n)),g.speed]))
  const head=JSON.parse(py.runPython('json.dumps(sustain(*json.loads(prefix)))'))
  const longer=new Float32Array(pcm.length+head.length-n)
  longer.set(head);longer.set(pcm.subarray(n),head.length)
  first-=head.length-n
  pcm=longer
 }
 let sum=0,count=0
 for(let i=0;i<pcm.length;i++){
  pcm[i]*=Math.min(1,i/359,(pcm.length-i-1)/359)
  if(Math.abs(pcm[i])>peak*.012){sum+=pcm[i]**2;count++}
 }
 if(!count)throw Error('No speech detected')
 const scale=g.energy*.085*Math.sqrt(count/sum)
 for(let i=0;i<pcm.length;i++)pcm[i]*=scale
 // Move replay boundaries into quiet troughs between syllables.
 const cuts=[0]
 for(const c of r.cuts){
    const approx=c-first
    let best=Infinity,at=approx
    for(let j=Math.max(cuts.at(-1)+240,approx-2400);j<=Math.min(pcm.length-240,approx+1680);j+=60){
       let e=.00008*((j-approx)/2400)**2
       for(let k=j-120;k<j+120;k++)e+=pcm[k]**2/240
       if(e<best){at=j;best=e}
    }
    if(at<=cuts.at(-1)||at>=pcm.length)throw Error('Could not align the phrases. Try a shorter section.')
    cuts.push(at)
 }
 cuts.push(pcm.length)
 return {pcm,cuts}
}
self.onmessage=async({data:d})=>{
 try{
  if(d.files)return await init(d.files)
  py.globals.set('raw',JSON.stringify(d))
  const groups=JSON.parse(py.runPython('json.dumps(prepare(**json.loads(raw)))'))
  for(const g of groups){
   let start=0
   g.parts.forEach((p,i)=>{
    const end=g.bounds[i]
    p.focus=g.delivery==='classic' ? -1 : g.focus[i]
    p.breaks=g.pauses.filter(pos=>pos>start&&pos<end).map(pos=>g.s.slice(start,pos).split(' ').length-1)
    p.kind=g.kinds[i]
    p.actor=g.voice==='af_heart'?'Heart':'Fenrir'
    start=end+1
   })
  }
  postMessage({parts:groups.flatMap(g=>g.parts)})
  let i=0
  for(let [idx,g] of groups.entries()){
    postMessage({status:'Rendering '+(idx+1)+' of '+groups.length+' · '+g.who})
    const {pcm,cuts}=await perform(g)
    postMessage({pcm,cuts,i,gap:g.gap},[pcm.buffer])
    i+=g.parts.length
  }
  postMessage({done:true})
 }catch(e){postMessage({error:String(e).split('ValueError: ').pop().trim().slice(-320)})}
}

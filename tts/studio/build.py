"""Package the local web voice. Model and runtime files stay out of Git."""
from pathlib import Path
import sys,os,json,base64,io,zipfile,shutil
base=Path(__file__).resolve().parent
os.chdir(base.parent.parent)
sys.path.insert(0,str(base.parent.parent))
from embed import runtime
assets=Path(sys.argv[1]) if len(sys.argv)>1 else base/'assets'
dist=assets/'node_modules/onnxruntime-web/dist'
target=Path(sys.argv[2]) if len(sys.argv)>2 else base/'offline'
target.mkdir(exist_ok=True)
files={p.name:p for p in Path('runtime').glob('py*')}
files.update(glue=dist/'ort-wasm-simd-threaded.mjs',timer=assets/'timer.onnx',model=assets/'studio.onnx',vocab=assets/'tokenizer.json',module=dist/'ort.wasm.bundle.min.mjs',wasm=dist/'ort-wasm-simd-threaded.wasm')
for voice in ['af_heart','am_fenrir']:files[voice]=assets/(voice+'.bin')
packed=json.loads(runtime().split('worker.postMessage(')[-1].rsplit(')',1)[0])
z=io.BytesIO(base64.b64decode(packed['sources']))
with zipfile.ZipFile(z,'a',zipfile.ZIP_DEFLATED) as a:
 a.write(base.parent/'plan.py','plan.py')
 a.write(base/'delivery.py','delivery.py')
files['sources']=z.getvalue()
files['engine']=(base/'engine.js').read_bytes()
tags=[]
for k,p in files.items():
 data=p if isinstance(p,bytes) else p.read_bytes()
 f=target/(k+'.js')
 f.write_text('loadPart('+json.dumps(k)+',"'+base64.b64encode(data).decode()+'")')
 tags.append('<script src="'+f.name+'"></script>')
(target/'Speak.html').write_text((base/'app.html.in').read_text().replace('<!--parts-->','\n'.join(tags)))
for f in ['Apache-2.0','MPL-2.0','PYTHON-LICENSE','NOTICE']:shutil.copy('runtime/'+f,target)
shutil.copy(base.parent/'NOTICES.txt',target)

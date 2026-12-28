"""Neural Selseya voice. Python with NumPy and onnxruntime, no server."""
import argparse,os,sys,json,wave
from pathlib import Path
import numpy as np
import onnxruntime as ort
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.chdir(ROOT)
from plan import plan
class Voice:
 def __init__(self,path):
    path=Path(path)
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=3
    self.net=ort.InferenceSession(str(path/'selseya.onnx'),opts,providers=['CPUExecutionProvider'])
    self.vocab=json.loads((path/'tokenizer.json').read_text())['model']['vocab']
    self.voices={n:np.fromfile(path/(n+'.bin'),dtype='<f4').reshape(-1,256) for n in ('af_heart','am_fenrir')}
 def phrase(self,p,voice='am_fenrir',speed=.89):
    codes=[self.vocab[c] for c in p['model']]
    v=self.voices[voice][len(codes)-1]
    extra=np.zeros((1,len(codes)+2),np.float32)
    extra[0,p.get('hold',[])]=round(6/speed)
    audio,self.frames=self.net.run(None,dict(extra=extra,input_ids=np.array([[0,*codes,0]],dtype='int64'),style=v[None,:],speed=np.array([speed],dtype='float32')))
    return audio.flatten()
 def speak(self,parts,voice='am_fenrir',speed=.89):
    chunks=[]
    for p in parts:
        chunks.extend([self.phrase(p,voice,speed),np.zeros(2400 if p['model'].endswith(',') else 7200)])
    return np.concatenate(chunks)
def write(path,x):
    assert np.isfinite(x).all() and max(abs(x))>.01
    with wave.open(str(path),'wb') as f:
        f.setparams((1,2,24000,0,'NONE',''))
        f.writeframes((x*(30000/max(abs(x)))).astype('<i2').tobytes())
if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('text');a.add_argument('--assets',default='tts/assets')
 a.add_argument('--voice',choices=['af_heart','am_fenrir'],default='am_fenrir')
 a.add_argument('--speed',type=float,default=.89);a.add_argument('--everyday',action='store_true')
 a.add_argument('-o',default='selseya.wav')
 args=a.parse_args()
 if not .6<=args.speed<=1.25:a.error('Speed must be between 0.6 and 1.25.')
 parts=plan(args.text,not args.everyday)
 for p in parts:print(p['text'],p['ipa'],p['model'])
 write(args.o,Voice(args.assets).speak(parts,args.voice,args.speed))

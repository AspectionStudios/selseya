import json,sys
from pathlib import Path
import numpy as np
import onnxruntime as ort
from delivery import prepare,shape
from embed import conversation
assets=Path(sys.argv[1])
opts=ort.SessionOptions()
opts.intra_op_num_threads=1
vocab=json.loads((assets/'tokenizer.json').read_text())['model']['vocab']
timer=ort.InferenceSession(str(assets/'timer.onnx'),opts)
voices={n:np.fromfile(assets/(n+'.bin'),dtype='<f4').reshape(-1,256) for n in ['af_heart','am_fenrir']}
count=0
for clear in (True,False):
 for voice,speed in [('af_heart',.97),('am_fenrir',.7)]:
  for scene in conversation()[0].values():
   for who,text in scene:
    for g in prepare(text,clear,voice,speed,1.45):
     s=g['s']
     a=voices[g['voice']][len(s)-1].copy()
     other='af_heart' if g['voice']=='am_fenrir' else 'am_fenrir'
     a[128:]+=g['mix']*(voices[other][len(s)-1,128:]-a[128:])
     a[128:]+=g['lean']*(voices[g['voice']][120,128:]-a[128:])
     extra=np.zeros((1,len(s)+2),np.float32)
     extra[0,[h for h in g['holds'] if h!=1]]=round(6/g['speed'])
     f=timer.run(None,dict(extra=extra,input_ids=np.array([[0,*[vocab[c] for c in s],0]],np.int64),
                  style=a[None,:],speed=np.array([g['speed']],np.float32)))[0].flatten()
     r=shape(g,f.astype(int).tolist())
     assert np.array_equal(f+r['extra'],r['frames'])
     assert min(r['frames'])>0 and len(r['pitch'])==2*sum(r['frames'])
     assert all(r['frames'][h]>6 for h in g['holds'] if h!=1)
     count+=1
  print(clear,voice,speed,count,flush=True)

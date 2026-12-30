"""Experimental conversational profile. Install next to speak.py."""
import argparse
from pathlib import Path
import numpy as np
import onnx
from onnx import numpy_helper
from speak import Voice, plan, write, ort

def edit(v,assets,amount,final):
    # Source and destination share a per-table scalar quantizer.
    net=onnx.load(Path(assets)/'selseya.onnx')
    count=0
    for t in net.graph.initializer:
        if t.name not in ('encoder.bert.embeddings.word_embeddings.weight_quantized',
                          'encoder.text_encoder.embedding.weight_quantized'):continue
        w=numpy_helper.to_array(t).astype(float)
        for dst,src,k in [('ɹ','ɾ',final),('ɑ','a',amount),('ɔ','o',amount)]:
            i,j=v.vocab[dst],v.vocab[src]
            w[i]+=k*(w[j]-w[i])
            count+=1
        t.CopyFrom(numpy_helper.from_array(np.rint(w).astype(np.int8),t.name))
    if count!=6:raise ValueError('Unexpected Kokoro model')
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=3
    v.net=ort.InferenceSession(net.SerializeToString(),opt,providers=['CPUExecutionProvider'])

def trim(x):
    blocks=x[:len(x)//120*120].reshape(-1,120)
    active=np.flatnonzero(np.mean(blocks**2,axis=1)>max(np.max(abs(x))*.006,.0002)**2)
    if not len(active):raise ValueError('Silent output')
    y=x[max(0,active[0]*120-960):(active[-1]+1)*120+1320].copy()
    fade=np.linspace(0,1,min(360,len(y)//2))
    y[:len(fade)]*=fade
    y[-len(fade):]*=fade[::-1]
    return y

def perform(v,parts,voice,expressive,edited):
    chunks=[]
    for i,p in enumerate(parts):
        p=p.copy()
        if edited:p['model']=p['model'][:-2].replace('ɹ','ɾ')+p['model'][-2:]
        speed=.89
        if expressive:
            speed=.88 if i==len(parts)-1 else (.94 if i else .91)
            if p['model'].startswith('mˈɪ sˈɑɪ '):
                p['model']=p['model'].replace('mˈɪ sˈɑɪ ','mɪ sɑɪ ',1)
                p['hold']=[h-2 for h in p['hold']]
        x=v.phrase(p,voice,speed)
        print(p['ipa'],p['model'],[int(v.frames.flatten()[j+1])*25 for j,c in enumerate(p['model']) if c in 'ɹɾ'])
        chunks.append(trim(x))
        if i<len(parts)-1:
            pause=90 if p['model'].endswith(',') else (240 if i==len(parts)-2 else 165)
            chunks.append(np.zeros(pause*24))
    return np.concatenate(chunks)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('text')
    a.add_argument('--assets',default='tts/assets')
    a.add_argument('--voice',choices=['am_fenrir','af_heart'],default='am_fenrir')
    a.add_argument('--blend',type=float,default=1.)
    a.add_argument('--final',type=float,default=.88)
    a.add_argument('--timing-only',action='store_true')
    a.add_argument('--expressive',action='store_true')
    a.add_argument('-o',default='accent.wav')
    args=a.parse_args()
    if not 0<=args.blend<=1 or not 0<=args.final<=1:a.error('Use 0 to 1')
    v=Voice(args.assets)
    if not args.timing_only:edit(v,args.assets,args.blend,args.final)
    write(args.o,perform(v,plan(args.text),args.voice,args.expressive,not args.timing_only))

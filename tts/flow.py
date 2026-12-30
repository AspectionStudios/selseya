"""Connected Selseya performance for the Python Kokoro runtime."""
import argparse
from pathlib import Path
import numpy as np
import onnx
from onnx import helper as h, TensorProto as T
from speak import Voice, plan, write, ort
from accent import trim
from cadence import flow

class Flow(Voice):
    def __init__(self, assets):
        super().__init__(assets)
        net=onnx.load(Path(assets)/'selseya.onnx')
        g=net.graph
        # Scale predicted fundamental frequency before both decoder paths.
        name='/encoder/F0_proj/Conv_output_0'
        idx=next(i for i,n in enumerate(g.node) if name in n.output)
        g.node[idx].output[0]='base_pitch'
        g.input.append(h.make_tensor_value_info('curve',T.FLOAT,[1,1,'ticks']))
        g.node.insert(idx+1,h.make_node('Mul',['base_pitch','curve'],[name]))
        onnx.checker.check_model(net)
        opts=ort.SessionOptions()
        opts.intra_op_num_threads=3
        self.net=ort.InferenceSession(net.SerializeToString(),opts,providers=['CPUExecutionProvider'])
        # Cheap first pass for token durations, without waveform synthesis.
        stop='/encoder/Clip_output_0'
        end=next(i for i,n in enumerate(g.node) if stop in n.output)
        del g.node[end+1:]
        del g.output[0]
        del g.input[-1]
        opts.log_severity_level=3
        self.timer=ort.InferenceSession(net.SerializeToString(),opts,providers=['CPUExecutionProvider'])

    @staticmethod
    def sequence(parts):
        """Return phonemes, preserved holds, boundaries and prominence."""
        s=''
        holds=[]
        bounds=[]
        scores=[]
        repeated=[]
        starts=[p['text'].casefold().rstrip('.,!?†‽…').split() for p in parts]
        for i,p in enumerate(parts):
            m=p['model'].translate(str.maketrans('ɑɔɹ','aoɾ'))
            visits=flow(p['text'])['visits']
            scores.append(visits)
            words=m[:-1].split()
            if len(words)!=len(visits):raise ValueError('Word alignment failed')
            shared=0
            if i:
                for a,b in zip(starts[i-1],starts[i]):
                    if a!=b:break
                    shared+=1
            shared=min(shared,len(words)-1)
            repeated.append(shared)
            # Track the original token indices so a held z survives stress edits.
            if s:s+=' '
            k=0
            for j,word in enumerate(words):
                if j:s+=' '
                light=visits[j]==0 or (j<shared and visits[j]<2)
                for c in word:
                    k+=1
                    if light and c=='ˈ':continue
                    s+=c
                    if k in p['hold']:holds.append(len(s))
                k+=1
            # Only link the start of a run. Leave room before its resolution.
            link=(i+2<len(parts) and len(words)>2 and m.endswith('.') and
                  starts[i][:2]==starts[i+1][:2]==starts[i+2][:2] and shared<2)
            if s.endswith('ɾ'):
                if i==len(parts)-1:s+='ə'
                else:s=s[:-1]+'r'
            s+=',' if link else m[-1]
            bounds.append(len(s))
        assert all(s[i-1]=='z' for i in holds)
        return s,holds,bounds,scores,repeated

    def group(self,parts,voice,mix,speed,depth):
        s,holds,bounds,scores,repeated=self.sequence(parts)
        codes=[self.vocab[c] for c in s]
        style=self.voices[voice][len(s)-1].copy()
        other='af_heart' if voice=='am_fenrir' else 'am_fenrir'
        style[128:]+=(self.voices[other][len(s)-1,128:]-style[128:])*mix
        extra=np.zeros((1,len(s)+2),np.float32)
        extra[0,holds]=round(6/speed)
        feed=dict(extra=extra,input_ids=np.array([[0,*codes,0]],np.int64),
                  style=style[None,:],speed=np.array([speed],np.float32))
        original=extra.copy()
        frames=self.timer.run(None,feed)[0].flatten().astype(int)
        # One frame of release on phrase-final taps. Move unused
        # frames onto punctuation so following alignment remains stable.
        for b in bounds:
            if s[b-3:b-1]!='ɾə':continue
            for k,n in [(b-2,2),(b-1,1)]:
                extra[0,k]+=n-frames[k]
                extra[0,b]+=max(0,frames[k]-n)
        start=1
        for i,b in enumerate(bounds):
            if i+1<len(bounds):
                target=5 if s[b-1]==',' else 10 if repeated[i+1] else 8
                extra[0,b]+=max(0,target-frames[b]-frames[b+1])
            pos=start
            for j,word in enumerate(s[start-1:b-1].split()):
                vowels=[pos+k for k,c in enumerate(word) if c in 'aɛɪiəou']
                if vowels:
                    nucleus=pos+word.index('ˈ')+1 if 'ˈ' in word else vowels[0]
                    if nucleus not in vowels:nucleus=vowels[0]
                    if scores[i][j]>=3 and frames[nucleus]<5:
                        extra[0,nucleus]+=1
                    elif j<repeated[i] and scores[i][j]<2 and frames[nucleus]>2:
                        extra[0,nucleus]-=1
                pos+=len(word)+1
            start=b+2
        frames+=(extra-original).flatten().astype(int)
        edges=np.r_[0,frames.cumsum()]*2
        curve=np.zeros(edges[-1])
        level=np.zeros_like(curve)
        start=1
        for i,b in enumerate(bounds):
            lo,hi=edges[start],edges[b]
            t=np.linspace(0,1,hi-lo)
            # Use Selseya's existing attention scale as relative prominence.
            visits=scores[i]
            words=s[start-1:b-1].split()
            if len(words)!=len(visits):raise ValueError('Word alignment failed')
            lifts=np.zeros_like(t)
            pos=start
            for word,weight in zip(words,visits):
                stress=word.find('ˈ')
                center=pos+stress+1 if stress>=0 else pos+len(word)//2
                peak=((edges[center]+edges[center+1])/2-lo)/max(1,hi-lo)
                width=np.clip(.45/len(words),.045,.16)
                lifts+=(-.22,.02,.42,1.25,1.55)[weight]*np.exp(-((t-peak)/width)**2)
                pos+=len(word)+1
            fall={',':.35,'?':1.1}.get(s[b-1],-1.25 if b==len(s) else -.72)
            curve[lo:hi]=(.55-min(i,4)*.14)*(1-t)+lifts+fall*t**3
            # A softer restart for familiar words, then restore emphasis.
            if s[b-1]=='?':
                curve[lo:hi]+=2.4*np.clip((t-.60)/.35,0,1)
            if repeated[i]:
                curve[lo:hi]-=.68*(1-t)**3
                level[lo:hi]-=1.7*(1-t)**3
            level[lo:hi]+=.85*lifts-.8*t**3
            start=b+2
        filt=np.hanning(11)
        pitch=2**(depth*np.convolve(curve,filt/filt.sum(),'same')/12)
        x,d=self.net.run(None,dict(feed,curve=pitch[None,None,:].astype(np.float32)))
        assert np.array_equal(d.flatten(),frames)
        self.trace.append(dict(phones=s,frames=frames.tolist(),holds=holds,
                               visits=scores,repeated=repeated,bounds=bounds))
        # F0 and level run at 80 Hz. Interpolate gain to avoid clicks.
        gain=np.convolve(level,filt/filt.sum(),'same')
        db=np.interp(np.arange(x.size)/300,np.arange(len(gain)),gain)
        return trim(x.flatten()*10**(depth*db/20))

    def read(self,text,voice='am_fenrir',mix=.65,speed=.80,depth=1.3):
        self.trace=[]
        groups=[[]]
        for p in plan(text):
            if sum(len(q['model'])+2 for q in groups[-1])+len(p['model'])>299 and groups[-1]:
                groups.append([])
            groups[-1].append(p)
        chunks=[]
        for group in groups:
            if chunks:chunks.append(np.zeros(6000))
            chunks.append(self.group(group,voice,mix,speed,depth))
        return np.concatenate(chunks)

    def dialogue(self,lines):
        """Merge consecutive turns by speaker, then pace the reply."""
        turns=[]
        for person,text in lines:
            if person not in ('A','B'):raise ValueError('Use A or B')
            if turns and turns[-1][0]==person:turns[-1][1]+=' '+text
            else:turns.append([person,text])
        if not turns:raise ValueError('Empty dialogue')
        chunks=[]
        trace=[]
        for i,(person,text) in enumerate(turns):
            if i:
                pause=135 if turns[i-1][1].strip().endswith(('?', '‽')) else 220
                chunks.append(np.zeros(24*pause))
            if person=='A':x=self.read(text)
            else:x=self.read(text,voice='af_heart',mix=.25,speed=.86,depth=1.1)
            trace.extend(dict(item,speaker=person) for item in self.trace)
            chunks.append(x*(.09/max(.001,np.sqrt(np.mean(x*x)))))
        self.trace=trace
        return np.concatenate(chunks)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('text')
    a.add_argument('--assets',default='tts/assets')
    a.add_argument('-o',default='flow.wav')
    a.add_argument('--voice',choices=['am_fenrir','af_heart'],default='am_fenrir')
    a.add_argument('--mix',type=float,default=.65)
    a.add_argument('--speed',type=float,default=.80)
    a.add_argument('--depth',type=float,default=1.3)
    args=a.parse_args()
    if not (0<=args.mix<=1 and .65<=args.speed<=1.2 and 0<=args.depth<=2):
        a.error('mix 0–1, speed 0.65–1.2, depth 0–2')
    v=Flow(args.assets)
    if args.text.startswith('@'):
        import json
        result=v.dialogue(json.loads(Path(args.text[1:]).read_text(encoding='utf-8')))
    else:
        result=v.read(args.text,args.voice,args.mix,args.speed,args.depth)
    write(args.o,result)

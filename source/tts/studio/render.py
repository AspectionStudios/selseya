from flow import Flow,write,trim,np,Path
from delivery import prepare,shape
import sys
def colour(x,shade):
    """Soften or brighten primarily the low-frequency voiced parts at 24 kHz."""
    if not any(shade):return x
    low=dark=bass=energy=0.
    y=np.empty_like(x)
    weight=np.interp(np.arange(len(x))/300,np.arange(len(shade)),shade)
    for i,z in enumerate(x):
        low+=.15*(z-low)
        dark+=.5*(z-dark)
        bass+=.006*(low*low-bass)
        energy+=.006*(z*z-energy)
        voiced=min(1,max(0,(bass/(energy+.00001)-.06)*2.3))
        y[i]=z+weight[i]*voiced*(.69*(dark-z)+.75*low)
    return y

def render(v,text,**settings):
    chunks=[]
    for g in prepare(text,**settings):
        s=g['s']
        a=v.voices[g['voice']][len(s)-1].copy()
        other='af_heart' if g['voice']=='am_fenrir' else 'am_fenrir'
        a[128:]+=g['mix']*(v.voices[other][len(s)-1,128:]-a[128:])
        a[128:]+=g['lean']*(v.voices[g['voice']][120,128:]-a[128:])
        a[:128]+=g['timbre']*(v.voices[g['voice']][120,:128]-a[:128])
        extra=np.zeros((1,len(s)+2),np.float32)
        extra[0,[h for h in g['holds'] if h!=1]]=round(6/g['speed'])
        feed=dict(extra=extra,input_ids=np.array([[0,*[v.vocab[c] for c in s],0]],np.int64),
                  style=a[None,:],speed=np.array([g['speed']],np.float32))
        frames=v.timer.run(None,feed)[0].flatten().astype(int).tolist()
        r=shape(g,frames)
        extra[0]+=np.array(r['extra'])
        x,d=v.net.run(None,dict(feed,curve=np.array([[r['pitch']]],np.float32)))
        assert np.array_equal(d.flatten(),r['frames'])
        x=trim(colour(x.flatten().astype(float),r["shade"])*np.interp(np.arange(x.size)/300,np.arange(len(r['gain'])),r['gain']))
        if 1 in g["holds"]:
            from delivery import sustain
            x=np.concatenate((sustain(x[:12000].tolist(),g["speed"]),x[12000:]))
        active=x[np.abs(x)>.012*np.max(abs(x))]
        chunks.extend([np.zeros(24*g['gap']),x*(g["energy"]*.085/np.sqrt(np.mean(active**2)))])
    return np.concatenate(chunks)
if __name__=='__main__':
    v=Flow(sys.argv[1])
    for name in sys.argv[2:]:
        write(str(Path(name).with_suffix('.wav')),render(v,Path(name).read_text()))

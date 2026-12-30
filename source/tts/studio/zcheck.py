"""Matched waveform probe of word-initial z. No timing annotations used for scoring."""
from render import Flow, render, np, write, Path
from itertools import product
import sys,wave

def friction(x):
    # Count high-frequency frames in the onset, using 20 ms windows every 5 ms.
    frames=np.lib.stride_tricks.sliding_window_view(x[:14400],480)[::120]
    power=abs(np.fft.rfft(frames*np.hanning(480)))**2
    hf=power[:,80:201].sum(axis=1)
    return 5*int((hf>max(hf)*.06).sum())

if __name__=='__main__':
    v=Flow(sys.argv[1])
    folder=Path(sys.argv[2])
    folder.mkdir(exist_ok=True)
    print('voice,mode,speed,short_ms,long_ms,difference_ms',flush=True)
    for voice,mode,speed in product(v.voices,['warm','bright'],[.7,.85,.97]):
        times=[]
        for mark in ['R08','U02']:
            path=folder/f'{voice}-{mode}-{speed}-{mark}.wav'
            if not path.exists():
                write(path,render(v,'Ehi{'+mark+':L} yer.',voice=voice,delivery=mode,speed=speed))
            with wave.open(str(path)) as f:
                assert f.getframerate()==24000
                x=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')/32768.
                assert len(x)>14400 and np.max(abs(x))>.1
                times.append(friction(x))
        print(voice,mode,speed,*times,times[1]-times[0],sep=',',flush=True)

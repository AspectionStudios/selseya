"""Small closed-set signal test for the two Ehi replies. Standard-library only."""
from pathlib import Path
import wave,struct,math,csv
def signal(path):
    with wave.open(str(path)) as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(1,2,24000)
        return struct.unpack('<14400h',f.readframes(14400))
def estimate(samples):
    energy=[(c-2*b+a)**2 for a,b,c in zip(samples,samples[1:],samples[2:])]
    levels=[sum(energy[i:i+480]) for i in range(0,len(energy)-479,120)]
    return 5*sum(v>max(levels)*.06 for v in levels)
if __name__=='__main__':
    cases=[]
    for path in sorted(Path('pairs').glob('*.wav')):
        voice,mode,speed,mark=path.stem.split('-')
        cases.append((voice,mode,speed,mark,estimate(signal(path))))
    assert len(cases)==24
    for voice in sorted(set(c[0] for c in cases)):
        train=[c for c in cases if c[0]!=voice]
        test=[c for c in cases if c[0]==voice]
        cutoff=(max(t for *_,m,t in train if m=='R08')+min(t for *_,m,t in train if m=='U02'))/2
        print(voice,cutoff,sum((t>cutoff)==(m=='U02') for *_,m,t in test),'/',len(test))
    with open('measurements.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['voice','mode','speed','mark','high_frequency_ms'])
        w.writerows(cases)
        for voice in sorted(set(c[0] for c in cases)):
            train=[c for c in cases if c[0]!=voice]
            cutoff=(max(t for *_,m,t in train if m=='R08')+min(t for *_,m,t in train if m=='U02'))/2
            correct=0
            for path in sorted(Path('extra').glob(voice+'*.wav')):
                _,mode,speed,mark=path.stem.split('-')
                value=estimate(signal(path))
                correct+=((value>cutoff)==(mark=='U02'))
                w.writerow([voice,mode,speed,mark,value])
            print('Additional speeds',voice,cutoff,correct,'/ 8')

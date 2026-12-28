"""Optional synthesis step. Run from repository root with espeakng-loader 0.2.4."""
from pathlib import Path
import ctypes as c,sys,subprocess,json,base64
import espeakng_loader as engine
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cadence import connected
from language import POSITIONS,PATHS
lib=engine.load_library()
rate=lib.espeak_Initialize(2,0,str(Path(engine.get_data_path()).parent).encode(),0)
assert rate>0 and lib.espeak_SetVoiceByName(b'en-us')==0
lib.espeak_SetParameter(1,125,0)
chunks=[]
@c.CFUNCTYPE(c.c_int,c.POINTER(c.c_short),c.c_int,c.c_void_p)
def wave(data,n,events):
    if data and n:chunks.append(c.string_at(data,2*n))
    return 0
lib.espeak_SetSynthCallback(wave)
lib.espeak_Synth.argtypes=[c.c_char_p,c.c_size_t,c.c_uint,c.c_int,c.c_uint,c.c_uint,c.c_void_p,c.c_void_p]
def render(word):
    chunks.clear()
    ipa=connected(word)
    phones=ipa.translate(str.maketrans({'ɛ':'E','ɪ':'I','ʃ':'S','u':'u:','a':'a','o':'O:','ə':'@','ˈ':"'",'r':'r'}))
    raw=('[[%s]]'%phones).encode()
    assert lib.espeak_Synth(raw,len(raw)+1,0,1,0,1|256,0,0)==0
    pcm=b''.join(chunks)
    assert len(pcm)>rate//2 and len(set(pcm))>64
    sound=subprocess.run(['ffmpeg','-loglevel','error','-f','s16le','-ar',str(rate),'-i','-','-af','silenceremove=start_periods=1:start_threshold=-60dB:start_silence=0.08','-f','mp3','-b:a','56k','-'],input=pcm,capture_output=True,check=True).stdout
    assert len(sound)>1500
    return base64.b64encode(sound).decode()
words='mi ti shen mey nar ler melu yer kora seya sel ram'.split()+['melu{R21:'+d+'}' for d in [*POSITIONS,*PATHS,'O']]
clips={w:render(w) for w in words}
assert len(set(clips.values()))==len(words)
Path('beginner/audio.json').write_text(json.dumps(clips))
print(len(clips),'synthetic clips')

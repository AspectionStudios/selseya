"""Actual Kokoro renders, with signal and frame validation."""
import sys, json, time
from pathlib import Path
from render import Flow, render, np,write
from embed import conversation
out=Path(sys.argv[2])
out.mkdir(exist_ok=True)
v=Flow(sys.argv[1])
cases={
 'signs':'Selseya. Selseya‽ Selseya… Selseya! Selseya? Selseya†',
 'replies':'A: Nei?\nB: Nei.\n'*5,
 'everyday':'Ehi{R08:L} yer. Ehi{U02:L} yer.',
 'distinct':'Ehi{R08:L} yer. Ehi{U02:L} yer.',
 'corners':'melu{R21:UR}. melu{R21:U>R}. melu{R21:R>U}.',
 'orbit':'Mi{H02:L} rimu~goU~turn~bendDL~orbit~leapL~resume.',
 'reopening':'lambu mazkad asnakazé nekū mãt lous thiel ettu hoyoyin waggamashami.',
 'full-scene':'\n'.join(a+': '+t for a,t in conversation()[0]['The Friend Who Returned']),
 'long':' '.join(['Mi{H02:L} nar shen{H02:R}.']*24),
 'dense':' '.join(['mi','sai','dar','walu','ti']*8)+'.',
 'minimal':'A.',
 'unicode':'Asnakaze\u0301 ma\u0303t neku\u0304.',
 'ritual':'A: Mi{H02:L} nar shen{H02:R}†\nB: Asnakazé‽',
 'refrain':'Hoyoyin hoyoyin hoyoyin hoyoyin.',
 'breath':'Mi{H02:L} nar shen{H02:R}, mi sai sila{H02:L} shim.',
 'near-limit':' '.join(['Waggamashami']*16)+'.'
}
log=[]
for i,(name,t) in enumerate(cases.items()):
    cfg=dict(voice='af_heart' if i%2 else 'am_fenrir',speed=.97 if i%3 or i==0 else .7,depth=.55 if i%4==1 else 1.45,clear=name!='everyday')
    if name in ('everyday','distinct'):cfg.update(speed=.85,voice='am_fenrir')
    if name in ('signs','full-scene'):cfg.update(speed=.85,depth=1.)
    start=time.monotonic()
    try:
        x=render(v,t,**cfg)
        y=x/abs(x).max()
        assert np.isfinite(y).all() and np.std(y)>.012 and len(y)>1200
        assert max(abs(y[0]),abs(y[-1]))<.002
        w=write(out/(name+'.wav'),x)
        log.append(dict(name=name,seconds=round(len(x)/24000,3),rms=round(float(np.std(y)),4),**cfg))
    except Exception as e:
        log.append(dict(name=name,error=repr(e)))
    print(log[-1],flush=True)
    (out/'waveforms.json').write_text(json.dumps(log,indent=2))
assert not any('error' in l for l in log)

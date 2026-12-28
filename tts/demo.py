from speak import Voice,plan,write
import sys,numpy as np
v=Voice(sys.argv[1])
def test(name):
 out=[]
 for txt in ['Selseya.','Mi{H02:L} nar shen{H02:R}.','melu{R21:UR}.','melu{R21:U>R}.','melu{R21:R>U}.','Ehi{R08:L} yer.','Ehi{U02:L} yer.']:
    p=plan(txt)[0]
    a=v.phrase(p,name)
    print(txt,p['model'],p['hold'],v.frames.tolist(),len(a),flush=True)
    if txt.startswith('Ehi{R08'):before=len(a);frames=v.frames
    if txt.startswith('Ehi{U02'):
        assert len(a)-before==4200 and np.sum(v.frames-frames)==7
        assert v.frames[0,1]-frames[0,1]==7
    bounds=np.where(abs(a)>.004)[0]
    out.extend([a[max(0,bounds[0]-2200):bounds[-1]+3500],np.zeros(9000)])
 write('tts/'+name+'.wav',np.concatenate(out))
for name in ['am_fenrir','af_heart']:test(name)

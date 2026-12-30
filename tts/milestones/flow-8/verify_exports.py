from pathlib import Path
import os
from ingest import *
import wave
from copy import deepcopy
results={}
for path in Path('examples').glob('*.json'):
    data=json.loads(path.read_text())
    with wave.open(str(path.with_suffix('.wav'))) as w:
        assert abs(w.getnframes()/24000-data['phrases'][-1]['end'])<.00005
    results[path.stem]=list(inspect(data))
    print(path,len(results[path.stem]),results[path.stem][0]['grammar'])
    for key in ('text','reading','performance','end'):
        bad=deepcopy(data)
        bad['phrases'][0][key]='Lambu.' if key!='end' else -1
        try:list(inspect(bad))
        except ValueError:pass
        else:raise AssertionError(key)
Path('analyses.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
# Replay the exported reply in each archived context.
os.chdir(Path(__file__).resolve().parents[3])
for title,scene in corpus().items():
    for reply in json.loads((Path(__file__).resolve().parent/'examples/final8-Short and long z.json').read_text())['phrases']:
        if scene[-1][1]!=reply['text']:continue
        d=Dialogue()
        for who,t in scene[:-1]:d.turn(who,t)
        print(title, d.turn('B',reply['text'])['event'])

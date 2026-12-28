from pathlib import Path
import sys,os,json
os.chdir(Path(__file__).resolve().parents[1])
sys.path.insert(0,str(Path.cwd()))
from plan import plan
from language import LEXICON
from embed import conversation
from cadence import connected
import csv
v=json.loads((Path(sys.argv[1] if len(sys.argv)>1 else 'tts/assets')/'tokenizer.json').read_text())['model']['vocab']
def check(items):
 for n,t in enumerate(items,1):
    for clear in [False,True]:
        try:
            for x in plan(t,clear):
                assert all(c in v for c in x['model']),x
                assert all(x['model'][i-1]=='z' for i in x['hold'])
                if not x['cues']:assert x['ipa']==connected(x['text'],clear=clear).removesuffix(' '+x['text'][-1]) if x['text'][-1] in '.?†‽…!,' else x['ipa']==connected(x['text'],clear=clear)
        except Exception as e:
            print('Failure',t,str(e)[:120]);raise
 print(n,'readings in both registers')
check(LEXICON)
check(t for scene in conversation()[0].values() for s,t in scene)
check(r['spelling'] for r in csv.DictReader(open('pair-readings.tsv'),delimiter='\t'))

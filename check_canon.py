"""Check the repository edition and the new compound in a clean checkout."""
from pathlib import Path
import csv, hashlib, re
from language import HANDS, render_lines, use_hand
from hands import STROKES
from native import decode
from speech import Dialogue
from cadence import connected

def main():
    with open('lexicon.tsv',encoding='utf-8') as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    assert len(rows)==len({row['form'] for row in rows})==1900
    assert len(STROKES)==48 and len(HANDS)==3
    for hand in HANDS:
        use_hand(hand)
        svg=render_lines(['Sel+seya'],'Selseya')
        if hand=='manuscript':
            assert svg==Path('script/selseya.svg').read_text()
        blind=re.sub(r' (?:aria-label|data-sign|class)="[^"]*"','',svg)
        assert decode(blind)==(hand,'sel+seya')
    assert connected('Sel+seya')=='ˌsɛl·ˈsɛja'
    event=Dialogue().turn('A','Mi{H02:L} halu sel+seya{H02:R}.')['event']
    assert event['source']=='A' and event['relation']=='halu'
    assert event['target']=={'head':'seya','modifiers':[('compound','sel')]}
    with open('evidence/svg-register.tsv',encoding='utf-8') as f:
        records=list(csv.DictReader(f,delimiter='\t'))
    assert len(records)==19
    for row in records:
        assert hashlib.sha256((Path('evidence')/row['filename']).read_bytes()).hexdigest()==row['sha256']
    for file in ('README.md','CANON.md'):
        for link in re.findall(r'\]\(([^)]+)\)',Path(file).read_text()):
            assert Path(link).exists(),link
    print('Verified 1,900 entries, 48 signs, three hands, the name, 19 historic drawings and reference links.')

if __name__=='__main__':
    main()

"""Comparative readings for the reconstructed river varieties."""
import csv
from pathlib import Path
from language import segment, SIGN_SOUNDS, VOWELS, LEXICON, pronunciation
from readings import regional

# Early written forms. The table covers the inherited stratum only.
ETYMA = {
 'tewi':'tew','kuli':'kul','namu':'nam','syeni':'shen','zemi':'zem',
 'syelu':'shel','kadu':'kad','nethi':'neth','melu':'mel','seli':'sel',
 'maru':'mar','peshu':'pesh',
 'kori':'kor','yeli':'yel','thomu':'thom','hiri':'hir',
 'nolu':'nol','syami':'sham','zeni':'zen','kweshu':'wesh','ramu':'ram',
 'sanu':'san','doli':'dol','lumi':'lum','tharu':'thar',
 'syali':'shal','noru':'nor','gari':'gar','zani':'zan','keni':'ken',
 'basi':'bas','masu':'mas','nari':'nar','leri':'ler',
 'tesu':'tes','damu':'dam','suli':'sul','reku':'rek','pori':'por',
 'seri':'ser','duni':'dun','sumi':'sum','kwuni':'wun','yori':'yor',
 'moru':'mor','rini':'rin','kani':'kan','teni':'ten','padi':'pad',
 'kuni':'kun','dari':'dar','tani':'tan','gudi':'gud','siri':'sir'
}


def change(proto):
    """Apply the sound shifts to one inherited stem before later rederivation."""
    tokens = segment(proto)
    if tokens[0:2] == ['s','y']:
        tokens[:2] = ['sh']
    if tokens[0:2] == ['k','w']:
        tokens[:2] = ['w']
    intermediate = ''.join(tokens)
    nuclei = sum(SIGN_SOUNDS.get(s,s) in VOWELS for s in tokens)
    if nuclei >= 2 and tokens[-1] in ('i','u') and tokens[-2] in (
            'n','l','m','r','s','sh','th','w','k','d','g','t'):
        tokens.pop()
    return intermediate, ''.join(tokens)


def comparisons():
    for early, outcome in ETYMA.items():
        proto = early
        middle, modern = change(proto)
        if modern != outcome:
            raise ValueError((proto, modern, outcome))
        yield (proto,middle,modern,LEXICON[modern]['gloss'],pronunciation(modern),
               regional(modern,'upland'))


if __name__=='__main__':
    with Path(__file__).with_name('sound-history.tsv').open('w') as f:
        writer=csv.writer(f,delimiter='\t')
        writer.writerow(['old','after onset mergers','landing spelling','sense','court','upland'])
        writer.writerows(comparisons())

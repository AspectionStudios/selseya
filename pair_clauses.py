"""Apply each host and partner to an ordinary predicate and compare event identity."""
from language import *
from pairing import LETTERS as ALPH
from speech import Dialogue
from trajectory import point
from cadence import connected
from voice import chant
from native_test import recover
def run():
    n=0
    for a,letter in ALPH.items():
        w=next(w for w,r in LEXICON.items() if r['class']=='V' and letter in segment(w) and r['frame'] in ('transitive','intransitive') and r['provenance']!='attested' and w not in ('we','pu','mirem','tori','rimu'))
        seat=segment(w).index(letter)+1
        suffix=' shen{H02:R}.' if LEXICON[w]['frame']=='transitive' else '.'
        clause='Mi{H02:L} '+w
        reference=Dialogue().turn('A',clause+suffix)['event']
        for b in ALPH:
            for d in [*POSITIONS,*PATHS,'O']:
                line=clause+'{'+b+':'+d+('@'+str(seat) if seat>1 else '')+'}'+suffix
                r=Dialogue().turn('A',line)
                assert r['event']==reference and r['perspective']['position']==point('C' if d=='O' else d),(line,r)
                assert connected(line) and chant(line)
                n+=1
        print(a,letter,w,seat,n)
    print(n,'sentences checked for viewpoint, event identity, connected and expanded speech')
if __name__=='__main__':run()

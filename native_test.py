from language import *
from native import decode
from embed import conversation
import re
def recover(line,hand):
    svg=render_lines([line],'test',2480)
    blind=re.sub(r' (?:aria-label|data-sign|class)="[^"]*"','',svg)
    h,out=decode(blind)
    assert h==hand
    assert re.sub(r' (?:aria-label|data-sign|class)="[^"]*"','',render_lines([out],'test',2480))==blind,(line,out)
    return out
def run():
    n=0
    cases=conversation()[0]
    for hand in HANDS:
        use_hand(hand)
        for word in LEXICON:
            assert recover(word,hand)==word
        for turns in cases.values():
            for who,line in turns:
                out=recover(line,hand)
                assert read_line(out)==read_line(line),(line,out)
                n+=1
        for sign,(places,_) in FUSION.items():
            for d in list(places)+[p for p,v in PATHS.items() if v in places]:
                for k in range(1,5):
                    w='melu{'+sign+':'+d+('@'+str(k) if k>1 else '')+'}'
                    assert recover(w,hand)==w
        for t in ['Mi{H02:L} melu shen+sel{H02:R}.','Thiel{U02:UL} mi{H02:L} melu shen{H02:R}.','Mi{H02:L} rimu~outU&outD~in, da ti{H02:L} ken.']:
            assert recover(t,hand).lower()==t.lower()
    print(len(LEXICON),'lexemes in three hands,',n,'whole turns, all docks, paths, compound and clause joins recovered from grouped outlines after label removal.')
if __name__=='__main__':run()

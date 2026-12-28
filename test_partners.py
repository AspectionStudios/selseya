"""Check a possible exchange for each private card pair, including rejected guesses."""
from language import HANDS,use_hand
from speech import Dialogue
from native_test import recover
rounds=[('A','nar',['kora','koram','taran'],['taran','seluk','weshin'],'taran'),
        ('B','melu',['shen','bana','mey'],['banir','mey'],'mey')]
def check():
    n=0
    for hand in HANDS:
        use_hand(hand)
        for first,verb,left,right,answer in rounds:
            assert set(left)&set(right)=={answer}
            second='B' if first=='A' else 'A'
            d=Dialogue()
            for obj in left:
                for sp,line in ((first,'Mi{H02:L} '+verb+' '+obj+'{H02:R}.'),(second,'Eya.' if obj in right else 'Eyo.')):
                    r=d.turn(sp,recover(line,hand))
                    assert r['event']==dict(source=sp,relation=verb,target=obj,frame=[]),r
                    assert bool(r['negative'])==(sp==second and obj!=answer)
                    n+=1
    print(n,'partner turns from unlabelled drawings passed including changes of speaker, verb and polarity')
if __name__=='__main__':check()
def interrupted():
    for hand in HANDS:
        use_hand(hand)
        for place in ('UR','UL','DL','DR'):
            d=Dialogue()
            for sp,line,subject in [('A','Mi{H02:L} melu{R21:UR} thena{H02:R}.','A'),('B','Mi{H02:L} nar{U02:UR} koram{H02:R}.','B'),('A','Ehi{R21:UR} yer.','thena'),('B','Ehi{U02:UR} thomim.','koram')]:
                r=d.turn(sp,recover(line.replace(':UR',':'+place),hand))
                assert r['event']['source']==subject
    print('12 interrupted exchanges across all four corners and three hands')
if __name__=='__main__': interrupted()

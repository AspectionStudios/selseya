"""Check pause placement and held z indices independently of model inference."""
from delivery import prepare, rebalance
from itertools import product
orbit='Waggamashami ettu hoyoyin thiel nekū mãt lous asnakazé lambu mazkad.'
reverse='Lambu mazkad asnakazé nekū mãt lous thiel ettu hoyoyin waggamashami.'
test=prepare(orbit)[0]
assert [test['s'][:k].count(' ')+1 for k in test['pauses']]==[4,8]
count=0
for name,mode,clear in product((orbit,reverse),('warm','bright','classic'),(True,False)):
    for n in range(1,11):
        line=' '.join(name[:-1].split()[:n])
        text='Ehi{U02:L} yer. '+line+' Ehi{U02:L} yer.'
        for g in prepare(text,delivery=mode,clear=clear):
            assert all(g['s'][h-1]=='z' for h in g['holds'])
            assert len(g['holds'])==sum(len(p['hold']) for p in g['parts'])
            assert all(g['s'][k-1:k+1]==', ' for k in g['pauses'])
            assert all(g['s'][b-1]=='.' for b in g['bounds'])
            assert len(g['s'])<=301
            if mode=='classic':assert not g['pauses']
        count+=1
f=[1,2,4,3,2,3,1]
rebalance('malˈi',1,5,f,2)
assert f==[1,2,3,3,2,4,1]
print(count,'phrase cases passed, syllable redistribution verified')

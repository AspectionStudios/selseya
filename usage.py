"""A valid dialogue context for every entry. These are syntax drills."""
from language import LEXICON,SACRED
from field import OPS
def example(w):
    row=LEXICON[w];kind=row['class']
    a='Mi{H02:L} ';b='Ti{H02:L} ';h='shen{H02:R}'
    if kind=='REF':
        short={'eha':'eha sum.','ehe':'ehe mi{H02:L} melu.','ehi':'ehi sul.','ehu':'ehu mi{H02:L} ler.','eho':'eho melu.','ohe':'ohe nar.','eya':'eya.','eyo':'eyo.','eyi':'eyi?'}[w]
        return [['A',a+'nar '+h+'.'],['B' if w!='eyi' else 'A',short[0].upper()+short[1:]]]
    if w in OPS:return [[ 'A', w.capitalize()+'.']]
    if kind in ('N','PRO'):
        if w in SACRED:return [['A',a+'relu en '+w+'†']]
        if kind=='PRO':line=w+'{H02:L} hal.'
        else:line=w+'{H02:L} hal.'
    elif kind=='V':
        if w=='pu':line=a+'pu sel{H02:R} ga ti.'
        elif w=='we':line=a+'we shen{H02:R}.'
        elif row['frame'].startswith('transitive'):line=a+w+' shay{H02:R}?'
        else:line='Rak{H02:L} '+w+'?'
    elif kind=='ADJ':line='Shay{H02:L} '+w+'?'
    elif kind=='ADV':line=a+'rimu '+w+'.'
    elif kind=='ADP':line=a+'rimu '+w+' res.'
    elif kind in ('NUM','DET'):line=a+'nar '+w+' hama{H02:R}.'
    elif kind=='COMP':line=a+'wal, sayi '+b.replace('Ti','ti')+'sul.'
    elif kind=='CONJ':line=a+'sul, '+w+' '+b.replace('Ti','ti')+'dun.'
    elif w in ('bai','wora','yoi','ori','tamu','rue','ne'):line=a+w+' sul.'
    elif w in ('tash','hiru','oren'):line=a+'nar '+h+' '+w+'.'
    elif w in ('mone','para','thiri'):line=b+'sul '+w+'?'
    elif w in ('nei','naye','senuy','teluye'):
        return {'nei':[['A',b+'sul?'],['B','Nei.']],
                'naye':[['A',a+'sul.'],['A','Naye mi{H02:L} dun.']],
                'senuy':[['A','Hoyoyin.'],['B','Senuy.']],
                'teluye':[['A','Nekū.'],['B','Teluye mi{H02:L} melu shen{H02:R}.']]}[w]
    else:line={
        'kemu':a+'nar kemu hama{H02:R}?','mon':b+'relu en mon?',
        'rak':'Rak{H02:L} sul?','shay':b+'nar shay{H02:R}?',
        'sai':'Mi sai shen{H02:L} sul.',
        'dai':'Mi{H02:L} laru dai ti.',
        'hei':'Shen{H02:L} hei ti{H02:R} nar sul.',
        'rei':'Shen{H02:L} rei ti{H02:L} nar sul.',
        'sui':a+'nar sui.','yawi':'Min{H02:L} wim yawi.'}[w]
    return [['A',line]]
if __name__=='__main__':
    from living import play
    import csv
    failed=[]
    with open('usage.tsv','w') as f:
        t=csv.writer(f,delimiter='\t')
        t.writerow(['word','class','context','literal reading','connected speech'])
        for w in LEXICON:
            ts=example(w)
            r=play(dict(turns=ts,hand='manuscript'))
            if 'error' in r:failed.append((w,r['error']));continue
            a=r['rows'][-1]
            t.writerow([w,LEXICON[w]['class'],' / '.join(' '.join(x) for x in ts),a['sense'],a['sound']])
    assert not failed,failed[:15]
    print(len(LEXICON),'entries exercised in conversation, pronounced and inscribed.')

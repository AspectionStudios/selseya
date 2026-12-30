"""Decimal place groups. An internal coefficient of one prevents adjacent powers coalescing."""
DIGITS='mu kan ten shal pad nem tos ker dal yon'.split()
NUM=set(DIGITS[1:]+['dez'])
def spell(n):
    if not isinstance(n,int) or n<0:raise ValueError('Expected a nonnegative count')
    if not n:return ['mu']
    result=[]
    for place,digit in reversed(list(enumerate(str(n)[::-1]))):
        d=int(digit)
        if not d:continue
        if d!=1 or result or not place:result.append(DIGITS[d])
        result.extend(['dez']*place)
    return result
def value(tokens):
    if tokens==['mu']:return 0
    n=0;prev=len(tokens)+1;i=0
    while i<len(tokens):
        if tokens[i] not in NUM:raise ValueError('Expected numeral')
        coefficient=1
        if tokens[i]!='dez':
            coefficient=DIGITS.index(tokens[i]);i+=1
        start=i
        while i<len(tokens) and tokens[i]=='dez':i+=1
        power=i-start
        if power>=prev:raise ValueError('Counts descend by place')
        prev=power
        n+=coefficient*10**power
    if not n:raise ValueError('Empty tally')
    return n
def collapse(fields):
    out=[];i=0
    while i<len(fields):
        start=i
        while i<len(fields) and fields[i][0] in NUM and fields[i][1] is None:i+=1
        if start==i:
            out.append(fields[i]);i+=1
        else:
            forms=[w[0] for w in fields[start:i]]
            value(forms)
            out.append((' '.join(forms),None,None))
    return out

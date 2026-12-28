from pathlib import Path
import csv,io
path=Path('lexicon.tsv')
raw=path.read_bytes().splitlines(keepends=True)
base=b''.join(raw[:1201])
have={r[0]:r for r in list(csv.reader(base.decode().splitlines(),delimiter='\t'))[1:]}
new=[]
for l in Path('voices-source.txt').read_text().splitlines():
    if l.startswith('#'):domain=l[2:]
    elif ' ' not in l:kind=l
    else:
        k,g=l.split(' ',1)
        new.append([k,'V' if kind=='I' else kind,g,{'V':'transitive','I':'intransitive'}.get(kind,''),domain,''])
for l in Path('local-forms.tsv').read_text().splitlines():
    if l.startswith('#'):continue
    k,*other=l.split()
    for a,x in enumerate(other):
        if x not in have and len(other)==2:new.append([x,'N',have[k][2],'','Heights' if a==0 else 'Delta',''])
        elif len(other)==3 and x in have:raise ValueError(x)
dups=[]
for row in new:
    if row[0] in have:dups.append((row[0],have[row[0]][2]))
    have[row[0]]=row
assert not dups and len(new)==400,(dups,len(new))
s=io.StringIO()
csv.writer(s,delimiter='\t',lineterminator='\n').writerows(new)
out=base+s.getvalue().encode()+b''.join(raw[1601:])
if len(raw)>1201 and b''.join(raw)!=out:
    raise ValueError('The vocabulary has been edited. Compare the generated rows before merging.')
path.write_bytes(out)

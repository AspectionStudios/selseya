from language import *
from ellipsis import FORMS
from varieties import BASE,ANALYSIS
import io
path=Path('lexicon.tsv')
old=path.read_bytes()
raw=b''.join(old.splitlines(keepends=True)[:1601])
names=set(r[0] for r in csv.reader(raw.decode().splitlines(),delimiter='\t'))|set(ANALYSIS)|{'nai'}
new=[]
for line in Path('tide-words.txt').read_text().splitlines():
    if line.startswith('#'):domain=line[2:]
    elif ' ' not in line:kind=line
    else:
        k,g=line.split(' ',1)
        new.append([k,'V' if kind=='I' else kind,g,{'I':'intransitive','V':'transitive'}.get(kind,''),domain,''])
for k,v in FORMS.items():new.append([k,'REF',v,'uses a surviving assertion','Shared reference',''])
for r in new:
    assert r[0] not in names,r[0]
    names.add(r[0]);pronunciation(r[0])
assert len(new)==300
s=io.StringIO()
csv.writer(s,delimiter='\t',lineterminator='\n').writerows(new)
data=raw+s.getvalue().encode()
if data!=old and old!=raw:raise ValueError('Compare and merge edits before rebuilding')
path.write_bytes(data)

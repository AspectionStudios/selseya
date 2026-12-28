"""Reading a complete dialogue, including deixis, speech variety and obligations."""
from pathlib import Path
import re
import csv
import json
from speech import Dialogue
from language import tokenize, LEXICON, render_lines
from readings import regional
from cadence import connected

UPLAND = {'kora':'kowa', 'pesh':'pes', 'rama':'lama', 'bana':'ama',
          'mey':'me', 'sali':'saliyu', 'hama':'amahe', 'neru':'neleu',
          'wolo':'wolon', 'kadu':'kalun', 'shalu':'salun', 'tew':'to'}
# These are local lexical substitutions, so preserve the participant attachment.
def local(line):
    output = []
    for token in tokenize(line):
        base, brace, tail = token.partition('{')
        keys = base.lower().split('+')
        if any(k in UPLAND for k in keys):
            base = '+'.join(UPLAND.get(k,k) for k in keys)
        output.append(base+brace+tail)
    return re.sub(r' ([,.?!…†‽])', r'\1', ' '.join(output))


def family(line):
    phrase = local(line)
    return dict(inscription=phrase, reading=regional(phrase,'upland'))


def performed(line):
    words = tokenize(line)
    if len(words) > 1 and words[0].lower() in ('waggamashami','hoyoyin','ettu'):
        return regional(line,'court')
    return connected(line)


def bell():
    state = Dialogue()
    with (Path(__file__).parent/'manuscript/bell.tsv').open() as f:
        for i,(chapter,speaker,line,english) in enumerate(csv.reader(f,delimiter='\t'),1):
            meaning = state.turn(speaker,line)
            yield dict(number=i,chapter=chapter,speaker=speaker,text=line,translation=english,
                       reading=performed(line),local=family(line),analysis=meaning)


if __name__ == '__main__':
    complete = list(bell())
    Path(__file__).with_name('manuscript').joinpath('bell.json').write_text(
        json.dumps(complete,ensure_ascii=False,indent=2))

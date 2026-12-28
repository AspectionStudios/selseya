"""Generate the comparative record and run the new controlled tests."""
import csv
import itertools
import json
from pathlib import Path
from cadence import predict, connected
from speech import Dialogue, READINGS
from language import LEXICON, read_line, render_lines

base = Path(__file__).resolve().parent


def scenes():
    with (base / 'scenes.tsv').open() as source:
        return list(csv.reader(source, delimiter='\t'))


def trials():
    dialogue = Dialogue()
    results = []
    previous = ''
    for scene, speaker, line, translation, note in scenes():
        if scene != previous:
            previous = scene
            dialogue = Dialogue()
        result = dialogue.turn(speaker, line)
        results.append(dict(scene=scene, speaker=speaker, text=line, translation=translation,
                            note=note, citation=read_line(line), connected=connected(line), result=result))
        render_lines([line],scene)
    assert results[3]['result']['event']['source'] == 'B'
    assert results[5]['result']['event']['target'] == 'shalu'
    assert results[5]['result']['event']['adjuncts'] == {'en':'rama'}
    assert results[8]['result']['evidence'] == 'tash'
    assert results[14]['result']['event']['target'] == {'modifiers':['ten'],'head':'hama'}
    assert results[17]['result']['force']=='directive' and results[17]['result']['negative']
    assert results[32]['result']['ground'] == 'orbit evoked by A'
    assert results[33]['result']['value']['event']['target'] == 'A'
    assert results[35]['result']['event']['relation'] == results[36]['result']['event']['relation']
    assert results[35]['result']['perspective']['position'] != results[36]['result']['perspective']['position']
    assert connected('mi ash') == 'ˈmɪj ˈaʃ'
    assert connected('mi. ash') == 'ˈmɪ . ˈaʃ'
    assert connected('lu en res').startswith('ˈluw ɛn')
    assert connected('en res') != read_line('en res')
    assert connected('shen kul') == 'ˈʃɛŋ ˈkul'
    cases = 0
    for verb, row in LEXICON.items():
        if not row['frame'].startswith('transitive'):
            continue
        for order in itertools.permutations(['mi{H02:L}',verb,'ti{H02:R}']):
            state = Dialogue().turn('B',' '.join(order))
            assert state['event'] == {'source':'B','target':'A','relation':verb,'frame':[]}
            cases += 1
    for question, wrong, right, slot in [
        ('Rak{H02:L} nar ti{H02:R}?','Na{H02:R}.','Mi{H02:L}.','source'),
        ('Ti{H02:L} nar rak{H02:R}?','Na{H02:L}.','Mi{H02:R}.','target')]:
        d = Dialogue()
        d.turn('A',question)
        try:
            d.turn('B',wrong)
        except ValueError:
            pass
        else:
            raise AssertionError(wrong)
        assert len(d.history)==1 and d.turn('B',right)['event'][slot]=='B'
    return results, cases


# Transcribed anchor positions, excluding the eight-word inferred anchor
# and trials where the speaker gave grouping only. Indices count from one.
observations = {
    'ABC':[2], 'ABCD':[2], 'ABCDE':[3], 'ABCDEF':[3], 'ABCDEFG':[3,4],
    'ABCDEFGHI':[2,3], 'ABCDEFGHIJ':[2,3], 'original':[8,10],
    'omit mazkad':[1], 'omit asnakazé':[1,9], 'omit both':[1],
}


def compare():
    with (base/'evidence/syntax-contacts.tsv').open() as f:
        rows = list(csv.DictReader(f,delimiter='\t'))
    table = []
    for row in rows:
        case = row['case']
        line = row['reading order']
        if case in observations:
            expected = observations[case]
        elif line == 'waggamashami asnakazé mazkad':
            expected = [2,3]
        else:
            continue
        predicted = predict(line,boundary=False)['positions']
        counts = [int(n) for n in row['contacts'].split()]
        peak = [i for i,n in enumerate(counts,1) if n == max(counts)]
        table.append([line,expected,predicted,peak,predict(line)['positions']])
    return table


if __name__ == '__main__':
    results, cases = trials()
    table = compare()
    print(len(results),'turns and',cases,'transitive permutations passed')
    print(len(table),'comparisons with',sum(r[1]==r[2] for r in table),'model matches and',
          sum(r[1]==r[3] for r in table),'peak matches')
    print(sum(r[1]==r[4] for r in table),'revised descriptive matches')
    assert predict('lambu mazkad asnakazé nekū mãt lous thiel ettu')['positions'] == [3,4]
    with (base/'anchor-comparison.tsv').open('w') as f:
        writer=csv.writer(f,delimiter='\t')
        writer.writerow(['sequence','source positions','construction prediction','highest count','revised model'])
        writer.writerows(table)
    (base/'scene-readings.json').write_text(json.dumps(results, ensure_ascii=False, indent=2))

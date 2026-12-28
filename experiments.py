#!/usr/bin/env python3
"""Reproducible contrast, evidence, and integration checks for the edition."""

import csv
import hashlib
import itertools
import re
from pathlib import Path
from xml.etree import ElementTree

import discourse
import language

ROOT = Path(__file__).resolve().parent
checks = []


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    checks.append(name)


def rows(file):
    with (ROOT / file).open(encoding='utf-8') as source:
        return list(csv.DictReader(source, delimiter='\t'))


def parse_svg(text):
    return ElementTree.fromstring(text)


source = ROOT / 'evidence/transcript.txt'
raw = source.read_bytes() if source.exists() else None
svg_rows = rows('evidence/svg-register.tsv')
check('19 diplomatic SVG records', len(svg_rows) == 19)
if raw is None:
    print('Private transcript absent. Checking every drawing against its archived digest.')
    for row in svg_rows:
        drawing=(ROOT/'evidence'/row['filename']).read_bytes()
        check(row['filename'],hashlib.sha256(drawing).hexdigest()==row['sha256'])
        parse_svg(drawing.decode())
else:
    check('SVG count in original',len(re.findall(rb'<svg\b.*?</svg>',raw,re.S))==len(svg_rows))
    for row, element in zip(svg_rows, re.finditer(rb'<svg\b.*?</svg>', raw, re.S)):
        path = (ROOT / 'evidence' / row['filename'])
        check(f'{path.name} exact extraction', path.read_bytes() == element[0]
              and hashlib.sha256(element[0]).hexdigest() == row['sha256']
              and raw.count(b'\n', 0, element.start()) + 1 == int(row['source_line']))
        parse_svg(element[0].decode())
    
check('68 phonological records', len(rows('evidence/phonology.tsv')) == 68)
check('33 graphemic stimuli and variants', len(rows('evidence/graphemics.tsv')) == 33)
check('24 original and continuation contact records', len(rows('evidence/syntax-contacts.tsv')) == 24)
lexicon = rows('lexicon.tsv')
check('1900 lexical entries with unique spellings and complete fields',
      len(lexicon) == len({row['form'] for row in lexicon}) == 1900
      and all(None not in row and None not in row.values() for row in lexicon))
for row in lexicon:
    if row["class"] != "CLIT":
        check(f'{row["form"]} has a valid reference reading', bool(language.pronunciation(row['form'])))
for row in rows('evidence/phonology.tsv')[:10]:
    check(f'{row["item"]} retains exact opening reading',
          language.pronunciation(row['item']) == row['creator_reading'])

check('48 distinct native contours',
      len(set(language.CONTOURS.values())) == len(language.CONTOURS) == 48
      and language.CONTOURS.keys() == language.DOCKS.keys())
parsed_sheet = parse_svg(language.alphabet())
check('all signs emitted into reference sheet',
      len({e.get('data-sign') for e in parsed_sheet.iter() if e.get('data-sign')}) == 48)
individual_signs = sorted((ROOT / 'script/glyphs').glob('*.svg'))
check('all 48 individual transparent glyph files reproduce from their contours',
      len(individual_signs) == 48 and all(
          path.read_text() == language.svg_document(
              language.glyph(path.stem, 10, 10), 120, 120, path.stem, background=False)
          for path in individual_signs))
routes = ('UR', 'R>U', 'U>R')
check('direct and sequential diagonal pronunciations differ on Ma',
      len({language.pronunciation(f'ma{{U02:{route}}}') for route in routes}) == 3)
def junction(route):
    graph = parse_svg(language.render_lines([f'ma{{U02:{route}}}'], 'path'))
    return next(node.get('d') for node in graph.iter() if node.get('stroke-width') == '3.8')


check('direct and sequential diagonal geometry differs independently of metadata',
      len({junction(route) for route in routes}) == 3)
for sign, (destinations, _) in language.FUSION.items():
    for destination in destinations:
        for letter in language.ROOT_LETTERS:
            token = f'a{letter}-a{{{sign}:{destination}@2}}'
            check(f'{sign} {destination} on {letter} admissible and drawable',
                  bool(language.pronunciation(token))
                  and parse_svg(language.render_lines([token], sign)) is not None)
for invalid in ('ma{H01:U}', 'ma{V02:R}', 'S01{C01:C}', 'ma{U02:R@3}', 'ma{U02:R>L}',
                'ma{U02:RR}', 'qa', 'mr'):
    try:
        language.pronunciation(invalid)
    except ValueError:
        check(f'{invalid} rejected', True)
    else:
        check(f'{invalid} rejected', False)
check('central C01 reflex is bilateral',
      language.pronunciation('ma{C01:C}').replace('ˈ', '') == 'kəmaka')
check('central C02 reflex is bilateral and distinct',
      language.pronunciation('ma{C02:C}').replace('ˈ', '') == 'məmama')
check('across-word nasal assimilates within a phrase',
      language.read_line('shen kul').replace('ˈ', '') == 'ʃɛŋ kul')
check('across-word nasal assimilation stops at force mark',
      language.read_line('shen. kul').replace('ˈ', '') == 'ʃɛn . kul')
check('across-word nasal assimilation stops at line reset',
      language.read_line('shen\nkul').replace('ˈ', '') == 'ʃɛn\nkul')
rtl = parse_svg(language.render_lines(['ma ne'], 'rtl'))
positions = {
    node.get('aria-label'): [int(re.search(r'translate\((\d+)', child.get('transform'))[1])
                             for child in node if child.get('transform')]
    for node in rtl.iter() if node.get('aria-label')
}
check('native reading progresses right to left in both words and cells',
      positions['ma'][0] > positions['ma'][1] > positions['ne'][0] > positions['ne'][1])

view = discourse.View('the tree fell')
left = discourse.fuse_view(view, 'H01', 'L')
right = discourse.fuse_view(view, 'H01', 'R')
check('mirrored horizontal views retain one assertion',
      left.position == (-1, 0) and right.position == (1, 0)
      and left.proposition == right.proposition == view.proposition)
check('overlay and intersection both reach the origin',
      discourse.fuse_view(left, 'C01', 'C').position ==
      discourse.fuse_view(right, 'C02', 'C').position == (0, 0))
order = [discourse.fuse_view(view, 'U02', route) for route in routes]
check('same coordinate keeps three scope histories',
      len({result.position for result in order}) == 1 and len(set(order)) == 3)

def read(*words):
    state = discourse.Conversation()
    for word in words:
        state.step(word)
    return state

original = read('waggamashami', 'ettu', 'hoyoyin', 'thiel', 'nekū', 'mãt',
                'lous', 'asnakazé', 'lambu', 'mazkad')
check('original ends the orbit and recovers the historical record',
      original.active_orbit is None and original.purpose.grounding == original.history[0])
check('original purpose remains open and action-oriented',
      original.purpose.open and original.purpose.operations == ('narrow', 'action'))
check('reversal narrows an action-oriented purpose rather than the other way around',
      read('nekū', 'lous', 'mãt').purpose.operations == ('action', 'narrow'))
check('doubling Nekū bounds the open value',
      read('nekū', 'nekū').purpose.open and read('nekū', 'nekū').purpose.operations == ('bound',))
open_purpose = read('nekū')
open_purpose.step('ke', action='remember someone')
check('an overt purpose names the action and closes the slot',
      not open_purpose.purpose.open and open_purpose.purpose.value == 'remember someone')
check('implicit dependencies work without overt antecedents',
      read('mãt').purpose.operations == ('implied', 'narrow')
      and read('mazkad').outward_acknowledgment == 'implicit')
check('preduction across Thiel with an implicit antecedent',
      read('hoyoyin', 'asnakazé', 'thiel', 'nekū').purpose.grounding == discourse.Record(
          'earlier experience', explicit=False))
for words, force in [
    (('waggamashami', 'ettu', 'hoyoyin'), 'experiential acknowledgment'),
    (('waggamashami', 'hoyoyin'), 'greeting'),
    (('hoyoyin', 'ettu', 'waggamashami'), 'identity question'),
    (('hoyoyin', 'waggamashami'), 'shared acknowledgment'),
]:
    check(f'force contrast: {" ".join(words)}', read(*words).force == force)

contact = {row['reading order']: row for row in rows('evidence/syntax-contacts.tsv')}
tokens = ('waggamashami', 'asnakazé', 'mazkad')
check('all six measured permutations support the middle contact reading',
      all(contact[' '.join(p)]['contacts'].split()[1] == '3' for p in itertools.permutations(tokens)))
check('a contact threshold cannot recover the nine-word anchors',
      contact['lambu mazkad asnakazé nekū mãt lous thiel ettu hoyoyin']['contacts'].split().count('3') == 4)
check('contact data preserve the missing outside values',
      sum('?' in contact[' '.join(p)]['contacts'] for p in itertools.permutations(tokens)) == 3)

lines = (ROOT / 'manuscript/passage.txt').read_text().splitlines()
for line in lines:
    for token in language.tokenize(line):
        if token not in language.PUNCTUATION:
            components, _, _ = language.split_word(token)
            check(f'manuscript vocabulary: {token}', components[0] in language.LEXICON)
check('passage has 13 lines and a registered native title', len(lines) == 14)
glossed = (ROOT / 'manuscript/passage.md').read_text()
glossed_lines = [match[1] for match in re.finditer(
    r'^\| (?:Title|\d+) \| \*\*(.*?)\*\* \|', glossed, re.M)]
check('the written manuscript and the annotated edition have the same text',
      glossed_lines == lines)
exp_svg = language.render_lines(lines, 'passage', max_width=2800)
check('all three manuscript fusion types survive composition',
      all(f'data-sign="{sign}"' in exp_svg for sign in ('C01', 'V01', 'U02')))
parse_svg(exp_svg)
check('the saved native manuscript is reproducible from the text',
      (ROOT / 'manuscript/passage.svg').read_text() == exp_svg)


from speech import Dialogue

reader = Dialogue()
for line in (ROOT / 'conversations.txt').read_text().splitlines():
    speaker, clause = line.split(maxsplit=1)
    reader.turn(speaker, clause)
turns = [entry[2] for entry in reader.history]
check('listener becomes speaker without changing the person', turns[2]['event'] == turns[3]['event'])
check('denial recalls question event', turns[5]['negative'] and turns[5]['event'] == turns[4]['event'])
check('explicit answer to a recalled question', turns[8]['recalled'] == turns[7]['event'] == turns[8]['event'])
check('unknown door opener', turns[9]['unknown'] == 'source')
check('prospective recall across a transition', turns[-2]['ground'] == 'orbit evoked by A' and turns[-2]['scope'] == 'prospective')
check('named purpose identifies listener', turns[-1]['value']['event']['target'] == 'B')
for index, line in enumerate(lines[1:], 1):
    reader.turn('B' if index == 11 else 'A', line)
check('opening recovers a stopped orbit', reader.history[-10][2]['ground'] == reader.record and not reader.active)
for predicate in ('ler','tes','melu','nar','por','ser','zek','mos'):
    example = ['mi{H02:L}', predicate, 'ti{H02:R}']
    comparisons = [reader.turn('A', ' '.join(order)) for order in itertools.permutations(example)]
    check(f'{predicate} preserves roles in six orders', all(
        r['event'] == dict(source='A', target='B', relation=predicate, frame=[]) for r in comparisons))
    check(f'{predicate} changes the close pair',len({tuple(r['group']) for r in comparisons}) == 6)
    reverse = reader.turn('A', f'mi{{H02:R}} {predicate} ti{{H02:L}}')
    check(f'{predicate} changes direction when the signs move', reverse['event']['source']=='B' and reverse['event']['target']=='A')
    for route in ('L','R','UR','U>R','R>U','C'):
        variant = reader.turn('A',f'mi{{H02:L}} {predicate}{{U02:{route}}} ti{{H02:R}}')
        check(f'{predicate} {route} preserves event', variant['event']==comparisons[0]['event'])
participants = [w for w,r in language.LEXICON.items()
                if r['class'] in ('N','PRO','WH') and w not in language.SACRED]
for side in 'LR':
    forms = [language.pronunciation(f'{w}{{H02:{side}}}') for w in participants]
    check(f'distinct participant readings on side {side}',len(set(forms))==len(forms))
for line in ('Mi{H02:L} ler.', 'Ti{H02:L} tes mi{H02:L}.', 'Ti{H02:L} sah shel{H02:R}.',
             'Mi se shel-ki tes-da.', 'Mi{H02:L} ettu.', 'Mi{H02:L} ne ne sah.'):
    try:
        Dialogue().turn('A',line)
    except ValueError:
        check(f'rejected {line}',True)
    else:
        raise AssertionError(line)


for sequence, recorded in contact.items():
    result = Dialogue().turn('A', sequence)
    evidence = result.get('reading', result)
    check('preserve ' + sequence, evidence['contacts'] == [
        int(n) if n != '?' else None for n in recorded['contacts'].split()])
check('observer beyond the circle', Dialogue().turn('A', 'mazkad '*7)['effect']=='observe from outside the circle')
check('unrecorded stages stay open', Dialogue().turn('A','mazkad '*4)['effect'] is None)
check('framing focuses the inner word', Dialogue().turn('A','lambu mazkad lambu')['focus']=='mazkad')
print(f'{len(checks)} checks passed.')

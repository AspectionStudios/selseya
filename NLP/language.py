#!/usr/bin/env python3
"""Horrifying Sorrys editorial spelling, pronunciation and SVG compositor."""
import argparse
import csv
import html
from hands import HANDS, design
import re
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ROOT_LETTERS = (
    'p b t d k g s z sh th h y a e i ee m n l r w uh o u'
).split()
ROOT_SIGNS = {letter: f'R{i:02}' for i, letter in enumerate(ROOT_LETTERS, 1)}
SIGN_SOUNDS = {
    'sh': 'ʃ', 'th': 'θ', 'y': 'j', 'e': 'ɛ', 'i': 'ɪ',
    'ee': 'i', 'uh': 'ə', 'ã': 'a', 'ū': 'u', 'é': 'ɛ', 'â': 'a',
}
HISTORICAL = {'ã': ('a', 'HST1'), 'ū': ('u', 'HST2'),
              'é': ('e', 'HST3'), 'â': ('a', 'HST4')}
SACRED = {'S01': 'nethara', 'S02': 'marrena'}
AXES = {'L': (-1, 0), 'R': (1, 0), 'U': (0, -1), 'D': (0, 1)}
DIAGONALS = {'UL': (-1, -1), 'UR': (1, -1), 'DL': (-1, 1), 'DR': (1, 1)}
POSITIONS = AXES | DIAGONALS | {'C': (0, 0)}
PATHS = {f'{vertical}>{horizontal}': vertical + horizontal
         for vertical in 'UD' for horizontal in 'LR'}
PATHS.update({f'{horizontal}>{vertical}': vertical + horizontal
              for vertical in 'UD' for horizontal in 'LR'})
FUSION = {
    'H01': (set('LR'), 'z'), 'H02': (set('LR'), 'l'), 'H03': (set('LR'), 'ʃ'),
    'V01': (set('UD'), 'k'), 'V02': (set('UD'), 'n'), 'V03': (set('UD'), 'h'),
    'Q01': (set(DIAGONALS), 't'), 'Q02': (set(DIAGONALS), 'w'),
    'U01': (set(AXES), 's'), 'U02': (set(POSITIONS), 'z'),
    'C01': ({'C'}, 'k'), 'C02': ({'C'}, 'm'),
}
PUNCTUATION = {'.': 'F01', '?': 'F05', '!': 'F04',
               '‽': 'F02', '…': 'F03', '†': 'F06', ',': None}
VOWELS = set('aɛɪiəou')
VOWEL_MAP = {
    direction: dict(zip('aɛɪiəou', changed))
    for direction, changed in {
        'L': 'oɛiioou', 'R': 'aaɪiaao', 'U': 'ɛiiieuu', 'D': 'aəɪɪaoo',
    }.items()
}
# The upper central reflex uses /ɛ/ wherever the compact table uses an e.
VOWEL_MAP['U']['ə'] = 'ɛ'
LETTERS = re.compile(r'sh|th|ee|uh|[a-zãūéâ]')
TOKEN = re.compile(r'(?:S0[12]|[\wãūéâ]+)(?:[-=+][a-z]+)*(?:\{[^{}\s]+\})*(?:~[a-zA-Z>&]+)*|[.?!‽…†,]')
ATTACHMENT = re.compile(r'(H0[123]|V0[123]|Q0[12]|U0[12]|C0[12]|R(?:0[1-9]|1[0-9]|2[0-4])):(O|[LRUDC]{1,2}|[LRUD]>[LRUD])(?:@(\d+))?')
NO_ATTACHMENT = (None, None, None, None)


def dictionary():
    with (ROOT / 'lexicon.tsv').open(encoding='utf-8') as stream:
        return {row['form']: row for row in csv.DictReader(stream, delimiter='\t')}


LEXICON = dictionary()


def segment(form):
    result = LETTERS.findall(form)
    if ''.join(result) != form or any(
            letter not in ROOT_SIGNS and letter not in HISTORICAL for letter in result):
        raise ValueError(f'Unknown segment in {form!r}')
    return result


def tokenize(text):
    text = unicodedata.normalize('NFC', text)
    tokens = TOKEN.findall(text)
    if ''.join(tokens) != ''.join(text.split()):
        raise ValueError(f'Unrecognized notation in {text!r}')
    return tokens


def _single(word):
    base, opening, specification = word.partition('{')
    if '+' in base:
        modifier, head = base.lower().split('+',1)
        if (LEXICON.get(modifier,{}).get('class') not in ('N','V') or
                LEXICON.get(head,{}).get('class') != 'N' or '@' in specification):
            raise ValueError('Use a noun or verb plus a nominal head, with automatic docking')
        _, letters, attachment = split_word(head + opening + specification)
        prefix = segment(modifier)
        mark, route, destination, host = attachment
        if mark:
            attachment = mark, route, destination, host + len(prefix)
        return [head,modifier], prefix + letters, attachment
    pieces = re.split('[-=]', base if base.startswith('S0') else base.lower())
    roots = [piece for form in pieces for piece in
             ([form] if form in SACRED else segment(form))]
    if not roots or not (opening and specification.startswith('R')) and not any(
            SIGN_SOUNDS.get(part, part) in VOWELS or part in SACRED for part in roots):
        raise ValueError(f'A word needs a vowel nucleus: {word!r}')
    if not opening:
        return pieces, roots, NO_ATTACHMENT
    match = ATTACHMENT.fullmatch(specification.removesuffix('}'))
    if not match:
        raise ValueError(f'Invalid fusion specification in {word!r}')
    mark, route, host = match.groups()
    destination = PATHS.get(route, route)
    if mark.startswith('R'):
        if route=='O':destination='C'
        if destination not in POSITIONS:raise ValueError('Invalid position')
    elif destination not in FUSION[mark][0]:
        raise ValueError(f'{mark} cannot dock at {route}')
    index = int(host or 1) - 1
    if not 0 <= index < len(roots):
        raise ValueError(f'Host index out of range in {word!r}')
    if roots[index] in SACRED:
        raise ValueError('Sacred compounds have no productive attachment docks')
    return pieces, roots, (mark, route, destination, index)


def parse_word(word):
    """Return every operation in the order recoverable from its physical place."""
    if '~' in word:
        from trajectory import parse
        parse(word)
        word=word.split('~')[0]
    base,brace,rest=word.partition('{')
    if not brace:
        pieces,roots,_=_single(base)
        return pieces,roots,()
    specs=re.findall(r'\{[^{}]+\}',brace+rest)
    if ''.join(specs)!=brace+rest:raise ValueError('Malformed attachment')
    ops=[]
    for spec in specs:
        pieces,roots,op=_single(base+spec)
        ops.append(op)
    cells={(o[3],o[2]) for o in ops}
    if len(cells)!=len(ops):raise ValueError('Two marks cannot occupy the same dock')
    # At each host read the center, vertical, horizontal and corner signs.
    order=('C','U','D','L','R','UL','UR','DL','DR')
    ops.sort(key=lambda op:(op[3],order.index(op[2])))
    return pieces,roots,tuple(ops)

def split_word(word):
    """Legacy single role interface. Use parse_word for the entire inscription."""
    pieces,roots,ops=parse_word(word)
    return pieces,roots,next((a for a in ops if a[0]=='H02'),ops[0] if ops else NO_ATTACHMENT)

def route_release(vowel,route,previous):
    # When final vowels neutralize, retain the leading vertical movement.
    if '>' not in route or route[0] not in 'UD':return []
    a,b=route.split('>')
    if VOWEL_MAP[b][VOWEL_MAP[a][vowel]]!=VOWEL_MAP[a][VOWEL_MAP[b][vowel]]:return []
    consonant='j' if a=='U' else 'h'
    return (['ə'] if previous==consonant else [])+[consonant,'ə']

def unfold(sounds,ops):
    # Anchor each reflex to the underlying stem. Insertions never move later docks.
    if any(m.startswith('R') for m,*_ in ops):
        from pairing import speak
        return speak(sounds,ops)
    stem=list(sounds)
    vowels=[i for i,v in enumerate(stem) if v in VOWELS]
    before,after=[],[]
    for mark,route,dest,host in ops:
        pivot=min(vowels,key=lambda i:(abs(i-host),i<host))
        # Marks on the first cell retain the inherited edge pattern.
        if host==0 and len(ops)==1:return apply_fusion(stem,mark,route,dest)
        consonant=FUSION[mark][1]
        v=stem_before=stem[pivot]
        if dest=='C':
            before.extend([consonant,'ə'])
            after.extend([consonant,v])
        elif route in DIAGONALS:
            other=vowels[-1] if pivot!=vowels[-1] else vowels[0]
            stem[pivot]=VOWEL_MAP[route[0]][v]
            stem[other]=VOWEL_MAP[route[1]][stem[other]]
            before.extend(stem[max(0,pivot-1):pivot+1])
            after.extend([consonant,stem[other]])
        else:
            for step in route.replace('>',''):v=VOWEL_MAP[step][v]
            if mark!='H02':stem[pivot]=v
            target=before if dest in ('L','U') else after
            if mark=='H02' and dest=='R' and stem[-1]=='l':target.append('ə')
            target.extend(route_release(stem_before,route,(target or stem)[-1])+[consonant,v])
        # A later seat leaves a local release. Vowel seats copy the incoming
        # nucleus, consonant seats carry the consonant across the word.
        if host:
            release=[sounds[host]] if host in vowels else [sounds[host],v]
            (after if dest in ('U','L','C') else before).extend(release)
    if len(ops)>1:
        # The second arm returns the last changed vowel across the central seam.
        before.append(stem[vowels[-1]])
        after.insert(0,stem[vowels[0]])
    return before+stem+after

def underlying(pieces):
    segments = []
    for piece in pieces:
        segments.extend(SIGN_SOUNDS.get(char, char)
                        for char in segment(SACRED.get(piece, piece)))
    return segments


def apply_fusion(sounds, mark, route, destination):
    """Apply vowel operations in written path order, then realize a junction."""
    first = next(i for i, sound in enumerate(sounds) if sound in VOWELS)
    last = max(i for i, sound in enumerate(sounds) if sound in VOWELS)
    onset = FUSION[mark][1]
    if mark == 'H02':
        # Preserve lexical vowel contrasts on participants. Avoid merging final l
        # with the onset of the target echo in careful speech.
        echo = VOWEL_MAP[route][sounds[first]]
        if route == 'L':
            return [onset, echo, *sounds]
        bridge = ['ə'] if sounds[-1] == onset else []
        return [*sounds, *bridge, onset, echo]
    if destination == 'C':
        echo = sounds[first]
        return [onset, 'ə', *sounds, onset, echo]
    if route in DIAGONALS:
        sounds[first], sounds[last] = (VOWEL_MAP[route[0]][sounds[first]],
                                        VOWEL_MAP[route[1]][sounds[last]])
        return [*sounds[:first+1], *sounds, onset, sounds[last]]
    release=route_release(sounds[first],route,sounds[-1])
    for step in route.replace('>', ''):
        sounds[first] = VOWEL_MAP[step][sounds[first]]
    echo = sounds[first]
    if destination in ('L', 'U'):
        return [onset, echo, *sounds]
    return [*sounds, *release, onset, echo]


def surface(sounds,clear=False):
    expanded = []
    for sound in sounds:
        if not clear and expanded and sound == expanded[-1] and sound not in VOWELS:
            continue
        if expanded and expanded[-1] not in VOWELS and sound not in VOWELS:
            pair = expanded[-1] + sound
            if clear and (pair in {'np','nb','nm','nk','ng'} or expanded[-1]==sound):
                expanded.append('ə')
            elif pair in {'np', 'nb', 'nm'}:
                expanded[-1] = 'm'
            elif pair in {'nk', 'ng'}:
                expanded[-1] = 'ŋ'
            elif pair not in {'mp', 'mb', 'nt', 'nd', 'lt', 'ld', 'lk', 'rt', 'rk', 'rs'}:
                expanded.append('ə')
        expanded.append(sound)
    if expanded[0] not in VOWELS and expanded[1] not in VOWELS:
        expanded.insert(1, 'ə')
    if expanded[-1] in {'b', 'g', 'h', 'p', 'j', 'w', 'θ'}:
        expanded.append('ə')
    return expanded


def pronunciation(word, regular=False, clear=False):
    if '~' in word:
        from trajectory import sound
        return sound(word,regular,clear)
    pieces, _, ops = parse_word(word)
    if '+' in word:
        modifier, head = word.split('+',1)
        return pronunciation(modifier,regular).replace('ˈ','ˌ') + '·' + pronunciation(head,regular,clear)
    row = LEXICON.get(pieces[0])
    if not regular and not ops and len(pieces) == 1 and row and row['provenance'] == 'attested':
        from voice import expansion
        return expansion(pieces[0])[0]
    sounds = underlying(pieces)
    if clear and len(ops)==1 and ops[0][0]=='U02' and ops[0][3]==0:
        # Deliberate speech retains the stem. Use the ordinary z-root echo
        # pattern with greater duration on the grammatical consonant.
        from pairing import speak
        sounds=speak(sounds,[('R08',*ops[0][1:])],long_z=True)
    elif ops:
        sounds = unfold(sounds,ops)
    else:
        contractions = {'ã': ('a', 'ɛ', 'o', 'a'), 'ū': ('u', 's'),
                        'é': ('ɛ', 'j', 'ɛ'), 'â': ('a', 'h', 'a')}
        logical = [char for part in pieces for char in segment(SACRED.get(part, part))]
        sounds = [part for char, sound in zip(logical, sounds)
                  for part in contractions.get(char, (sound,))]
    output = surface(sounds,clear)
    nuclei = [i for i, sound in enumerate(output) if sound in VOWELS]
    stress = nuclei[-2] if len(nuclei) > 1 else nuclei[0]
    onset = stress - 1 if stress and output[stress - 1] not in VOWELS else stress
    output.insert(onset, 'ˈ')
    return ''.join(output)


def read_line(line, regular=False):
    if '\n' in line:
        return '\n'.join(read_line(row, regular) for row in line.splitlines())
    tokens = tokenize(line)
    result = []
    for i, token in enumerate(tokens):
        if token in PUNCTUATION:
            result.append(token)
            continue
        sound = pronunciation(token, regular)
        next_token = tokens[i+1] if i+1 < len(tokens) else ''
        if next_token and next_token not in PUNCTUATION and sound == sound.lower():
            next_start = pronunciation(next_token, regular).lstrip('ˈ')[:1]
            if sound.endswith('n') and next_start in {'p', 'b', 'm', 'k', 'g'}:
                sound = sound[:-1] + ('m' if next_start in {'p', 'b', 'm'} else 'ŋ')
        result.append(sound)
    return ' '.join(result)


CONTOURS, DOCKS = design('manuscript')


def use_hand(hand):
    global CONTOURS, DOCKS
    CONTOURS, DOCKS = design(hand)


OPPOSITE = {(x, y): key for key, (x, y) in POSITIONS.items()}


def glyph(sign, x, y, scale=1):
    strokes = ''.join(f'<path d="M{part}"/>' for part in CONTOURS[sign].split('M')[1:])
    return (f'<g transform="translate({x:g} {y:g}) scale({scale:g})" data-sign="{sign}" '
            f'fill="#261e19" stroke="none">{strokes}</g>')


def fused(sign, x, y, mark, route, destination, body=True):
    output = [glyph(sign, x, y)] if body else []
    dx, dy = POSITIONS[destination]
    if not dx and not dy:
        if mark.startswith('R'):
            from pairing import center
            return ''.join(output)+center(sign,x,y,mark,route)
        output.append(glyph(mark, x+8, y+8, .84))
        return ''.join(output)
    cx, cy = x+50+dx*64, y+50+dy*59
    mark_x, mark_y = cx-21, cy-21
    output.append(glyph(mark, mark_x, mark_y, .42))
    local_x, local_y = DOCKS[sign][destination]
    remote_x, remote_y = DOCKS[mark][OPPOSITE[-dx, -dy]]
    start_x, start_y = x+local_x, y+local_y
    end_x, end_y = mark_x+remote_x*.42, mark_y+remote_y*.42
    if len(route) == 1:
        bend = min(5,abs(complex(end_x-start_x,end_y-start_y))*.22)
        method = f'Q{(start_x+end_x)/2-dy*bend:g} {(start_y+end_y)/2+dx*bend:g} {end_x:g} {end_y:g}'
    elif route in DIAGONALS:
        control_x = (start_x+end_x)/2-dy*9
        control_y = (start_y+end_y)/2+dx*9
        method = f'Q{control_x:g} {control_y:g} {end_x:g} {end_y:g}'
    elif route[0] in 'LR':
        method = f'H{end_x:g} V{end_y:g}'
    else:
        method = f'V{end_y:g} H{end_x:g}'
    output.append(f'<path d="M{start_x:g} {start_y:g} {method}" stroke-width="3.8"/>')
    return ''.join(output)


def word_cells(token):
    if '~' in token:
        from trajectory import cells
        return word_cells(token.split('~')[0])+sum(word_cells(c)-16 for c in cells(token))
    if token in PUNCTUATION:return 56
    _,roots,ops=parse_word(token)
    return 104*len(roots)+40+64*len({o[3] for o in ops})

def render_word(token,x,y):
    if '~' in token:
        from trajectory import cells
        tail=cells(token)
        right=x+word_cells(token)
        base=token.split('~')[0]
        right-=word_cells(base)
        body=render_word(base,right,y)
        for c in tail:
            right-=word_cells(c)-16
            body+='<g transform="translate('+str(right)+' '+str(y)+')">'+render_word(c,0,0)+'</g>'
        return '<g class="trajectory">'+body+'</g>' 
    if token in PUNCTUATION:
        sign=PUNCTUATION[token]
        return glyph(sign,x+4,y+26,.48) if sign else f'<g transform="translate({x+31} {y+58})"><path d="M0 0q-3 12 -12 14"/></g>'
    _,roots,ops=parse_word(token)
    pieces=[]
    seats={op[3] for op in ops}
    for i,letter in enumerate(roots):
        here=[a for a in ops if a[3]==i]
        offset=x+104*(len(roots)-i-1)+22+64*sum(j>i for j in seats)+32*(i in seats)
        root,history=HISTORICAL.get(letter,(letter,None))
        sign=root if root in SACRED else ROOT_SIGNS[root]
        if '+' in token and i==len(segment(token.split('+')[0].lower())):
            pieces.append(f'<path d="M{offset+110} {y+102}q-6 8 -14 0"/>')
        pieces.append(glyph(sign,offset,y))
        for mark,route,dest,_ in here:
            pieces.append(fused(sign,offset,y,mark,route,dest,False))
        if history:
            tag_offset=8 if any(POSITIONS[o[2]][0]>0 for o in here) else 61
            if any(o[2]=='D' for o in here):tag_offset=85
            pieces.append(glyph(history,offset+tag_offset,y+98,.31))
    return f'<g aria-label="{html.escape(token,quote=True)}">' + ''.join(pieces)+'</g>'

def svg_document(body, width, height, title, background=True):
    paper = '<rect width="100%" height="100%" fill="#f5edda"/>' if background else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}"><title>{html.escape(title)}</title>'
            f'{paper}'
            f'<g fill="none" stroke="#2b251e" stroke-width="4.7" '
            f'stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>\n')


def render_lines(lines, title, max_width=None):
    """Lay out logical lines, optionally wrapping at word boundaries."""
    rows = []
    for line in lines:
        tokens = tokenize(line)
        if not tokens:
            continue
        parts = [[]]
        used = 0
        for token in tokens:
            cell = word_cells(token)
            if max_width and used + cell > max_width and parts[-1] and token not in PUNCTUATION:
                parts.append([])
                used = 0
            parts[-1].append(token)
            used += cell
        rows.extend((part, bool(i)) for i, part in enumerate(parts))
    if not rows:
        raise ValueError('No text to render')
    width = max(sum(map(word_cells, row)) + 35*continuation for row, continuation in rows)+100
    height = 160*len(rows)+64
    output = []
    for i, (row, continuation) in enumerate(rows):
        right = width-48-35*continuation
        for token in row:
            right -= word_cells(token)
            output.append(render_word(token, right, 44+i*160))
    return svg_document(''.join(output), width, height, title)


def alphabet():
    labels = {value: key for key, value in ROOT_SIGNS.items()}
    output = []
    for i, sign in enumerate(sorted(CONTOURS, key=lambda key: (
        ['R', 'H', 'V', 'Q', 'U', 'C', 'F', 'HST', 'S'].index(key.rstrip('0123456789')), key
    ))):
        x, y = 24+(i % 8)*144, 24+(i // 8)*145
        output.append(glyph(sign, x+16, y))
        output.append(f'<text x="{x+66}" y="{y+114}" text-anchor="middle" '
                      'fill="#2b251e" stroke="none" font-family="sans-serif" font-size="13">'
                      f'{sign} {labels.get(sign, "")}</text>')
    return svg_document(''.join(output), 1176, 886, 'Horrifying Sorrys · 48 editorial signs')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True, dest='command')
    say = sub.add_parser('say')
    say.add_argument('text')
    style = say.add_mutually_exclusive_group()
    style.add_argument('--expanded', action='store_true', help='expanded register with historical cues')
    style.add_argument('--connected', action='store_true', help='conversational reading')
    style.add_argument('--recital', action='store_true', help='recorded pairs in citation context')
    style.add_argument('--regular', action='store_true', help='use regularized IPA even for the original words')
    render = sub.add_parser('render')
    render.add_argument('source', type=Path)
    render.add_argument('output', type=Path)
    render.add_argument('--line-width', type=int, help='wrap logical lines at word boundaries')
    sheet = sub.add_parser('alphabet')
    sheet.add_argument('output', type=Path)
    glyphs = sub.add_parser('glyphs')
    glyphs.add_argument('directory', type=Path)
    for command in (render,sheet,glyphs):
        command.add_argument('--hand',choices=HANDS,default='manuscript')
    args = parser.parse_args()
    if args.command != 'say':
        use_hand(args.hand)
    try:
        if args.command == 'say':
            from cadence import connected, recital
            if args.expanded:
                from voice import chant
                for line in args.text.splitlines():print(chant(line))
            elif args.connected or args.recital:
                read = connected if args.connected else recital
                for line in args.text.splitlines():
                    print(read(line))
            else:
                print(read_line(args.text, args.regular))
        elif args.command == 'render':
            args.output.write_text(render_lines(args.source.read_text().splitlines(),
                                               args.source.stem, args.line_width))
        elif args.command == 'alphabet':
            args.output.write_text(alphabet())
        else:
            args.directory.mkdir(parents=True, exist_ok=True)
            for sign in CONTOURS:
                document = svg_document(glyph(sign, 10, 10), 120, 120, sign, background=False)
                (args.directory / f'{sign}.svg').write_text(document)
    except ValueError as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()

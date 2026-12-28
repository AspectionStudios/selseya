"""Check the shipped outlines, composition, route distinctions and sign order."""
from pathlib import Path
import xml.etree.ElementTree as ET
import language as lang
from hands import HANDS

base = Path(__file__).resolve().parent
plates = {}
outlines = set()
count = 0
for hand in HANDS:
    lang.use_hand(hand)
    folder = base/'script'
    if hand != 'manuscript':
        folder /= hand
    assert len(lang.CONTOURS)==48
    for sign,d in lang.CONTOURS.items():
        svg=(folder/'glyphs'/f'{sign}.svg').read_text()
        ET.fromstring(svg)
        assert svg == lang.svg_document(lang.glyph(sign,10,10),120,120,sign,False)
        assert d not in outlines
        outlines.add(d)
    for filename in ('alphabet','opening','fusion-samples'):
        tree=ET.parse(folder/f'{filename}.svg')
        ids=[g.get('data-sign') for g in tree.iter() if 'data-sign' in g.attrib]
        assert ids and ids==plates.setdefault(filename,ids)
    hosts=[s for s in lang.CONTOURS if s.startswith('R')]
    assert len(hosts)==24
    for host in hosts:
        tests=set()
        for mark,(allowed,_) in lang.FUSION.items():
            for route in sorted(set(lang.POSITIONS)|set(lang.PATHS)):
                dest=lang.PATHS.get(route,route)
                if dest not in allowed:
                    continue
                svg=lang.fused(host,60,60,mark,route,dest)
                tree=ET.fromstring('<svg>'+svg+'</svg>')
                assert [g.get('data-sign') for g in tree.findall('g')]==[host,mark]
                assert len(tree.findall('path'))==int(dest!='C')
                assert svg not in tests
                tests.add(svg)
                count+=1
print(len(outlines),'distinct outlines and',count,'fusion cases passed across three hands.')

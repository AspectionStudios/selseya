"""Rebuild the three sign libraries and specimen pages with Inkscape."""
import os
from pathlib import Path
import subprocess
import tempfile
import language as lang
from hands import HANDS
from html import escape

root = Path(__file__).parent
script = root/'script'
sample = (script/'fusion-samples.txt').read_text().splitlines()
opening = ['Waggamashami ettu hoyoyin.', 'Thiel nekū mãt lous asnakazé lambu mazkad.']
names = {'ancestral':'Stone', 'manuscript':'Reed', 'everyday':'Running hand'}
notes = ['Cut faces · squared turns','Broad nib · fine exits','Shortened strokes · forward slant']

def label(x,y,words,size=21,color='#4d3c32',font='DejaVu Sans'):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="{font}" font-size="{size}">{escape(words)}</text>'


def export(path,svg,width):
    path.write_text(svg)
    with tempfile.TemporaryDirectory() as cache:
        env = dict(os.environ,XDG_CONFIG_HOME=cache,XDG_CACHE_HOME=cache)
        subprocess.run(['inkscape',str(path),'--export-filename='+str(path.with_suffix('.png')),
                        '--export-width='+str(width)],env=env,check=True,capture_output=True)


def specimen():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1185">',
             '<rect width="100%" height="100%" fill="#f5edda"/>',
             label(65,60,'HORRIFYING SORRYS OF REALITY      /      SCRIPT STUDIES',19,'#903b24'),
             label(62,145,'Three hands, one inscription',68,'#2b211b','DejaVu Serif'),
             label(65,195,'Read from right to left. The same signs write Hoyoyin, Ettu and Waggamashami in each hand.',23)]
    for i,hand in enumerate(HANDS):
        lang.use_hand(hand)
        y = 244+280*i
        parts += [f'<path d="M65 {y}H1435" stroke="#b69d79"/>',
                  label(65,y+52,hand.upper(),23,'#903b24'),label(405,y+52,notes[i],21)]
        for j,sign in enumerate(('R01','R05','R09','R13','R17','R21')):
            parts.append(lang.glyph(sign,936+j*85,y+4,.65))
        row = lang.render_lines(['Hoyoyin ettu waggamashami?'],'Who are you?')
        parts.append(row.replace('<svg ','<svg x="42" y="'+str(y+87)+'" preserveAspectRatio="xMidYMid meet" ').replace(
            'width="'+row.split('width="')[1].split('"')[0]+'" height="224"', 'width="1416" height="155"'))
    parts += ['<path d="M65 1084H1435" stroke="#b69d79"/>',
              label(65,1142,'Hoyoyin   ·   Ettu   ·   Waggamashami',28,'#352a23','DejaVu Serif'),
              label(1130,1142,'“Who are you?”',30,'#903b24','DejaVu Serif'),'</svg>']
    return ''.join(parts)


def build():
    export(script/'three-hands.svg',specimen(),2100)
    for hand in HANDS:
        lang.use_hand(hand)
        folder = script if hand=='manuscript' else script/hand
        glyphs = folder/'glyphs'
        glyphs.mkdir(parents=True,exist_ok=True)
        for sign in lang.CONTOURS:
            (glyphs/f'{sign}.svg').write_text(lang.svg_document(lang.glyph(sign,10,10),120,120,sign,False))
        export(folder/'alphabet.svg',lang.alphabet(),1800)
        export(folder/'fusion-samples.svg',lang.render_lines(sample,'fusion-samples'),1900)
        export(folder/'opening.svg',lang.render_lines(opening,'The opening',2450),2000)
    lang.use_hand('manuscript')
    original = root/'manuscript/passage.txt'
    export(original.with_suffix('.svg'),lang.render_lines(original.read_text().splitlines(),'passage',2800),2400)


if __name__ == '__main__':
    build()

"""Stroke skeletons and the three scribal conventions. Coordinates are in a 100-unit cell."""
from pathlib import Path
from math import hypot
from functools import lru_cache

HANDS = ('ancestral','manuscript','everyday')
STROKES = {}
for line in Path(__file__).with_name('script').joinpath('strokes.txt').read_text().splitlines():
    sign, instructions = line.split(maxsplit=1)
    STROKES[sign] = [(s.startswith('*'),[complex(int(t[:2]),int(t[2:]))
                      for t in s.strip('*').split()]) for s in instructions.split(' / ')]

# Common cursive abbreviations. The short hand folds the pen back in a single movement.
FAST = {
    'R17': '1171 3328 7821 8753 3875 4757 2639',
    'R13': '6319 2040 3879 7858 4950',
    'R05': '1782 3347 3519 3347 7355 8119 / 5450 5477',
    'R08': '1830 4047 7420 6864 3886 4659 7155',
    'R18': '1975 2924 4819 5982 8069 / 3840 7819',
    'R21': '1380 7120 5664 2220 3270 7782',
    'R24': '2118 3480 6669 7630 2256 5214',
    'H02': '1727 5339 7420 5339 7069 3390'
}


def point(p):
    return f'{p.real:.2f},{p.imag:.2f}'


def draw(points, hand, small):
    """Offset a pen path on both sides, then close it at the cut and the exit."""
    first, last = points[0],points[-1]
    directions = [(b-a)/abs(b-a) for a,b in zip(points,points[1:])]
    sides = [[],[]]
    for i,p in enumerate(points):
        before = directions[max(i-1,0)]
        after = directions[min(i,len(directions)-1)]
        axis = before+after
        tangent = axis/abs(axis) if abs(axis)>.25 else after
        normal = tangent*1j
        width = {'ancestral':3.75,'manuscript':1.85+3.45*abs(tangent.imag+.24*tangent.real),
                 'everyday':2.85}[hand]
        if small:
            width += 1.15
        if not i:
            if hand == 'ancestral':
                normal += .85*tangent
            elif hand == 'manuscript':
                normal += 1.05*tangent
                width *= 1.2
        elif i == len(points)-1:
            width *= {'ancestral':.63,'manuscript':.11,'everyday':.49}[hand]
        for side,sign in zip(sides,(1,-1)):
            side.append(p+sign*normal*width)

    def edge(side):
        if hand=='ancestral':
            return 'L'+' '.join(map(point,side[1:]))
        path = ''
        rounding = .17 if hand=='manuscript' else .34
        for a,b,c in zip(side,side[1:],side[2:]):
            path += f'L{point(b+(a-b)*rounding)}Q{point(b)} {point(b+(c-b)*rounding)}'
        return path+'L'+point(side[-1])
    left,right = sides
    right.reverse()
    return 'M'+point(left[0])+edge(left)+'L'+point(right[0])+edge(right)+'Z'


@lru_cache(None)
def design(hand):
    outlines = {}
    docks = {}
    for sign,strokes in STROKES.items():
        if hand=='everyday' and sign in FAST:
            strokes = [(False,[complex(int(t[:2]),int(t[2:])) for t in s.split()])
                       for s in FAST[sign].split(' / ')]
        paths = []
        candidates = []
        for optional,points in strokes:
            if optional and hand=='everyday':
                continue
            slant = {'ancestral':0,'manuscript':.08,'everyday':.19}[hand]
            pts = [p+(50-p.imag)*slant for p in points]
            paths.append(draw(pts,hand,not sign.startswith(('R','S'))))
            # Take the dock on a surviving straight section clear of nib tips.
            margin = {'ancestral':.12,'manuscript':.23,'everyday':.37}[hand]
            for a,b in zip(pts,pts[1:]):
                candidates.extend([a+(b-a)*t for t in (margin,.5,1-margin)])
        outlines[sign] = ' '.join(paths)
        docks[sign] = {}
        for key,z in zip(('L','R','U','D','UL','UR','DL','DR'),(-1,1,-1j,1j,-1-1j,1-1j,-1+1j,1+1j)):
            target = 50+50j+z*64
            best = min(candidates,key=lambda p:abs(p-target))
            docks[sign][key] = (best.real,best.imag)
    return outlines,docks

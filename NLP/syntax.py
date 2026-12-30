"""Clause composition and the distinction between motion and its endpoint."""
from dataclasses import dataclass
from language import tokenize, LEXICON

LINKS = {'da':'sequence', 'go':'contrast', 'tale':'condition', 'rey':'reason',
         'wan':'during', 'gai':'alternative', 'sayi':'content', 'shei':'unless', 'wari':'before', 'dori':'after', 'lashi':'concession'}
RELATIVES = {'hei':'source', 'rei':'target'}


def clauses(reader, speaker, tokens):
    """A linker has the whole remaining phrase as its right operand."""
    from continuity import linked
    if ',' not in tokens:return reader.turn(speaker,' '.join(tokens))
    return linked(reader,speaker,tokens)


def relative(fields):
    """hei and rei follow the head and take one opposite participant plus a verb."""
    result = []
    i = 0
    while i < len(fields):
        root, mark, route = fields[i]
        if root not in RELATIVES:
            result.append(fields[i])
            i += 1
            continue
        if (root=='hei' and not mark and result and result[-1][1]=='H02'
            and i+1<len(fields) and fields[i+1][1] is None
            and LEXICON[fields[i+1][0]]['class']=='ADJ'):
            result.append(('quality',fields[i+1][0],None))
            i+=2
            continue
        if not result or result[-1][1] != 'H02' or i+2 >= len(fields):
            raise ValueError('Relative clause needs a marked head and a complete relation')
        other, verb = fields[i+1:i+3]
        if mark or other[1] != 'H02' or other[2] != ('R' if root=='hei' else 'L'):
            raise ValueError('Relative clause must supply the opposite role')
        if verb[1] or not LEXICON[verb[0]]['frame'].startswith('transitive'):
            raise ValueError('Relative requires a plain two-place verb')
        result.append(('relative', RELATIVES[root], (other[0],verb[0])))
        i += 3
    return result


@dataclass(frozen=True)
class Motion:
    phase: str = 'unlocated'
    orbit: bool = False
    path: tuple = ()
    recognized: bool = False
    places: tuple = ()
    frames: tuple = ()

    def advance(self, step):
        phase, orbit, recognized = self.phase, self.orbit, self.recognized
        if step in ('center','remain centered'):
            phase, orbit, recognized = step, False, True
        elif step == 'orbit':
            phase, orbit = 'resistance' if recognized else 'orbit', True
        elif step == 'stop':
            phase, orbit = 'rest', False
        elif step in ('ascent','descent','birth','turn','death','resurrection','withdraw','approach'):
            phase = step
        elif step in ('outward up','outward down'):
            phase, orbit = step, False
            if self.path and {step,self.path[-1]} == {'outward up','outward down'}:
                phase = 'outward on both vertical arms'
        else:
            raise ValueError(step)
        assigned={'death':(-1,-1),'birth':(1,-1),'resurrection':(-1,0),'ascent':(0,1),'descent':(0,-1),
                  'center':(0,0),'remain centered':(0,0),'outward up':(0,1),'outward down':(0,-1)}
        places=(assigned[step],) if step in assigned else self.places if step=='stop' else ()
        return Motion(phase, orbit, self.path+(step,), recognized,places,self.frames+((step,places,orbit,recognized),))


def trajectory(line):
    steps = {'sul{C01:C}':'center','tori{Q02:UL}':'orbit','ettu':'stop',
             'rimu{U01:U}':'ascent','tori':'turn','mas':'death','resu':'resurrection',
             'dun':'withdraw','sul':'approach','mirem{V01:U}':'outward up','mirem{V01:D}':'outward down'}
    motion = Motion()
    for token in tokenize(line):
        if token in steps:
            motion = motion.advance(steps[token])
    return motion

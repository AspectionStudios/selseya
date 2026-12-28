"""Regional readings, semantic history and proposed recitation paths."""
from dataclasses import asdict
from cadence import connected
from language import tokenize, PUNCTUATION, split_word, LEXICON
from speech import Dialogue, READINGS
from syntax import Motion, trajectory
import csv
from pathlib import Path

def regional(line, variety='landing'):
    if variety not in ('landing','upland','court'):
        raise ValueError('Unknown variety')
    words = tokenize(line)
    sounds = connected(line).split()
    if variety == 'court':
        # Licensed pauses suppress sandhi and retain function word stress.
        from language import pronunciation
        return ' '.join(w if w in PUNCTUATION else pronunciation(w) for w in words)
    if variety == 'upland':
        for i, sound in enumerate(sounds):
            if sound == sound.lower():
                sounds[i] = sound.replace('θ','t').replace('ʃ','s').replace('ɛj','ej')
    return ' '.join(sounds)


def path(line):
    """Generate a teaching recitation. A return stays within its own clause."""
    words = [w for w in tokenize(line) if w not in PUNCTUATION]
    key = ' '.join(words).lower()
    if key in READINGS:
        return dict(status='creator record', **READINGS[key])
    if ',' in line:
        first, second = line.split(',',1)
        return [path(first),path(second.strip().split(maxsplit=1)[1])]
    parts = [split_word(w) for w in words]
    names = [x[0][0] for x in parts]
    if not names:
        raise ValueError('Empty clause')
    relation = next((i for i,w in enumerate(names,1)
                     if LEXICON[w]['class'] in ('V','ADJ')),None)
    suspended = len(names) >= 6 and names[-1] in ('ettu','thiel')
    end = len(names)-int(suspended)
    visits = list(range(1,end+1))
    if relation:
        visits += list(range(end-1,relation-1,-1))
        for i,word in enumerate(names,1):
            if LEXICON[word]['class']=='WH':
                visits.append(i)
    elif end >= 3:
        visits += list(range(end-1,1,-1))
    return dict(status='proposed performance',visits=visits,
                contacts=[visits.count(i) for i in range(1,len(names)+1)],
                final_influence=suspended)


def cycle():
    last = None
    with (Path(__file__).parent/'manuscript/crossing.tsv').open() as source:
        for title, speaker, line, translation in csv.reader(source, delimiter='\t'):
            if title != last:
                dialogue = Dialogue()
                last = title
                motion = Motion()
            result = dialogue.turn(speaker,line)
            # A wan background is already in force at the main event.
            order = line.split(', wan ')[::-1]
            for clause in order:
                for step in trajectory(clause).path:
                    motion = motion.advance(step)
            yield dict(title=title, speaker=speaker, text=line, translation=translation,
                       meaning=result, movement=asdict(motion), path=path(line),
                       **{style:regional(line,style) for style in ('court','landing','upland')})

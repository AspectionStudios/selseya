"""Construction reader for dialogue. Each input line belongs to one speaker."""
from dataclasses import dataclass, field, asdict
from pathlib import Path
from copy import deepcopy
from syntax import relative
from continuity import Memory, apply
import tally
import csv
import json
import sys

from cadence import predict, connected
from discourse import View, fuse_view
from language import LEXICON, split_word, tokenize, PUNCTUATION, read_line, SACRED

FORMULAS = {
    'waggamashami ettu hoyoyin': 'greet after return',
    'waggamashami hoyoyin': 'greeting',
    'hoyoyin ettu waggamashami': 'ask identity',
    'hoyoyin waggamashami': 'acknowledge shared knowledge',
    'lambu mazkad': 'recognize the other through self-recognition',
    'mazkad lambu': 'shared knowledge through lived experience',
    'hoyoyin': 'greeting',
    'lambu': 'self-recognition',
    'mazkad': 'recognition with implied self-knowledge',
    'ettu ettu': 'authoritative closure',
    'hoyoyin hoyoyin': 'greeting anticipating good news',
    'hoyoyin hoyoyin hoyoyin': 'greeting promising good news',
    'hoyoyin hoyoyin hoyoyin hoyoyin': 'reunion',
    'lambu mazkad lambu mazkad': 'understanding',
    'lambu lambu mazkad mazkad': 'reassurance',
    'lambu mazkad mazkad lambu': 'understanding with reassurance',
}
for phrase, sense in list(FORMULAS.items()):
    if len(phrase.split()) == 4 and 'lambu' in phrase:
        FORMULAS[' '.join('mazkad' if x == 'lambu' else 'lambu'
                          for x in phrase.split())] = sense

def contact_readings():
    """Keep incomplete observations and their original qualifications."""
    with (Path(__file__).parent / 'evidence/syntax-contacts.tsv').open() as stream:
        return {row['reading order']: {
                    'contacts': [int(n) if n != '?' else None for n in row['contacts'].split()],
                    'evidence': row['anchors or grouping']}
                for row in csv.DictReader(stream, delimiter='\t')}


READINGS = contact_readings()
LIMITS = dict(waggamashami=3, ettu=2, hoyoyin=4, thiel=2, nekū=7,
              mãt=7, lous=3, asnakazé=7, lambu=3, mazkad=7)
STAGES = {
    'waggamashami': ['statement of wisdom', 'mystery'],
    'ettu': ['authoritative closure'],
    'thiel': ['anticipatory emphasis'],
    'hoyoyin': ['anticipate good news', 'assured good news', 'reunion'],
    'nekū': ['bound openness', 'reopen', 'open and closed together',
             'one and two together', 'inherit three and four as a pair', 'complete the inherited pair'],
    'mãt': ['periodic restriction', 'reopen restriction', 'two states of restriction',
            'one and two together', 'inherit three and four as a pair', 'complete the inherited pair'],
    'lous': ['narrow the action', 'complete the sequential return'],
    'asnakazé': ['pointed reminder', 'recognize shared knowing', 'hold conflicting commitments',
                 'form a clause reaching back to four and grouping one and two',
                 'operate on the resulting clause', 'deliberate final stop'],
    'lambu': ['nothing is impossible', 'affirm affirmation'],
    'mazkad': ['that is me too', 'refer to the third Lambu as a unit', None, None,
               'complete the two triplets', 'observe from outside the circle'],
}


def pattern(words):
    key = ' '.join(words)
    if key in READINGS:
        return dict(source='recorded sequence', **READINGS[key])
    if len(set(words)) == 1 and len(words) > 1 and words[0] in LIMITS:
        stem = words[0]
        count = len(words)
        if count > LIMITS[stem]:
            return dict(source='reported limit', effect='beyond the last distinct reading')
        source = 'analogy' if stem == 'mãt' and count > 2 else 'repetition table'
        return dict(source=source, effect=STAGES[stem][count-2])
    if len(words) == 3 and len(set(words)) == 2:
        a, b, c = words
        if a == b:
            return dict(source='emphasis analogy', emphasis='accumulate', focus=a)
        if a == c:
            return dict(source='emphasis analogy', emphasis='converge', focus=b)
        return dict(source='emphasis analogy', emphasis='transfer', focus=c)
    return None


def reopen(d,sp,word):
    """Recall the other speaker's question as originally interpreted."""
    from language import parse_word
    _,_,ops=parse_word(word)
    if len(ops)>1 or '~' in word:raise ValueError('Use one question mark placement')
    if ops:
        sign,path,_,cell=ops[0]
        if cell!=0 or (sign!='U02' and not sign.startswith('R')):
            raise ValueError('Choose U02 or an intersecting root on the first cell')
    for i in reversed(range(len(d.history))):
        who,line,r=d.history[i]
        if who==sp or not r['force'].startswith('ask') or not r.get('event',{}).get('relation') or 'guess_at' in r:continue
        if ops and not any(a['sign']==sign and a.get('joining',a['path'])==path
                           for a in (r.get('perspective') or {}).get('docks',())):continue
        d.pending=deepcopy(r)
        return dict(force='return to question',question_turn=i+1,asked_by=who,echo=line,context={})
    raise ValueError('No matching question from the other speaker')

def exchange(d,sp,line):
    if sp not in ('A','B'):raise ValueError('Use A or B')
    ts=tokenize(line)
    if len(ts)==2 and ts[1]=='?' and ts[0].lower().split('{')[0]=='senuy':
        return reopen(d,sp,ts[0])
    p=d.pending or {}
    base=p.get('_resume',p)
    slot=base.get('unknown')
    if len(ts)>1 and ts[-1]=='?' and slot:
        from ellipsis import fragment
        scratch=Dialogue(pending=deepcopy(base))
        body=ts[:-1]
        first=body[0].lower()
        kind=LEXICON.get(first,{}).get('class')
        nominal=(slot in ('source','target') and '{H02:' in body[-1]
                 and (len(body)==1 or fragment(scratch,sp,body)))
        simple=(slot=='count' and all(t.lower() in tally.NUM or t.lower()=='mu' for t in body)
                or len(body)==1 and ((slot in ('time','manner') and kind=='ADV')
                or (slot=='reason' and kind=='N'))
                or len(body)==2 and first==slot and LEXICON.get(body[-1].lower(),{}).get('class') in ('N','PRO'))
        if nominal or simple:
            guess=scratch._turn(sp,' '.join(body)+'.')
            if guess['force']!='answer':raise ValueError('Offer a value for the requested role')
            guess.update(force='ask confirmation',guess_at=slot,context={})
            d.pending=deepcopy(guess)
            d.pending['_resume']=deepcopy(base)
            return guess
    original=p.pop('_resume',None)
    result=apply(d,sp,line)
    if original:
        if result['force']=='request repetition' and d.pending:d.pending['_resume']=original
        if result['force']=='answer' and ts[0].lower()=='ne':
            d.pending=original
            result['resumed_slot']=original['unknown']
    return result


@dataclass
class Dialogue:
    active: bool = False
    record: str | None = None
    pending: dict | None = None
    history: list = field(default_factory=list)
    open_purpose: dict | None = None
    recalls: list = field(default_factory=list)
    commitments: dict = field(default_factory=dict)

    memory: Memory = field(default_factory=Memory)

    def turn(self,speaker,line):
        # Past analyses are immutable inside the reader. Copy only mutable state.
        trial=Dialogue()
        trial.history=list(self.history)
        for k in ('pending','active','record','open_purpose','recalls','commitments'):
            setattr(trial,k,deepcopy(getattr(self,k)))
        trial.memory=self.memory.fork()
        from varieties import canonical,add,SHORT,line_of
        from ellipsis import expand
        standard,carry=expand(trial,speaker,canonical(line))
        result=exchange(trial,speaker,standard)
        if carry:result["ellipsis"]=carry
        add(result)
        short=SHORT.get(line_of(tokenize(line)).casefold())
        if short:result['familiar']=short[1]
        if standard!=line:result['full_form']=standard
        from cadence import flow
        result["estimate"]=flow(line)
        for k in ('memory','pending','active','record','open_purpose','recalls','commitments'):
            setattr(self,k,getattr(trial,k))
        self.history.append((speaker,line,result))
        return result

    def _turn(self, speaker, line):
        if speaker not in ('A', 'B'):
            raise ValueError('Use A or B for a two-speaker exchange')
        words = tokenize(line)
        edge = words.pop() if words and words[-1] in PUNCTUATION else ''
        if not words or any(word in PUNCTUATION for word in words):
            raise ValueError('Supply one clause per line')
        from ellipsis import fragment
        phrase=fragment(self,speaker,words) if edge!='?' else None
        if phrase:
            phrase['forecast']=predict(line)
            self.pending=None
            self.commitments[speaker]=phrase
            self.history.append((speaker,line,phrase))
            return phrase
        many=self.pending and self.pending.get('unknown')=='count' and all(w.lower() in tally.NUM or w.lower()=='mu' for w in words)
        if self.pending and edge != '?' and (len(words) == 1 or many):
            question = self.pending.get('unknown')
            value = words[0].lower()
            kind = LEXICON.get(value,{}).get('class')
            if many:
                value=' '.join(words).lower()
                tally.value(value.split())
                kind='NUM'
            if (question=='count' and kind=='NUM') or (question in ('time','manner') and kind=='ADV') or (question=='reason' and kind=='N'):
                answer = deepcopy(self.pending)
                event = answer['event']
                if question == 'count':
                    for role in ('source','target'):
                        participant = event.get(role)
                        if isinstance(participant,dict) and 'kemu' in participant.get('modifiers',[]):
                            mods = participant['modifiers']
                            mods[mods.index('kemu')] = value
                else:
                    event['frame'][event['frame'].index({'time':'mone','reason':'para','manner':'thiri'}[question])] = value
                answer.update(force='answer', unknown=None, forecast=predict(line),group=None)
                self.pending = None
                self.commitments[speaker] = answer
                self.history.append((speaker,line,answer))
                return answer
        if edge != '?' and self.pending and self.pending.get('unknown') in ('en','ga','do','wep','she','thu','sha','nera','borahe','kadi','yelo','male','sura','hayo','nebi'):
            role = self.pending['unknown']
            if len(words)==2 and words[0].lower()==role and LEXICON.get(words[1].lower(),{}).get('class') in ('N','PRO'):
                answer = deepcopy(self.pending)
                value = {'mi':speaker, 'ti':'B' if speaker=='A' else 'A'}.get(words[1].lower(),words[1].lower())
                answer['event']['adjuncts'][role] = value
                answer.update(force='answer',unknown=None,forecast=predict(line),group=None)
                self.pending = None
                self.commitments[speaker] = answer
                self.history.append((speaker,line,answer))
                return answer
        if edge != '?' and self.pending and self.pending.get('unknown') and len(words) == 1:
            token = words[0]
            parts, _, (mark, route, _, _) = split_word(token)
            role = self.pending['unknown']
            if mark == 'H02' and role in ('source', 'target'):
                if route != ('L' if role == 'source' else 'R') or LEXICON[parts[0]]['class'] not in ('N','PRO'):
                    raise ValueError('Answer must fill the requested role')
                person = {'mi':speaker,'ti':'B' if speaker=='A' else 'A'}.get(parts[0],parts[0])
                if '+' in token:
                    person = dict(head=person, modifiers=[('compound',parts[1])])
                answer = dict(self.pending, event={**self.pending['event'], role:person},
                              force='answer', unknown=None, forecast=predict(line), group=None)
                self.pending = None
                self.commitments[speaker] = answer
                self.history.append((speaker,line,answer))
                return answer
        observation = pattern([word.lower() for word in words])
        if observation and len(set(word.lower() for word in words)) == 1:
            result = dict(force='repetition', **observation)
        elif observation and 'emphasis' in observation and all(w.lower() in LIMITS for w in words):
            result = dict(force='emphasis', **observation)
        else:
            result = self.parse(speaker, words)
            if observation:
                result['reading'] = observation
        result['forecast'] = predict(line)
        if edge == '?' and not result['force'].startswith('ask'):
            result['force'] = 'ask confirmation'
        if edge == '!' and result['force'] == 'assert':
            result['force'] = 'directive'
        if result.get('force') == 'open purpose':
            self.open_purpose = deepcopy(result)
        elif result.get('force') == 'named purpose':
            self.open_purpose = None
        if 'event' in result and result['force'] in ('assert','answer','correction'):
            self.commitments[speaker] = result
        if result['force'].startswith('ask'):
            self.pending = result.copy()
        else:
            self.pending = None
        if result.get('stopped'):
            self.active = False
        if result.get('experience'):
            self.active = not result.get('stopped', False)
            self.record = result['experience']
            self.recalls.append((len(self.history),speaker,self.record))
        self.history.append((speaker, line, result))
        return result

    def parse(self, speaker, words):
        phrase = ' '.join(words).lower()
        if phrase in FORMULAS:
            result = {'force': FORMULAS[phrase]}
            if phrase.startswith('waggamashami '):
                result['experience'] = 'orbit evoked by ' + speaker
                result['stopped'] = 'ettu' in phrase
            return result
        if phrase == 'senuy' and self.history:
            return dict(force='request repetition',echo=self.history[-1][1])
        if phrase in ('ne','nei') and self.pending and 'event' in self.pending and not self.pending.get('unknown'):
            answer = dict(self.pending, group=None,evidence=None)
            answer.update(force='answer', recalled=self.pending['event'])
            if phrase == 'ne':
                answer['negative'] = not answer['negative']
            return answer

        fields = []
        for token in words:
            parts, _, (mark, route, _, _) = split_word(token)
            root = parts[0]
            if '+' in token:
                fields.append(('component',parts[1],None))
            elif len(parts) != 1 or root not in LEXICON:
                raise ValueError(f'Expected a dictionary word, got {token}')
            if mark and (LEXICON[root]['class'] in ('PART', 'DISC') or root == 'nekū'):
                raise ValueError('Fused discourse words require a contextual reading')
            fields.append((root, mark, route))
        names = [x[0] for x in fields]
        if names[0] == 'naye':
            if speaker not in self.commitments:
                raise ValueError('A correction needs a prior commitment by the speaker')
            replacement = self.event(speaker,fields[1:])
            if replacement['force'] != 'assert':
                raise ValueError('The replacement must be asserted')
            replacement.update(force='correction',replaces=self.commitments[speaker]['event'])
            return replacement
        if names[0] == 'teluye':
            if not self.open_purpose:
                raise ValueError('No open purpose to resume')
            content = self.event(speaker,fields[1:])
            from field import fits
            from spatial import attach
            attach(words[1:],content)
            fits(self.open_purpose,content)
            return dict(self.open_purpose,force='named purpose',value=content)
        if names == ['thiel']:
            return dict(force='transition')
        if names[0] == 'waggamashami' and len(names) > 1:
            raise ValueError('Use a separate line for a new induction')
        if names == ['waggamashami']:
            return {'force': 'induce', 'experience': 'orbit evoked by ' + speaker}
        if names == ['ettu']:
            return {'force': 'stop', 'stopped': True}
        if names == ['asnakazé'] and self.open_purpose:
            return dict(self.open_purpose,scope='retrospective',ground=self.record or 'presupposed experience')
        if names == ['asnakazé']:
            return {'force': 'preduction', 'ground': self.record or 'presupposed experience'}
        if 'nekū' in names or names[0] in ('mãt', 'lous', 'thiel'):
            return self.purpose(speaker, fields)
        if names[0] == 'asnakazé':
            answer = self.event(speaker, fields[1:])
            answer['recalled'] = (self.pending or {}).get('event') or self.record or 'presupposed experience'
            return answer
        return self.event(speaker, fields)

    def purpose(self, speaker, fields):
        # Sequences are composed by field.fold before atomic interpretation.
        if len(fields)!=1:raise ValueError('Place an opening before the proposition')
        name=fields[0][0]
        if name=='nekū':return dict(force='open purpose',operations=[])
        r=deepcopy(self.open_purpose) if self.open_purpose else dict(force='open purpose',operations=[])
        if name in ('lous','mãt'):
            from field import action
            required=r.get('requires',{}).get('relation')
            if name=='lous' and required and not action(required):raise ValueError('Lous conflicts with the chosen state')
            r['operations'].append('action' if name=='lous' else 'narrow')
        return r

    def event(self, speaker, fields):
        people = {'mi': speaker, 'ti': 'B' if speaker == 'A' else 'A'}
        fields = relative(tally.collapse(fields))
        roles, adjuncts, frame = {}, {}, []
        modal = aspect = owner = last_role = binding = None
        modes = ('bai','wora','yoi')
        aspects = ('ori','tamu','rue')
        relation = unknown = evidence = None
        negative = asking = False
        modifiers = []
        prep = None
        for index, (root, mark, route) in enumerate(fields):
            if root == 'component':
                modifiers.append(('compound',mark))
                continue
            if root == 'quality':
                if not last_role:raise ValueError('A quality needs a nominal head')
                roles[last_role]=dict(head=roles[last_role],quality=mark)
                continue
            if root == 'relative':
                other, verb = route
                roles[last_role] = dict(head=roles[last_role], relative=verb,
                                        gap=mark, other=people.get(other,other))
                continue
            kind = 'NUM' if ' ' in root else LEXICON[root]['class']
            if mark and kind not in ('N','PRO','WH','V','ADJ'):
                raise ValueError('This word cannot bear a role or view')
            if root in ('sui','yawi') and not mark and not binding:
                binding = root
                continue
            if not mark and root in modes and not modal:
                modal = root
                continue
            if not mark and root in aspects and not aspect:
                aspect = root
                continue
            if not mark and root == 'dai' and not prep and relation:
                prep = root
                continue
            if not mark and kind in ('N','PRO') and index+1 < len(fields) and fields[index+1][0]=='sai':
                holder=people.get(root,root)
                owner = dict(head=holder,owner=owner) if owner else holder
                continue
            if root=='sai' and owner and not mark:
                continue
            if kind == 'ADP' and not mark and not prep and not modifiers:
                prep = root
                continue
            if not mark and not prep and root in ('kemu','mone','para','thiri'):
                if unknown:
                    raise ValueError('Ask about one role per turn')
                unknown = {'kemu':'count','mone':'time','para':'reason','thiri':'manner'}[root]
                asking = True
                if root == 'kemu':
                    modifiers.append(root)
                else:
                    frame.append(root)
                continue
            if kind=='NUM' and ('kemu' in modifiers or 'mu' in modifiers):raise ValueError('Competing counts')
            if kind in ('NUM','DET') and not mark and any(
                    isinstance(item,str) and ('NUM' if ' ' in item else LEXICON[item]['class'])==kind for item in modifiers):
                raise ValueError('Use one number and one determiner per noun')
            if kind in ('NUM', 'DET') and not mark:
                modifiers.append(root)
                continue
            if kind in ('N', 'PRO', 'WH'):
                if prep and not mark:
                    role = prep
                    destination = adjuncts
                elif mark == 'H02' and not prep:
                    role = 'source' if route == 'L' else 'target'
                    destination = roles
                else:
                    raise ValueError(f'Missing dock or adposition on {root}')
                if role in destination:
                    raise ValueError('Repeated role ' + role)
                value = people.get(root, root)
                if owner:
                    value = dict(head=value,owner=owner)
                    owner = None
                if destination is roles:
                    last_role = role
                destination[role] = dict(head=value, modifiers=modifiers) if modifiers else value
                if kind == 'WH':
                    if unknown:
                        raise ValueError('Ask about one role per turn')
                    unknown = role
                    asking = True
                modifiers = []
                prep = None
            elif prep or modifiers:
                raise ValueError('An introductory word needs a nominal head')
            elif root == 'ettu' and not mark and not asking and (index == 1 or (len(roles) == 1 and not relation and fields[index-1][1] == 'H02')):
                asking = True
            elif root == 'ne' and not mark and not negative:
                negative = True
            elif root in ('oren','hiru','tash') and index == len(fields)-1:
                evidence = root
            elif kind in ('V','ADJ') and relation is None:
                relation = (root, mark, route)
            elif kind == 'ADV' and not mark:
                frame.append(root)
            else:
                raise ValueError(f'Unlicensed argument or operator {root}')
        if prep or modifiers or owner:
            raise ValueError('Missing noun after introductory word')
        if relation is None or 'source' not in roles:
            raise ValueError('An event requires a source and a relation')
        root, mark, route = relation
        row = LEXICON[root]
        needs_target = row['frame'].startswith('transitive') or root in ('pu', 'we')
        if binding:
            if 'target' in roles or not needs_target:
                raise ValueError('Binding requires exactly one unsupplied target')
            if binding == 'yawi' and roles['source'] not in ('min','mir','tin','nan'):
                raise ValueError('Use an overt plural source for a reciprocal')
            roles['target'] = roles['source'] if binding=='sui' else 'one another'
        if root=='yer' and 'target' in roles:needs_target=True
        if needs_target != ('target' in roles):
            raise ValueError(f'Check target of {root}')
        event = dict(**roles, relation=root, frame=frame)
        if adjuncts:
            event['adjuncts'] = adjuncts
        if binding:
            event['binding'] = binding
        if modal:
            event['mode'] = modal
        if aspect:
            event['aspect'] = aspect
        if 'dai' in adjuncts and row['class'] != 'ADJ':
            raise ValueError('Comparison requires an adjective')
        view = View(root)
        if mark:
            view = fuse_view(view, mark, route)
        return dict(force='ask' if asking else 'assert', event=event, negative=negative,
                    unknown=unknown, evidence=evidence, state=row['class'] == 'ADJ',
                    perspective=asdict(view),
                    group=[x[0] for x in fields[1:]] if len(fields) == 3 else None)
if __name__ == '__main__':
    dialogue = Dialogue()
    for line in Path(sys.argv[1]).read_text().splitlines():
        if line.strip():
            speaker, text = line.split(maxsplit=1)
            print(json.dumps(dict(line=line, reading=read_line(text), connected=connected(text),
                                  analysis=dialogue.turn(speaker, text)), ensure_ascii=False))

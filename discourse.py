"""A small executable model of the opening's discourse operators."""

from dataclasses import dataclass, field, replace
from language import AXES, DIAGONALS, FUSION, PATHS


@dataclass(frozen=True)
class View:
    proposition: str
    position: tuple[int, int] = (0, 0)
    construal: tuple[str, ...] = ()


def fuse_view(view, sign, route):
    """Retain the proposition and compose the new viewpoint in path order."""
    if sign.startswith('R'):
        from spatial import construe
        v=construe([(sign,route,'C' if route=='O' else PATHS.get(route,route),0)])
        return replace(view,position=v['position'],construal=view.construal+v['construal'])
    destination = PATHS.get(route, route)
    if destination not in FUSION[sign][0]:
        raise ValueError(f'{sign} cannot dock at {route}')
    if destination == 'C':
        effect = {
            'C01': ('assert-common-ground',),
            'C02': (*view.construal, 'overlay-perspectives'),
            'U02': ('return-to-center',),
        }[sign]
        return replace(view, position=(0, 0), construal=effect)
    x, drawing_y = (AXES | DIAGONALS)[destination]
    steps = tuple(f'{sign}:{step}' for step in route.split('>'))
    return replace(view, position=(x, -drawing_y), construal=view.construal + steps)


@dataclass(frozen=True)
class Record:
    origin: str
    explicit: bool


@dataclass(frozen=True)
class Purpose:
    operations: tuple[str, ...] = ()
    value: str | None = None
    grounding: Record | None = None

    @property
    def open(self):
        return self.value is None


@dataclass
class Conversation:
    """Scope mechanisms for the ten inherited words and explicit purpose phrases."""

    active_orbit: Record | None = None
    history: list[Record] = field(default_factory=list)
    purpose: Purpose | None = None
    frame: Record | None = None
    transitions: int = 0
    utterance: list[str] = field(default_factory=list)
    self_acknowledgment: str | None = None
    outward_acknowledgment: str | None = None

    def step(self, word, *, beginning='listener’s current state', action=None):
        word = word.lower()
        if word == 'waggamashami':
            event = Record(beginning, explicit=True)
            self.active_orbit = event
            self.history.append(event)
        elif word == 'ettu':
            self.active_orbit = None
        elif word == 'thiel':
            self.purpose = None
            self.transitions += 1
        elif word == 'nekū':
            if self.utterance[-1:] == ['nekū'] and self.purpose is not None:
                self.purpose = replace(self.purpose, operations=self.purpose.operations + ('bound',))
            else:
                self.purpose = Purpose(grounding=self.frame)
        elif word in ('mãt', 'lous'):
            target = self.purpose or Purpose(grounding=self.frame, operations=('implied',))
            operation = 'narrow' if word == 'mãt' else 'action'
            self.purpose = replace(target, operations=target.operations + (operation,))
        elif word == 'asnakazé':
            self.frame = self.history[-1] if self.history else Record('earlier experience', explicit=False)
            if self.purpose is not None:
                self.purpose = replace(self.purpose, grounding=self.frame)
        elif word == 'lambu':
            self.self_acknowledgment = 'expressed'
        elif word == 'mazkad':
            self.outward_acknowledgment = self.self_acknowledgment or 'implicit'
        elif word == 'ke' and action:
            if self.purpose is None or not self.purpose.open:
                raise ValueError('An open purpose is required in this construction')
            self.purpose = replace(self.purpose, value=action)
        elif word != 'hoyoyin':
            raise ValueError(f'{word!r} is outside the scope of this construction model')
        self.utterance.append(word)

    @property
    def force(self):
        conventional = {
            ('waggamashami', 'ettu', 'hoyoyin'): 'experiential acknowledgment',
            ('waggamashami', 'hoyoyin'): 'greeting',
            ('hoyoyin', 'ettu', 'waggamashami'): 'identity question',
            ('hoyoyin', 'waggamashami'): 'shared acknowledgment',
        }
        return conventional.get(tuple(self.utterance))

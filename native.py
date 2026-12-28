"""Transcribe the compositor's vector outlines and joints without reading its labels."""
from functools import lru_cache
import re
import xml.etree.ElementTree as ET
import language as lang
import trajectory
from hands import design,HANDS
from language import ROOT_SIGNS,HISTORICAL,SACRED,PUNCTUATION,FUSION,POSITIONS,parse_word

BASE={s:l for l,s in ROOT_SIGNS.items()}|{s:s for s in SACRED}
HIST={s:(l,b) for l,(b,s) in HISTORICAL.items()}
FORCE={s:t for t,s in PUNCTUATION.items() if s}
DIR={p:n for n,p in POSITIONS.items()}
@lru_cache(None)
def alphabet(hand):
    contours,_=design(hand)
    return {tuple('M'+x for x in curves.split('M')[1:]):sign for sign,curves in contours.items()}

def shape(el):
    return tuple(child.get('d') for child in el)
def transform(el):
    m=re.fullmatch(r'translate\(([-.0-9]+) ([-.0-9]+)\) scale\(([0-9.]+)\)',el.get('transform',''))
    if m is None:raise ValueError('Missing sign placement')
    return tuple(map(float,m.groups()))
def decode_word(g,book):
    letters=[];marks=[];joins={}
    children=list(g)
    for i,ch in enumerate(children):
        if ch.get('d'):
            if re.fullmatch(r'M[0-9.]+ [0-9.]+q-6 8 -14 0',ch.get('d')):joins[len(letters)]='+'
            continue
        name=book.get(shape(ch))
        a,b,size=transform(ch)
        if name in BASE and size==1:
            letters.append(BASE[name]);x,y=a,b
        elif name in HIST and size==.31:
            letter,plain=HIST[name]
            if not letters or letters[-1]!=plain:raise ValueError('Unpaired historical vowel')
            letters[-1]=letter
        elif (name in FUSION or name in ROOT_SIGNS.values()) and letters:
            if size==.74 and name in BASE:route='C'
            elif size==.56 and name in BASE:route='O'
            elif size==.84:route='C'
            elif size==.42:
                dx,dy=round((a-x-29)/64),round((b-y-29)/59)
                dest=DIR[dx,dy]
                line=children[i+1].get('d','')
                turn=re.findall('[HVQ]',line)
                if turn==['Q']:route=dest
                elif len(dest)==2 and turn in (['H','V'],['V','H']):
                    route='>'.join(dest[::-1] if turn[0]=='H' else dest)
                else:raise ValueError('Missing or ambiguous path joint')
            else:raise ValueError('Unknown attachment scale')
            marks.append((name,route,len(letters)))
        else:raise ValueError('Unrecognized sign or writing hand')
    base=''.join(joins.get(i,'')+l for i,l in enumerate(letters))
    shift=next(iter(joins),0)
    marks=''.join('{'+s+':'+d+('@'+str(k-shift) if k-shift!=1 else '')+'}' for s,d,k in marks)
    word=base+marks
    parse_word(word)
    return word

@lru_cache(None)
def carriers(hand):
    before=lang.CONTOURS,lang.DOCKS
    try:
        lang.use_hand(hand)
        return trajectory.glyphbook()
    finally:lang.CONTOURS,lang.DOCKS=before

def decode(svg):
    if len(svg)>4000000 or '<!' in svg:raise ValueError('Use an unmodified turn SVG from the reader')
    try:
        doc=ET.fromstring(svg)
        body=next(e for e in doc if e.tag.split('}')[-1]=='g')
        probe=next(el for el in body.iter() if el.get('transform','').endswith('scale(1)'))
        hand=next(h for h in HANDS if shape(probe) in alphabet(h))
        book=alphabet(hand);words=[]
        for node in body:
            if node.get('transform'):
                if node[0].get('d')=='M0 0q-3 12 -12 14':words.append(',')
                else:words.append(FORCE[book[shape(node)]])
            elif node[0].get('transform'):words.append(decode_word(node,book))
            else:
                word=decode_word(node[0],book)+trajectory.decode(node,carriers(hand))
                parse_word(word)
                words.append(word)
        line=re.sub(r' ([.?!‽…†,])',r'\1',' '.join(words))
        return hand,line
    except (ET.ParseError,KeyError,StopIteration,IndexError,OverflowError,TypeError) as exc:
        raise ValueError('Use the original grouped vectors from a single turn') from exc

"""Optional visual QA with PyMuPDF. Test ink in each component separately."""
import fitz
from language import *
from pairing import LETTERS as ALPH,crossing
def test():
    for hand in HANDS:
        use_hand(hand)
        stamps=set()
        for host in ALPH:
            for mark in ALPH:
                shift,hit=crossing(hand,host,mark)
                parts=[glyph(host,0,0),glyph(mark,shift.real,shift.imag,.74)]
                def pixels(s):
                    with fitz.open(stream=svg_document(s,100,100,'',False).encode(),filetype='svg') as doc:
                        return doc[0].get_pixmap(colorspace=fitz.csGRAY,alpha=True).samples[1::2]
                a,b=map(pixels,parts)
                i,j=int(hit.real),int(hit.imag)
                assert any(a[y*100+x]>128 and b[y*100+x]>128 for y in range(j-3,j+4) for x in range(i-3,i+4)),(hand,host,mark)
                for mode in ['C','O']:
                    stamp=pixels(fused(host,0,0,mark,mode,'C'))
                    assert stamp not in stamps,(hand,host,mark,mode)
                    stamps.add(stamp)
        print(hand,'576 ink crossings and',len(stamps),'distinct rendered center forms')
if __name__=='__main__':test()

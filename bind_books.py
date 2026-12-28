"""Regenerate both editions using current story, register and plate PDFs."""
import fitz,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
source=Path('grammar.md').read_text()
with TemporaryDirectory() as tmp:
    for full in [False,True]:
        output='grammar.pdf' if full else 'guide.pdf'
        text=source if full else source[source.index('# Quadrants and continuous change'):]
        core=Path(tmp)/'body.pdf'
        subprocess.run(['pandoc','--pdf-engine=xelatex',*(['--toc','--number-sections'] if full else []),'-V','mainfont=DejaVu Serif','-V','monofont=DejaVu Sans Mono','-V','geometry:margin='+('0.85in' if full else '0.74in'),'-V','fontsize=10pt','-o',str(core)],input=text,text=True,check=True)
        book=fitz.open(core)
        toc=book.get_toc()
        if not toc:toc=[[1,'Quadrants and continuous change',1]]
        for fname,title in ([('friend','The Friend Who Returned'),('register','Experimental register')] if full else [])+[('quadrants','Twenty-one spatial readings'),('joins','Paired roots and conversations')]+([('voices','Along the river'),('salt','The Salt Ledger'),('tide','Words for the crossing')] if full else []):
            with fitz.open('manuscript/'+fname+'.pdf') as part:
                toc.append([1,title,len(book)+1])
                book.insert_pdf(part)
        book.set_toc(toc)
        book.set_metadata({'title':'Horrifying Sorrys · '+('Sounding grammar' if full else 'Spatial field guide')})
        book.save(output,garbage=4,deflate=True)
        book.close()
        fitz.TOOLS.mupdf_warnings()
        with fitz.open(output) as doc:
            print(output,len(doc),doc.get_toc()[-3:])
            assert not doc.is_repaired
            for p in doc:
                assert len(p.get_text())>30
                p.get_pixmap(matrix=fitz.Matrix(.75,.75))
            assert not fitz.TOOLS.mupdf_warnings()

import subprocess,fitz
out='manuscript/fieldwork.pdf'
subprocess.run(['pandoc','partners.md','--pdf-engine=xelatex','-V','geometry:margin=0.9in','-V','mainfont=DejaVu Serif','-V','monofont=DejaVu Sans Mono','-V','colorlinks=true','-o',out],check=True)
with fitz.open(out) as f:
    assert len(f)==4,[p.get_text()[:25] for p in f]
    for i,n in enumerate('AB',1):
        assert f[i].get_text().startswith(n)
        with fitz.open() as d:
            d.insert_pdf(f,from_page=i,to_page=i)
            d.save('manuscript/card-'+n+'.pdf',garbage=4,deflate=True)

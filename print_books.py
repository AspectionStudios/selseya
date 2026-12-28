"""Typeset the local editions with Playwright and Chromium."""
from playwright.sync_api import sync_playwright
from pathlib import Path
root=Path(__file__).resolve().parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium')
 p=b.new_page(viewport=dict(width=375,height=820))
 p.set_content((root/'reader.html').read_text())
 print(p.locator('#matches').inner_text(),p.locator('#bell article').count())
 p.evaluate("""() => {
 const start=document.querySelector('#stories');
 if(!start) throw Error('Missing stories');
 while(document.body.firstElementChild!==start) document.body.firstElementChild.remove();
 const end=document.querySelector('#bell');
 while(end.nextElementSibling) end.nextElementSibling.remove();
 end.remove();
 document.querySelector('nav').remove();
 for (const d of document.querySelectorAll('details')) d.replaceWith(d.querySelector('b'))
 }""")
 p.add_style_tag(content='body{font-size:12pt;margin:0;padding:0} h1{font-size:31pt} h2{break-after:avoid;font-size:23pt} h2:not(#oar){break-before:page} article{padding:9pt 0;break-inside:avoid} svg{max-height:80pt} b,.say,small{font:10pt system-ui} p{margin:3pt 0}')
 p.pdf(path=str(root/'manuscript/stories.pdf'),format='A4',print_background=True,margin=dict(top='15mm',bottom='15mm',left='18mm',right='18mm'))
 p.set_content((root/'manuscript/bell.html').read_text())
 p.pdf(path=str(root/'manuscript/bell.pdf'),format='A4',print_background=True,display_header_footer=True,header_template='<span></span>',footer_template='<div style="width:100%;text-align:center;font-size:9px"><span class="pageNumber"></span></div>',margin=dict(top='15mm',bottom='15mm',left='18mm',right='18mm'))
 b.close()

from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium')
 p=b.new_page()
 for stem in ('friend','register'):
    f=Path('manuscript',stem)
    p.set_content(f.with_suffix('.html').read_text())
    print(stem,p.locator('section').count(),p.locator('svg').count())
    p.pdf(path=str(f.with_suffix('.pdf')),prefer_css_page_size=True,print_background=True,display_header_footer=True,header_template='<span></span>',footer_template='<div style="width:100%;text-align:center;font-size:9px"><span class="pageNumber"></span></div>')
 b.close()

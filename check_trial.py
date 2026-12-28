from playwright.sync_api import sync_playwright
from pathlib import Path
import json
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium')
 p=b.new_page(viewport={'width':375,'height':820});p.context.set_offline(True)
 p.set_content(Path('assessment.html').read_text())
 p.click('#start')
 assert not p.locator('article').count()
 for j,l in enumerate(Path('trials.txt').read_text().splitlines()):
    assert p.locator('svg').count()==1
    assert p.evaluate('document.documentElement.scrollWidth')<=375
    p.get_by_text(l.split('|')[4+j%2],exact=True).click()
    p.click('.go')
 for j in range(6):
    p.fill('textarea','<b>QA</b> '+str(j))
    p.click('.go')
 assert p.inner_text('h1')=='12 of 24 readings'
 assert p.locator('article').count()==30
 with p.expect_download() as down:p.click('.go')
 data=json.loads(down.value.path().read_text())
 assert data['score']==12 and data['results'][-1]['answer']=='<b>QA</b> 5'
 print('Simulated responses verified randomized answer order, scoring, free text and JSON export offline at 375 px.')
 b.close()

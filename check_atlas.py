from playwright.sync_api import sync_playwright
from pathlib import Path
from atlas import CASES,sentence
from speech import Dialogue
from language import pronunciation
import json
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium')
 p=b.new_page(viewport={'width':375,'height':812})
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
 p.set_content(Path('Quadrants.html').read_text())
 assert not errors,errors
 for i,(title,r,c,*rest) in enumerate(CASES):
    p.select_option('#example',str(i))
    assert p.inner_text('#sound')==pronunciation(r+c)
    m=Dialogue().turn('A',sentence(r,c))['context']['movement']
    states=p.evaluate('compute(stages)')
    for (code,loc,orbit,known),s in zip(m['frames'],states,strict=True):
        assert [list(x) for x in loc]==[[x/94,-y/94] for x,y in s['loc']],(title,code,s)
        assert s['known']==known and s['orbit']==orbit,(title,code)
    assert p.evaluate('document.documentElement.scrollWidth')<=375
 for i,n in enumerate([9,13,10,11,19,14,7,12,8]):
    p.locator('#map button').nth(i).click()
    assert p.inner_text('#title')==CASES[n][0]
 p.click('#clear')
 p.select_option('#root','rimu')
 for op,d in [('out','U'),('out','D'),('in','')]:
    p.select_option('#op',op)
    if d:p.select_option('#dir',d)
    p.locator('#parallel').set_checked(d=='D')
    p.click('#add')
 assert p.inner_text('#roman')=='rimu~outU&outD~in'
 p.click('#before')
 assert '∥' in p.inner_text('#where')
 p.click('#undo')
 p.select_option('#op','resume');p.click('#add')
 assert 'no continuing' in p.inner_text('#err')
 for hand in ['everyday','ancestral','manuscript']:
    p.select_option('#hand',hand)
    with p.expect_download() as dl:p.click('#save')
    assert 'path' in dl.value.path().read_text()
 p.set_viewport_size({'width':1130,'height':1050})
 p.select_option('#example','0');p.evaluate('scrollTo(0,0)')
 for index in [3,4]:
    assert p.evaluate("""index=>{
    const g=document.querySelectorAll('#plane g')[index]
    return Array.from(g.querySelectorAll('path')).every(path=>{
     for(let j=0;j<=120;j++){
       let v=path.getPointAtLength(j*path.getTotalLength()/120)
       if(Math.hypot(v.x,v.y)<40)return false
     }return true})
    }""",index)
 p.screenshot(path='/tmp/atlas.png')
 assert not errors,errors[:2]
 p.set_content(Path('manuscript/quadrants.html').read_text())
 p.pdf(path='manuscript/quadrants.pdf',print_background=True,prefer_css_page_size=True)
 print('21 examples matched at every stage, 375px layout, controls and native export in three hands passed')
 b.close()

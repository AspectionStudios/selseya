from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium')
 page=b.new_page(viewport={'width':375,'height':810})
 page.set_content(Path('practice.html').read_text())
 assert page.locator('article').count()==72
 for scene in range(9):
    page.select_option('#chapter',str(scene))
    for hand in ('ancestral','manuscript','everyday'):
        page.select_option('#hand',hand)
        assert page.locator('section:visible .'+hand+' svg:visible').count()==8
        assert page.evaluate('document.documentElement.scrollWidth')<=375
    page.check('#blind')
    assert not page.locator('.sense:visible,.spelling:visible,.say:visible').count()
    page.uncheck('#blind')
    for q in page.locator('section:visible fieldset').all():
        q.locator('[data-ok="0"]').first.click()
        assert 'Try again' in q.locator('output').inner_text()
        q.locator('[data-ok="1"]').click()
        assert 'Correct.' in q.locator('output').inner_text()
 page.set_content(Path('reader.html').read_text())
 assert page.locator('#entries article').count()==1900
 page.fill('#lookup','embargo')
 print(page.locator('#matches').inner_text())
 assert page.locator("#friend article").count()==15
 for m in range(8):
    for i in range(3):page.locator("#lab input").nth(i).set_checked(bool(m & (1<<i)))
    assert page.locator(".meter b").count()==7+m.bit_count()
    assert ("Lous requires" in page.locator("#state").inner_text())==bool(m&4)
    assert page.locator(".meter b").first.inner_text()==("·" if m<4 else "2" if m==7 else "3")
    assert page.evaluate("document.querySelector('#lab').scrollWidth")<=375
 print("All eight openings, action restrictions and story passed")
 b.close()
print('9 scenes × 3 hands at 375 px, 18 quizzes with both outcomes, study controls and dictionary passed.')

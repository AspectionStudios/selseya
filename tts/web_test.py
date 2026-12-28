"""Exercise a local copy in Chromium with all requests served from disk."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import tempfile,wave
root=Path(__file__).resolve().parent/'offline'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium')
 p=b.new_page(viewport=dict(width=390,height=840))
 p.on('console',lambda m:print(m.text[:220],flush=True) if m.type!='warning' else None)
 p.on('pageerror',lambda e:print('Error',e,e.stack,flush=True))
 from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
 from functools import partial
 from threading import Thread
 srv=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
 Thread(target=srv.serve_forever,daemon=True).start()
 p.goto('http://127.0.0.1:%s/Speak.html'%srv.server_port,timeout=60000)
 srv.shutdown()
 print('Loaded',p.inner_text('#status'))
 p.context.set_offline(True)
 def wait(expr):
    p.wait_for_function("("+expr+") || document.querySelector('.error')",timeout=120000)
    print(p.inner_text('#status'),flush=True)
    assert not p.locator('.error').count()
 wait('ready')
 for example in ['Who sings?','One corner','An orbit']:
    p.get_by_text(example,exact=True).first.click()
    p.click('#go');wait('!busy')
    print(p.locator('.ipa').all_text_contents())
    assert p.evaluate('document.body.scrollWidth<=390')
    if example=='Who sings?':
        p.screenshot(path='/tmp/speak-test.png',full_page=True)
        assert p.evaluate('parts[1].hold[0]')==1
        with p.expect_download() as dl:p.click('#save')
        with wave.open(str(dl.value.path())) as w:
            assert w.getframerate()==24000 and w.getnframes()>24000
        p.select_option('#register','everyday');p.select_option('#voice','af_heart')
        p.click('#go');wait('!busy')
        assert p.evaluate('parts[0].ipa===parts[1].ipa')
 p.fill('textarea','???');p.click('#go')
 p.wait_for_selector('.error')
 p.fill('textarea','Selseya.');p.click('#go');wait('!busy')
 assert p.evaluate('player.duration>0 || player.readyState===0')
 b.close()

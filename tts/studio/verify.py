from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,wave
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium')
 t=b.new_page(viewport=dict(width=390,height=840))
 t.on('pageerror',lambda e:print(str(e)[:350],flush=True))
 from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
 from threading import Thread
 from functools import partial
 srv=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=sys.argv[1]))
 Thread(target=srv.serve_forever,daemon=True).start()
 t.goto('http://127.0.0.1:%d/Speak.html'%srv.server_port,timeout=90000)
 srv.shutdown()
 t.context.set_offline(True)
 def wait(expr):
    t.wait_for_function("("+expr+") || document.querySelector('.error')",timeout=160000)
    print(t.inner_text('#status'),flush=True)
    assert not t.locator('.error').count()
 wait('ready')
 for text in ['???','A:','Mi{XX:Z}.','a '*41,'Nei. '*25]:
    t.fill('#text',text)
    t.click('#go')
    t.wait_for_selector('.error')
    assert t.is_enabled('#go') and t.is_hidden('#save')
 print('Invalid cases recovered',flush=True)
 t.get_by_text('The return',exact=True).first.click()
 t.click('#go')
 t.wait_for_selector('article',timeout=30000)
 t.click('#stop')
 wait('ready')
 assert t.is_hidden('#save') and t.locator('article').count()==0
 print('Cancellation recovered',flush=True)

 for k in sys.argv[2:]:
    t.get_by_text(k,exact=True).first.click()
    if k=='When the fever broke':
        t.get_by_text('Quiet exchange',exact=True).first.click()
    if k=='A quiet yes':
        t.locator('#text').evaluate('t=>t.setSelectionRange(5,5)')
        t.click('#notes button:last-child')
        assert '[hesitant]' not in t.input_value('#text')
        t.click('#notes button:first-child')
        assert t.input_value('#text').startswith('A: [hesitant] ')
    if k in ('When the sound fades','A quiet yes'):
        t.select_option('#voice','af_heart')
        t.select_option('#delivery','warm')
        t.select_option('#reply','bright')
    t.click('#go');wait('!busy')
    assert t.evaluate('document.body.scrollWidth<=390 && parts.every(p=>p.end>p.start)')
    if k=='A quiet yes':
        assert t.evaluate("parts.map(p=>p.intent).join(',')==='hesitant,urgent,relieved,gentle' && parts.every(p=>!p.text.includes('['))")
    if k=='Ten cues':
        assert t.locator('article .pause').count()==2
        assert t.locator('article mark').count()==1
    if k=='When the fever broke':
        assert t.locator('article').count()==10
        assert t.evaluate("parts[2].kind==='wh' && parts[2].focus===0")
    if k=='Rapid replies':
        t.locator('article button').first.click()
        t.wait_for_function('player.paused && player.currentTime>0',timeout=6000)
        assert t.evaluate('Math.abs(player.currentTime-parts[0].end)<.12')
        print('Replay stopped at boundary',flush=True)
    with t.expect_download() as info:t.click('#nlp')
    info.value.save_as('/tmp/web-'+k+'.json')
    with t.expect_download() as dl:t.click('#save')
    dl.value.save_as('/tmp/web-'+k+'.wav')
    with wave.open(str(dl.value.path())) as w:print(w.getnframes()/24000,flush=True)
    if k==sys.argv[2]:
        t.click('#pin')
        assert t.is_visible('#saved')
        t.evaluate('ref.play()')
        t.wait_for_function('player.paused && !ref.paused')
        t.evaluate('ref.pause()')
        with t.expect_download() as dl2:t.click('#downloadRef')
        assert dl2.value.path().read_bytes()==dl.value.path().read_bytes()
        print('Pinned WAV identical',flush=True)
    elif k==sys.argv[-1]:
        assert t.evaluate('kept.url!==url && kept.text!==document.querySelector("#text").value')
        t.click('#restore')
        assert t.evaluate('kept.text===document.querySelector("#text").value && JSON.stringify(kept.settings)===JSON.stringify(settings())')
        t.click('#discard')
        assert t.is_hidden('#saved')
        print('Restored and discarded reference',flush=True)
 b.close()

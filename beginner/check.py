from pathlib import Path
from playwright.sync_api import sync_playwright
import fitz
folder=Path(__file__).resolve().parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium')
 p=b.new_page(viewport={'width':375,'height':820})
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.context.set_offline(True)
 p.set_content((folder/'start.html').read_text())
 assert not errors,errors
 p.screenshot(path='/tmp/sel-home.png')
 p.pdf(path=str(folder/'First-voices.pdf'),prefer_css_page_size=True,print_background=True)
 with fitz.open(folder/'First-voices.pdf') as book:
  print(len(book),[p.get_text()[:22] for p in book],flush=True)
  for i in [0,8,9]:book[i].get_pixmap(matrix=fitz.Matrix(.6,.6)).save('/tmp/sel%d.png'%i)
 def check():
  assert not errors,errors
  assert p.evaluate('document.body.scrollWidth<=375')
 for i in range(8):
  p.select_option('[aria-label=Lesson]',str(i))
  check()
  for j in range(2):
   p.evaluate('answer(%d,2);answer(%d,1)'%(j,j))
 assert p.inner_text('#count').startswith('16')
 for i in range(6):
  p.locator('nav button').nth(i).click();check()
  if i==1:
   p.screenshot(path='/tmp/sel-map.png')
   assert p.locator('.grid button').count()==18
   p.locator('.grid button').nth(11).click()
  if i==2:
   p.evaluate("""()=>{for(const k in D.signs){sign=k;for(step=1;step<=D.signs[k][2].length;step++)write()}}""")
   p.evaluate("step=1;sign='R17';write()")
   p.locator('canvas').scroll_into_view_if_needed()
   r=p.locator('canvas').bounding_box()
   p.mouse.move(r['x']+30,r['y']+10);p.mouse.down();p.mouse.move(r['x']+70,r['y']+100,steps=10);p.mouse.up()
   assert p.evaluate("document.querySelector('canvas').getContext('2d').getImageData(0,0,600,600).data.some(x=>x>0)")
  if i==3:
   p.evaluate("""()=>{for(let i=0;i<216;i++){
    mode=i%2;setIndex(i);const a=choices(i)
    if(new Set(a).size!=3)throw Error(i)
    grade(a.findIndex(x=>x!=all[i][1]));if(!document.querySelector('.reply'))throw Error(i)
    grade(a.indexOf(all[i][1]));if(!document.querySelector('.correct'))throw Error(i)
   }}""")
  if i==4:
   p.click('text=Play sound');p.wait_for_function("player.currentTime>0")
   p.evaluate("""async()=>{for(let j=0;j<30;j++){
    listening=j;listen();const opts=[...document.querySelectorAll('section .bar button')].map(b=>b.textContent)
    if(new Set(opts).size!=3||!opts.includes(sounds[j]))throw Error(j)
    hear(sounds[j]);let a=new Audio('data:audio/mpeg;base64,'+D.audio[sounds[j]])
    await new Promise((yes,no)=>{a.onloadedmetadata=yes;a.onerror=no})
    if(a.duration<0.2)throw Error('short')
   }}""")
 check()
 print('8 lessons, 16 checks, 48 signs, drawing, 216 practice items, 30 playable MP3s and mobile layout passed')
 b.close()

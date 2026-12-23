from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge')
 page=b.new_page(viewport={'width':390,'height':845})
 page.on('pageerror',lambda e: print(e))
 page.goto(__import__('pathlib').Path('standalone/index.html').resolve().as_uri())
 page.set_default_timeout(2500)
 click=lambda v:page.get_by_role('button',name=v,exact=True).first.click()
 for i in range(2):
  click('+ Zákazka')
  page.fill('[name=driver]','Test')
  page.fill('[name=task]','Lom')
  click('Uložiť')
  if i: assert 'Kolízia' in page.inner_text('#err');page.click('#cancel')
 click('Začať');page.reload();click('Ukončiť')
 for t,n in [('Technika',19),('Katalóg',65)]:
  click(t);assert page.locator('.row').count()==n
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 click('Nadrozmer')
 click('+ Plán')
 for k,v in dict(model='Test',trailer='TT12',mass=20000,tare=18000,len=6000,deck=10000,pos=1000,cg=3000,pin=0,axle=8000,weights='8000 10000 10000 10000').items():
  page.fill('[name='+k+']',str(v))
 result=''.join(page.inner_text('#out').split())
 assert result.count('10000kg')==2 and 'rozdiel0kg' in result,result
 click('Uložiť')
 page.reload()
 click('Nadrozmer')
 click('Otvoriť plán')
 assert page.input_value('[name=trailer]')=='TT12'
 page.click('#cancel')
 page.set_viewport_size({'width':1280,'height':800})
 click('Dispečing')
 assert page.locator('#list .row').count()==1
 print('OK')

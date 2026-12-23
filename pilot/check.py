from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge')
 page=b.new_page(viewport={'width':390,'height':845})
 page.on('pageerror',lambda e: print(e))
 page.goto(__import__('pathlib').Path('pilot/index.html').resolve().as_uri())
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
 print('OK')

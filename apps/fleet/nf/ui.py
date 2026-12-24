from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for w in [390,1250]:
  p=b.new_page(viewport={'width':w,'height':910});p.set_default_timeout(3700);p.on('pageerror',lambda e: print('ERROR',e));p.on('dialog',lambda d:d.accept());p.on('console',lambda e:print(e.text[:185]) if e.type=='error' else None)
  p.goto(Path('win/index.html').resolve().as_uri())
  p.wait_for_timeout(500)
  print(p.title(),p.evaluate("[typeof NF,typeof client, document.documentElement.scrollWidth]"))
  p.click('#accountOpen');p.screenshot(path=f'nf/user{w}.png')
  p.click('[data-page=device]');p.select_option('#theme','dark');p.click('[data-page=updates]')
  p.set_input_files('#offlineUpdate','nf/NEXUS-FLEET-0.3.0.nfu')
  p.wait_for_timeout(400);print(p.inner_text('#feedback'))
  p.click('#closePrefs')
  p.locator('nav button').nth(3).click()
  p.get_by_text('Otvoriť plán',exact=True).first.click()
  p.click('[data-v=orbit]');p.wait_for_timeout(500)
  print(p.inner_text('.note3')[:80]);p.close()

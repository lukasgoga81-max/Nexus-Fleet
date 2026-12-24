import json
from pathlib import Path
from playwright.sync_api import sync_playwright
test=Path('nf/old.html')
test.write_text(Path('win/index.html').read_text().replace('builtin="0.3.0"','builtin="0.2.9"'))
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox','--disable-gpu'])
 p=b.new_page();p.set_default_timeout(4500);p.on('pageerror',lambda e:print(e));p.on('dialog',lambda d:d.accept())
 p.goto(test.resolve().as_uri())
 p.click('#accountOpen');p.click('[data-page=updates]')
 assert p.evaluate("NF.version")=='0.2.9'
 p.evaluate("localStorage.setItem('test-after-update','ok')")
 pack=Path('nf/NEXUS-FLEET-0.3.0.nfu')
 obj=json.loads(pack.read_text())
 obj['data']='AAAA'+obj['data'][4:]
 p.set_input_files('#offlineUpdate',dict(name='corrupt.nfu',mimeType='application/json',buffer=json.dumps(obj).encode()))
 p.wait_for_timeout(300)
 assert 'súčet' in p.inner_text('#feedback'),p.inner_text('#feedback')
 obj['version']='9.0.0'
 p.set_input_files('#offlineUpdate',dict(name='changed.nfu',mimeType='application/json',buffer=json.dumps(obj).encode()))
 p.wait_for_timeout(300);assert 'podpis' in p.inner_text('#feedback')
 p.set_input_files('#offlineUpdate',str(pack));p.wait_for_timeout(1000)
 p.wait_for_selector('#accountOpen')
 assert p.evaluate("NF.version")=='0.3.0'
 assert p.evaluate("localStorage.getItem('test-after-update')")=='ok'
 print('signature, checksum, install, restart, retention passed')
test.unlink()

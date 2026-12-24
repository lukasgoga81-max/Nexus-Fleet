from playwright.sync_api import sync_playwright
from pathlib import Path
import time, json
rev=0;state=None;errors=[]
def route(r):
 global rev,state
 req=r.request;path=req.url.split('?')[0];data=req.post_data_json if req.post_data else {}
 def ok(x,code=200):
  r.fulfill(status=code,json=x,headers={'Access-Control-Allow-Origin':req.headers.get('origin','*'),'Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'GET,POST,OPTIONS,PUT,DELETE','Access-Control-Allow-Credentials':'true'})
 if req.method=='OPTIONS':return ok({})
 if path.endswith('/token'):return ok(dict(access_token='localtest',token_type='bearer',expires_in=3600,refresh_token='test',user=dict(id='u',email='admin@example.invalid')))
 if path.endswith('/logout'):return ok({})
 if path.endswith('/nf_update'):return ok(json.loads(Path('nf/latest.json').read_text()))
 if path.endswith('/nf_fleet'):
  a=data['action'];x=data['args']
  if a=='profile':return ok({'owner':True,'requests':[],'companies':[dict(id='company',name='Moja firma',role='admin')]})
  if a=='team':return ok([dict(id='u',email='admin@example.invalid',role='admin')])
  if a=='read':return ok(dict(rev=rev,state=state if x.get('rev')!=rev else None))
  if a=='write':
   if x['rev']!=rev:return ok(dict(message='CONFLICT'),409)
   state=x['state'];rev+=1;return ok(dict(rev=rev))
 print('Unexpected request',path);return ok({},500)
def wait(p, expr):
 for i in range(35):
  if p.evaluate(expr):return
  p.wait_for_timeout(100)
 raise Exception((expr,p.inner_text("#syncMark"),errors))
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox','--disable-gpu'])
 def page(w):
  p=b.new_page(viewport={'width':w,'height':920});p.set_default_timeout(3700);p.on('pageerror',lambda e: errors.append(str(e)));p.on('dialog',lambda d:d.accept())
  p.route('https://*.supabase.co/**',route)
  p.goto(Path('win/index.html').resolve().as_uri())
  p.click('#accountOpen');p.fill('#mail','admin@example.invalid');p.fill('#pw','example-not-real');p.click('#loginForm .primary')
  p.wait_for_timeout(650);print(p.inner_text('#feedback'),p.inner_text('#syncMark'),errors)
  assert p.evaluate("space.name")=='Moja firma'
  p.click('#closePrefs')
  return p
 a=page(1250);b2=page(390)
 a.evaluate("save({fleet:[{code:'NF-001',group:'Doprava',type:'Test',state:'Voľné'}],jobs:[],rigs:[]})");wait(a,'!dirty')
 b2.evaluate('sync()');assert b2.evaluate('db.fleet[0].code')=='NF-001'
 a.evaluate("save({...db,fleet:[{...db.fleet[0],code:'NF-002'}]})");wait(a,'!dirty')
 b2.evaluate("save({...db,fleet:[{...db.fleet[0],code:'NF-003'}]})");wait(b2,'conflict')
 b2.click('#accountOpen');b2.click('#useServer');wait(b2,"db.fleet[0].code==='NF-002'")
 b2.click('[data-page=identity]');b2.click('#logout');wait(b2,"!person");assert b2.evaluate("db.fleet.length")==19
 a.reload();wait(a,"space&&db.fleet[0].code==='NF-002'")
 print('OK two devices, conflict, logout, persisted session',errors);assert not errors

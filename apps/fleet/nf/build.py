from pathlib import Path as P
import base64
r=lambda x:P(x).read_text()
s=r('win/index.html').replace('0.2.0 · LOKÁLNE','0.3.0').replace('NEXUS FLEET • 0.2.0','NEXUS FLEET • 0.3.0').replace('Lokálna skúšobná verzia.','NEXUS FLEET · Záloha otvorenej evidencie.').replace('Nahradiť lokálne údaje zálohou?', 'Nahradiť otvorenú evidenciu zálohou? Pri otvorenej firme sa nahradia aj údaje na serveri.')
s=s.replace("default-src 'none';","default-src 'none'; connect-src https://naadnjlgfxstbkordwij.supabase.co;")
s=s.replace('</header>','</header>'+r('nf/settings.html')).replace('</style>',r('nf/prefs.css')+'</style>')
s=s.replace("function save(next){try{","function save(next){if(space)return pendingSave(next);try{")
s=s.replace("||!v.fleet.length||","||")
s=s.replace("const v=JSON.parse(await file.text()),str=", "const v=valid(JSON.parse(await file.text())),str=")
s=s.replace("$('backup').onclick=()=>{const a=", "$('backup').onclick=()=>{if(window.FleetNative)return FleetNative.exportData(JSON.stringify(db));const a=")
s=s.replace('()=>window.print()', '()=>window.FleetNative?FleetNative.printPlan():window.print()').replace('accept=".json"','accept="*/*"')
s=s.replace("link.target='_blank'","link.target=window.FleetNative?'_self':'_blank'")
s=s.replace("let selected=db.jobs.find","const originLocal=JSON.parse(JSON.stringify(db));let selected=db.jobs.find")
s=s.replace("if(!raw){","if(!raw){",1)
s=s.replace("let viewport3;", "let viewport3;")
s=s.replace("if(!available.length)return alert('Žiadna dostupná technika.","if(!available.length)return alert('Žiadna dostupná technika.")
i=s.rindex('</script>')
s=s[:i]+';\n</script><script>/*'+r('node_modules/@supabase/supabase-js/LICENSE')+'*/\n'+r('nf/lib.min.js').replace('</script','<\\/script')+'</script><script>\n'+r('nf/client.js')+s[i:]
P('nf/app.html').write_text(s)
boot=r('nf/boot.js').replace('__PUB__',r('nf/update.pub'))
out='<!doctype html><html lang="sk"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NEXUS FLEET</title><body style="font:16px system-ui;background:#102639;color:white">NEXUS FLEET · Načítavam…<script id="payload" type="text/plain">'+base64.b64encode(s.encode()).decode()+'</script><script>'+boot+'</script></body></html>'
P('win/index.html').write_text(out)
P('android/assets/index.html').write_text(out.replace('const shell="0.3.0"','const shell="0.3.1"'))

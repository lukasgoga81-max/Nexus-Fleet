from pathlib import Path
src=Path('release/NEXUS-FLEET-3D.html').read_text()
src=src.replace('NEXUS FLEET • Pracovný návrh','NEXUS FLEET • 0.2.0').replace('DEMO · LOKÁLNE','0.2.0 · LOKÁLNE').replace('Len skúšobné údaje.', 'Lokálna skúšobná verzia. Pred prenosom alebo odinštalovaním ulož zálohu JSON. Obnova nahradí údaje v tomto zariadení.')
src=src.replace('<meta charset="utf-8">','''<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; worker-src blob:; object-src 'none'; base-uri 'none'; form-action 'none'">''')
src=src.replace("if(!j.driver","if(!j.driver")
src=src.replace("if(j.load?.pair){let parts", """if(j.load?.shape&&!shapes.includes(j.load.shape))throw Error();
 if(j.load?.pair){let parts""")
src=src.replace('</style>',"""@media(max-width:600px){input,select,textarea{font-size:16px}button{min-height:38px}footer details{padding:10px 0}} @media print{dialog[open]{position:static!important;height:auto!important;max-height:none!important;overflow:visible!important}}
</style>""")
Path('win/index.html').write_text(src)
idx=src.index("$('backup').onclick=")
src=src[:idx]+"""$('backup').onclick=()=>FleetNative.exportData(JSON.stringify(db));
"""+src[src.index("$('restore').onchange=",idx):]
src=src.replace('()=>window.print()','()=>FleetNative.printPlan()').replace("link.target='_blank'","link.target='_self'").replace('accept=".json"','accept="application/json,*/*"')
Path('android/assets/index.html').write_text(src)

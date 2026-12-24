(async()=>{
const shell="0.3.0",builtin="0.3.0",key='__PUB__';
const decode=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
const newer=(a,b)=>{for(let i=0;i<3;i++){let d=Number(a.split('.')[i])-Number(b.split('.')[i]);if(d)return d>0}return false};
const store=(value)=>new Promise((resolve,reject)=>{
 const req=indexedDB.open('nf-packages',1);
 req.onupgradeneeded=()=>req.result.createObjectStore('files');
 req.onerror=()=>reject(req.error);req.onblocked=()=>reject(Error('Úložisko je obsadené.'));
 req.onsuccess=()=>{const db=req.result,t=db.transaction('files',value===undefined?'readonly':'readwrite'),o=t.objectStore('files');
 const job=value===undefined?o.get('active'):value?o.put(value,'active'):o.delete('active');
 t.oncomplete=()=>{db.close();resolve(job.result)};t.onabort=()=>{db.close();reject(Error('Nedostatok miesta pre aktualizáciu.'))}}
});
async function verify(p,body=false){
 if(!p||!/^\d{1,5}\.\d{1,5}\.\d{1,5}$/.test(p.version)||!/^\d+\.\d+\.\d+$/.test(p.minShell)||p.format!=='nf-update-1'||!/^[a-f0-9]{64}$/.test(p.sha256))throw Error('Neplatný balík NEXUS FLEET.');
 const k=await crypto.subtle.importKey('spki',decode(key),{name:'ECDSA',namedCurve:'P-256'},false,['verify']);
 const msg=[p.format,p.version,p.minShell,p.sha256].join('\n');
 if(!await crypto.subtle.verify({name:'ECDSA',hash:'SHA-256'},k,decode(p.sig),new TextEncoder().encode(msg)))throw Error('Neplatný podpis aktualizácie.');
 if(newer(p.minShell,shell))throw Error('Potrebná novšia aplikácia z GitHub Releases.');
 if(!body)return;
 if(!p.data||p.data.length>6500000)throw Error('Nesprávna veľkosť balíka.');
 const bytes=decode(p.data);
 const hex=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
 if(hex!==p.sha256)throw Error('Kontrolný súčet nesedí.');
 return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text()
}
let version=builtin,html,problem='';
try{
 const p=await store();
 if(p&&newer(p.version,builtin)){
 if(sessionStorage.getItem('nf-loading')===p.version)throw Error('Nedokončený štart.');
 html=await verify(p,true);version=p.version;sessionStorage.setItem('nf-loading',version)
 }
}catch(e){html=null;version=builtin;problem='Spustená vstavaná verzia. '+e.message;sessionStorage.removeItem('nf-loading')}
window.NF={version,shell,newer,verify,problem,ready:()=>sessionStorage.removeItem('nf-loading'),install:async p=>{await verify(p,true);if(!newer(p.version,version))throw Error('Balík nie je novší ako spustená verzia.');await store(p);location.reload()}};
if(!html)html=new TextDecoder().decode(decode(document.getElementById('payload').textContent));
document.open();document.write(html);document.close()
})().catch(e=>{document.body.textContent='NEXUS FLEET · '+e.message})

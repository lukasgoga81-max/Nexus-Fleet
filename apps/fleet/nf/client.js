const server='https://naadnjlgfxstbkordwij.supabase.co';
const client=makeClient(server,'sb_publishable_fy6zjleqQTZmRu5ToX8Xqg_EjKVUiev',{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:false,storageKey:'nf-session-v1'}});
const readSetting=(k,v)=>{try{return localStorage.getItem('nf-'+k)??v}catch{return v}};
const setting=(k,v)=>localStorage.setItem('nf-'+k,v);
let person=null,profile=null,space=null,epoch=0,editSeq=0,revision=0,dirty=false,conflict=false,busy=false,writing=false,clock,offer=null;
const roles={admin:'Správca',dispatcher:'Dispečer',manager:'Manažér'};
const feedback=s=>$('feedback').textContent=s;
function status(s,bad=false){
 $('syncMark').textContent=s;$('syncMark').className=bad?'warn':'';
 $('cloudInfo').textContent=space?space.name+' · '+roles[space.role]+' · '+s:'Lokálne údaje sa neodosielajú.';
 $('modeName').textContent=space?.name||'Lokálne údaje';
 $('syncNow').disabled=!space;
 $('conflicts').hidden=!conflict;
 $('firstCopy').hidden=!space||space.role!=='admin'||revision!==0||dirty||db.fleet.length>0;
 $('adminBox').hidden=space?.role!=='admin'
}
function friendly(e){
 const s=e?.message||String(e);
 for(const [k,v] of Object.entries({'Invalid login':'Nesprávny e-mail alebo heslo.','Email not confirmed':'Najskôr potvrď e-mail.','VERIFY_EMAIL':'Najskôr potvrď e-mail.','rate limit':'Príliš veľa pokusov. Skús to neskôr.','USER_MISSING':'Zadaj iný, už overený účet.','NO_ACCESS':'Účet nemá prístup. Obnov prístupy.','NAME':'Názov musí mať 2 až 120 znakov.','Failed to fetch':'Server nie je dostupný. Skontroluj internet.','Password should':'Použi dlhšie heslo.','already registered':'Tento e-mail už má účet.'}))if(s.includes(k))return v;
 return s.slice(0,200)
}
const rpc=async(action,args={})=>{
 const {data,error}=await client.rpc('nf_fleet',{action,args}).abortSignal(AbortSignal.timeout(18000));
 if(error)throw error;return data
};
function page(id){
 for(const b of document.querySelectorAll('.ptabs button')){b.classList.toggle('on',b.dataset.page===id);$(b.dataset.page).hidden=b.dataset.page!==id}
 feedback('');$('prefs').scrollTop=0
}
function openPrefs(id){if(!$('prefs').open)$('prefs').showModal();page(id)}
$('accountOpen').onclick=()=>openPrefs(person?'office':'identity');
$('closePrefs').onclick=()=>$('prefs').close();
$('prefs').onclose=()=>{$('pw').value='';$('newPass').value=''};
document.querySelectorAll('.ptabs button').forEach(b=>b.onclick=()=>page(b.dataset.page));
function run(fn){return async e=>{
 e?.preventDefault();if(busy)return;busy=true;feedback('Pracujem…');
 try{const msg=await fn();feedback(typeof msg==='string'?msg:'')}catch(err){feedback(friendly(err))}finally{busy=false}
}}
function valid(v){
 const str=x=>typeof x==='string'&&x.trim().length;
 if(!v||!Array.isArray(v.fleet)||!Array.isArray(v.jobs)||!v.fleet.every(a=>[a.code,a.type,a.group,a.state].every(str))||new Set(v.fleet.map(x=>norm(x.code))).size!==v.fleet.length)throw Error('Chybná evidencia techniky.');
 if(v.rigs&&(!Array.isArray(v.rigs)||!v.rigs.every(validRig)))throw Error('Chybné karty súprav.');
 for(const j of v.jobs){
 if(![j.driver,j.task,j.day,j.start,j.end,j.state].every(str)||!v.fleet.some(x=>x.code===j.code))throw Error('Neplatná zákazka.');
 const l=j.load;if(!l)continue;
 if(!str(l.model)||!str(l.trailer)||!Object.values(l).every(x=>typeof x==='string')||l.shape&&!shapes.includes(l.shape))throw Error('Neplatný plán.');
 if(l.pair){const pair=JSON.parse(l.pair);if(!Array.isArray(pair)||pair.length!==2||!pair.every(validRig)||pair[0].id!==j.code||rid(pair[1].id)!==rid(l.trailer))throw Error('Neplatná zostava.')}
 }
 return v
}
function draw(v){
 db=v;selected=null;$('fields').replaceChildren();$('garage').replaceChildren();$('msg').textContent='';choose(0)
}
const draftKey=()=> 'nf-draft-'+person.id+'-'+space.id;
function pendingSave(v){
 if(space.role==='manager'){alert('Tento účet má iba právo čítať.');return false}
 if(conflict){alert('Najskôr vyrieš konflikt v nastaveniach firmy.');return false}
 try{
 valid(v);
 const draft=JSON.stringify({rev:revision,state:v});
 if(new Blob([draft]).size>4200000)throw Error('Záloha je príliš veľká.');
 localStorage.setItem(draftKey(),draft);
 db=v;dirty=true;editSeq++;render();status('Čaká na odoslanie');void sync();return true
 }catch(e){alert('Neuložené. '+friendly(e));return false}
}
function setProfileUI(){
 $('sessionBox').hidden=!person;$('loginForm').hidden=!!person;$('officeGuest').hidden=!!person;$('org').hidden=!person;
 $('who').textContent=person?.email||'';$('identityNote').textContent=profile?.owner?'Správca NEXUS FLEET':'Prihlásený účet';
 $('orgSelect').replaceChildren(new Option('Lokálne údaje',''));$('requests').replaceChildren();$('team').replaceChildren();$('renameTo').value='';$('member').value='';$('companyInput').value='';
 if(!profile)return;
 for(const c of profile.companies)$('orgSelect').add(new Option(c.name+' · '+roles[c.role],c.id));
 $('orgSelect').value=space?.id||'';
 $('pending').textContent=profile.pending?'Čaká na schválenie · '+profile.pending:'';
 $('requestBox').open=!profile.companies.length;
 if(profile.owner){
 $('requests').append(el('h3','Žiadosti o firmu · '+profile.requests.length));
 for(const r of profile.requests){
 const row=el('div',r.name+' · '+r.email+' ');
 for(const [a,title] of [['approve','Schváliť'],['reject','Zamietnuť']]){
 const b=el('button',title);b.onclick=run(async()=>{if(confirm(title+' žiadosť pre '+r.name+'?')){await rpc(a,{id:r.id});await refresh()}});row.append(b)
 }
 $('requests').append(row)
 }
 }
}
function resetLocal(){
 epoch++;space=null;dirty=conflict=writing=false;revision=editSeq=0;
 raw=localStorage.getItem(key);locked=false;
 let data=originLocal;
 try{if(raw)data=JSON.parse(raw)}catch{locked=true}
 draw(data);status(person?'Lokálny režim':'Bez prihlásenia');setProfileUI()
}
async function team(){
 if(space?.role!=='admin')return;
 const mark=epoch,list=await rpc('team',{company:space.id});
 if(mark!==epoch)return;
 $('renameTo').value=space.name;$('team').replaceChildren();
 for(const x of list){
 const row=el('div',x.email+' · '+(roles[x.role]||x.role)+' ');
 if(['manager','dispatcher'].includes(x.role)){
 const b=el('button','Odobrať');b.onclick=run(async()=>{if(confirm('Odobrať prístup pre '+x.email+'?')){await rpc('remove',{company:space.id,id:x.id});await team()}});row.append(b)
 }
 $('team').append(row)
 }
}
async function switchTo(id,force=false){
 if(!force&&(dirty||writing))throw Error('Pred prepnutím synchronizuj zmeny alebo ich zálohuj a načítaj server.');
 if(!id){resetLocal();if(person)setting('space-'+person.id,'local');return}
 const c=profile.companies.find(x=>x.id===id);if(!c)throw Error('Firma nedostupná.');
 const mark=epoch;const v=await rpc('read',{company:id});
 if(mark!==epoch||$('dlg').open||writing||dirty&&!force)throw Error('Prepnutie bolo prerušené. Skús znova.');
 const slot='nf-draft-'+person.id+'-'+id;
 const draft=!force&&localStorage.getItem(slot)?JSON.parse(localStorage.getItem(slot)):null;
 const data=valid(draft?.state||v.state||{fleet:[],jobs:[],rigs:[]});
 if(force)localStorage.removeItem(slot);
 epoch++;space=c;revision=draft?.rev??v.rev;editSeq=0;locked=c.role==='manager';dirty=!!draft;conflict=dirty&&(draft.rev!==v.rev||locked);writing=false;
 setting('space-'+person.id,id);draw(data);setProfileUI();
 status(conflict?'Konflikt · otvor nastavenia firmy':dirty?'Čaká na odoslanie':'Synchronizované · rev. '+revision,conflict);
 if(dirty&&!conflict)void sync();
 await team()
}
async function sync(){
 if(!space||writing||conflict||(!dirty&&$('dlg').open))return;
 const mark=epoch,seq=editSeq,org=space.id,write=dirty;
 writing=true;
 try{
 const result=await rpc(write?'write':'read',{company:org,rev:revision,...(write?{state:db}:{})});
 if(mark!==epoch)return;
 if(write){
 revision=result.rev;
 if(editSeq===seq){localStorage.removeItem(draftKey());dirty=false}
 else localStorage.setItem(draftKey(),JSON.stringify({rev:revision,state:db}))
 }else if(!dirty&&!$('dlg').open&&result.rev!==revision){
 draw(valid(result.state));revision=result.rev
 }
 status(dirty?'Čaká na odoslanie':'Synchronizované · rev. '+revision+' · '+new Date().toLocaleTimeString('sk-SK'))
 }catch(e){
 if(mark!==epoch)return;
 if(e.message==='NO_ACCESS'){resetLocal();status('Prístup zrušený · lokálny režim',true);return}
 conflict=e.message==='CONFLICT';
 status(conflict?'Konflikt · zálohuj zmeny v nastaveniach firmy':(dirty?'Zmeny čakajú · ':'')+friendly(e),true)
 }finally{
 if(mark===epoch){writing=false;if(dirty&&!conflict&&editSeq!==seq)setTimeout(sync,80)}
 }
}
function schedule(){
 clearInterval(clock);const sec=Number($('interval').value);
 if(sec)clock=setInterval(()=>{if(!document.hidden&&!busy)void sync()},sec*1000)
}
window.addEventListener('online',()=>sync());
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!busy)void sync()});
async function refresh(first=false){
 const v=await rpc('profile');profile=v;
 if(space&&!v.companies.some(c=>c.id===space.id))resetLocal();
 setProfileUI();
 const last=readSetting('space-'+person.id,'');
 if(first&&last!=='local'&&v.companies.length)await switchTo(v.companies.find(c=>c.id===last)?.id||v.companies[0].id);
 else if(space){space=v.companies.find(c=>c.id===space.id);locked=space.role==='manager';status('Prístupy obnovené');await team()}
 if(first&&$('autoUpdate').checked)void checkVersion(false)
}
async function connected(user){
 person=user;setProfileUI();status('Načítavam firmy…');
 try{await refresh(true);if(!space)status('Lokálny režim · vyber firmu')}catch(e){status('Lokálny režim · obnov prístupy',true);throw e}
}
const credentials=()=>({email:$('mail').value.trim(),password:$('pw').value});
$('loginForm').onsubmit=run(async()=>{
 const {data,error}=await client.auth.signInWithPassword(credentials());$('pw').value='';if(error)throw error;
 await connected(data.user);page('office');return space?'Prihlásenie úspešné.':'Požiadaj o firmu alebo o priradenie k existujúcej firme.'
});
$('register').onclick=run(async()=>{
 if(!$('loginForm').reportValidity())return;
 const input=credentials();if(input.password.length<10)throw Error('Použi aspoň 10 znakov.');
 const {error}=await client.auth.signUp(input);$('pw').value='';if(error)throw error;
 return 'Skontroluj e-mail aj spam. Po potvrdení sa vráť do aplikácie a prihlás sa.'
});
$('again').onclick=run(async()=>{
 if(!$('mail').reportValidity())return;
 const {error}=await client.auth.resend({type:'signup',email:credentials().email});if(error)throw error;return 'Skontroluj doručenú poštu.'
});
$('savePass').onclick=run(async()=>{
 const password=$('newPass').value;if(password.length<10)throw Error('Použi aspoň 10 znakov.');
 const {error}=await client.auth.updateUser({password});$('newPass').value='';if(error)throw error;return 'Heslo bolo zmenené.'
});
$('logout').onclick=run(async()=>{
 if(writing||dirty)throw Error('Najskôr synchronizuj alebo zálohuj a vyrieš neodoslané zmeny.');
 const {error}=await client.auth.signOut({scope:'local'});if(error)throw error;
 clearSession();return 'Odhlásené na tomto zariadení.'
});
function clearSession(){
 person=profile=null;if($('dlg').open)$('dlg').close();
 $('mail').value='';$('pw').value='';$('newPass').value='';$('pending').textContent='';offer=null;
 $('upgrade').hidden=$('installUpdate').hidden=$('delay').hidden=true;
 resetLocal();page('identity')
}
client.auth.onAuthStateChange((event)=>{if(event==='SIGNED_OUT'&&person)clearSession()});
$('reloadProfile').onclick=run(()=>refresh());
$('switchOrg').onclick=run(()=>switchTo($('orgSelect').value));
$('syncNow').onclick=run(()=>sync());
$('sendRequest').onclick=run(async()=>{await rpc('request',{name:$('companyInput').value});await refresh();return 'Žiadosť bola uložená.'});
$('rename').onclick=run(async()=>{await rpc('rename',{company:space.id,name:$('renameTo').value});await refresh();return 'Názov bol zmenený.'});
$('grant').onclick=run(async()=>{await rpc('add',{company:space.id,email:$('member').value,role:$('access').value});$('member').value='';await team();return 'Prístup bol uložený.'});
$('draftBackup').onclick=$('exportNow').onclick=()=>$('backup').click();
$('useServer').onclick=run(async()=>{if(confirm('Zahodiť miestne neodoslané zmeny a načítať firemnú verziu?'))await switchTo(space.id,true)});
$('firstCopy').onclick=run(async()=>{
 if(!space||revision!==0||dirty||space.role!=='admin')return;
 const src=localStorage.getItem(key);if(!src)throw Error('Lokálne sú len ukážkové údaje. Vytvor techniku alebo obnov vlastnú zálohu.');
 const v=valid(JSON.parse(src));
 if(confirm('Preniesť lokálnu evidenciu do firmy '+space.name+'? Skontroluj, či neobsahuje DEMO údaje. Technika '+v.fleet.length+', zákazky '+v.jobs.length+'.'))pendingSave(v)
});
function theme(){
 const v=$('theme').value;document.documentElement.classList.toggle('night',v==='dark'||v==='auto'&&matchMedia('(prefers-color-scheme: dark)').matches)
}
$('theme').value=readSetting('theme','auto');theme();
$('theme').onchange=()=>{setting('theme',$('theme').value);theme()};
matchMedia('(prefers-color-scheme: dark)').addEventListener('change',theme);
$('interval').value=readSetting('interval','30');$('interval').onchange=()=>{setting('interval',$('interval').value);schedule()};schedule();
$('version').textContent='NEXUS FLEET '+NF.version+' · aplikácia '+NF.shell;
$('autoUpdate').checked=readSetting('updates','yes')==='yes';
$('autoUpdate').onchange=()=>setting('updates',$('autoUpdate').checked?'yes':'no');
$('upgrade').onclick=()=>openPrefs('updates');
async function releaseData(download){
 const {data,error}=await client.rpc('nf_update',{download}).abortSignal(AbortSignal.timeout(45000));
 if(error)throw error;
 if(!data)throw Error('Aktualizačný kanál vyžaduje prístup do firmy.');return data
}
async function checkVersion(manual){
 if(!manual&&Number(readSetting('later','0'))>Date.now())return;
 try{
 if(!person)throw Error('Najskôr sa prihlás.');
 $('updateStatus').textContent='Overujem podpis a verziu…';
 const m=await releaseData(false);await NF.verify(m);
 const available=NF.newer(m.version,NF.version);
 offer=available?m:null;
 $('upgrade').hidden=$('installUpdate').hidden=$('delay').hidden=!available;
 $('upgrade').textContent='Aktualizácia '+m.version;
 $('updateStatus').textContent=available?'Dostupná verzia '+m.version+'. Pred reštartom dokonči úpravy.':'Používaš aktuálnu verziu '+NF.version+'.'
 }catch(e){$('updateStatus').textContent=friendly(e)}
}
function canRestart(){
 if(writing||dirty||conflict||$('dlg').open)throw Error('Najskôr dokonči úpravy a synchronizáciu.');
}
$('checkUpdate').onclick=run(()=>checkVersion(true));
$('delay').onclick=()=>{setting('later',String(Date.now()+86400000));$('upgrade').hidden=true;$('updateStatus').textContent='Kontrola odložená o 24 hodín.'};
$('installUpdate').onclick=run(async()=>{
 canRestart();const p=await releaseData(true);if(!offer||offer.sha256!==p.sha256)throw Error('Skontroluj verziu znova.');
 canRestart();await NF.install(p)
});
$('offlineUpdate').onchange=run(async()=>{
 const f=$('offlineUpdate').files[0];$('offlineUpdate').value='';if(!f)return;
 if(f.size>6600000)throw Error('Veľký súbor. Vyber balík .nfu.');
 const p=JSON.parse(await f.text());await NF.verify(p,true);
 if(!NF.newer(p.version,NF.version))throw Error('Balík nie je novší ako spustená verzia.');
 canRestart();if(confirm('Použiť overenú verziu '+p.version+' a reštartovať?'))await NF.install(p)
});
page('identity');setProfileUI();status(NF.problem||'Bez prihlásenia');
client.auth.getSession().then(async({data,error})=>{
 if(error)throw error;
 if(data.session)await connected(data.session.user)
}).catch(e=>status(friendly(e),true));
NF.ready();

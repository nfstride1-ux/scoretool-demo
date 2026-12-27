/* Cloud sync (1 Dec 2026, Nathe: "Cloud sync free for everyone, start building"). Plan: /workspace/scoretool-cloud-sync/plan.md.
   Opt in from Me > Sync my scores. Sign-in is the Google / Apple sign-in ScoreTool already has (Supabase, same session key as Plans).
   Only this archer's main record (KEY: scoretool.v1 or scoretool.v1.<id>) is synced. Lingkana keys, the Archery Calendar link,
   photos and every other localStorage key are never read or written here.
   Safety rules:
   - Before the first sync on a phone, a full copy of the archer's record is kept on the phone (scoretool.acct.cloud.presync.<id>). Never deleted by the app.
   - Merge, never replace. A blank phone only downloads. A record is only removed when it was removed on another device and is unchanged here.
   - Removals are kept 30 days (on the phone and in the cloud) and can be put back from Recently removed.
   - More than LIMIT removals in one sync: the sync stops and asks first.
   - The same item changed on two devices: both are kept and the archer picks one.
   - Nothing is applied while a card is being scored. */
(function(){
const SB='https://sllsqpfqwckwtljzjxli.supabase.co',PUB='sb_publishable_t2g3KYdoGeTtcXTO-URK9g_Nf69SEFq',AUTHK='scoretool.stripe.auth',TBL='scoretool_sync';
const LIMIT=3,DAY=864e5,KEEP=30*DAY,SEP='\u0001';
/* phone-only settings and one-off flags: not synced */
const DEVICE=new Set(['profile','unlocked','sampleCleaned','presetSeeded','coachSeeded','diarySeeded','bowsSeeded','hideFace','sbarSide','rot','cb','lastRound','lastDisc','statsMore','lgNextBtn','fpVolShown','fpHold']);
const isObj=v=>!!v&&typeof v==='object'&&!Array.isArray(v);
function stab(v){if(v===undefined||typeof v==='function')return'null';if(v===null||typeof v!=='object')return JSON.stringify(v);
 if(Array.isArray(v))return'['+v.map(stab).join(',')+']';return'{'+Object.keys(v).sort().filter(k=>v[k]!==undefined&&typeof v[k]!=='function').map(k=>JSON.stringify(k)+':'+stab(v[k])).join(',')+'}'}
function hash(v){const s=stab(v);let a=0xdeadbeef,b=0x41c6ce57;for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);a=Math.imul(a^c,2654435761);b=Math.imul(b^c,1597334677)}
 a=Math.imul(a^(a>>>16),2246822507)^Math.imul(b^(b>>>13),3266489909);b=Math.imul(b^(b>>>16),2246822507)^Math.imul(a^(a>>>13),3266489909);return(b>>>0).toString(36)+'.'+(a>>>0).toString(36)+'.'+s.length}
const clone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
/* S -> records. Arrays: each item with an id is its own record (rid "i:<id>"); items without an id go together in rid "*".
   Anything else is one record (rid "="). */
function extract(o){const M=new Map();if(!isObj(o))return M;
 for(const k of Object.keys(o)){if(DEVICE.has(k)||k[0]==='_'||o[k]===undefined||typeof o[k]==='function')continue;const v=o[k];
  if(Array.isArray(v)){const seen=new Set(),left=[];
   for(const x of v){const id=isObj(x)&&x.id!=null&&x.id!==''?String(x.id):null;if(id!==null&&!seen.has(id)){seen.add(id);M.set(k+SEP+'i:'+id,{type:k,rid:'i:'+id,data:x})}else left.push(x)}
   if(left.length)M.set(k+SEP+'*',{type:k,rid:'*',data:left})}
  else M.set(k+SEP+'=',{type:k,rid:'=',data:v})}
 return M}
/* union merge for the rare case both sides changed something that is not a single item: nothing is dropped */
function deepMerge(l,r){if(isObj(l)&&isObj(r)){const o={...r};for(const k of Object.keys(l))o[k]=k in r?deepMerge(l[k],r[k]):l[k];return o}
 if(Array.isArray(l)&&Array.isArray(r)){const out=l.slice(),ids=new Set(l.filter(x=>isObj(x)&&x.id!=null).map(x=>String(x.id))),js=new Set(l.map(stab));
  for(const x of r){if(isObj(x)&&x.id!=null){if(!ids.has(String(x.id))){ids.add(String(x.id));out.push(x)}}else if(!js.has(stab(x))){js.add(stab(x));out.push(x)}}return out}
 return l===undefined?r:l}
/* the merge. base = {rk: hash at last good sync}. rows = cloud rows for this archer. Returns what to do; changes nothing. */
function plan(o,base,rows){const L=extract(o),R=new Map();for(const r of rows||[])R.set(r.type+SEP+r.rid,r);
 const out={set:new Map(),del:[],up:[],rdel:[],conflicts:[],base:Object.assign({},base||{})};
 const keys=new Set([...L.keys(),...R.keys(),...Object.keys(base||{})]);
 for(const rk of keys){const l=L.get(rk),r=R.get(rk),b=(base||{})[rk],i=rk.indexOf(SEP),type=rk.slice(0,i),rid=rk.slice(i+1);
  const live=!!(r&&!r.deleted&&r.data!==undefined&&r.data!==null),hl=l?hash(l.data):null,hr=live?hash(r.data):null;
  if(l&&live){if(hl===hr){out.base[rk]=hl;continue}
   const lc=hl!==b,rc=hr!==b;
   if(!lc){out.set.set(rk,r.data);out.base[rk]=hr;continue}
   if(!rc){out.up.push({type,rid,data:l.data,deleted:false});out.base[rk]=hl;continue}
   if(rid.startsWith('i:')){out.conflicts.push({rk,type,rid,local:l.data,remote:r.data,at:r.updated_at||''});continue}
   const m=deepMerge(l.data,r.data);out.set.set(rk,m);out.up.push({type,rid,data:m,deleted:false});out.base[rk]=hash(m);continue}
  if(l){/* not live in the cloud */
   if(r&&r.deleted&&b!==undefined&&hl===b){out.del.push({rk,type,rid,data:l.data});continue}/* removed on another device, unchanged here */
   out.up.push({type,rid,data:l.data,deleted:false});out.base[rk]=hl;continue}/* new here, or changed here (kept) */
  if(live){if(b===undefined||hr!==b){out.set.set(rk,r.data);out.base[rk]=hr;continue}/* new elsewhere, or edited elsewhere after a removal here: kept */
   out.rdel.push({rk,type,rid,data:r.data});continue}/* removed on this device */
  delete out.base[rk]}
 return out}
/* apply record changes to an archer object in place. Unchanged items keep their identity. */
function applyTo(o,set,dels){const by={};const touch=(rk,v,del)=>{const i=rk.indexOf(SEP),k=rk.slice(0,i),rid=rk.slice(i+1);(by[k]=by[k]||{set:{},del:{}});if(del)by[k].del[rid]=1;else by[k].set[rid]=v};
 set.forEach((v,rk)=>touch(rk,v,false));(dels||[]).forEach(rk=>touch(rk,null,true));
 for(const k of Object.keys(by)){const c=by[k],sr=c.set,dr=c.del;
  if('='in sr){o[k]=clone(sr['=']);continue}if(dr['=']){delete o[k];continue}
  const cur=Array.isArray(o[k])?o[k]:[],seen=new Set(),out=[];let leftDone=false;
  const leftNew=('*'in sr)?clone(sr['*']):(dr['*']?[]:null);
  for(const x of cur){const id=isObj(x)&&x.id!=null&&x.id!==''?String(x.id):null;
   if(id!==null&&!seen.has(id)){seen.add(id);const rid='i:'+id;if(dr[rid])continue;if(rid in sr){out.push(clone(sr[rid]));continue}out.push(x);continue}
   if(leftNew===null){out.push(x);continue}if(!leftDone){leftDone=true;out.push(...leftNew)}}
  if(leftNew!==null&&!leftDone)out.push(...leftNew);
  for(const rid of Object.keys(sr)){if(!rid.startsWith('i:'))continue;if(!seen.has(rid.slice(2))){seen.add(rid.slice(2));out.push(clone(sr[rid]))}}
  o[k]=out}
 return o}
window.STSYNC_ENGINE={extract,plan,applyTo,hash,deepMerge,LIMIT};
if(typeof document==='undefined'||typeof localStorage==='undefined')return;

/* ---------- phone side ---------- */
const E=window.EXTRA_VIEWS=window.EXTRA_VIEWS||{};
const h=t=>String(t??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const tid=()=>(typeof TESTER!='undefined'&&TESTER&&TESTER.id)||'nathe';
const tname=()=>(typeof TESTER!='undefined'&&TESTER&&(TESTER.short||TESTER.name))||(typeof S!='undefined'&&S&&S.profile)||'you';
const MK=()=>'scoretool.acct.cloud.'+tid(),TK=()=>'scoretool.acct.cloud.trash.'+tid(),PK=()=>'scoretool.acct.cloud.presync.'+tid(),PEND='scoretool.acct.cloud.pending';
const rd=k=>{try{return JSON.parse(localStorage.getItem(k)||'null')}catch(e){return null}};
const meta=()=>Object.assign({on:false,pid:'',uid:'',email:'',base:{},last:'',conflicts:[],ask:null,note:''},rd(MK())||{});
const putMeta=m=>{try{localStorage.setItem(MK(),JSON.stringify(m));return true}catch(e){return false}};
const trash=()=>(rd(TK())||[]).filter(x=>x&&Date.now()-x.at<KEEP);
/* Recently removed = removed here by a sync (phone bin) + removed on any device (cloud, 30 days), not already back on this device */
function bin(){const L=typeof S!='undefined'?extract(S):new Map(),seen=new Set(),out=[];
 for(const t of [...trash(),...((meta().cloudRemoved)||[])]){if(!t||!t.data||Date.now()-t.at>=KEEP)continue;const rk=t.type+SEP+t.rid;if(seen.has(rk)||L.has(rk))continue;seen.add(rk);out.push(t)}
 return out.sort((a,b)=>b.at-a.at)}
const putTrash=a=>{try{localStorage.setItem(TK(),JSON.stringify(a.filter(x=>Date.now()-x.at<KEEP)))}catch(e){}};
const devId=()=>{let d=localStorage.getItem('scoretool.acct.cloud.device');if(!d){d=Math.random().toString(36).slice(2,10);try{localStorage.setItem('scoretool.acct.cloud.device',d)}catch(e){}}return d};
const scoring=()=>typeof cur!='undefined'&&!!cur;
const here=()=>typeof view!='undefined'&&view==='lab_sync';
const redraw=()=>{if(here()&&typeof render==='function'&&!scoring())render()};
let busy=false,status='',lastErr='';
/* ---- server ---- */
function auth(){const a=rd(AUTHK);if(!a||!a.access_token)return null;return window.stAuthLatest?window.stAuthLatest(a):a}
async function refresh(a){try{if(window.stAuthLatest){const n=window.stAuthLatest(a);if(!n)return '';if(n.access_token&&n.access_token!==a.access_token)return n.access_token}const r=await fetch(SB+'/auth/v1/token?grant_type=refresh_token',{method:'POST',headers:{'Content-Type':'application/json',apikey:PUB,Authorization:'Bearer '+PUB},body:JSON.stringify({refresh_token:a.refresh_token})});
 if(!r.ok)return '';const j=await r.json();if(!j.access_token)return '';const o={access_token:j.access_token,refresh_token:j.refresh_token||a.refresh_token,email:a.email||''};localStorage.setItem(AUTHK,JSON.stringify(o));if(window.stAuthSaved)window.stAuthSaved(o);return j.access_token}catch(e){return ''}}
class SyncErr extends Error{constructor(kind,msg){super(msg||kind);this.kind=kind}}
async function api(path,opt){let a=auth();if(!a)throw new SyncErr('signedout');
 const go=t=>fetch(SB+path,Object.assign({},opt,{headers:Object.assign({apikey:PUB,Authorization:'Bearer '+t,'Content-Type':'application/json',Accept:'application/json'},(opt&&opt.headers)||{})}));
 let r;try{r=await go(a.access_token);if(r.status===401&&a.refresh_token){const t=await refresh(a);if(t)r=await go(t)}}catch(e){throw new SyncErr('offline')}
 if(r.status===401)throw new SyncErr('signedout');
 if(!r.ok){let j=null;try{j=await r.json()}catch(e){}const c=String(j&&j.code||'');if(r.status===404||/PGRST20[25]|42P01/.test(c))throw new SyncErr('notready');throw new SyncErr('server',String(r.status))}
 const t=await r.text();return t?JSON.parse(t):null}
async function whoAmI(){const j=await api('/auth/v1/user',{method:'GET'});if(!j||!j.id)throw new SyncErr('signedout');return{uid:String(j.id),email:String(j.email||'')}}
async function pull(pid){const out=[];for(let off=0;;off+=1000){const j=await api('/rest/v1/'+TBL+'?select=type,rid,data,deleted,deleted_at,updated_at&pid=eq.'+encodeURIComponent(pid)+'&order=type,rid&limit=1000&offset='+off,{method:'GET'});
 out.push(...(j||[]));if(!j||j.length<1000)break}return out}
async function push(uid,pid,list){for(let i=0;i<list.length;i+=200){const body=list.slice(i,i+200).map(x=>({user_id:uid,pid,type:x.type,rid:x.rid,data:x.data===undefined?null:x.data,deleted:!!x.deleted,deleted_at:x.deleted?new Date().toISOString():null,device:devId()}));
 await api('/rest/v1/'+TBL+'?on_conflict=user_id,pid,type,rid',{method:'POST',headers:{Prefer:'resolution=merge-duplicates,return=minimal'},body:JSON.stringify(body)})}}
async function profiles(){const j=await api('/rest/v1/'+TBL+'?select=pid,data&type=eq._profile&rid=eq.%3D',{method:'GET'});return(j||[]).map(r=>({pid:r.pid,name:(r.data&&r.data.name)||r.pid}))}
/* ---- one sync ---- */
function label(type,data){const d=data||{};
 if(type==='sessions'){let t='';try{if(typeof total==='function'&&Array.isArray(d.ends))t=' · '+total(d)}catch(e){}return(d.date||'')+' · '+(d.round||'Round')+t}
 const nm={diary:'Diary',bows:'Bow',setup:'Setup',best:'Best',plots:'Plot',customRounds:'Custom round',notes:'Notes',tune:'Tune',arrowSets:'Arrows',matches:'Match',coaches:'Coach'}[type]||type;
 const t=d.name||d.title||d.round||d.text||d.date||'';return nm+(t?': '+String(t).slice(0,40):'')}
async function syncNow(opts){opts=opts||{};let m=meta();if(!m.on||busy)return;if(scoring()&&!opts.force){status='Waiting until you finish scoring.';return}
 if(typeof navigator!='undefined'&&navigator.onLine===false){status='No signal. Your scores are safe on this device and will sync later.';redraw();return}
 busy=true;status='Syncing…';lastErr='';redraw();
 try{
  if(!localStorage.getItem(PK())){try{localStorage.setItem(PK(),JSON.stringify({at:new Date().toISOString(),key:KEY,data:localStorage.getItem(KEY)}))}catch(e){throw new SyncErr('space')}}
  const who=await whoAmI();if(m.uid&&m.uid!==who.uid){m.base={};m.conflicts=[];m.pid=''}m.uid=who.uid;m.email=who.email;
  if(!m.pid){const P=await profiles();const mine=P.find(p=>p.pid===tid());
   if(mine||!P.length){m.pid=tid()}else{m.ask={kind:'profile',list:P};putMeta(m);status='';return}}
  const rows=await pull(m.pid);
  const live=rows.filter(r=>r.type!=='_profile');
  const p=plan(S,m.base,live);
  const removals=p.del.length+p.rdel.length;
  if(removals>LIMIT&&opts.removals!=='remove'&&opts.removals!=='keep'){m.ask={kind:'removals',n:removals,items:[...p.del,...p.rdel].slice(0,12).map(x=>label(x.type,x.data))};putMeta(m);status='';return}
  if(opts.removals==='keep'){p.del.forEach(x=>{p.up.push({type:x.type,rid:x.rid,data:x.data,deleted:false});p.base[x.rk]=hash(x.data)});p.rdel.forEach(x=>{p.set.set(x.rk,x.data);p.base[x.rk]=hash(x.data)});p.del=[];p.rdel=[]}
  const up=p.up.slice();p.rdel.forEach(x=>{up.push({type:x.type,rid:x.rid,data:x.data,deleted:true});delete p.base[x.rk]});
  up.push({type:'_profile',rid:'=',data:{name:tname()},deleted:false});
  await push(m.uid,m.pid,up);
  if(scoring()){status='Waiting until you finish scoring.';return}/* re-check: a card may have started while the server answered */
  const T=trash();p.del.forEach(x=>{T.push({type:x.type,rid:x.rid,data:x.data,at:Date.now()});delete p.base[x.rk]});putTrash(T);
  if(p.set.size||p.del.length){applyTo(S,p.set,p.del.map(x=>x.rk));save()}
  m=Object.assign(meta(),{uid:m.uid,email:m.email,pid:m.pid,on:true,base:p.base,last:new Date().toISOString(),ask:null,
   conflicts:p.conflicts.map(c=>({rk:c.rk,type:c.type,rid:c.rid,remote:c.remote,at:c.at,label:label(c.type,c.local)}))});
  const Lnow=extract(S);m.cloudRemoved=rows.filter(r=>r.deleted&&r.data&&r.deleted_at&&Date.now()-Date.parse(r.deleted_at)<KEEP&&!Lnow.has(r.type+SEP+r.rid)).map(r=>({type:r.type,rid:r.rid,data:r.data,at:Date.parse(r.deleted_at)}));
  p.rdel.forEach(x=>m.cloudRemoved.push({type:x.type,rid:x.rid,data:x.data,at:Date.now()}));
  if(!putMeta(m))throw new SyncErr('space');
  window._stSyncHash=hash(S);
  const old=rows.filter(r=>r.deleted&&r.data&&r.deleted_at&&Date.now()-Date.parse(r.deleted_at)>=KEEP);
  if(old.length)api('/rest/v1/'+TBL+'?pid=eq.'+encodeURIComponent(m.pid)+'&deleted=eq.true&deleted_at=lt.'+encodeURIComponent(new Date(Date.now()-KEEP).toISOString()),{method:'PATCH',headers:{Prefer:'return=minimal'},body:JSON.stringify({data:null})}).catch(()=>{});
  status='';if(typeof render==='function'&&!scoring()&&(p.set.size||p.del.length||here()))render()}
 catch(e){const k=e&&e.kind;lastErr=k==='offline'?'No signal. Your scores are safe on this device and will sync later.':k==='signedout'?'Signed out. Sign in again to keep syncing. Your scores are safe on this device.':k==='notready'?'Sync isn\u2019t switched on yet on our side. Your scores are safe on this device.':k==='space'?'This device is out of space, so nothing was synced. Your scores are unchanged.':'Sync didn\u2019t finish. Your scores are safe on this device. Try again soon.';status=''}
 finally{busy=false;redraw()}}
window.stSyncNow=syncNow;
/* ---- put things back ---- */
async function putBack(type,rid,data){if(!data||scoring())return false;const rk=type+SEP+rid;applyTo(S,new Map([[rk,data]]),[]);save();
 const m=meta();m.base[rk]=hash(data);m.cloudRemoved=(m.cloudRemoved||[]).filter(x=>!(x.type===type&&x.rid===rid));putMeta(m);putTrash(trash().filter(x=>!(x.type===type&&x.rid===rid)));
 if(m.on&&m.uid&&m.pid){try{await push(m.uid,m.pid,[{type,rid,data,deleted:false}])}catch(e){}}return true}
function presyncAdd(){const p=rd(PK());if(!p||!p.data)return 0;let o;try{o=JSON.parse(p.data)}catch(e){return 0}
 const L=extract(S),add=new Map();extract(o).forEach((v,rk)=>{if(v.rid.startsWith('i:')&&!L.has(rk))add.set(rk,v.data)});
 if(!add.size)return 0;applyTo(S,add,[]);save();return add.size}
/* ---- sign in: the Plans Google / Apple sign-in; the pending flag brings the archer back here ---- */
function signIn(provider){try{localStorage.setItem(PEND,JSON.stringify({id:tid(),at:Date.now()}))}catch(e){}
 if(typeof window.scoretoolOAuth==='function')window.scoretoolOAuth(provider)}
(function back(){const p=rd(PEND);if(!p)return;const q=new URLSearchParams(location.search),hh=new URLSearchParams((location.hash||'').replace(/^#/,''));
 if(Date.now()-(p.at||0)>15*60000){localStorage.removeItem(PEND);return}
 const a=auth();if(!a&&!q.get('error')&&!hh.get('error'))return;
 localStorage.removeItem(PEND);window._plansBoot=0;window._plansHash=0;window._planNotice='';
 if(!a)window._stSyncNote='Sign-in didn\u2019t work. Try again.';
 try{history.replaceState(null,'',location.pathname+'?p=lab_sync')}catch(e){}
 const go=()=>{try{nav('lab_sync')}catch(e){}};if(document.readyState==='complete')setTimeout(go,0);else addEventListener('load',()=>setTimeout(go,0))})();
/* ---- screen: Me > Sync my scores ---- */
const fmt=iso=>{try{return new Date(iso).toLocaleString('en-AU',{day:'numeric',month:'short',hour:'numeric',minute:'2-digit'})}catch(e){return''}};
function screen(){const m=meta(),a=auth(),T=bin(),note=window._stSyncNote||'';window._stSyncNote='';
 let x=`<div class="card" id="synccard"><span class="kicker">Free · phone and computer</span>
<p class="small">Keep ${h(tname())}'s scores the same on your phone and computer. Sign in on each device and your scores are added together. Nothing on this device is deleted to do it.</p>`;
 if(!a){x+=`<button class="btn ghost full" id="syncgoogle" type="button">Continue with Google</button> <button class="btn ghost full" id="syncapple" type="button">Continue with Apple</button>`}
 else{x+=`<p class="small" id="syncwho">Signed in${m.email?' as '+h(m.email):''}.</p>
<label class="syncsw"><input type="checkbox" id="syncon" role="switch" ${m.on?'checked':''}> <b>Sync is ${m.on?'on':'off'}</b></label>`;
  if(m.on)x+=`<p class="small" id="syncstat" role="status">${h(status||lastErr||(m.last?'Last synced '+fmt(m.last)+'.':'Not synced yet.'))}</p><button class="btn alt" id="syncnow" type="button" ${busy?'disabled':''}>Sync now</button>`}
 x+=`<p class="small" id="syncnote" role="status">${h(note)}</p></div>`;
 if(m.ask&&m.ask.kind==='profile')x+=`<div class="card" id="syncpick"><span class="kicker">One question</span><h2 style="margin:2px 0 6px">Whose scores are these?</h2><p class="small">Your account already has scores for:</p>
${m.ask.list.map(p=>`<button class="btn alt full" type="button" data-syncpid="${h(p.pid)}">${h(p.name)}, that's me</button>`).join('')}<button class="btn ghost full" type="button" id="syncnewpid">A different archer</button></div>`;
 if(m.ask&&m.ask.kind==='removals')x+=`<div class="card" id="syncask"><span class="kicker">Check first</span><h2 style="margin:2px 0 6px">This sync would remove ${m.ask.n} items</h2>
<ul class="small">${m.ask.items.map(t=>'<li>'+h(t)+'</li>').join('')}</ul><p class="small">They were removed on one of your devices. If you remove them, you can still put them back for 30 days.</p>
<button class="btn alt full" type="button" id="synckeep">Keep them all</button> <button class="btn ghost full" type="button" id="syncremove">Remove them</button></div>`;
 if(m.on&&(m.conflicts||[]).length)x+=`<div class="card" id="syncconf"><span class="kicker">Pick one</span><h2 style="margin:2px 0 6px">Changed on two devices</h2>
${m.conflicts.map((c,i)=>`<div class="syncrow"><p class="small"><b>${h(c.label)}</b></p><button class="btn alt" type="button" data-synckeepl="${i}">Keep this device's</button> <button class="btn ghost" type="button" data-synckeepr="${i}">Keep the other device's</button></div>`).join('')}</div>`;
 if(T.length)x+=`<div class="card" id="syncbin"><span class="kicker">30 days</span><h2 style="margin:2px 0 6px">Recently removed</h2>
${T.map((t,i)=>`<div class="syncrow"><p class="small">${h(label(t.type,t.data))} <span class="muted">· removed ${h(fmt(new Date(t.at).toISOString()))}</span></p><button class="btn ghost" type="button" data-syncback="${i}">Put back</button></div>`).join('')}</div>`;
 if(a)x+=`<div class="card" id="syncmore"><span class="kicker">More</span>
${localStorage.getItem(PK())?'<button class="btn ghost full" type="button" id="syncpresync">Bring back anything from before sync</button>':''}
<button class="btn ghost full" type="button" id="syncdelete">Delete my cloud copy</button>
<p class="small">Your scores are kept in your own private space, only for your account. They are never shared or sold. Delete my cloud copy removes them from the cloud. This device keeps its scores. <a href="privacy.html">Privacy</a></p></div>`;
 return x}
function bindScreen(){const $$=s=>document.getElementById(s),m=meta();
 if($$('syncgoogle'))$$('syncgoogle').onclick=()=>signIn('google');if($$('syncapple'))$$('syncapple').onclick=()=>signIn('apple');
 if($$('syncon'))$$('syncon').onchange=e=>{const mm=meta();mm.on=!!e.target.checked;if(!mm.on){mm.ask=null}putMeta(mm);render();if(mm.on)syncNow()};
 if($$('syncnow'))$$('syncnow').onclick=()=>syncNow({force:false});
 document.querySelectorAll('[data-syncpid]').forEach(b=>b.onclick=()=>{const mm=meta();mm.pid=b.dataset.syncpid;mm.ask=null;mm.base={};putMeta(mm);syncNow()});
 if($$('syncnewpid'))$$('syncnewpid').onclick=()=>{const mm=meta();let pid=tid();if((mm.ask.list||[]).some(p=>p.pid===pid))pid=pid+'-'+devId();mm.pid=pid;mm.ask=null;mm.base={};putMeta(mm);syncNow()};
 if($$('synckeep'))$$('synckeep').onclick=()=>{const mm=meta();mm.ask=null;putMeta(mm);syncNow({removals:'keep'})};
 if($$('syncremove'))$$('syncremove').onclick=()=>{const mm=meta();mm.ask=null;putMeta(mm);syncNow({removals:'remove'})};
 document.querySelectorAll('[data-synckeepl],[data-synckeepr]').forEach(b=>b.onclick=async()=>{const mm=meta(),i=+(b.dataset.synckeepl??b.dataset.synckeepr),c=mm.conflicts[i];if(!c||scoring())return;
  if(b.dataset.synckeepr!=null){applyTo(S,new Map([[c.rk,c.remote]]),[]);save();mm.base[c.rk]=hash(c.remote)}
  else{const l=extract(S).get(c.rk);if(l){mm.base[c.rk]=hash(l.data);try{await push(mm.uid,mm.pid,[{type:c.type,rid:c.rid,data:l.data,deleted:false}])}catch(e){lastErr='Sync didn\u2019t finish. Try again soon.'}}}
  mm.conflicts.splice(i,1);putMeta(mm);render()});
 document.querySelectorAll('[data-syncback]').forEach(b=>b.onclick=async()=>{const t=bin()[+b.dataset.syncback];if(!t)return;await putBack(t.type,t.rid,t.data);window._stSyncNote='Put back: '+label(t.type,t.data)+'.';render()});
 if($$('syncpresync'))$$('syncpresync').onclick=()=>{if(scoring())return;const n=presyncAdd();window._stSyncNote=n?('Brought back '+n+' item'+(n===1?'':'s')+' from before sync.'):'Nothing missing. Everything from before sync is already here.';render();if(n&&meta().on)syncNow()};
 if($$('syncdelete'))$$('syncdelete').onclick=async()=>{if(!confirm('Delete your cloud copy? This removes your synced scores from the cloud for every archer on this account. The scores on this device stay.'))return;
  const mm=meta();try{if(!mm.uid){const w=await whoAmI();mm.uid=w.uid}await api('/rest/v1/'+TBL+'?user_id=eq.'+encodeURIComponent(mm.uid),{method:'DELETE',headers:{Prefer:'return=minimal'}});
   mm.on=false;mm.base={};mm.conflicts=[];mm.ask=null;mm.pid='';mm.last='';putMeta(mm);window._stSyncNote='Cloud copy deleted. Sync is off. This device still has its scores.'}
  catch(e){window._stSyncNote='Couldn\u2019t delete the cloud copy just now. Try again soon.'}render()}}
E.lab_sync=function(){app.innerHTML='<div class="labbar"><button class="btn ghost labback" type="button" id="syncback">‹ Me</button><h1>Sync my scores</h1></div>'+screen();
 document.getElementById('syncback').onclick=()=>nav('lab_me');const clr=()=>{if(here())document.querySelectorAll('#tabs button').forEach(b=>b.setAttribute('aria-current','false'))};clr();setTimeout(clr,0);bindScreen();if(meta().on&&!busy&&!status&&!lastErr&&!window._stSyncOpened){window._stSyncOpened=1;syncNow()}};
if(typeof LABSEC!='undefined')LABSEC.lab_sync='me';
if(E.lab_me){const baseMe=E.lab_me;E.lab_me=function(){baseMe.apply(this,arguments);const menu=app.querySelector('.labmenu');if(!menu||document.getElementById('syncrow'))return;const on=meta().on;
 menu.insertAdjacentHTML('afterbegin',`<button class="labrow" id="syncrow" type="button"><span class="i" aria-hidden="true">🌐</span><span><b>Sync my scores</b><small>${on?'On. Phone and computer stay the same':'Free. Your scores on your phone and computer'}</small></span><span class="go" aria-hidden="true">›</span></button>`);
 document.getElementById('syncrow').onclick=()=>nav('lab_sync')}}
/* ---- automatic: on open, when back online, every minute if something changed, and when the app is put away ---- */
function auto(){const m=meta();if(!m.on||busy||scoring()||m.ask)return;if(window._stSyncHash===hash(S)&&Date.now()-Date.parse(m.last||0)<5*60000)return;syncNow()}
if(meta().on){setTimeout(auto,3000)}
setInterval(auto,60000);addEventListener('online',auto);document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')auto()});
})();

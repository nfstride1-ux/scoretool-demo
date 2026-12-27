/* Archery Calendars profile in ScoreTool (27 Dec 2026, Nathe: "if i have a archery calendars profile ... that should be the profile").
   Signed in to an Archery Calendars account (shared sign-in from archerycalendars.com, or "Already on Archery Calendars? Sign in"):
   - no ScoreTool profile on this device yet: one is made with the account's name (public.profiles.display_name) and opened;
   - profiles already here: the one with this account id, or the same name, is linked to the account. Nothing is renamed,
     removed, replaced or copied. Scores are never touched. No match: every profile stays as it is.
   The profile list keeps the account id as "uid". public.profiles is only read. */
(function(){
const SB='https://sllsqpfqwckwtljzjxli.supabase.co',PUB='sb_publishable_t2g3KYdoGeTtcXTO-URK9g_Nf69SEFq',AUTHK='scoretool.stripe.auth';
const MIRROR='scoretool.authshare',PEND='scoretool.aclink.pending',OTP='scoretool.aclink.otp',SEEN='scoretool.aclink.seen',PULL='scoretool.aclink.pull';
const rd=k=>{try{return JSON.parse(localStorage.getItem(k)||'null')}catch(e){return null}};
const wr=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}};
const del=k=>{try{localStorage.removeItem(k)}catch(e){}};
const esc=t=>String(t??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const lib=window.ArchAuthShare||null;
const store=lib?lib.create({key:MIRROR}):null;
const shared=!!(store&&store.enabled);
const jwt=t=>lib?lib.jwt(t):null;
const auth=()=>{const a=rd(AUTHK);return a&&a.access_token?a:null};
const uidFrom=t=>String((jwt(t)||{}).sub||'');
const hdr=t=>({apikey:PUB,Authorization:'Bearer '+t,Accept:'application/json'});
async function getJSON(path,t,opt){
 const ctl=typeof AbortController==='function'?new AbortController():null,tm=ctl?setTimeout(()=>ctl.abort(),8000):0;
 try{const r=await fetch(SB+path,Object.assign({headers:hdr(t)},opt||{},ctl?{signal:ctl.signal}:{}));
  let j=null;try{j=await r.json()}catch(e){}return{ok:r.ok,status:r.status,j}}
 catch(e){return{ok:false,status:0,j:null}}finally{clearTimeout(tm)}}
const post=(path,body)=>getJSON(path,PUB,{method:'POST',headers:Object.assign(hdr(PUB),{'Content-Type':'application/json'}),body:JSON.stringify(body)});

/* ---- bridge between scoretool.stripe.auth and the shared cookie ---- */
function full(a,user){const c=jwt(a.access_token)||{},exp=+c.exp||0;if(!exp||!a.refresh_token||!user||!user.id)return null;
 return{access_token:a.access_token,refresh_token:a.refresh_token,token_type:'bearer',expires_at:exp,expires_in:Math.max(0,exp-Math.floor(Date.now()/1000)),user}}
let publishing='';
function publish(a,user){if(!shared||!a||!a.access_token)return;
 const cur=rd(MIRROR);
 if(cur&&cur.access_token===a.access_token&&cur.user&&cur.user.id){if(store.cookieValue()==null&&!store.signedOut())store.setItem(MIRROR,JSON.stringify(cur));return}
 const u=user||(cur&&cur.user&&cur.user.id&&cur.user.id===uidFrom(a.access_token)?cur.user:null);
 const s=full(a,u);
 if(s){store.setItem(MIRROR,JSON.stringify(s));return}
 if(!uidFrom(a.access_token)||publishing===a.access_token)return;
 publishing=a.access_token;
 getJSON('/auth/v1/user',a.access_token).then(r=>{if(publishing===a.access_token)publishing='';const now=auth();
  if(!now||now.access_token!==a.access_token)return;
  if(!r.ok||!r.j||!r.j.id){const c=jwt(now.access_token)||{};const f=full(now,{id:c.sub,aud:'authenticated',role:'authenticated',email:c.email||now.email||'',user_metadata:c.user_metadata||{},app_metadata:c.app_metadata||{}});if(f)store.setItem(MIRROR,JSON.stringify(f));return}
  const f=full(now,r.j);if(f)store.setItem(MIRROR,JSON.stringify(f))})}
function adopt(){if(!shared)return false;
 const a=auth();
 if(a&&publishing&&publishing===a.access_token)return false;
 if(store.signedOut()&&!store.cookieValue()){del(MIRROR);if(a){del(AUTHK);del('scoretool.stripe.entitlement');return true}return false}
 const raw=store.getItem(MIRROR);let s=null;try{s=raw?JSON.parse(raw):null}catch(e){}
 if(s&&s.access_token&&s.refresh_token){
  if(a&&a.access_token===s.access_token)return false;
  const email=String((s.user&&s.user.email)||(jwt(s.access_token)||{}).email||'');
  if(a&&uidFrom(a.access_token)!==uidFrom(s.access_token))del('scoretool.stripe.entitlement');
  wr(AUTHK,{access_token:s.access_token,refresh_token:s.refresh_token,email});return true}
 if(a)publish(a);return false}
const incoming=/(^|[#&])access_token=/.test(location.hash||'');
if(!incoming)adopt();
/* called by plans.js and sync.js whenever they save a session */
window.stAuthSaved=function(a){publish(a);setTimeout(()=>{if(document.readyState!=='loading')hydrate(false)},0)};
/* before a refresh: use the newest shared session if the other site refreshed it */
window.stAuthLatest=function(a){if(!shared)return a;adopt();return auth()};

/* ---- account name ---- */
async function refreshNow(a){a=window.stAuthLatest(a);if(!a||!a.refresh_token)return null;
 const r=await post('/auth/v1/token?grant_type=refresh_token',{refresh_token:a.refresh_token});
 if(!r.ok||!r.j||!r.j.access_token)return null;
 const n={access_token:r.j.access_token,refresh_token:r.j.refresh_token||a.refresh_token,email:a.email||(r.j.user&&r.j.user.email)||''};
 wr(AUTHK,n);publish(n,r.j.user);return n}
async function call(path){let a=window.stAuthLatest(auth());if(!a)return{ok:false,status:401,j:null};
 let r=await getJSON(path,a.access_token);
 if(r.status===401){const n=await refreshNow(a);if(n)r=await getJSON(path,n.access_token)}
 return r}
function cleanName(s){return String(s||'').replace(/[&<>"]/g,'').replace(/\s+/g,' ').trim().slice(0,40).trim()}
async function account(){
 const a=auth();if(!a)return null;
 let user=null;const m=rd(MIRROR);
 if(m&&m.user&&m.user.id&&m.access_token===a.access_token)user=m.user;
 if(!user){const r=await call('/auth/v1/user');if(!r.ok||!r.j||!r.j.id)return null;user=r.j;publish(auth(),user)}
 const uid=String(user.id);
 const p=await call('/rest/v1/profiles?select=display_name&id=eq.'+encodeURIComponent(uid));
 if(p.status===401||p.status===0)return null;
 const row=p.ok&&Array.isArray(p.j)?p.j[0]:null,md=user.user_metadata||{};
 const name=[row&&row.display_name,md.full_name,md.name,String(user.email||'').split('@')[0]].map(cleanName).find(n=>n.length>=2)||'Archer';
 return{uid,name,email:String(user.email||''),user}}

/* ---- profiles on this device ---- */
function archers(){const A=rd('scoretool.archers');return Array.isArray(A)?A:[]}
const fold=s=>String(s||'').trim().replace(/\s+/g,' ').toLowerCase();
function findMatch(A,acc){return A.find(x=>x&&x.id&&x.uid===acc.uid)||A.find(x=>x&&x.id&&!x.uid&&fold(x.name)===fold(acc.name))||null}
function openProfile(id){localStorage.setItem('scoretool.tester',id);const u=new URL(location.href);u.searchParams.delete('tester');
 history.replaceState(history.state,'',u.pathname+u.search+u.hash);location.reload()}
function create(acc){const A=archers();
 let id;do{id='u'+Math.random().toString(36).slice(2,8)}while(A.some(x=>x&&x.id===id)||localStorage.getItem('scoretool.v1.'+id)!=null);
 /* anything saved before there was a profile (for example a league opened from its link) comes along; the old copy stays */
 if(!A.length){const v1=localStorage.getItem('scoretool.v1');if(v1){try{localStorage.setItem('scoretool.v1.'+id,v1)}catch(e){return false}}}
 A.push({id,name:acc.name,short:acc.name.split(/\s+/)[0],bow:'Compound',junior:false,uid:acc.uid});
 if(!wr('scoretool.archers',A))return false;
 try{localStorage.setItem('scoretool.dname.asked.'+id,String(Date.now()))}catch(e){}
 wr(PULL,{id,uid:acc.uid,at:Date.now()});
 openProfile(id);return true}
function link(id,uid){const A=archers(),x=A.find(y=>y&&y.id===id);if(!x||x.uid)return;x.uid=uid;wr('scoretool.archers',A);
 if(typeof TESTERS!=='undefined'){const t=TESTERS.find(y=>y.id===id);if(t)t.uid=uid}}

/* ---- hydration ---- */
let busy=false,state='',acc=null,fresh=false,done='',failed=false;
const active=()=>typeof TESTER!=='undefined'&&TESTER?TESTER:null;
const pickerUp=()=>!!document.getElementById('whopick');
function redraw(){if(pickerUp()&&typeof render==='function')render()}
function canAuto(){if(active())return false;if(archers().some(x=>x&&x.id))return false;
 if(window._lkFlow||window._plansHash||window._plansBoot)return false;
 if(/^#(lk|lingkana|share=|coach=|cv=|sheet=|join=|plans)/.test(location.hash||''))return false;
 const q=new URLSearchParams(location.search);if(q.get('tester')||/^lk-|lingkana/.test(q.get('page')||''))return false;
 return true}
async function hydrate(force){
 const a=auth();if(!a||busy)return;
 const tokUid=uidFrom(a.access_token);
 if(!force&&tokUid&&done===tokUid)return;
 const A=archers();
 if(tokUid&&A.some(x=>x&&x.uid===tokUid)){done=tokUid;
  if(!active()&&canSelect()){const x=A.find(y=>y&&y.uid===tokUid);openProfile(x.id)}return}
 if(!force&&tokUid&&active()&&rd(SEEN)===tokUid){done=tokUid;return}
 if(!A.length&&!canAuto())return;
 busy=true;
 if(!A.length){state='loading';redraw()}
 try{
  const got=await account();
  if(!got){state='';failed=true;redraw();return}
  acc=got;done=got.uid;state='';
  const L=archers();
  if(!L.some(x=>x&&x.id)){if(canAuto()&&create(got))return;redraw();return}
  const hit=findMatch(L,got);
  if(hit){link(hit.id,got.uid);
   if(!active()&&canSelect()){openProfile(hit.id);return}}
  wr(SEEN,got.uid);redraw()}
 catch(e){state='';failed=true;redraw()}
 finally{busy=false}}
function canSelect(){if(active())return false;if(window._lkFlow||window._plansHash||window._plansBoot)return false;
 if(/^#(lk|lingkana|share=|coach=|cv=|sheet=|join=|plans)/.test(location.hash||''))return false;
 const q=new URLSearchParams(location.search);return !q.get('tester')&&!/^lk-|lingkana/.test(q.get('page')||'')}

/* synced scores already in this account: bring them onto the new profile */
async function pullIfSynced(){const p=rd(PULL),t=active();if(!p||!t||p.id!==t.id)return;
 del(PULL);if(Date.now()-(p.at||0)>10*60000)return;
 const r=await call('/rest/v1/scoretool_sync?select=pid,data&type=eq._profile&rid=eq.%3D');
 if(!r.ok||!Array.isArray(r.j)||!r.j.length)return;
 const L=r.j.filter(x=>x&&x.pid);
 const pick=L.length===1?L[0]:L.find(x=>x.data&&(fold(x.data.name)===fold(t.name)||fold(x.data.name)===fold(t.short)));
 if(!pick)return;
 const k='scoretool.acct.cloud.'+t.id,m=rd(k)||{};if(m.on)return;
 wr(k,Object.assign(m,{on:true,pid:pick.pid,uid:p.uid,base:{},conflicts:[],ask:null}));
 if(typeof window.stSyncNow==='function')window.stSyncNow()}

/* ---- sign in from the profile screen ---- */
let open=false,msg='',sent='';
(function(){const o=rd(OTP);if(o&&o.em&&Date.now()-(o.at||0)<3600000){sent=o.em;open=true}else if(o)del(OTP)})();
function setSent(em){sent=em||'';if(em)wr(OTP,{em,at:Date.now()});else del(OTP)}
function say(t){msg=t||'';const n=document.getElementById('acmsg');if(n)n.textContent=msg}
function panel(){
 const email=sent?`<form id="acotpf" novalidate><p class="small">We emailed a code to ${esc(sent)}.</p>
<label for="acotp">Code from the email</label><input id="acotp" type="text" inputmode="numeric" autocomplete="one-time-code" maxlength="10">
<button class="btn alt full" type="submit" style="margin-top:8px">Sign in with code</button></form>
<button class="btn ghost full" id="acagain" type="button" style="margin-top:8px">Use a different email</button>`
 :`<form id="acemf" novalidate><label for="acem">Your Archery Calendars email</label><input id="acem" type="email" autocomplete="email" inputmode="email">
<button class="btn alt full" type="submit" style="margin-top:8px">Email me a sign-in code</button></form>`;
 return `<div id="acpanel" ${open?'':'hidden'} style="margin-top:10px" data-clarity-mask="true">${email}
<button class="btn ghost full" id="acgoogle" type="button" style="margin-top:8px">Continue with Google</button>
<button class="btn ghost full" id="acapple" type="button" style="margin-top:8px">Continue with Apple</button>
<p class="small" id="acmsg" role="status">${esc(msg)}</p></div>`}
window.stAcPickerTop=function(){
 if(state==='loading'||(auth()&&canAuto()&&!done&&!failed))return `<div class="card dark" id="whopick"><span class="kicker">Your profile</span><h1>Loading your profile…</h1><p role="status">Getting your Archery Calendars profile.</p></div>`;
 return ''};
window.stAcPickerHTML=function(){
 if(auth()){if(acc&&archers().length&&!findMatch(archers(),acc))return `<div class="card" id="aclink"><span class="kicker">Archery Calendars</span><button class="btn ghost full" id="acuse" type="button">Use my Archery Calendars profile (${esc(acc.name)})</button></div>`;return ''}
 return `<div class="card" id="aclink"><span class="kicker">Archery Calendars</span>
<button class="btn alt full" id="acsignin" type="button" aria-expanded="${open?'true':'false'}" aria-controls="acpanel">Already on Archery Calendars? Sign in</button>${panel()}</div>`};
window.stAcBind=function(){
 const $=id=>document.getElementById(id);
 if(auth()&&!active()){
  const u=$('acuse');if(u)u.onclick=()=>{if(acc&&!findMatch(archers(),acc))create(acc)};
  if(!busy&&!failed&&!done&&canSelect())setTimeout(()=>hydrate(true),0);
  return}
 const b=$('acsignin');if(!b)return;
 b.onclick=()=>{open=!open;const p=$('acpanel');if(p)p.hidden=!open;b.setAttribute('aria-expanded',open?'true':'false')};
 const ef=$('acemf');if(ef)ef.onsubmit=async e=>{e.preventDefault();const em=($('acem').value||'').trim().toLowerCase();
  if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em)){say('Please enter a valid email address.');return}
  const bt=ef.querySelector('button');bt.disabled=true;say('Sending…');
  const back=location.origin+location.pathname;
  const r=await post('/auth/v1/otp?redirect_to='+encodeURIComponent(back),{email:em,create_user:false});
  bt.disabled=false;
  if(!r.ok){const t=String((r.j&&(r.j.msg||r.j.message||r.j.error_description))||'');
   say(r.status===0?'No signal. Try again.':r.status===429?'Too many sign-in emails. Wait a minute and try again.':/signup|not allowed|not found/i.test(t)?'No Archery Calendars account uses that email. Check it, or create a profile below.':'Couldn’t send the code. Try again.');return}
  setSent(em);msg='Check your inbox (and Spam).';redraw();const o=$('acotp');if(o)o.focus()};
 const of=$('acotpf');if(of)of.onsubmit=async e=>{e.preventDefault();const tok=($('acotp').value||'').replace(/\D/g,'');
  if(tok.length<6){say('Enter the code from the email.');return}
  const bt=of.querySelector('button');bt.disabled=true;say('Signing in…');
  const r=await post('/auth/v1/verify',{type:'email',email:sent,token:tok});
  bt.disabled=false;
  if(!r.ok||!r.j||!r.j.access_token){say(r.status===0?'No signal. Try again.':r.status===429?'Too many tries. Wait a minute and try again.':'That code didn’t work. Check the newest email and try again.');return}
  const n={access_token:r.j.access_token,refresh_token:r.j.refresh_token||'',email:(r.j.user&&r.j.user.email)||sent};
  wr(AUTHK,n);setSent('');msg='';open=false;fresh=true;failed=false;done='';
  if(shared&&r.j.user){const f=full(n,r.j.user);if(f)store.setItem(MIRROR,JSON.stringify(f))}
  if(typeof scoretoolEntitlementVerify==='function')scoretoolEntitlementVerify();
  hydrate(true);redraw()};
 const ag=$('acagain');if(ag)ag.onclick=()=>{setSent('');msg='';redraw()};
 const go=prov=>{wr(PEND,{at:Date.now()});say('Opening…');
  if(typeof window.scoretoolOAuth==='function')window.scoretoolOAuth(prov,say).then(()=>{if(msg!=='Opening…')del(PEND)})};
 const g=$('acgoogle'),ap=$('acapple');if(g)g.onclick=()=>go('google');if(ap)ap.onclick=()=>go('apple')};

/* ---- start ---- */
function boot(){
 const p=rd(PEND);
 if(p){del(PEND);if(Date.now()-(p.at||0)<15*60000&&(incoming||window._plansBoot||location.hash==='#plans')){
  window._plansBoot=0;window._plansHash=0;const note=window._planNotice;window._planNotice='';window._planRestOpen=0;
  try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}
  if(incoming&&auth())fresh=true;else{open=true;msg=note||'Sign-in didn’t work. Try again.'}}}
 if(auth()&&sent)setSent('');
 pullIfSynced();
 if(auth())hydrate(fresh);
 const again=()=>{if(document.hidden)return;if(adopt()){failed=false;done='';hydrate(true);redraw()}};
 document.addEventListener('visibilitychange',again);addEventListener('pageshow',e=>{if(e.persisted)again()});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});else setTimeout(boot,0);
window.stAcHydrate=()=>hydrate(true);
})();

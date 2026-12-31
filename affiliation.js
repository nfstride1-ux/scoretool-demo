/* Optional club, federation and country on the signed-in Archery Calendars account (31 Dec 2026).
   Same fields as archerycalendars.com Account. Reads public.archer_affiliations (own row only) and
   writes through public.save_archer_affiliation(p_club_name, p_club_id, p_federation, p_country).
   Club picks and saved club/federation names also go to the anonymous record_club_demand tally:
   no user id, email or IP. Scores, sign-in, rankings, Lingkana and the paid-picker are not touched. */
(function(){
const SB='https://sllsqpfqwckwtljzjxli.supabase.co',PUB='sb_publishable_t2g3KYdoGeTtcXTO-URK9g_Nf69SEFq';
const AUTHK='scoretool.stripe.auth',LOCAL='scoretool.affiliation',SEEN='scoretool.demandSeen';
const E=window.EXTRA_VIEWS=window.EXTRA_VIEWS||{};
const esc=t=>String(t??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const rd=k=>{try{return JSON.parse(localStorage.getItem(k)||'null')}catch(e){return null}};
const wr=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}};
const auth=()=>{const a=rd(AUTHK);return a&&a.access_token?a:null};
const jwt=t=>{try{const p=String(t||'').split('.')[1];if(!p)return null;const s=p.replace(/-/g,'+').replace(/_/g,'/');return JSON.parse(atob(s+'==='.slice((s.length+3)%4)))}catch(e){return null}};
const uidFrom=t=>String((jwt(t)||{}).sub||'');
let HINTS={clubs:[],orgs:[],countries:[['AUS','Australia']]},hintsP=null,loaded=null,msg='';

function loadHints(){
 if(hintsP)return hintsP;
 hintsP=fetch('data/affiliation_hints.json').then(r=>r.ok?r.json():null).then(j=>{
  if(j&&Array.isArray(j.clubs))HINTS=j;
  return HINTS}).catch(()=>HINTS);
 return hintsP}

function demandNorm(q){
 return String(q||'').toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,' ').replace(/\s+/g,' ').trim().slice(0,80)}
function demandOk(n){
 if(!n||n.length<3)return false;
 if(/@|https?:|www\./.test(n))return false;
 if(/\d{5,}/.test(n.replace(/ /g,'')))return false;
 if(/^(the|and|for|club|archery|event|events|search)$/.test(n))return false;
 return true}
function demandCountry(extra){
 const c=String(extra||'').toUpperCase();
 return /^[A-Z]{2,3}$/.test(c)?c:''}
function demandSeen(key){
 try{const bag=JSON.parse(sessionStorage.getItem(SEEN)||'{}');if(bag[key])return true;bag[key]=1;sessionStorage.setItem(SEEN,JSON.stringify(bag))}catch(e){}
 return false}
/* Same helper as archery-calendar app.js recordDemand: anonymous POST, anon key only. */
function recordDemand(term,kind,country){
 const n=demandNorm(term);if(!demandOk(n))return;
 const k=String(kind||''),c=demandCountry(country),key=[k,n,c].join('|');
 if(demandSeen(key))return;
 try{
  fetch(SB+'/rest/v1/rpc/record_club_demand',{method:'POST',headers:{apikey:PUB,Authorization:'Bearer '+PUB,'Content-Type':'application/json'},
   body:JSON.stringify({p_term:n,p_kind:k,p_country:c||null})}).catch(()=>{})}catch(e){}}
window.stRecordClubDemand=recordDemand;
function recordClubPick(club){
 if(!club||!club.name)return;
 recordDemand(club.name,'club_pick',club.country||'AUS')}

function localAff(){const o=rd(LOCAL);return o&&typeof o==='object'?o:{}}
function saveLocal(o){wr(LOCAL,{club_name:o.club_name||'',club_id:o.club_id||'',federation:o.federation||'',country:o.country||''})}

function countries(){const rows=Array.isArray(HINTS.countries)&&HINTS.countries.length?HINTS.countries:[['AUS','Australia']];
 return rows.filter(r=>r&&r[0])}
function clubHints(country){
 const cc=country||'';
 return (HINTS.clubs||[]).filter(c=>!cc||cc==='AUS'?!c.country:c.country===cc).slice(0,400)}
function fedHints(){
 const names=[];
 (HINTS.orgs||[]).forEach(o=>{if(o&&o.name)names.push(o.name)});
 (HINTS.clubs||[]).forEach(c=>{if(c&&/national|federation|association|body/i.test(c.kind||''))names.push(c.name)});
 return [...new Set(names)].slice(0,200)}
function findClub(name){
 const n=demandNorm(name);if(!n)return null;
 return (HINTS.clubs||[]).find(c=>demandNorm(c.name)===n||(c.aliases||[]).some(a=>demandNorm(a)===n))||null}

function hdr(t){return{apikey:PUB,Authorization:'Bearer '+t,Accept:'application/json'}}
async function getJSON(path,t,opt){
 const ctl=typeof AbortController==='function'?new AbortController():null,tm=ctl?setTimeout(()=>ctl.abort(),8000):0;
 try{const o=Object.assign({},opt||{}),headers=Object.assign(hdr(t),o.headers||{});delete o.headers;
  const r=await fetch(SB+path,Object.assign({headers},o,ctl?{signal:ctl.signal}:{}));
  let j=null;try{j=await r.json()}catch(e){}return{ok:r.ok,status:r.status,j}}
 catch(e){return{ok:false,status:0,j:null}}finally{clearTimeout(tm)}}
async function refreshNow(a){
 a=window.stAuthLatest?window.stAuthLatest(a):a;if(!a||!a.refresh_token)return null;
 const r=await getJSON('/auth/v1/token?grant_type=refresh_token',PUB,{method:'POST',headers:Object.assign(hdr(PUB),{'Content-Type':'application/json'}),body:JSON.stringify({refresh_token:a.refresh_token})});
 if(!r.ok||!r.j||!r.j.access_token)return null;
 const n={access_token:r.j.access_token,refresh_token:r.j.refresh_token||a.refresh_token,email:a.email||(r.j.user&&r.j.user.email)||''};
 wr(AUTHK,n);if(window.stAuthSaved)window.stAuthSaved(n);return n}
async function authed(path,opt){
 let a=window.stAuthLatest?window.stAuthLatest(auth()):auth();if(!a)return{ok:false,status:401,j:null};
 let r=await getJSON(path,a.access_token,opt);
 if(r.status===401){const n=await refreshNow(a);if(n)r=await getJSON(path,n.access_token,opt)}
 return r}

function current(){
 const a=Object.assign({club_name:'',club_id:'',federation:'',country:'AUS'},localAff(),loaded||{});
 if(!a.country)a.country='AUS';
 return a}

function formHtml(){
 const a=current(),clubs=clubHints(a.country),feds=fedHints();
 return `<form id="affil" data-clarity-mask="true">
<span class="kicker">Account</span><h2>Club and federation <span class="small muted">(optional)</span></h2>
<p class="small">Skip this if you like. It is the same club, federation and country as your Archery Calendars account. Only you can read or change it.</p>
<label for="affCtry">Country</label>
<select id="affCtry">${countries().map(([c,n])=>`<option value="${esc(c)}" ${a.country===c?'selected':''}>${esc(n)}</option>`).join('')}</select>
<label for="affClub">Club</label>
<input id="affClub" maxlength="120" list="affClubList" autocomplete="organization" placeholder="Start typing, or skip" value="${esc(a.club_name||'')}">
<datalist id="affClubList">${clubs.map(c=>`<option value="${esc(c.name)}"></option>`).join('')}</datalist>
<label for="affFed">Federation / governing body</label>
<input id="affFed" maxlength="120" list="affFedList" autocomplete="off" placeholder="e.g. Archery Australia, USA Archery" value="${esc(a.federation||'')}">
<datalist id="affFedList">${feds.map(n=>`<option value="${esc(n)}"></option>`).join('')}</datalist>
<div class="row" style="gap:8px;flex-wrap:wrap;margin-top:10px"><button class="btn alt" type="submit">Save club details</button>
<button class="btn ghost" type="button" id="affSkip">Skip for now</button></div>
<p class="small" id="affMsg" role="status">${esc(msg)}</p></form>`}

function cardHtml(){return `<div class="card" id="affilcard">${formHtml()}</div>`}

function fill(row){
 if(!row)return;
 loaded={club_name:row.club_name||'',club_id:row.club_id||'',federation:row.federation||'',country:row.country||''};
 saveLocal(loaded);
 const club=document.getElementById('affClub'),fed=document.getElementById('affFed'),ctry=document.getElementById('affCtry');
 if(club)club.value=loaded.club_name;
 if(fed)fed.value=loaded.federation;
 if(ctry&&loaded.country){ctry.value=loaded.country;const list=document.getElementById('affClubList');
  if(list)list.innerHTML=clubHints(loaded.country).map(c=>`<option value="${esc(c.name)}"></option>`).join('')}}

async function loadAffiliation(){
 const a=auth();if(!a)return;
 const uid=uidFrom(a.access_token);if(!uid)return;
 const r=await authed('/rest/v1/archer_affiliations?select=club_name,club_id,federation,country&user_id=eq.'+encodeURIComponent(uid));
 if(!r.ok||!Array.isArray(r.j)||!r.j[0])return;
 fill(r.j[0])}

function say(t){msg=t||'';const n=document.getElementById('affMsg');if(n)n.textContent=msg}

function bindAffiliation(){
 const f=document.getElementById('affil');if(!f)return;
 loadAffiliation();
 const skip=document.getElementById('affSkip');
 if(skip)skip.onclick=()=>{msg='';if(typeof nav==='function')nav('lab_me')};
 const ctry=document.getElementById('affCtry');
 if(ctry)ctry.onchange=()=>{const list=document.getElementById('affClubList');if(!list)return;
  list.innerHTML=clubHints(ctry.value).map(c=>`<option value="${esc(c.name)}"></option>`).join('')};
 const club=document.getElementById('affClub');
 if(club)club.onchange=()=>{const hit=findClub(club.value);if(hit)recordClubPick(hit)};
 f.onsubmit=async e=>{
  e.preventDefault();
  const club_name=(document.getElementById('affClub').value||'').trim().slice(0,120);
  const federation=(document.getElementById('affFed').value||'').trim().slice(0,120);
  const country=(document.getElementById('affCtry').value||'').trim().toUpperCase();
  if(club_name&&( /@/.test(club_name)||/https?:/i.test(club_name)||/\d{6,}/.test(club_name))){say('Please use a club name, not an email, link or phone number.');return}
  if(federation&&( /@/.test(federation)||/https?:/i.test(federation)||/\d{6,}/.test(federation))){say('Please use a federation name, not an email, link or phone number.');return}
  const hit=findClub(club_name);
  const row={club_name,club_id:hit?hit.id:'',federation,country};
  saveLocal(row);loaded=row;
  if(hit)recordClubPick(hit);
  if(club_name)recordDemand(club_name,'profile_club',country);
  if(federation)recordDemand(federation,'profile_federation',country);
  const a=auth();
  if(!a){say('Saved on this device. Sign in to keep it on your Archery Calendars account.');return}
  say('Saving…');
  const r=await authed('/rest/v1/rpc/save_archer_affiliation',{method:'POST',headers:{'Content-Type':'application/json',Prefer:'return=representation'},
   body:JSON.stringify({p_club_name:club_name||null,p_club_id:row.club_id||null,p_federation:federation||null,p_country:country||null})});
  if(!r.ok){say(r.status===0?'Saved on this device. No signal to update the account copy.':'Saved on this device. The account copy could not be updated just now.');return}
  if(r.j&&typeof r.j==='object'&&!Array.isArray(r.j))fill(r.j);
  say('Saved. Archery Calendars will show the same club details.')}}

function signInCard(){
 const a=auth();
 if(a)return `<div class="card" id="affwho"><span class="kicker">Archery Calendars</span><p class="small">Signed in${a.email?' as '+esc(a.email):''}. Club details stay with this account.</p></div>`;
 return `<div class="card" id="affwho"><span class="kicker">Archery Calendars</span><h2>Sign in to save club details</h2>
<p class="small">The free app still works without an account. Sign in with the same Archery Calendars account to keep club, federation and country on both apps.</p>
<button class="btn ghost full" id="affgoogle" type="button">Continue with Google</button>
<button class="btn ghost full" id="affapple" type="button" style="margin-top:8px">Continue with Apple</button>
<p class="small muted">Or use Already on Archery Calendars? Sign in on the profile screen, including an email code.</p></div>`}

function bindSignIn(){
 const g=document.getElementById('affgoogle'),ap=document.getElementById('affapple');
 const go=prov=>{if(typeof window.scoretoolOAuth==='function')window.scoretoolOAuth(prov)};
 if(g)g.onclick=()=>go('google');if(ap)ap.onclick=()=>go('apple')}

function paintAccount(){
 const app=document.getElementById('app');if(!app)return;
 app.innerHTML=`<div class="labbar"><button class="btn ghost labback" type="button" id="affback">‹ Me</button><h1>Account</h1></div>${signInCard()}${cardHtml()}`;
 const b=document.getElementById('affback');if(b)b.onclick=()=>nav('lab_me');
 bindSignIn();bindAffiliation()}

function injectProfile(){
 if(typeof view!=='undefined'&&view!=='lab_profile'&&view!=='lab_account')return;
 const app=document.getElementById('app');if(!app||document.getElementById('affilcard'))return;
 const bar=app.querySelector('.labbar');
 if(bar)bar.insertAdjacentHTML('afterend',cardHtml());else app.insertAdjacentHTML('beforeend',cardHtml());
 bindAffiliation()}

E.lab_account=function(){loadHints().then(()=>{if(typeof view!=='undefined'&&view!=='lab_account')return;paintAccount()})};
if(typeof LABSEC!=='undefined')LABSEC.lab_account='me';

function addMeRow(){
 if(typeof view!=='undefined'&&view!=='lab_me')return;
 const menu=document.querySelector('#app .labmenu');if(!menu||document.getElementById('affrow'))return;
 const a=current();
 const small=a.club_name||a.federation?([a.club_name,a.federation].filter(Boolean).join(' · ')):'Optional club, federation and country';
 menu.insertAdjacentHTML('afterbegin',`<button class="labrow" id="affrow" type="button"><span class="i" aria-hidden="true">🪪</span><span><b>Account</b><small>${esc(small)}</small></span><span class="go" aria-hidden="true">›</span></button>`);
 document.getElementById('affrow').onclick=()=>nav('lab_account')}

const _render=typeof render==='function'?render:null;
if(_render){render=function(){const r=_render.apply(this,arguments);try{addMeRow();if(typeof view!=='undefined'&&view==='lab_profile')loadHints().then(injectProfile)}catch(e){}return r}}

loadHints();
if(auth())loadAffiliation();
})();

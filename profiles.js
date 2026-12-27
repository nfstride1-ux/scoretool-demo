/* Archer profiles on this phone (25 Nov 2026). Every archer is an ordinary user: there is no built-in list of people, no
   preloaded results and no special accounts. Each profile's scores live in this phone's localStorage
   (scoretool.v1.<id>; the first profile ever made on older phones keeps the original key scoretool.v1).
   Profiles are created on this phone (scoretool.archers). A phone that was already using a profile from the old built-in list keeps it:
   it is turned into a normal profile here, named from that profile's own saved data, so nobody loses their scores. */
const TESTERS=[];
(function(){try{
 let A=JSON.parse(localStorage.getItem('scoretool.archers')||'[]')||[];if(!Array.isArray(A))A=[];
 /* a phone left in the old read-only "viewing as" mode goes back to its owner's own profile */
 if(localStorage.getItem('scoretool.adminReturn')=='nathe')localStorage.setItem('scoretool.tester','nathe');
 let cur=localStorage.getItem('scoretool.tester');
 /* 25 Nov 2026 (fix): the name for a profile from before testing ended comes ONLY from what this phone already saved for that id:
    its own score file's profile name, then its own display-name pick, then the name cache. Last resort: the id itself, capitalised. */
 const idCap=id=>String(id).charAt(0).toUpperCase()+String(id).slice(1);
 const phoneName=id=>{const J=k=>{try{return JSON.parse(localStorage.getItem(k)||'null')}catch(e){return null}};
  const d=J(id=='nathe'?'scoretool.v1':'scoretool.v1.'+id),o=J('scoretool.dname.'+id),D=J('scoretool.names')||{};
  const c=[d&&typeof d.profile=='string'?d.profile:'',o&&typeof o.n=='string'?o.n:'',D[id]&&typeof D[id].n=='string'?D[id].n:''].map(x=>String(x||'').trim()).find(x=>x.length>=2&&!/^(tester|archer)\s*\d*$/i.test(x));
  return String(c||idCap(id)).slice(0,40)};
 /* scores left in the original key after the tester list was removed: put them back on the nathe profile */
 const v1=(function(){try{return JSON.parse(localStorage.getItem('scoretool.v1')||'null')}catch(e){return null}})();
 const v1Has=!!(v1&&((typeof v1.profile=='string'&&v1.profile.trim().length>=2)||(Array.isArray(v1.sessions)&&v1.sessions.length)));
 if(!cur&&v1Has){cur='nathe';localStorage.setItem('scoretool.tester','nathe')}
 /* ?tester=nathaniel / nathe still opens that profile on a test or preview page, even before any scores are copied in */
 let want=(new URLSearchParams(location.search).get('tester')||'').toLowerCase();
 if(want=='nathan'||want=='nathaniel')want='nathe';
 if(want=='nathe'){
  if(!A.some(a=>a&&a.id==='nathe')){
   const nm=phoneName('nathe');
   const name=(nm==='Nathe'&&!(v1&&typeof v1.profile=='string'&&v1.profile.trim()))?'Nathaniel':nm;
   A.push({id:'nathe',name,short:name.split(/\s+/)[0],bow:'Compound',founding:true});
   localStorage.setItem('scoretool.archers',JSON.stringify(A));
  }
  cur='nathe';localStorage.setItem('scoretool.tester','nathe');
 }
 if(cur&&!A.some(a=>a&&a.id===cur)){
  const nm=phoneName(cur);
  A.push({id:cur,name:nm,short:nm.split(/\s+/)[0],bow:'Compound',founding:true}); /* an archer from before testing ended: keeps the free-for-life promise (19 Nov 2026) */localStorage.setItem('scoretool.archers',JSON.stringify(A));
 }
 /* a profile the first clean-up build already turned into just the capitalised id gets its own saved name, if the phone has one */
 let up=false;A.forEach(a=>{if(a&&a.founding&&a.id&&a.name===idCap(a.id)){const nm=phoneName(a.id);if(nm!==a.name){a.name=nm;a.short=nm.split(/\s+/)[0];up=true}}});if(up)localStorage.setItem('scoretool.archers',JSON.stringify(A));
 A.forEach(a=>{if(!a||!a.id||TESTERS.some(t=>t.id===a.id))return;
  const name=String(a.name||'Archer').slice(0,40);
  TESTERS.push({id:String(a.id),name,short:String(a.short||name).split(/\s+/)[0],bow:a.bow||'Compound',data:false,custom:!a.founding,founding:!!a.founding,junior:!!a.junior,uid:a.uid?String(a.uid):''})});
 /* the old read-only "viewing as" mode is gone */
 localStorage.removeItem('scoretool.adminReturn');
}catch(e){}})();
window.ADMIN_VIEW=false;
const isGuest=t=>!!(t&&t.guest);window.isGuest=isGuest;
const TESTER=(function(){const q=new URLSearchParams(location.search).get('tester');let id=(q||'').toLowerCase();
 if(id=='nathan'||id=='nathaniel')id='nathe';
 if(TESTERS.some(t=>t.id==id))localStorage.setItem('scoretool.tester',id);else{id=localStorage.getItem('scoretool.tester');
  /* an old ?tester= link for a profile that isn't on this phone: drop it from the address and carry on as usual (own profile or sign-up) */
  if(q)try{const u=new URL(location.href);u.searchParams.delete('tester');history.replaceState(history.state,'',u.toString())}catch(e){}}
 return TESTERS.find(t=>t.id==id)||null})();
function setTester(id){localStorage.setItem('scoretool.tester',id);const u=new URL(location.href);u.searchParams.delete('tester');u.hash='';location.href=u.toString()}
function testerLink(id){return location.origin+location.pathname+'?tester='+id}
function pickerLabel(t){if(t.junior){const D=window.NM_DEF;if(D&&D[t.id])return D[t.id];return t.short}return t.name}
function stOnTestOrLab(){const path=String(location.pathname||'');return /\/test(\/|$)/.test(path)||/\/scoretool-lab\//.test(path)}
function stNeedsScoreLoad(){return stOnTestOrLab()&&!(typeof S!='undefined'&&S&&Array.isArray(S.sessions)&&S.sessions.length)&&!(window.myDataHas&&myDataHas('sheets'))}
function stLoadScoresCard(){if(!stOnTestOrLab())return'';
 const onTest=/\/test(\/|$)/.test(String(location.pathname||''));
 const live=onTest?`<button class="btn full" id="nplive" type="button">Copy my live scores onto this test page</button>`:'';
 return `<div class="card" id="npload"><span class="kicker">Already in ScoreTool</span><h2>Load my scores</h2>
<p class="small">${onTest?'If you already have scores in the live ScoreTool app on this phone, copy them here without changing the live ones. Or restore a backup file you saved in that app (Me, then Settings).':'This preview starts with no scores. In the ScoreTool app on your home screen, open Me, then Settings, then Save a backup file. Come back here and load that file. Live scores are not changed.'}</p>
${live}
<button class="btn ghost full" id="npbk" type="button" style="margin-top:8px">Load scores from a backup file</button>
<input type="file" id="npbkfile" accept=".json,application/json" hidden>
<p class="small" id="nploadmsg" role="status"></p></div>`}
function stBindLoadScores(){
 const msg2=document.getElementById('nploadmsg');
 const live=document.getElementById('nplive');
 if(live)live.onclick=()=>{
  if(typeof window.__stCopyLiveToTest!='function'){if(msg2)msg2.textContent='Open this as the in-app test page (the address ends with /test/) to copy live scores in one tap. Or load a backup file.';return}
  const r=window.__stCopyLiveToTest();
  if(!r||!r.ok){if(msg2)msg2.textContent=(r&&r.err)||'No live ScoreTool scores were found on this phone. If you use the home-screen app, save a backup there and load it here.';return}
  if(msg2)msg2.textContent='Copied '+(r.sessions||0)+' shoot'+(r.sessions==1?'':'s')+'. Opening them…';
  setTimeout(()=>location.reload(),400);
 };
 const bk=document.getElementById('npbk'),fi=document.getElementById('npbkfile');
 if(bk&&fi){bk.onclick=()=>fi.click();
  fi.onchange=()=>{const file=fi.files&&fi.files[0];if(!file)return;const rd=new FileReader();
   rd.onerror=()=>{if(msg2)msg2.textContent='That file could not be read.'};
   rd.onload=()=>{if(typeof stBackupRestore=='function')stBackupRestore(String(rd.result||''));else if(msg2)msg2.textContent='Restore is not available on this page.';fi.value=''};
   rd.readAsText(file)}}
}
function testerPicker(){const wait=window.stAcPickerTop?stAcPickerTop():'';if(wait)return wait;return`<div class="card dark" id="whopick"><span class="kicker">Your profile</span><h1>Who's shooting?</h1><p>Scores stay on this phone. Create your profile to get started.</p>
${TESTERS.length?`<div class="row" style="gap:6px;flex-wrap:wrap;justify-content:flex-start;margin-bottom:8px">${TESTERS.map(t=>`<button class="btn ghost" data-tester="${t.id}">${pickerLabel(t).replace(/[&<>"]/g,'')}</button>`).join('')}</div>`:''}
${window.stAcPickerHTML?stAcPickerHTML():''}
<div class="card" id="newprofile"><span class="kicker">New archer</span><h2>Create my profile</h2>
<label for="npname">Your name</label><input id="npname" maxlength="40" autocomplete="name">
<label class="small" style="display:flex;gap:8px;align-items:center;margin-top:8px"><input id="npjun" type="checkbox" style="width:auto"> Under 16. The list shows a nickname, not a full name.</label>
<p class="small" id="npmsg"></p><button class="btn alt full" id="npc" type="button">Create my profile</button></div>
${stLoadScoresCard()}
<p class="small muted">You can change this later in Me.</p></div>`}
function bindTesterPicker(root){(root||document).querySelectorAll('[data-tester]').forEach(b=>b.onclick=()=>setTester(b.dataset.tester));
 if(window.stAcBind&&document.getElementById('whopick'))stAcBind();
 const c=document.getElementById('npc');if(!c)return;
 c.onclick=()=>{const n=(document.getElementById('npname').value||'').trim();const msg=document.getElementById('npmsg');
  if(n.length<2){msg.textContent='Use at least 2 characters.';return}
  const id='u'+Math.random().toString(36).slice(2,8),junior=!!(document.getElementById('npjun')&&document.getElementById('npjun').checked);
  let A=[];try{A=JSON.parse(localStorage.getItem('scoretool.archers')||'[]')||[]}catch(e){A=[]}
  A.push({id,name:n,short:n.split(/\s+/)[0],bow:'Compound',junior});
  localStorage.setItem('scoretool.archers',JSON.stringify(A));
  setTester(id)}
 stBindLoadScores()}
function testerCard(){return`<div class="card" id="archercard"><span class="kicker">Profile</span><h2>${TESTER?String(TESTER.name).replace(/[&<>"]/g,''):'No profile yet'}</h2><p class="small muted">Scores stay on this phone, separate for each archer.</p>
<div class="row" style="gap:6px;flex-wrap:wrap;justify-content:flex-start">${TESTER?TESTERS.filter(t=>t.id!=TESTER.id).map(t=>`<button class="btn ghost" data-tester="${t.id}">Switch to ${pickerLabel(t).replace(/[&<>"]/g,'')}</button>`).join(''):''}</div></div>`}

/* Resume where you left off (Nathe t1392u, 5 Dec 2026: "same rule to every scoring: when you leave the page, when you score it goes
   back to where you were").
   One shared piece for every scorecard:
   - Each card tells stRs.note(kind,key,pos,label,extra) where it is (archer, target or end, arrow, screen, the stay-until-Next hold).
     That is kept in its OWN localStorage key (scoretool.rs.v1), never inside S, so the card's saved data is not touched at all. It is
     phone-only (never synced), it holds no scores, and a card saved before this change simply has no entry: it resumes from its own data (first unscored arrow).
   - Home and the Score tab show a "Resume scoring" card for the last card you were scoring. One tap puts back the same archer,
     target or end, arrow and screen, whichever tab you left to, or after the app was closed or reloaded.
   - Casual group cards, league cards and Just me cards are noted by wrapping their screen functions here, so every round and league
     shares this code. IFAA and the ABA group card call note() themselves (they sit inside their own files).
   The stay-until-Next rule is not touched: nothing here moves an archer on, and Next after the last archer still goes to the Score Sheet. */
(function(){
const MAXAGE=3*864e5,KEEP=14*864e5;
const REG={};
const esc=t=>String(t??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const KEY='scoretool.rs.v1';
let MEM=null;
const box=()=>{try{if(MEM)return MEM;let o=null;try{o=JSON.parse(localStorage.getItem(KEY)||'null')}catch(e){}
  if(!o||typeof o!=='object'||Array.isArray(o))o={};if(!o.c||typeof o.c!=='object')o.c={};MEM=o;return MEM}catch(e){return null}};
const persist=()=>{try{if(MEM)localStorage.setItem(KEY,JSON.stringify(MEM))}catch(e){}};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function note(kind,key,pos,label,extra){
  try{
    const b=box();if(!b||!kind||key==null)return;
    const k=kind+'|'+key,old=b.c[k],rec={kind,key:String(key),pos:String(pos||''),label:String(label||''),x:extra||{}};
    const now=Date.now();
    if(old&&same({kind:old.kind,key:old.key,pos:old.pos,label:old.label,x:old.x},rec)&&b.last===k&&now-(old.t||0)<60e3)return;
    rec.t=now;b.c[k]=rec;b.last=k;
    for(const q of Object.keys(b.c))if(now-(b.c[q].t||0)>KEEP)delete b.c[q];
    persist();
  }catch(e){}
}
function get(kind,key){const b=box();return b&&b.c[kind+'|'+key]||null}
function clear(kind,key){const b=box();if(!b)return;delete b.c[kind+'|'+key];if(b.last===kind+'|'+key)delete b.last;persist()}
const reg=(kind,o)=>{REG[kind]=o};
/* The card to offer: the most recently scored one that still has scoring left (and is under 3 days old). */
function pick(){
  const b=box(),L=[];
  if(b)for(const k of Object.keys(b.c)){const r=b.c[k];if(!r||Date.now()-(r.t||0)>MAXAGE)continue;const d=REG[r.kind];let ok=false;try{ok=!!(d&&d.alive(r.key,r))}catch(e){}if(ok)L.push({kind:r.kind,key:r.key,t:r.t,pos:r.pos,label:r.label,rec:r})}
  for(const kind of Object.keys(REG)){const d=REG[kind];if(!d.info)continue;let i=null;try{i=d.info()}catch(e){}if(i&&Date.now()-(i.t||0)<=MAXAGE)L.push({kind,key:'',t:i.t||0,pos:i.pos||'',label:i.label||'',rec:null,ext:true})}
  L.sort((a,b)=>b.t-a.t);return L[0]||null;
}
function go(c){
  const d=REG[c.kind];if(!d)return;
  let ok=false;try{ok=d.open(c.key,c.rec)!==false}catch(e){console.error('resume',e)}
  if(!ok&&c.rec){clear(c.kind,c.key);paint()}
}
const SCREENS='#csview,#cssheet,#csentryscreen,#lgview,#lgtsheet,#lgtentry,#ifaaview,#pgview,#lkevlist,.lkf';
function paint(){
  try{
    const old=document.getElementById('rsbanner');if(old)old.remove();
    const app=document.getElementById('app');if(!app||typeof view==='undefined')return;
    if(view!=='home'&&view!=='score')return;
    if(view==='score'&&typeof cur!=='undefined'&&cur)return;
    if(app.querySelector(SCREENS))return;
    const c=pick();if(!c)return;
    const el=document.createElement('div');el.className='card';el.id='rsbanner';el.style.cssText='border:2px solid #2563eb;margin-bottom:10px';
    el.innerHTML=`<span class="kicker">Resume scoring</span><div style="font-weight:800;font-size:17px;margin:2px 0">${esc(c.label)}</div>${c.pos?`<div class="small" id="rspos" style="margin:0 0 8px">${esc(c.pos)}</div>`:''}<button type="button" class="btn full" id="rsgo" style="min-height:52px;background:#2563eb;border:0;color:#fff;font-weight:800;font-size:17px">Resume scoring &rsaquo;</button>${c.rec?`<button type="button" class="btn ghost full" id="rsno" style="margin-top:6px;min-height:40px">Not now</button>`:''}`;
    app.insertBefore(el,app.firstChild);
    el.querySelector('#rsgo').onclick=()=>go(c);
    const no=el.querySelector('#rsno');if(no)no.onclick=()=>{clear(c.kind,c.key);el.remove()};
  }catch(e){}
}
window.stRs={note,get,clear,reg,paint,pick,go};

/* ---------- Just me (every round on the Score tab, including ABA / 3D) ---------- */
function sessPos(x){
  try{const R=ROUNDS[x.round]||{},E=x.ends||[];
    if(R.aba){const n=E.filter(e=>e&&e.length).length;return 'Target '+Math.min(R.ends||99,n+1)+(R.ends?' of '+R.ends:'')}
    const L=E.length,last=E[L-1]||[];
    if(!L)return 'End 1';
    return endComplete(R,last,L-1)?'End '+Math.min(R.ends||L+1,L+1):'End '+L+', arrow '+(last.length+1);
  }catch(e){return ''}
}
reg('sess',{
  alive:key=>{const x=(S.sessions||[]).find(s=>String(s.id)===String(key));return !!(x&&!x.sample&&!x.finished&&!isDone(x)&&arrowsIn(x)>0)},
  open:(key,rec)=>{const x=(S.sessions||[]).find(s=>String(s.id)===String(key));if(!x)return false;
    const same=typeof cur!=='undefined'&&cur===x;
    if(!same){cur=x;sv=(rec&&rec.x&&rec.x.m)||'sheet';fix=null;justDone=false;fldHold=null;fldHoldId=null;try{history.pushState({scoring:1},'')}catch(e){}}
    nav('score');scrollTo(0,0)}
});
function noteCur(){
  try{if(typeof cur!=='undefined'&&cur&&cur.id&&!cur.sample&&ROUNDS[cur.round]&&arrowsIn(cur)>0&&!cur.finished&&!isDone(cur)){note('sess',cur.id,sessPos(cur),cur.round+' · Just me',{m:(ROUNDS[cur.round].aba?'entry':sv)});return true}}catch(e){}
  return false}
window.stRs.noteCur=noteCur;
if(typeof score==='function'){const _sc=score;score=function(){const r=_sc.apply(this,arguments);
  try{if(!noteCur())paint()}catch(e){}
  return r}}
if(typeof home==='function'){const _h=home;home=function(){const r=_h.apply(this,arguments);paint();return r}}

/* ---------- Casual group card ---------- */
const csLabel=cs=>(cs.round||'Casual')+' · Casual'+(cs.name?' · '+cs.name:'');
function csPos(cs,id,mode){
  try{const R=csR(cs),nm=csNm?csNm(cs,id):id;
    if(mode==='s')return 'Score Sheet';
    const E=(csEnt(cs,id)||{e:[]}).e||[],L=E[E.length-1];
    if(L&&L.length===R.ape&&window._csHold&&window._csHold.id===id)return nm+' · '+(R.d3?'Target ':'End ')+E.length+' done, tap Next';
    if(L&&L.length&&L.length<R.ape)return nm+' · '+(R.d3?'Target ':'End ')+E.length+', arrow '+(L.length+1);
    return nm+' · '+(R.d3?'Target ':'End ')+(E.length+1)+', arrow 1';
  }catch(e){return ''}
}
reg('cs',{
  alive:key=>{const cs=csGet(key);return !!(cs&&cs.status!=='invite'&&!csFin(cs)&&!csLocked(cs)&&cs.ppl.some(p=>csCanScore(cs,p.id))&&!csAllDone(cs))},
  open:(key,rec)=>{const cs=csGet(key);if(!cs)return false;
    const x=(rec&&rec.x)||{},ids=cs.ppl.map(p=>p.id).filter(id=>csCanScore(cs,id));
    nav('score');
    window._csv=key;
    const a=x.a&&ids.map(String).includes(String(x.a))&&!csDoneP(cs,ids.find(i=>String(i)===String(x.a)))?ids.find(i=>String(i)===String(x.a)):null;
    window._csAct=a;window._csFx=null;
    const R=csR(cs);
    if(R.d3){csView(key);return}
    if(x.m==='e'&&a){const E=(csEnt(cs,a)||{e:[]}).e||[],L=E[E.length-1];
      window._csHold=(x.h&&L&&L.length===R.ape)?{id:a,n:E.length}:null;
      window._csScoreMode='entry';csEntryScreen(key)}
    else{window._csHold=null;csGroupSheet(key)}
    scrollTo(0,0)}
});
function wrap(name,after){const f=window[name];if(typeof f!=='function')return;const w=function(){const r=f.apply(this,arguments);try{after.apply(this,arguments)}catch(e){}return r};window[name]=w}
wrap('csEntryScreen',function(code){
  const cs=csGet(code);if(!cs||!document.getElementById('csentryscreen'))return;
  const id=window._csAct,E=(csEnt(cs,id)||{e:[]}).e||[],L=E[E.length-1],R=csR(cs);
  const hold=!!(window._csHold&&window._csHold.id===id&&L&&L.length===R.ape);
  note('cs',code,csPos(cs,id,'e'),csLabel(cs),{m:'e',a:id,h:hold?E.length:0})});
wrap('csGroupSheet',function(code){
  const cs=csGet(code);if(!cs||!document.getElementById('cssheet'))return;
  note('cs',code,'Score Sheet',csLabel(cs),{m:'s',a:null,h:0})});

/* ---------- League card (non-Lingkana; Lingkana keeps its own record in lkflow.js and is offered below) ---------- */
const lgLabel=lg=>(lg.name||'League')+' · League';
function lgPos(lg,E,mode){
  try{if(mode==='sheet')return 'Score Sheet';
    const id=window._lgAct,w=E.w,en=(lgEnt(lg,id,w)||{e:[]}).e||[],L=en[en.length-1],nm=lgName(id);
    if(L&&L.length===3&&window._lgHold&&window._lgHold.id===id)return nm+' · End '+en.length+' done, tap Next';
    if(L&&L.length&&L.length<3)return nm+' · End '+en.length+', arrow '+(L.length+1);
    return nm+' · End '+(en.length+1)+', arrow 1';
  }catch(e){return ''}
}
reg('lg',{
  alive:(key,rec)=>{const lg=lgGet(key);if(!lg||lg.fin)return false;const x=(rec&&rec.x)||{};if(!x.ids||!x.ids.length)return false;
    if(typeof lkIs==='function'&&lkIs(lg))return false;
    return !x.ids.every(id=>lgDoneE(lgEnt(lg,id,x.w)||{e:[]}))},
  open:(key,rec)=>{const lg=lgGet(key);const x=(rec&&rec.x)||{};if(!lg||!x.ids||!x.ids.length)return false;
    nav('score');
    const ids=x.ids.slice();
    window._lgE={code:key,w:x.w,ids};window._lgRet=0;window._lgFixRange=null;window._lgFixRet=null;window._csFx=null;
    const a=x.a&&ids.map(String).includes(String(x.a))?ids.find(i=>String(i)===String(x.a)):null;
    window._lgAct=a;window._lgScoreMode=x.m==='entry'?'entry':'sheet';window._lgtInner=1;
    const L=a?(((lgEnt(lg,a,x.w)||{e:[]}).e)||[]).slice(-1)[0]:null;
    window._lgHold=(x.h&&a&&L&&L.length===3)?{id:a,n:x.h}:null;
    if(window._lgScoreMode==='entry'&&!a)window._lgAct=lgWavePick(lg,x.w,ids);
    lgView(key);scrollTo(0,0)}
});
wrap('lgView',function(code){
  const E=window._lgE;if(!E||E.code!=code||window._lkScoreIds)return;
  const lg=lgGet(code);if(!lg||(typeof lkIs==='function'&&lkIs(lg)))return;
  if(!document.getElementById('lgtsheet')&&!document.getElementById('lgtentry')&&!document.getElementById('lgentry')&&!document.querySelector('#lgview [data-lgk]'))return;
  const mode=document.getElementById('lgtsheet')?'sheet':'entry';
  const id=window._lgAct,en=id?((lgEnt(lg,id,E.w)||{e:[]}).e||[]):[],L=en[en.length-1],hold=!!(window._lgHold&&window._lgHold.id===id&&L&&L.length===3);
  note('lg',code,lgPos(lg,E,mode),lgLabel(lg),{w:E.w,ids:E.ids.slice(),m:mode,a:mode==='entry'?id:null,h:hold?en.length:0})});

/* ---------- IFAA and ABA group cards: the position (archer, target, hold, sheet) is already saved in the day record ---------- */
const hubView=()=>typeof(window.EXTRA_VIEWS||{}).lab_group==='function'?'lab_group':'score';
reg('ifaa',{
  alive:key=>{try{const d=(ifaaEv().days||[]).find(y=>y.id==key);return !!(d&&!ifaaAllDone(d))}catch(e){return false}},
  open:key=>{const d=(ifaaEv().days||[]).find(y=>y.id==key);if(!d)return false;nav(hubView());ifaaView(key);scrollTo(0,0)}
});
reg('pg',{
  alive:key=>{try{const d=pgEv().days.find(y=>y.id==key);return !!(d&&!pgAllDone(d))}catch(e){return false}},
  open:key=>{const d=pgEv().days.find(y=>y.id==key);if(!d)return false;nav(hubView());pgView(key);scrollTo(0,0)}
});

/* ---------- Lingkana: its own resume record (lkflow.js) is offered here too ---------- */
reg('lk',{alive:()=>true,info:()=>typeof window.lkFlowResumeInfo==='function'?window.lkFlowResumeInfo():null,open:()=>{if(typeof window.lkFlowResume==='function'){nav('score');window.lkFlowResume()}}});
})();

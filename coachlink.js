/* Coach link (1 Dec 2026, Nathe t1276u/t1280u): the archer sends a coach a view-only link to their analytics and diary.
   No server: the link itself carries a snapshot (scores, per-round stats, notes, setup changes, diary) made on this phone, packed
   into the part of the address after '#', which browsers never send to a web server. The coach sees it as it was when the link was
   made; the archer makes a new link to update it. The archer picks the date range and what goes in. Nothing is stored for the coach. */
(function(){
const E=t=>String(t??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const b64u=u8=>{let s='';for(let i=0;i<u8.length;i+=0x8000)s+=String.fromCharCode.apply(null,u8.subarray(i,i+0x8000));return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')};
const ub64=t=>{t=t.replace(/-/g,'+').replace(/_/g,'/');while(t.length%4)t+='=';const s=atob(t),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u};
async function pipe(u8,T){const st=new Blob([u8]).stream().pipeThrough(T);return new Uint8Array(await new Response(st).arrayBuffer())}
async function pack(obj){const raw=new TextEncoder().encode(JSON.stringify(obj));
 if(typeof CompressionStream=='function'){try{return'1.'+b64u(await pipe(raw,new CompressionStream('deflate-raw')))}catch(e){}}return'0.'+b64u(raw)}
async function unpack(t){const k=t.slice(0,2),body=ub64(t.slice(2));let u=body;
 if(k=='1.'){if(typeof DecompressionStream!='function')throw new Error('old browser');u=await pipe(body,new DecompressionStream('deflate-raw'))}else if(k!='0.')throw new Error('bad');
 return JSON.parse(new TextDecoder().decode(u))}
const RANGES=[['30','Last 30 days'],['90','Last 3 months'],['365','Last 12 months'],['all','Everything']];
const dOff=n=>new Date(Date.now()-n*864e5).toLocaleDateString('en-CA');
const noteOf=x=>{const N=S.notes||{};return x.s?(N[x.s.id]||''):x.r?(N['o:'+x.date+'|'+x.r.round]||''):''};
const tagNames=t=>{try{return t&&typeof tagsOf=='function'?tagsOf(t).map(z=>z[1]).filter(Boolean):[]}catch(e){return[]}};
const arrowCount=x=>x.ends&&x.ends.length?x.ends.flat().length:((typeof roundArrows=='function'&&roundArrows(x.round))||0);
const endTot=e=>typeof endSum=='function'?endSum(e):e.reduce((t,a)=>t+(a=='X'?10:a=='M'?0:(+a||0)),0);
/* the snapshot: short keys keep the link small */
function snapshot(o){const C=S.coachLink||{},from=o.range=='all'?'0000-00-00':dOff(+o.range),to=new Date().toLocaleDateString('en-CA'),inR=d=>d>=from&&d<=to;
 const L=(window.statShoots?statShoots():[]).filter(x=>!x.inc&&inR(x.date)).slice(-60);
 const s=L.map(x=>{const n=o.notes?noteOf(x):'',a=arrowCount(x),es=(x.ends||[]).slice(0,40).map(endTot);return[x.date,x.round,x.score,a,es,o.notes?n.slice(0,400):'',tagNames(n),x.src||'']});
 const mine=A=>(A||[]).filter(y=>y.archer==S.profile&&inR(y.date));
 const d=o.diary?mine(S.diary).sort((a,b)=>a.date<b.date?-1:1).slice(-60).map(y=>[y.date,String(y.text||'').slice(0,600)]):[];
 const u=o.setup?mine(S.setup).filter(y=>!y.sample).sort((a,b)=>a.date<b.date?-1:1).slice(-60).map(y=>[y.date,y.cat||'',String(y.change||'').slice(0,160),String(y.reason||'').slice(0,160),String(y.noticed||'').slice(0,160)]):[];
 return{v:1,n:S.profile||'Archer',f:o.range=='all'?(L[0]?L[0].date:to):from,t:to,m:Date.now(),s,d,u,o:{n:o.notes?1:0,d:o.diary?1:0,u:o.setup?1:0}}}
/* the plain app address: no ?p= page or ?tester= from the archer's own phone */
async function makeLink(o){return location.origin+location.pathname+'#cv='+await pack(snapshot(o))}
window.coachLinkMake=makeLink;window.coachLinkUnpack=unpack;
/* ---------- archer side: the card on Me > Coaches & parents ---------- */
function opts(){const C=S.coachLink=S.coachLink||{};return{range:RANGES.some(r=>r[0]==C.range)?C.range:'90',notes:C.notes!==0,diary:C.diary!==0,setup:C.setup!==0}}
window.coachShareCard=function(){const o=opts(),ck=(id,k,l)=>`<label class="small cl-tick" style="display:flex;gap:10px;align-items:center;margin:6px 0;font-weight:600"><input type="checkbox" id="${id}" ${o[k]?'checked':''} style="width:22px;height:22px;min-width:22px;margin:0;flex:none;accent-color:#2563eb"> ${l}</label>`;
 return`<div class="card" id="coachsharecard"><span class="kicker">Coach</span><h2>Send my coach a link</h2>
 <p class="small">A view-only link to your analytics and diary: scores, averages, trends by round, your notes, setup changes and diary entries. Your coach doesn't need ScoreTool or an account. They can't change anything.</p>
 <label for="clrange">What to include</label><select id="clrange">${RANGES.map(r=>`<option value="${r[0]}" ${r[0]==o.range?'selected':''}>${r[1]}</option>`).join('')}</select>
 ${ck('clnotes','notes','My notes and tags on each shoot')}${ck('cldiary','diary','My shooting diary')}${ck('clsetup','setup','My bow & setup changes')}
 <button class="btn alt" id="clmake" style="margin-top:6px">Make coach link</button><div id="clout"></div>
 <p class="small muted" style="margin-bottom:0">The link holds a copy of what you picked, as it is right now. It isn't stored anywhere else. Make a new link to send an update. Anyone with the link can see it, so only send it to your coach.</p></div>`};
window.bindCoachShare=function(){const c=document.getElementById('coachsharecard');if(!c)return;const C=S.coachLink=S.coachLink||{};
 const q=id=>document.getElementById(id);
 q('clrange').onchange=e=>{C.range=e.target.value;save();q('clout').innerHTML=''};
 [['clnotes','notes'],['cldiary','diary'],['clsetup','setup']].forEach(([id,k])=>q(id).onchange=e=>{C[k]=e.target.checked?1:0;save();q('clout').innerHTML=''});
 q('clmake').onclick=async()=>{const b=q('clmake');b.disabled=true;b.textContent='Making…';let url='';try{url=await makeLink(opts())}catch(e){}b.disabled=false;b.textContent='Make coach link';
  const O=q('clout');if(!url){O.innerHTML='<p class="small">Could not make the link on this phone.</p>';return}
  const n=snapshot(opts()).s.length;
  O.innerHTML=`<p class="small" style="margin:8px 0 4px" id="clsum">Link made: ${n} shoot${n==1?'':'s'}${opts().diary?', diary':''}${opts().setup?', setup changes':''}.</p><input readonly id="cllink" value="${E(url)}" aria-label="coach link">
  <div class="row" style="gap:6px;flex-wrap:wrap;margin-top:6px;justify-content:flex-start">${navigator.share?'<button class="btn alt" id="clshare">Send…</button>':''}<button class="btn ghost" id="clcopy">Copy link</button><a class="btn ghost" id="clprev" href="${E(url)}">Preview</a></div>`;
  q('clcopy').onclick=()=>{const done=()=>q('clcopy').textContent='Copied ✓';(navigator.clipboard?navigator.clipboard.writeText(url):Promise.reject()).then(done,()=>{q('cllink').select();document.execCommand('copy');done()})};
  if(q('clshare'))q('clshare').onclick=()=>navigator.share({title:(S.profile||'My')+' archery: analytics and diary',text:'My ScoreTool analytics and diary (view only):',url}).catch(()=>{});
  q('clprev').onclick=()=>{try{sessionStorage.setItem('scoretool.cvprev',typeof view!='undefined'?view:'home')}catch(e){}}}};
/* ---------- coach side: #cv= ---------- */
const avg=a=>a.length?a.reduce((t,x)=>t+x,0)/a.length:NaN,f1=x=>isFinite(x)?x.toFixed(1):'-',f2=x=>isFinite(x)?x.toFixed(2):'-';
const fmt=d=>{try{return new Date(d+'T12:00:00').toLocaleDateString('en-AU',{day:'numeric',month:'short',year:'numeric'})}catch(e){return d}};
function roundStats(s){const M={};s.forEach(x=>{(M[x[1]]=M[x[1]]||[]).push(x)});
 return Object.entries(M).map(([r,L])=>{const sc=L.map(x=>x[2]),k=Math.min(3,Math.floor(L.length/2));
  return{r,L,n:L.length,best:Math.max(...sc),av:avg(sc),last:sc[sc.length-1],k,tr:k?avg(sc.slice(-k))-avg(sc.slice(0,k)):NaN,apa:avg(L.filter(x=>x[3]).map(x=>x[2]/x[3]))}}).sort((a,b)=>b.n-a.n||a.r.localeCompare(b.r))}
function halfLine(es){if(!es||es.length<4)return'';const h=Math.floor(es.length/2),a=avg(es.slice(0,h)),b=avg(es.slice(es.length-h));
 return`First half ${f1(a)} an end, second half ${f1(b)} an end`}
function cvHtml(D){const s=D.s||[],R=roundStats(s),arrows=s.reduce((t,x)=>t+(x[3]||0),0),pts=s.filter(x=>x[3]).reduce((t,x)=>t+x[2],0),apa=arrows?pts/arrows:NaN;
 let pv=null;try{pv=sessionStorage.getItem('scoretool.cvprev')}catch(e){}
 const chart=R.filter(x=>x.n>=2).slice(0,3).map(x=>`<div class="card cv-chart"><h3>${E(x.r)}</h3><p class="small muted" style="margin-top:0">${x.n} shoots · best ${x.best} · average ${f1(x.av)}${isFinite(x.tr)?` · ${x.k==1?'latest vs first':'last '+x.k+' vs first '+x.k}: ${x.tr>=0?'+':'−'}${f1(Math.abs(x.tr))}`:''}</p><div style="max-width:600px">${typeof lineChart=='function'?lineChart([{name:'Score',data:x.L.map(y=>y[2]),c:'#1d4ed8'}],{labels:x.L.map(y=>y[0].slice(5))}):''}</div></div>`).join('');
 return`${pv?'<button class="btn ghost labback" id="cvback" style="margin:0 0 8px">‹ Back</button>':''}<div class="card dark" id="cvhead"><span class="kicker">Coach view · view only</span><h1>${E(D.n)}</h1>
 <p class="small" style="margin:0">Analytics and diary from ${fmt(D.f)} to ${fmt(D.t)}. A copy made ${fmt(new Date(D.m).toLocaleDateString('en-CA'))}; ask ${E(String(D.n).split(' ')[0])} for a new link to see newer shoots.</p>
 <div class="stats"><div class="stat"><b id="cvn">${s.length}</b>shoots</div><div class="stat"><b>${arrows}</b>arrows</div><div class="stat"><b>${f2(apa)}</b>per arrow</div></div></div>
 <div class="card" id="cvrounds"><h3>By round</h3>${R.length?`<div style="overflow-x:auto"><table class="pg-tab"><thead><tr><th>Round</th><th>Shoots</th><th>Best</th><th>Average</th><th>Latest</th><th>Per arrow</th></tr></thead><tbody>${R.map(x=>`<tr><td>${E(x.r)}</td><td>${x.n}</td><td><b>${x.best}</b></td><td>${f1(x.av)}</td><td>${x.last}</td><td>${f2(x.apa)}</td></tr>`).join('')}</tbody></table></div>`:'<p class="small muted">No finished shoots in this range.</p>'}</div>
 ${chart}
 <div class="card" id="cvshoots"><h3>Shoots${s.length?` (${s.length})`:''}</h3>${s.slice().reverse().map(x=>`<div class="list-item"><div class="row" style="justify-content:space-between;gap:8px"><span><b>${E(x[1])}</b><br><span class="small muted">${fmt(x[0])}${x[7]=='comp'||x[7]=='official'?' · competition':x[7]=='paper'?' · paper score sheet':''}${x[3]?` · ${x[3]} arrows · ${f2(x[2]/x[3])} an arrow`:''}</span></span><b style="font-size:20px">${x[2]}</b></div>
  ${halfLine(x[4])?`<div class="small muted">${halfLine(x[4])}</div>`:''}${x[6]&&x[6].length?`<div class="small">Tags: ${x[6].map(E).join(', ')}</div>`:''}${x[5]?`<div class="small" style="margin-top:2px">“${E(x[5])}”</div>`:''}</div>`).join('')||'<p class="small muted">No finished shoots in this range.</p>'}</div>
 ${D.o&&D.o.u?`<div class="card" id="cvsetup"><h3>Bow &amp; setup changes</h3>${(D.u||[]).slice().reverse().map(y=>`<div class="list-item"><div class="small muted">${fmt(y[0])} · ${E(y[1])}</div><div>${E(y[2])}${y[3]?` <span class="small muted">(${E(y[3])})</span>`:''}</div>${y[4]?`<div class="small">Noticed: ${E(y[4])}</div>`:''}</div>`).join('')||'<p class="small muted">No setup changes in this range.</p>'}</div>`:''}
 ${D.o&&D.o.d?`<div class="card" id="cvdiary"><h3>Shooting diary</h3>${(D.d||[]).slice().reverse().map(y=>`<div class="list-item"><div class="small muted">${fmt(y[0])}</div><div style="white-space:pre-wrap">${E(y[1])}</div></div>`).join('')||'<p class="small muted">No diary entries in this range.</p>'}</div>`:''}
 <p class="small muted" style="margin:4px 4px 12px">These are ${E(String(D.n).split(' ')[0])}'s own records from ScoreTool. Nothing here can be changed.</p>
 ${pv?'':`<a class="btn full ghost" href="${E(location.origin+location.pathname)}">Open ScoreTool</a>`}`}
window.renderCoachView=async function(){const tabs=document.getElementById('tabs');if(tabs)tabs.hidden=true;const app=document.getElementById('app');
 app.innerHTML='<div class="card">Opening…</div>';let D=null;try{D=await unpack(decodeURIComponent(location.hash.slice(4)))}catch(e){}
 if(!D||D.v!==1||!Array.isArray(D.s)){app.innerHTML='<div class="card" id="cvbad"><h2>This coach link can\'t be opened</h2><p class="small">It may be cut short or made by a newer ScoreTool. Ask the archer to send it again. If it still fails, try a newer browser.</p></div>';return}
 app.innerHTML=cvHtml(D);scrollTo(0,0);
 const bk=document.getElementById('cvback');if(bk)bk.onclick=()=>{let pv='home';try{pv=sessionStorage.getItem('scoretool.cvprev')||'home';sessionStorage.removeItem('scoretool.cvprev')}catch(e){}history.replaceState(null,'',location.href.split('#')[0]);if(tabs)tabs.hidden=false;nav(pv)}};
})();

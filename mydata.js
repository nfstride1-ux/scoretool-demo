/* Import my data (25 Nov 2026, Nathe: option (b)). An archer's own official scoresheets, results, ABA sheets and sight marks are
   no longer shipped with the app. Nathe sends each archer their own file directly; the archer picks it here (Tools > Import my data).
   The file is read on this phone only (no upload, no network) and kept in this phone's storage under scoretool.mydata.<profile id>.
   The screens that used to read the shipped files (Scorecards, Best, Ranks, sight marks) read the same shapes from here instead.
   Importing again never wipes or duplicates anything already on the phone. Nothing in this file names or describes any person. */
(function(){
const PID=()=>(typeof TESTER!='undefined'&&TESTER)?TESTER.id:null;
const MKEY=id=>'scoretool.mydata.'+id,LKEY=id=>'scoretool.mydata.last.'+id;
const read=k=>{try{return JSON.parse(localStorage.getItem(k)||'null')}catch(e){return null}};
let MD=PID()?read(MKEY(PID())):null;
window.myData=()=>MD;
/* Results already saved on this phone by the old Tools > My results source page (removed 25 Nov 2026, Nathe t1165u):
   pasted or CSV rows (scoretool.imported.<profile>) and typed official results (scoretool.official.<profile>).
   Nothing new is written to these keys; they are only read so those results keep showing in PBs, Stats and the calendar. */
const OWHO=()=>(typeof TESTER!='undefined'&&TESTER&&TESTER.id)||'guest';
const IKEY=()=>'scoretool.imported.'+OWHO(),OKEY=()=>'scoretool.official.'+OWHO();
function imports(){const a=read(IKEY());return Array.isArray(a)?a:[]}
window.importedShoots=function(){return imports().filter(r=>r&&r.imported&&r.date&&r.round&&r.score>0).map(r=>({
 id:r.id,date:r.date,round:r.round,score:+r.score,ends:[],dists:[],flagged:0,src:'imported',inc:false,
 event:r.event||'',club:'',rating:null,url:'',field:/field/i.test(r.round)||/field/i.test(r.discipline||''),imported:true,
 division:r.division||'',discipline:r.discipline||'',diary:!!r.diary}))};
function officials(){const a=read(OKEY());return Array.isArray(a)?a:[]}
/* C4: a finished official round the archer typed in. Not a scored session, so it cannot replace one. */
window.officialAdded=function(){return officials().filter(r=>r&&r.official&&r.finished&&r.date&&r.round&&r.score>0).map(r=>({
 id:r.id,date:r.date,round:r.round,score:+r.score,max:r.max>0?+r.max:null,tens:r.tens===0||r.tens>0?+r.tens:null,xs:r.xs===0||r.xs>0?+r.xs:null,
 ends:Array.isArray(r.ends)?r.ends:[],event:r.event||'',official:true,finished:true,src:'official'}))};

window.myDataHas=k=>!!(MD&&MD[k]&&(k!='sheets'||(Array.isArray(MD.sheets.sheets)&&MD.sheets.sheets.length)));
/* a profile with imported sheets loads them like the old built-in profiles did */
if(MD&&typeof TESTER!='undefined'&&TESTER&&myDataHas('sheets')){TESTER.data=true;if(MD.bow)TESTER.bow=MD.bow}
/* the old file addresses are answered from this phone's own copy; without one they are simply not there (no network request) */
const _fetch=window.fetch.bind(window);
const local=p=>{if(/\/data\/(my_scoresheets|sheets_[\w-]+)\.json$/.test(p))return myDataHas('sheets')?['application/json',JSON.stringify(MD.sheets)]:null;
 if(/\/data\/(nathe_ad|ad_[\w-]+)\.json$/.test(p))return myDataHas('ad')?['application/json',JSON.stringify(MD.ad)]:null;
 if(/\/data\/archer_scores\.csv$/.test(p))return MD&&typeof MD.scoresCsv=='string'&&MD.scoresCsv?['text/csv',MD.scoresCsv]:null;
 return undefined};
window.fetch=function(input,init){try{const u=new URL(typeof input=='string'?input:input.url,location.href);
  if(u.origin==location.origin){const r=local(u.pathname);if(r!==undefined)return Promise.resolve(r?new Response(r[1],{status:200,headers:{'content-type':r[0]}}):new Response('',{status:404}))}}catch(e){}
 return _fetch(input,init)};

/* ---------- validate + merge ---------- */
const MAX=4e6;
function check(j){if(!j||typeof j!='object')return'That file is not a ScoreTool data file.';
 if(j.app!=='ScoreTool'||j.kind!=='mydata')return'That file is not a ScoreTool "my data" file.';
 if(j.format!==1)return'This file was made for a newer ScoreTool. Update the app and try again.';
 if(j.sheets!=null&&!(typeof j.sheets=='object'&&Array.isArray(j.sheets.sheets)))return'The scoresheets in this file look damaged.';
 if(j.ad!=null&&typeof j.ad!='object')return'The official results in this file look damaged.';
 if(j.scoresCsv!=null&&typeof j.scoresCsv!='string')return'The results list in this file looks damaged.';
 if(j.sessions!=null&&!Array.isArray(j.sessions))return'The saved shoots in this file look damaged.';
 if(j.sight!=null&&!(typeof j.sight=='object'&&j.sight.marks&&typeof j.sight.marks=='object'))return'The sight marks in this file look damaged.';
 if(!j.sheets&&!j.ad&&!j.scoresCsv&&!j.sessions&&!j.sight)return'This file has nothing to import.';
 return''}
const shKey=s=>[s.d,s.rd,s.ev,s.sc,s.div,s.url].join('|');
function merge(old,j){const M=old?JSON.parse(JSON.stringify(old)):{},R={sheets:[0,0],ad:'',rows:[0,0],sessions:[0,0],sight:''};
 if(j.sheets){const cur=M.sheets&&Array.isArray(M.sheets.sheets)?M.sheets:{...j.sheets,sheets:[]};const have=new Set(cur.sheets.map(shKey));
  j.sheets.sheets.forEach(s=>{if(!s||typeof s!='object')return;const k=shKey(s);if(have.has(k)){R.sheets[1]++;return}have.add(k);cur.sheets.push(s);R.sheets[0]++});
  ['archer','source','fetched'].forEach(k=>{if(j.sheets[k]!=null&&(!cur.fetched||String(j.sheets.fetched||'')>=String(cur.fetched||'')))cur[k]=j.sheets[k]});M.sheets=cur}
 if(j.ad){if(!M.ad||String(j.ad.generated||'')>String(M.ad.generated||'')){R.ad=M.ad?'updated':'added';M.ad=j.ad}else R.ad='already there'}
 if(j.scoresCsv){const L=j.scoresCsv.split(/\r?\n/).filter(Boolean);const O=(M.scoresCsv||'').split(/\r?\n/).filter(Boolean);
  const head=O[0]||L[0],have=new Set(O.slice(1));const out=[head,...O.slice(1)];L.slice(1).forEach(l=>{if(have.has(l)){R.rows[1]++;return}have.add(l);out.push(l);R.rows[0]++});M.scoresCsv=out.join('\n')}
 if(j.sessions)M.sessions=j.sessions;
 if(j.sight)M.sight=j.sight;
 ['bow','name'].forEach(k=>{if(j[k])M[k]=j[k]});M.imported=new Date().toISOString();return{M,R}}
/* shoots: added to this profile's own list by id, never replacing one already there */
function addSessions(L,R){if(!Array.isArray(L)||typeof S=='undefined'||!S)return;S.sessions=S.sessions||[];
 L.forEach(x=>{if(!x||!x.id||!Array.isArray(x.ends))return;if(S.sessions.some(y=>y.id==x.id)){R.sessions[1]++;return}S.sessions.push(JSON.parse(JSON.stringify(x)));R.sessions[0]++})}
/* sight marks: onto the archer's EXISTING bow of that name (never creates a bow), as a new arrow set; a set that already has marks is left alone */
const norm=x=>String(x||'').toLowerCase().replace(/\s+/g,'');
function addSight(G,R){if(!G||typeof S=='undefined'||!S||!S.profile){if(R)R.sight='waiting for a profile';return false}
 const me=S.profile,b=(S.bows||[]).find(x=>x.archer==me&&norm(x.name)==norm(G.bow));
 if(!b){if(R)R.sight='bow "'+G.bow+'" not found on this phone yet (add it in My archery, then open Import my data again)';return false}
 const sets=S.arrowSets||[],ex=sets.find(a=>a.archer==me&&norm(a.name)==norm(G.set));
 const has=a=>{const m=a.id=='arrows1'?(b.marks||{}):((b.setMarks||{})[a.id]||{});return Object.keys(m).some(d=>m[d]&&(m[d].v||m[d].h))};
 if(ex&&(ex.id=='arrows1'||has(ex))){if(R)R.sight='already there';return true}
 let a=ex;if(!a){a={id:(typeof G.id=='string'&&G.id)||'as-imp-'+norm(G.set).replace(/[^a-z0-9]/g,'')+'-'+Date.now().toString(36),archer:me,name:G.set,src:G.src||'Imported'};S.arrowSets=sets;sets.push(a)}
 const m={};for(const d in G.marks){const v=G.marks[d];m[d]=typeof v=='object'?v:{v:String(v)}}b.setMarks=b.setMarks||{};b.setMarks[a.id]=m;if(R)R.sight=Object.keys(m).length+' marks added to '+G.set+' on '+b.name;return true}
/* a file imported before the bow existed: try the sight marks again on the next opens */
function retrySight(){try{if(!MD||!MD.sight||MD.sightDone||typeof S=='undefined'||!S)return;if(addSight(MD.sight,null)){save();MD.sightDone=1;localStorage.setItem(MKEY(PID()),JSON.stringify(MD))}}catch(e){}}
addEventListener('load',()=>setTimeout(retrySight,500));

/* ---------- screen (Tools > Import my data) ---------- */
const h=t=>String(t??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function summary(R){const p=[];if(R.sheets[0]||R.sheets[1])p.push(`Official scoresheets: ${R.sheets[0]} added${R.sheets[1]?`, ${R.sheets[1]} already there`:''}`);
 if(R.ad)p.push('Official results and rankings: '+R.ad);if(R.rows[0]||R.rows[1])p.push(`Results list: ${R.rows[0]} added${R.rows[1]?`, ${R.rows[1]} already there`:''}`);
 if(R.sessions[0]||R.sessions[1])p.push(`Saved shoots: ${R.sessions[0]} added${R.sessions[1]?`, ${R.sessions[1]} already there`:''}`);if(R.sight)p.push('Sight marks: '+R.sight);return p}
/* registered by lab.js (rewards.js replaces the views object after this file runs) */
window.MYDATA_VIEW=function(){const id=PID(),last=id?read(LKEY(id)):null;
 app.innerHTML=`<div class="labbar"><button class="btn ghost labback" data-go="tools">‹ Tools</button><h1>Import my data</h1></div>
 <div class="card" id="mydatacard"><p class="small">Open the file you were sent (it ends in <b>.json</b>). It brings back your own official scoresheets, results, PBs and sight marks on this phone.</p>
 <p class="small muted">The file is read on this phone only. It isn't uploaded anywhere. Scores already on this phone are kept, and importing the same file again adds nothing twice.</p>
 ${id?`<input type="file" id="mdfile" accept=".json,application/json" aria-label="Choose your data file"><p class="small" id="mdmsg" role="status" style="font-weight:600"></p>`:`<p class="small">Create your profile first, then come back here.</p>`}
 ${last?`<div class="card" id="mdlast"><span class="kicker">Last import</span><p class="small muted">${h(new Date(last.at).toLocaleString())}</p><ul class="small">${last.lines.map(l=>`<li>${h(l)}</li>`).join('')}</ul></div>`:''}</div>`;
 app.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>nav(b.dataset.go));
 const f=document.getElementById('mdfile');if(!f)return;const msg=document.getElementById('mdmsg');
 f.onchange=()=>{const file=f.files&&f.files[0];if(!file)return;if(file.size>MAX){msg.textContent='That file is too big to be a ScoreTool data file.';return}
  const rd=new FileReader();rd.onerror=()=>{msg.textContent='Could not read that file.'};
  rd.onload=()=>{let j;try{j=JSON.parse(rd.result)}catch(e){msg.textContent='That file is not a ScoreTool data file.';return}
   const bad=check(j);if(bad){msg.textContent=bad;return}
   const {M,R}=merge(MD,j);
   try{addSessions(j.sessions,R);if(j.sight&&addSight(j.sight,R))M.sightDone=1;if(typeof save=='function')save();
    localStorage.setItem(MKEY(id),JSON.stringify(M))}catch(e){msg.textContent='There is not enough room on this phone to import that file. Nothing was changed.';return}
   MD=M;const lines=summary(R);localStorage.setItem(LKEY(id),JSON.stringify({at:new Date().toISOString(),lines}));
   msg.textContent='Imported. Opening it now…';setTimeout(()=>{const u=new URL(location.href);u.searchParams.set('p','lab_mydata');location.replace(u.toString())},900)};
  rd.readAsText(file)}};

/* ---------- Archer's Diary "My Events.xlsx" (16 Dec 2026, Nathe t1482u/t1483u) ----------
   Archer's Diary's own Export button (My Events > search your name > tap it > Export) downloads "My Events.xlsx".
   The file is read on this phone only: no upload, and nothing here contacts Archer's Diary.
   New results are ADDED to this profile's imported official results (scoretool.mydata.<profile>.sheets), never replacing,
   changing or deleting a result, scoresheet, saved shoot or league data already on the phone. */
const ADKEY_LAST=id=>'scoretool.adxlsx.last.'+id;
const ADOWN=()=>(typeof TESTER!='undefined'&&TESTER&&TESTER.id)||null;
/* zip reader (stored or deflated entries), using the browser's own DecompressionStream */
async function unzip(buf){const u=new Uint8Array(buf),dv=new DataView(buf);let e=-1;
 for(let i=u.length-22;i>=Math.max(0,u.length-66000);i--){if(dv.getUint32(i,true)==0x06054b50){e=i;break}}
 if(e<0)throw new Error('not a zip');
 const n=dv.getUint16(e+10,true);let p=dv.getUint32(e+16,true);const out={};
 for(let k=0;k<n;k++){if(dv.getUint32(p,true)!=0x02014b50)break;
  const method=dv.getUint16(p+10,true),csz=dv.getUint32(p+20,true),nl=dv.getUint16(p+28,true),xl=dv.getUint16(p+30,true),cl=dv.getUint16(p+32,true),lo=dv.getUint32(p+42,true);
  const name=new TextDecoder().decode(u.subarray(p+46,p+46+nl));
  const lnl=dv.getUint16(lo+26,true),lxl=dv.getUint16(lo+28,true),start=lo+30+lnl+lxl,data=u.subarray(start,start+csz);
  if(method==0)out[name]=data;else if(method==8){const s=new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw'));out[name]=new Uint8Array(await new Response(s).arrayBuffer())}
  p+=46+nl+xl+cl}
 return out}
const xmlOf=b=>new DOMParser().parseFromString(new TextDecoder().decode(b),'application/xml');
const tags=(el,t)=>Array.from(el.getElementsByTagNameNS('*',t));
const colOf=ref=>{const m=/^([A-Z]+)/.exec(ref||'');if(!m)return -1;let c=0;for(const ch of m[1])c=c*26+ch.charCodeAt(0)-64;return c-1};
function serialISO(n){const d=new Date(Math.round((n-25569)*86400e3));return isNaN(d)?'':d.toISOString().slice(0,10)}
async function readXlsx(buf){const Z=await unzip(buf);
 const sheetName=Object.keys(Z).filter(k=>/^xl\/worksheets\/sheet\d*\.xml$/.test(k)).sort()[0];if(!sheetName)throw new Error('no sheet');
 const ss=Z['xl/sharedStrings.xml']?tags(xmlOf(Z['xl/sharedStrings.xml']),'si').map(si=>tags(si,'t').map(t=>t.textContent).join('')):[];
 const rows=[];
 tags(xmlOf(Z[sheetName]),'row').forEach(r=>{const R=[];tags(r,'c').forEach(c=>{const i=colOf(c.getAttribute('r')),t=c.getAttribute('t');let v='';
   if(t=='s'){const x=tags(c,'v')[0];v=x?ss[+x.textContent]??'':''}
   else if(t=='inlineStr')v=tags(c,'t').map(x=>x.textContent).join('');
   else{const x=tags(c,'v')[0];v=x?x.textContent:''}
   R[i>=0?i:R.length]={v,t:t||'n',s:c.getAttribute('s')}});rows.push(R)});
 return rows}
const txt=c=>c?String(c.v??'').trim():'';
const isSerial=c=>!!c&&(c.t=='n'||!c.t)&&/^\d+(\.\d+)?$/.test(String(c.v))&&+c.v>20000&&+c.v<80000;
function dateOf(c){if(!c)return'';const v=txt(c);if(!v)return'';
 if(isSerial(c))return serialISO(+v);
 let m=/^(\d{4})-(\d{2})-(\d{2})/.exec(v);if(m)return m[1]+'-'+m[2]+'-'+m[3];
 m=/^(\d{1,2})[\/\-](\d{1,2})[\/\-](\d{4})/.exec(v);if(m)return m[3]+'-'+m[2].padStart(2,'0')+'-'+m[1].padStart(2,'0');
 m=/^(\d{1,2})[\/\-](\d{1,2})[\/\-](\d{2})$/.exec(v);if(m)return '20'+m[3]+'-'+m[1].padStart(2,'0')+'-'+m[2].padStart(2,'0');
 return ''}
const dmy=iso=>{const [y,m,d]=iso.split('-');return (+d)+'/'+(+m)+'/'+y.slice(2)};
/* rows -> results. Columns found by their headings, so a changed column order still reads. */
function adRows(rows){const hi=rows.findIndex(R=>R&&R.some(c=>/^date$/i.test(txt(c)))&&R.some(c=>/^round$/i.test(txt(c)))&&R.some(c=>/^score$/i.test(txt(c))));
 if(hi<0)return null;const H=rows[hi].map(c=>txt(c).toLowerCase()),col=n=>H.indexOf(n);
 const iN=col('name'),iC=col('club'),iD=col('date'),iK=col('class'),iV=col('division'),iS=col('discipline'),iR=col('round'),iSc=col('score'),iRt=col('rating');
 const out=[];let skipped=0;
 rows.slice(hi+1).forEach(R=>{if(!R||!R.some(c=>txt(c)))return;const d=dateOf(R[iD]),rd=txt(R[iR]),sc=parseFloat(txt(R[iSc]));
  if(!d||!rd||!(sc>0)){skipped++;return}
  const nc=iN>=0?R[iN]:null;let ev=txt(nc);if(isSerial(nc)){const nd=serialISO(+nc.v);ev=nd==d?dmy(d):dmy(nd)} /* older rows carry the date where the event name would be */
  out.push({d,ev,club:iC>=0?txt(R[iC]):'',disc:iS>=0?txt(R[iS]):'',cls:iK>=0?txt(R[iK]):'',div:iV>=0?txt(R[iV]):'',rd,sc:Math.round(sc),rt:iRt>=0?txt(R[iRt]):'',url:'',ds:[],ok:false,part:false,src:'adxlsx'})});
 return {rows:out,skipped}}
const nk=s=>String(s??'').toLowerCase().replace(/\s+/g,' ').trim();
const k4=r=>[r.d,nk(r.rd),+r.sc,nk(r.ev)].join('|'),k3=r=>[r.d,nk(r.rd),+r.sc].join('|'),k2=r=>[r.d,+r.sc].join('|');
const shiftDay=(d,o)=>{const x=new Date(d+'T00:00:00Z');x.setUTCDate(x.getUTCDate()+o);return x.toISOString().slice(0,10)};
function pbMap(){const m={};try{if(typeof officialPbRows=='function'){const P=officialPbRows();(P.rows||[]).forEach(g=>{if(g.best)m[(P.bow||'')+'|'+g.rd]=+g.best.sc})}}catch(e){}return m}
function adMerge(list){const id=ADOWN();if(!id)return {err:'Create your profile first, then try again.'};
 const M=MD?JSON.parse(JSON.stringify(MD)):{};
 const cur=M.sheets&&Array.isArray(M.sheets.sheets)?M.sheets:{archer:(TESTER&&TESTER.name)||'',source:"Archer's Diary My Events export",fetched:new Date().toISOString().slice(0,10),sheets:[]};
 const S4=new Set(),S3=new Set(),S2=new Set();
 cur.sheets.forEach(s=>{if(!s)return;S4.add(k4(s));S3.add(k3(s));S2.add(k2(s))});
 try{(window.importedShoots?importedShoots():[]).concat(window.officialAdded?officialAdded():[]).forEach(s=>{const r={d:s.date,rd:s.round,sc:s.score,ev:s.event};S4.add(k4(r));S3.add(k3(r));S2.add(k2(r))})}catch(e){}
 try{if(typeof findReal=='function')findReal((typeof S!='undefined'&&S&&S.profile)||'').forEach(r=>{const d=typeof normDate=='function'?normDate(r.date):r.date;const x={d,rd:r.round,sc:r.score,ev:r.event};S4.add(k4(x));S3.add(k3(x));S2.add(k2(x))})}catch(e){}
 let added=0,already=0;const F4=new Set(),F3=new Set();
 list.forEach(r=>{const a=k4(r),b=k3(r);let dup;
  if(F4.has(a))dup=true; /* the same row twice in this file */
  else if(S4.has(a))dup=true; /* same date, round, score and event already here */
  else if(S3.has(b)&&!F3.has(b))dup=true; /* same date, round and score already here, event named differently */
  else if(!nk(r.ev)&&S2.has(k2(r)))dup=true;
  else if(nk(r.ev)&&[-1,1].some(o=>S4.has(k4({...r,d:shiftDay(r.d,o)})))&&!F3.has(b))dup=true; /* same event, round and score dated one day apart (multi-day shoot: scoresheet day vs export day) */
  if(dup){already++;F4.add(a);return}
  F4.add(a);F3.add(b);cur.sheets.push(r);added++});
 if(added){M.sheets=cur;M.imported=new Date().toISOString();
  try{localStorage.setItem(MKEY(id),JSON.stringify(M))}catch(e){return {err:'There is not enough room on this phone to save these results. Nothing was changed.'}}
  MD=M;if(typeof TESTER!='undefined'&&TESTER)TESTER.data=true}
 return {added,already}}
async function adImportFile(file){const buf=await file.arrayBuffer();let rows;
 try{rows=await readXlsx(buf)}catch(e){return {err:'That file is not an Archer\'s Diary "My Events.xlsx" export.'}}
 const P=adRows(rows);if(!P)return {err:'That file is not an Archer\'s Diary "My Events.xlsx" export (no Date, Round and Score columns).'};
 if(!P.rows.length)return {err:'No results were found in that file.'};
 const before=pbMap();const R=adMerge(P.rows);if(R.err)return R;R.before=before;
 return {added:R.added,already:R.already,read:P.rows.length,skipped:P.skipped,before:R.before}}
window.adImportFile=adImportFile;
/* PBs counted after the reload, when every PB screen has read the new results */
function adFinishPending(){try{const id=ADOWN();if(!id)return;const p=read(ADKEY_LAST(id));if(!p||!p.pending)return;
 if(window._adImportPage===p.at)return; /* still on the page that imported: count after the reload */
 if(window._bsReady===false||typeof officialPbRows!='function'||!Object.keys(pbMap()).length){p.tries=(p.tries||0)+1;if(p.tries<24){localStorage.setItem(ADKEY_LAST(id),JSON.stringify(p));clearTimeout(window._adWait);window._adWait=setTimeout(()=>{adFinishPending();adPlace()},250);return}}
 if(false){clearTimeout(window._adWait);window._adWait=setTimeout(()=>{adFinishPending();adPlace()},250);return} /* wait until the saved official results are loaded */
 const after=pbMap(),b=p.before||{};let npb=0;Object.keys(after).forEach(k=>{if(!(k in b)||after[k]>b[k])npb++});
 p.pending=false;p.newPbs=npb;p.pbList=Object.keys(after).filter(k=>!(k in b)||after[k]>b[k]).map(k=>({round:k.split('|').slice(1).join('|'),score:after[k],was:(k in b)?b[k]:null}));
 localStorage.setItem(ADKEY_LAST(id),JSON.stringify(p))}catch(e){}}
function adSummaryText(p){if(!p)return'';const a=p.added,n=p.newPbs;
 return `Added ${a} new result${a==1?'':'s'}${p.already?` (${p.already} already there)`:''}${n==null?'':`, ${n} new PB${n==1?'':'s'}`}.`}
window.adLastSummary=()=>{const id=ADOWN();return id?read(ADKEY_LAST(id)):null};
addEventListener('load',()=>setTimeout(adFinishPending,300));
async function adHandleFile(file,msg,after){if(!file)return;msg.textContent='Reading your file…';
 let R;try{R=await adImportFile(file)}catch(e){R={err:'Could not read that file.'}}
 if(R.err){msg.textContent=R.err;return}
 const id=ADOWN();const p={at:new Date().toISOString(),added:R.added,already:R.already,read:R.read,before:R.before,pending:R.added>0};if(!p.pending)p.newPbs=0;
 try{localStorage.setItem(ADKEY_LAST(id),JSON.stringify(p))}catch(e){}
 if(R.added>0){window._adImportPage=p.at;msg.textContent=`Added ${R.added} new result${R.added==1?'':'s'}. Updating your PBs…`;setTimeout(()=>location.reload(),700)}
 else{adFinishPending();msg.textContent=adSummaryText(window.adLastSummary());if(after)after()}}
window.adHandleFile=adHandleFile;
/* Import my data also accepts the .xlsx export (same import, same rules) */
const _mdView=window.MYDATA_VIEW;if(typeof _mdView=='function'){window.MYDATA_VIEW=function(){_mdView.apply(this,arguments);
 const f=document.getElementById('mdfile');if(!f)return;f.setAttribute('accept','.json,application/json,.xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
 const card=document.getElementById('mydatacard');if(card){const p=card.querySelector('p.small');if(p)p.insertAdjacentHTML('afterend',`<p class="small" id="mdxlsxnote">You can also pick your Archer's Diary <b>My Events.xlsx</b> export here. New results are added; nothing already on this phone is changed.</p>`)}
 const msg=document.getElementById('mdmsg'),prev=f.onchange;
 f.onchange=function(ev){const file=f.files&&f.files[0];if(file&&/\.xlsx$/i.test(file.name)){adHandleFile(file,msg);return}return prev&&prev.call(this,ev)};
 const last=window.adLastSummary();if(last&&card&&!document.getElementById('mdadlast'))card.insertAdjacentHTML('beforeend',`<div class="card" id="mdadlast"><span class="kicker">Last Archer's Diary update</span><p class="small muted">${h(new Date(last.at).toLocaleString())}</p><p class="small"><b>${h(adSummaryText(last))}</b></p></div>`)}}
/* ---------- Rankings screen: "Update from Archer's Diary" ---------- */
const AD_MYEVENTS='https://www.archersdiary.com/MyEvents.aspx';
function adCardHTML(){const last=window.adLastSummary();
 return `<div class="card" id="adupdate"><span class="kicker">Archer's Diary</span><h2 style="margin:2px 0 8px">Update from Archer's Diary</h2>
 <p class="small" style="margin:0 0 6px">Bring your Archer's Diary results into your PBs:</p>
 <ol class="small" style="margin:0 0 10px 1.3em;padding:0"><li>Open Archer's Diary <b>My Events</b>.</li><li>Search your name and tap it.</li><li>Tap <b>Export</b>. It downloads <b>My Events.xlsx</b>.</li></ol>
 <a class="btn full" id="adopen" href="${AD_MYEVENTS}" target="_blank" rel="noopener">Open Archer's Diary My Events</a>
 ${ADOWN()?`<label class="btn alt full" for="adfile" style="margin-top:8px;display:block;text-align:center">Choose the downloaded file</label>
 <input type="file" id="adfile" accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" aria-label="Choose the downloaded My Events.xlsx file" hidden>`:`<p class="small">Create your profile first, then come back here.</p>`}
 <p class="small" id="admsg" role="status" style="font-weight:600"></p>
 <p class="small muted" style="margin:4px 0 0">The file is read on this phone only. Scores already on this phone are kept, and importing the same file again adds nothing twice.</p>
 ${last&&!last.pending?`<p class="small" id="adlast" style="margin:6px 0 0"><b>Last update:</b> ${h(adSummaryText(last))}</p>`:''}</div>`}
function adPlace(){try{if(typeof view!='undefined'&&view!='lab_ranks'&&view!='rewards')return;if(document.getElementById('adupdate'))return;
 const slot=document.getElementById('rank-slot')||document.getElementById('realrank')||document.getElementById('rankcard')||document.getElementById('c-class');
 if(slot)slot.insertAdjacentHTML('afterend',adCardHTML());else app.insertAdjacentHTML('beforeend',adCardHTML());
 const f=document.getElementById('adfile'),msg=document.getElementById('admsg');if(f)f.onchange=()=>adHandleFile(f.files&&f.files[0],msg)}catch(e){}}
window.adPlace=adPlace;
(function(){const appEl=document.getElementById('app');if(!appEl||!window.MutationObserver)return;let q=false;
 new MutationObserver(()=>{if(q)return;q=true;setTimeout(()=>{q=false;adFinishPending();adPlace()},60)}).observe(appEl,{childList:true,subtree:true});
 addEventListener('load',()=>setTimeout(()=>{adFinishPending();adPlace()},400))})();
})();

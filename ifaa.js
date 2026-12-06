/* C10: IFAA Field and Hunter scorers (11 Nov 2026). Official rounds are reusable.
   The Peel event package is named after the live listing: IFAA WA State Titles – Peel Archers
   (event id peel-ifaa-2026-12-05). Preview only: no merge, no GitHub Pages, no live calendar button.
   Distances, faces and scores are from the IFAA Book of Rules, 4 April 2021, Art. V A and V B, plus Annexure 04/1. */
(function(){
const EV_ID='peel-ifaa-2026-12-05';
/* 1 Dec 2026 (Nathe t1278u): the card is now 'IFAA Scorecard', a template, not an official or registered scorecard. The Peel event id stays
   (calendar links keep working) but the Peel name is no longer shown. The Round list is every round in IFAA Book of Rules 2021-2022
   (Rev 04 April 2021) Article V A-J, which IFAA says still governs tournaments (ifaa-archery.org By-laws page). */
const EV_NAME='IFAA Scorecard',SC_NAME='IFAA Scorecard',TPL_LINE='Template only, not an official scorecard.';
const KEYS=['5','4','3','M'];
const STYLES=['BB','FU','FS','BH','BU','BL','TR'];
const AGES=['Adult','Young Adult','Veteran','Senior','Junior','Cub'];
const DAYS=[
  {date:'2026-12-05',label:'Saturday – IFAA Field Round',round:'IFAA Field Round',kind:'field'},
  {date:'2026-12-06',label:'Sunday – IFAA Hunter Round',round:'IFAA Hunter Round',kind:'hunter'}
];
/* Official 14-target unit tables (Art. V A 1 / V B 1). Reference only; clubs set course order. */
const UNIT={
 field:[
  {face:65,n:4,shot:'walk-up',adult:'80-70-60-50 yd',junior:'50 yd',cub:'30-25-20-15 yd',metric:'73.15-64.00-54.85-45.70 m; J 45.70 m; C 27.45-22.85-18.30-13.70 m'},
  {face:65,n:1,shot:'straight',adult:'65 yd',junior:'50 yd',cub:'30 yd',metric:'59.45 / 45.70 / 27.45 m'},
  {face:65,n:1,shot:'straight',adult:'60 yd',junior:'45 yd',cub:'25 yd',metric:'54.85 / 41.15 / 22.85 m'},
  {face:65,n:1,shot:'straight',adult:'55 yd',junior:'40 yd',cub:'20 yd',metric:'50.30 / 36.60 / 18.30 m'},
  {face:50,n:4,shot:'walk-up',adult:'45-40-35-30 yd',junior:'as adult',cub:'20 yd',metric:'41.15-36.60-32.00-27.45 m; C 18.30 m'},
  {face:50,n:4,shot:'fan',adult:'35-35-35-35 yd',junior:'as adult',cub:'20 yd',metric:'32.00 m four times; C 18.30 m'},
  {face:50,n:1,shot:'straight',adult:'50 yd',junior:'as adult',cub:'20 yd',metric:'45.70 m; C 18.30 m'},
  {face:50,n:1,shot:'straight',adult:'45 yd',junior:'as adult',cub:'15 yd',metric:'41.15 m; C 13.70 m'},
  {face:50,n:1,shot:'straight',adult:'40 yd',junior:'as adult',cub:'15-15-15-15 yd',metric:'36.60 m; C 13.70 m four times'},
  {face:35,n:1,shot:'straight',adult:'30 yd',junior:'as adult',cub:'10 yd',metric:'27.45 m; C 9.15 m'},
  {face:35,n:1,shot:'straight',adult:'25 yd',junior:'as adult',cub:'10 yd',metric:'22.85 m; C 9.15 m'},
  {face:35,n:1,shot:'straight',adult:'20 yd',junior:'as adult',cub:'10 yd',metric:'18.30 m; C 9.15 m'},
  {face:35,n:1,shot:'straight',adult:'15 yd',junior:'as adult',cub:'10 yd',metric:'13.70 m; C 9.15 m'},
  {face:20,n:4,shot:'walk-up',adult:'35-30-25-20 ft',junior:'as adult',cub:'20 ft',metric:'10.65-9.15-7.60-6.10 m; C 6.10 m'}
 ],
 hunter:[
  {face:65,n:4,shot:'walk-up',adult:'70-65-61-58 yd',junior:'50 yd',cub:'30-25-20-15 yd',metric:'64.00-59.45-55.80-53.05 m; J 45.70 m; C 27.45-22.85-18.30-13.70 m'},
  {face:65,n:4,shot:'walk-up',adult:'64-59-55-52 yd',junior:'50 yd',cub:'30 yd',metric:'58.50-53.95-50.30-47.55 m; C 27.45 m'},
  {face:65,n:4,shot:'walk-up',adult:'58-53-48-45 yd',junior:'45 yd',cub:'25 yd',metric:'53.05-48.45-43.90-41.15 m; J 41.15 m; C 22.85 m'},
  {face:50,n:4,shot:'walk-up',adult:'53-48-44-41 yd',junior:'41 yd',cub:'20 yd',metric:'48.45-43.90-40.25-37.50 m; J 37.50 m; C 18.30 m'},
  {face:50,n:1,shot:'straight',adult:'48 yd',junior:'as adult',cub:'20 yd',metric:'43.90 m; C 18.30 m'},
  {face:50,n:1,shot:'straight',adult:'44 yd',junior:'as adult',cub:'20 yd',metric:'40.23 m; C 18.30 m'},
  {face:50,n:1,shot:'straight',adult:'40 yd',junior:'as adult',cub:'20 yd',metric:'36.60 m; C 18.30 m'},
  {face:50,n:4,shot:'fan',adult:'36-36-36-36 yd',junior:'as adult',cub:'15 yd',metric:'32.90 m four times; C 13.70 m'},
  {face:35,n:4,shot:'fan',adult:'32-32-32-32 yd',junior:'as adult',cub:'15-15-15-15 yd',metric:'29.25 m four times; C 13.70 m four times'},
  {face:35,n:4,shot:'fan',adult:'28-28-28-28 yd',junior:'as adult',cub:'10 yd',metric:'25.60 m four times; C 9.15 m'},
  {face:35,n:2,shot:'walk-up',adult:'23-20 yd',junior:'as adult',cub:'10 yd',metric:'21.05-18.30 m; C 9.15 m'},
  {face:35,n:2,shot:'walk-up',adult:'19-17 yd',junior:'as adult',cub:'10 yd',metric:'17.35-15.55 m; C 9.15 m'},
  {face:35,n:2,shot:'walk-up',adult:'15-14 yd',junior:'as adult',cub:'10 yd',metric:'13.70-12.80 m; C 9.15 m'},
  {face:20,n:1,shot:'straight',adult:'11 yd',junior:'as adult',cub:'20 ft',metric:'10.05 m; C 6.10 m'}
 ]
};
const K543=['5','4','3','M'],K54321=['5','4','3','2','1','M'];
const U2=(u,n)=>[...Array(n)].map((_,q)=>({dist:'Unit '+(q+1),unit:'',size:'20-65',type:'ifaa',ends:u}));
/* Art. V: A Field, B Hunter, H Expert Field (14-target units, 4 arrows, round = 2 units); C/D Animal marked/unmarked (14-target units,
   up to 3 arrows, first hit scores: 20/18, 16/14, 12/10); E 3-D Hunting (1 arrow: 20/16/10); F 3-D Standard (2 arrows, both count: 10/8/5);
   G International (10 targets a unit, 3 arrows, 5-4-3); I Flint Indoor (units of 7 ends x 4 arrows, 5-4-3 as Field); J Indoor (units of 6 ends
   x 5 arrows, 5-4-3-2-1, X for ties only).
   X-ring (Nathe t1387u): an X is stored as the string "X" in the ends array — an extra marker, not a rewrite of 5.
   Older arrows saved as "5" stay 5 and are not counted as X. Totals stay the same.
   IFAA Book of Rules 2021-2022 (Rev 04 April 2021):
     Art. V H 3 (Expert Field): the white X in the centre of the 5-spot is used for tie-breakers only; the arrow still scores 5.
     Art. V J 2 a (Indoor): the X-ring in the centre of the 5 (bulls-eye) is used for tie-breakers only; the arrow still scores 5.
     Art. V A 3 / V B 3 (Field / Hunter): the spot scores 5. The printed X in that 5-spot is recorded the same way (X = 5, counted in a draw).
     Flint Indoor uses Field faces; International uses Hunter faces, so they also have the X.
     Animal and 3-D faces have no X-ring (Art. V C 2-3 / E / F): kill and wound / vital only.
     When two scores are tied, the higher X count ranks first (Art. V H 3 / V J 2 a). Art. IV I 1 f then holds a shoot-off as the tournament rules require.
   xv:5 so the shared val()/xValOf path also scores an IFAA X as 5, never 10.
*/
const IFAA_ROUNDS={
 'IFAA Field Round':{ends:28,ape:4,face:'IFAA 20-65cm',max:560,ifaa:'field',unit:14,xs:true,xv:5,keys:K543,blocks:U2(14,2)},
 'IFAA Hunter Round':{ends:28,ape:4,face:'IFAA 20-65cm',max:560,ifaa:'hunter',unit:14,xs:true,xv:5,keys:K543,blocks:U2(14,2)},
 'IFAA Field unit (14 targets)':{ends:14,ape:4,face:'IFAA 20-65cm',max:280,ifaa:'field',unit:14,xs:true,xv:5,keys:K543,blocks:U2(14,1)},
 'IFAA Hunter unit (14 targets)':{ends:14,ape:4,face:'IFAA 20-65cm',max:280,ifaa:'hunter',unit:14,xs:true,xv:5,keys:K543,blocks:U2(14,1)},
 'IFAA Expert Field Round':{ends:28,ape:4,face:'IFAA expert field 20-65cm',max:560,ifaa:'expert',unit:14,xs:true,xv:5,keys:K54321,blocks:U2(14,2)},
 'IFAA Animal Round (marked distances)':{ends:28,ape:1,face:'IFAA animal',max:560,ifaa:'animal',unit:14,xs:false,first:[[20,18],[16,14],[12,10]],kind:'3d',blocks:U2(14,2)},
 'IFAA Animal Round (unmarked distances)':{ends:28,ape:1,face:'IFAA animal',max:560,ifaa:'animalu',unit:14,xs:false,first:[[20,18],[16,14],[12,10]],kind:'3d',blocks:U2(14,2)},
 'IFAA 3-D Hunting Round (1 arrow)':{ends:28,ape:1,face:'IFAA 3-D',max:560,ifaa:'3dh',unit:14,xs:false,keys:['20','16','10','M'],lab:{'20':'Kill','16':'Vital','10':'Wound'},kind:'3d',blocks:U2(14,2)},
 'IFAA 3-D Standard Round (2 arrows)':{ends:28,ape:2,face:'IFAA 3-D',max:560,ifaa:'3ds',unit:14,xs:false,keys:['10','8','5','M'],lab:{'10':'Kill','8':'Vital','5':'Wound'},kind:'3d',blocks:U2(14,2)},
 'IFAA International Round':{ends:20,ape:3,face:'IFAA hunter 35-65cm',max:300,ifaa:'intl',unit:10,xs:true,xv:5,keys:K543,blocks:U2(10,2)},
 'IFAA Flint Indoor Round':{ends:14,ape:4,face:'IFAA field 20/35cm',max:280,ifaa:'flint',unit:7,xs:true,xv:5,keys:K543,word:'End',blocks:U2(7,2)},
 'IFAA Indoor Round':{ends:12,ape:5,face:'IFAA indoor 40cm',max:300,ifaa:'indoor',unit:6,xs:true,xv:5,keys:K54321,word:'End',blocks:U2(6,2)}
};
const IFAA_GROUPS=[['Field and Hunter',['IFAA Field Round','IFAA Hunter Round','IFAA Expert Field Round','IFAA Field unit (14 targets)','IFAA Hunter unit (14 targets)']],
 ['Animal and 3-D',['IFAA Animal Round (marked distances)','IFAA Animal Round (unmarked distances)','IFAA 3-D Hunting Round (1 arrow)','IFAA 3-D Standard Round (2 arrows)']],
 ['International',['IFAA International Round']],['Indoor',['IFAA Flint Indoor Round','IFAA Indoor Round']]];
const IFAA_ALL=IFAA_GROUPS.flatMap(g=>g[1]);
/* round helpers: arrows a target, keys, points a target, word */
const RD=r=>ROUNDS[r]||IFAA_ROUNDS[r];
const rKeys=R=>{if(R&&R.first)return['K','W','M'];const K=(R&&R.keys)||K543;return(R&&R.xs&&K[0]!='X')?['X',...K]:K};
const ifaaPts=a=>a=='X'||a=='x'?5:a=='M'||a==''||a==null?0:+a;
const ifaaXcount=ends=>(ends||[]).reduce((n,e)=>n+(e||[]).filter(a=>a=='X'||a=='x').length,0);
const tMax=R=>R&&R.first?R.first[0][0]:(R&&R.ape||4)*Math.max(...rKeys(R).filter(k=>k!='M').map(k=>ifaaPts(k)));
const rWord=R=>(R&&R.word)||'Target';
if(typeof ROUNDS=='object')Object.keys(IFAA_ROUNDS).forEach(k=>{ROUNDS[k]=ROUNDS[k]?Object.assign(ROUNDS[k],{keys:IFAA_ROUNDS[k].keys,xs:IFAA_ROUNDS[k].xs,xv:IFAA_ROUNDS[k].xv}):IFAA_ROUNDS[k]});
const isIfaaR=r=>{const R=typeof r=='string'?ROUNDS[r]:r;return!!(R&&R.ifaa)};
const pegOf=k=>k=='hunter'?'red':/animal|3d/.test(k)?'yellow':'white';
const ifaaEsc=t=>String(t??'').replace(/[&<>"]/g,c=>({ '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;' }[c]));
const ifaaNk=n=>String(n||'').trim().toLowerCase().replace(/\s+/g,' ');
function ifaaRun(ends,R){R=R||{ends:28,ape:4,max:560,unit:14};const tm=tMax(R);const u=R.unit||14,e=ends||[];
 const tot=i=>{const x=e[i]||[];return x.length===(R.ape||4)?x.reduce((t,a)=>t+ifaaPts(a),0):null};
 const xt=i=>{const x=e[i]||[];return x.length===(R.ape||4)?x.filter(a=>a=='X'||a=='x').length:0};
 let u1=0,u2=0,day=0,n1=0,n2=0,n=0,x1=0,x2=0,xday=0;
 for(let i=0;i<e.length;i++){const t=tot(i);if(t==null)continue;const xi=xt(i);n++;day+=t;xday+=xi;if(i<u){u1+=t;x1+=xi;n1++}else{u2+=t;x2+=xi;n2++}}
 const two=R.ends>u;return{n,u1,u2,day,n1,n2,uMax:u*tm,tMax:tm,dayMax:R.max,two,x1,x2,xday,tgt:i=>tot(i),xt}}
const LINES={hunter:'Hunter: 5 spot (X in the centre also scores 5 and is counted in a draw), 4 inner, 3 outer. The line belongs to the lower zone; the arrow must cut through the line for the higher value.',
 field:'Field: 5 spot (X in the centre also scores 5 and is counted in a draw), 4 inner, 3 outer. There is no painted line; the arrow must cut into the higher scoring area.',
 expert:'Expert Field: 5, 4, 3, 2, 1 from the spot out (the X is for ties only and still scores 5). A line separates the zones; the arrow must cut the line for the higher value.',
 animal:'Animal, marked distances: up to 3 arrows, shoot until a hit. Arrow 1 kill 20, wound 18; arrow 2 16 / 14; arrow 3 12 / 10. The line belongs to the lower zone.',
 animalu:'Animal, unmarked distances: up to 3 arrows, shoot until a hit. Arrow 1 kill 20, wound 18; arrow 2 16 / 14; arrow 3 12 / 10. On 3-D targets, horns, antlers, stand and base do not score.',
 '3dh':'3-D Hunting: one arrow. Kill 20, vital 16, wound 10. Horns, antlers, stand and base do not score.',
 '3ds':'3-D Standard: two arrows from two markers, both count. Kill 10, vital 8, wound 5. Horns, antlers, stand and base do not score.',
 intl:'International: 10 targets a unit, 3 arrows a target on Hunter faces (35, 50, 65 cm). 5 spot (X in the centre also scores 5 and is counted in a draw), 4 inner, 3 outer.',
 flint:'Flint Indoor: 7 ends of 4 arrows a unit on 20 and 35 cm field faces. 5 spot (X in the centre also scores 5 and is counted in a draw), 4 inner, 3 outer.',
 indoor:'IFAA Indoor: 6 ends of 5 arrows a unit at 20 yards (cubs 10 yards). 5, 4, 3, 2, 1 from the centre; the X is for ties only and still scores 5.'};
function ifaaLine(k){return LINES[k]||LINES.field}
function ifaaRef(k,age){if(!/^(field|hunter|expert)$/.test(k))return'';const rows=UNIT[k]||UNIT.field,peg=pegOf(k),adult=!age||!/junior|cub/i.test(age);
 return`<details class="ifaa-ref" style="margin:6px 0 0"><summary class="small">${k=='hunter'?'Hunter':'Field'} unit distances (reference, not course order)</summary>
 <p class="small muted" style="margin:4px 0">Adult markers are ${peg}. Junior (blue) and cub (black) distances are in the table. The course at a club is marked in its own order; score targets 1–${rows.length==14?'14 or 1–28':rows.length} as you walk it.</p>
 <div style="overflow:auto"><table class="pg-tab" style="font-size:12px"><thead><tr><th>#</th><th>Face</th><th>Shot</th><th>Adult (${peg})</th><th>Junior</th><th>Cub</th></tr></thead><tbody>
 ${rows.map((r,i)=>`<tr><td>${i+1}</td><td>${r.face} cm</td><td>${ifaaEsc(r.shot)}${r.n>1?' · '+r.n+' markers':''}</td><td>${ifaaEsc(r.adult)}</td><td>${ifaaEsc(r.junior)}</td><td>${ifaaEsc(r.cub)}</td></tr>`).join('')}
 </tbody></table></div></details>`}

/* ---------- known profiles on this phone (guests stay on the group card only) ---------- */
function ifaaKnown(nm){const k=ifaaNk(nm);if(!k)return null;
 if(typeof S!='undefined'&&ifaaNk(S.profile)===k)return{me:true,name:S.profile,key:typeof KEY!='undefined'?KEY:'scoretool.v1'};
 const testers=typeof TESTERS!='undefined'?TESTERS:[];
 const all=t=>{const L=[t.name,t.ad];if(typeof NM_VARIANTS!='undefined'&&NM_VARIANTS[t.id])L.push(...NM_VARIANTS[t.id]);return L.filter(Boolean).map(ifaaNk)};
 const t=testers.find(x=>all(x).includes(k));if(!t)return null;
 const key=t.id=='nathe'?'scoretool.v1':'scoretool.v1.'+t.id;
 return{me:typeof KEY!='undefined'&&key===KEY,id:t.id,name:t.name,key}}
function ifaaWriteSess(prof,sess){if(!prof||!sess)return;
 if(prof.me){S.sessions=S.sessions||[];const i=S.sessions.findIndex(s=>s.id==sess.id);if(i>=0)S.sessions[i]=sess;else S.sessions.push(sess);save();return}
 let o=null;try{o=JSON.parse(localStorage.getItem(prof.key)||'null')}catch(e){o=null}if(!o||typeof o!='object')return;/* do not invent a profile */
 o.sessions=o.sessions||[];const i=o.sessions.findIndex(s=>s.id==sess.id);if(i>=0)o.sessions[i]=sess;else o.sessions.push(sess);
 try{localStorage.setItem(prof.key,JSON.stringify(o))}catch(e){}}
function ifaaSessOf(x,d){const R=RD(d.round),ends=(x.ends||[]).map(e=>(e||[]).slice());
 while(ends.length&&!(ends[ends.length-1]||[]).length)ends.pop();
 const s={id:x.sid,date:d.date,round:d.round,ends,pos:ends.map(()=>[]),note:'',finished:true,ifaa:R&&R.ifaa,max:R&&R.max};
 if(d.ev)s.calEv=d.ev;return s}
function ifaaPbLine(prof,round,score){if(!prof)return'';
 const prev=[];
 const read=obj=>{for(const s of(obj.sessions||[])){if(s.round==round&&s.finished&&s.id){const R=ROUNDS[round];if(!R||!s.ends||s.ends.filter(e=>e&&e.length).length<R.ends)continue;prev.push(s.ends.reduce((t,e)=>t+(e||[]).reduce((u,a)=>u+ifaaPts(a),0),0))}}};
 if(prof.me)read(S);else{try{read(JSON.parse(localStorage.getItem(prof.key)||'null')||{})}catch(e){}}
 if(!prev.length)return`First ${round} on this phone.`;
 const pb=Math.max(...prev);return score>pb?`New PB for this round, beating ${pb}.`:score==pb?'Equal to your PB for this round.':''}

/* ---------- event store (S.ifaa), separate from the Peel ABA 3D card (S.peel) ---------- */
const DEF_N=4,MAX_N=5;
function ifaaEv(){S.ifaa=S.ifaa||{days:[]};return S.ifaa}
const ifaaDay=id=>(ifaaEv().days||[]).find(d=>d.id==id);
function ifaaTot(x,R){return ifaaRun(x.ends,R||RD(x.round)||{ends:28,ape:4,max:560,unit:14}).day}
function ifaaDone(x,R){R=R||RD(x.round);const E=x.ends||[];return!!R&&E.length>=R.ends&&E.slice(0,R.ends).every(e=>e&&e.length==R.ape)}
function ifaaN(x,R){const n=R&&R.ape||4;return(x.ends||[]).filter(e=>e&&e.length==n).length}
function ifaaEventTot(nm,ev){const k=ifaaNk(nm);return ifaaEv().days.filter(d=>!ev||d.ev==ev).reduce((t,d)=>t+d.a.filter(x=>ifaaNk(x.nm)==k).reduce((u,x)=>u+ifaaTot(x,RD(d.round)),0),0)}
function ifaaEventXs(nm,ev){const k=ifaaNk(nm);return ifaaEv().days.filter(d=>!ev||d.ev==ev).reduce((t,d)=>t+d.a.filter(x=>ifaaNk(x.nm)==k).reduce((u,x)=>u+ifaaRun(x.ends,RD(d.round)).xday,0),0)}
/* an event's maximum: the rounds of its days (2 days are counted even before Day 2 is started, at Day 1's round) */
function ifaaEvMax(ev){const D=ifaaEv().days.filter(d=>d.ev==ev),nd=Math.max(D.length,(D[0]&&D[0].nd)||2);let m=0;for(let q=0;q<nd;q++){const d=D[q]||D[0];m+=d?(RD(d.round)||{max:0}).max:0}return m}
function ifaaNewDay(o){const names=(o.names||[]).map(n=>String(n||'').trim().slice(0,40)).filter(Boolean).slice(0,MAX_N);
 if(!names.length)return null;const round=o.round,R=ROUNDS[round];if(!R||!R.ifaa)return null;
 const d={id:'if'+Date.now().toString(36),date:o.date||(typeof today=='function'?today():''),round,ev:o.ev||'',nd:o.ev?(o.nd||2):1,a:names.map((n,i)=>({nm:n,style:o.styles&&o.styles[i]||'',age:o.ages&&o.ages[i]||'Adult',ends:[[]],sid:'ifs'+Date.now().toString(36)+i})),at:0,scorer:o.scorer||'',counter:o.counter||'',tick1:false,tick2:false};
 ifaaEv().days.push(d);ifaaEv().open=d.id;save();return d}

/* a target's arrows (R.ape), then the next archer still on this target (or the next target). No skip.
   Animal rounds (R.first): up to 3 arrows, shoot until a hit; K/W score by arrow number (20/18, 16/14, 12/10), 3 misses = 0.
   The misses so far on a target are kept in x.am[target]. */
function ifaaHit(d,j,k){const R=RD(d.round);if(!R||rKeys(R).indexOf(k)<0)return false;if(d.hold!=null)return false;const x=d.a[j];if(!x||ifaaDone(x,R))return false;const ape=R.ape||4;
 let i=(x.ends||[]).findIndex(e=>(e||[]).length<ape);if(i<0){if((x.ends||[]).length>=(R.ends||28))return false;x.ends.push([]);i=x.ends.length-1}
 if(R.first){const am=x.am=x.am||[];if(k=='M'){am[i]=(am[i]||0)+1;if(am[i]>=R.first.length)x.ends[i].push('M');else{save();return true}}
  else{const n=(am[i]||0)+1;x.ends[i].push(String(R.first[n-1][k=='K'?0:1]))}}
 else x.ends[i].push(k);
 if(x.ends[i].length==ape){const nx=ifaaNext(d,j),need=ifaaN(x,R);const wave=d.a.every(y=>ifaaDone(y,R)||ifaaN(y,R)>=need);d.at=nx;d.hold=j;if(wave)d.sheet=1;else delete d.sheet}save();return true}
function ifaaNext(d,j){const R=RD(d.round),L=d.a.length,need=i=>ifaaN(d.a[i],R);
 const low=Math.min(...d.a.map((x,i)=>ifaaDone(x,R)?1e9:need(i)));if(low>=(R&&R.ends||28))return j;
 for(let s=1;s<=L;s++){const q=(j+s)%L;if(!ifaaDone(d.a[q],R)&&need(q)==low)return q}return j}
function ifaaUndo(d,j){const x=d.a[j],R=RD(d.round)||{};if(!x||!x.ends)return;
 if(d.hold!=null){delete d.hold;delete d.sheet;d.at=j;}
 if(R.first){const am=x.am=x.am||[],c=x.ends.findIndex(e=>(e||[]).length<1);if(c>=0&&(am[c]||0)>0){am[c]--;d.at=j;save();return}}
 let i=x.ends.length-1;while(i>=0&&!(x.ends[i]||[]).length){x.ends.pop();i--}if(i<0){x.ends=[[]];d.at=j;save();return}
 const v=x.ends[i].pop();if(R.first&&v=='M'&&x.am)x.am[i]=R.first.length-1;
 if(!x.ends[i].length&&x.ends.length>1)x.ends.pop();if(!x.ends.length)x.ends=[[]];d.at=j;save()}
function ifaaAllDone(d){return d.a.length>0&&d.a.every(x=>ifaaDone(x,RD(d.round)))}
function ifaaSave(d){if(!ifaaAllDone(d))return false;
 const pb=[];d.a.forEach(x=>{const R=RD(d.round),run=ifaaRun(x.ends,R),sess=ifaaSessOf(x,d),prof=ifaaKnown(x.nm);
  if(prof){const line=ifaaPbLine(prof,d.round,run.day);ifaaWriteSess(prof,sess);if(line)pb.push({nm:x.nm,line,score:run.day})}
  /* guests stay on this card only; no fake profile */});
 const R0=RD(d.round);d.saved={at:Date.now(),a:d.a.map(x=>({nm:x.nm,tot:ifaaTot(x,R0),n:ifaaN(x,R0),xs:ifaaRun(x.ends,R0).xday,sid:x.sid})),pb};save();return true}
/* the values a recorded arrow can be changed to */
const ifaaVals=R=>R&&R.first?[...new Set(R.first.flat().map(String)),'M']:rKeys(R);
function ifaaEdit(d,j,ti,ai,k){const R0=RD(d.round);if(ifaaVals(R0).indexOf(k)<0)return false;const x=d.a[j];if(!x||!x.ends[ti]||x.ends[ti][ai]==null)return false;
 x.ends[ti][ai]=k;if(d.saved){const prof=ifaaKnown(x.nm);if(prof)ifaaWriteSess(prof,ifaaSessOf(x,d));
  const rec=d.saved.a.find(r=>r.sid==x.sid||ifaaNk(r.nm)==ifaaNk(x.nm));if(rec){rec.tot=ifaaTot(x,R0);rec.n=ifaaN(x,R0);rec.xs=ifaaRun(x.ends,R0).xday}}
 save();return true}
/* Fix a past target without moving the current scoring position (at, hold, sheet). */
function ifaaFixGet(){const f=window._ifaafix;return(f&&typeof f.j==='number')?f:null}
function ifaaFixOpen(j,ti){window._ifaafix={j:j,ti:ti==null?null:ti,ai:null}}
function ifaaFixClose(){window._ifaafix=null}

/* ---------- UI ---------- */
const ifaaHome=()=>nav(typeof(window.EXTRA_VIEWS||{}).lab_group=='function'?'lab_group':'score');
const ifaaBack=()=>`<button class="btn ghost labback" id="ifaabk" style="margin:0 0 8px">&lsaquo; Back</button>`;
const ifaaDate=d=>d?new Date(d+'T00:00').toLocaleDateString('en-AU',{weekday:'short',day:'numeric',month:'short'}):'';
/* the Clubs card: every IFAA card on this phone, grouped by event (a 2-day event shows Day 1 and Day 2), newest first */
function ifaaEvents(){const E=ifaaEv(),G=[],by={};E.days.forEach(d=>{const k=d.ev||('one:'+d.id);if(!by[k]){by[k]={ev:d.ev||'',days:[]};G.push(by[k])}by[k].days.push(d)});
 G.forEach(g=>g.nd=g.ev?Math.max(g.days.length,g.days[0].nd||2):1);return G.reverse()}
function ifaaCard(){const G=ifaaEvents();
 const row=(g,q)=>{const d=g.days[q],dt=d?d.date:'',lab=d?d.round:(g.ev==EV_ID&&DAYS[q]?DAYS[q].round:'');
  return`<div class="list-item row ifaa-dayrow" style="align-items:center"><span><b>${g.nd>1?'Day '+(q+1):'1-day'}</b> <span class="small muted">${ifaaEsc(ifaaDate(dt)||'')}${lab?(dt?' · ':'')+ifaaEsc(lab):''}${d?' · '+d.a.length+' archer'+(d.a.length>1?'s':''):''}</span></span>${d?`<button class="btn ghost" style="white-space:nowrap" data-ifaad="${d.id}">Open</button>`:q==g.days.length?`<button class="btn alt" style="white-space:nowrap" data-ifaenew="${ifaaEsc(g.ev)}" data-ifaq="${q}">Start Day ${q+1}</button>`:`<span class="small muted">after Day ${q}</span>`}</div>`};
 const evs=G.map(g=>`<div class="ifaa-ev" style="margin:6px 0 0">${g.nd>1?`<div class="small muted" style="margin:6px 0 2px">2-day event${g.days.length?' · '+ifaaEsc((g.days[0].round||'')+(g.days[1]?' + '+g.days[1].round:'')):''}</div>`:''}${[...Array(g.nd)].map((_,q)=>row(g,q)).join('')}${g.nd>1&&g.days.length?`<details style="margin-top:4px"><summary class="small">Event totals (out of ${ifaaEvMax(g.ev)})</summary>${ifaaEvTable(g.ev)}</details>`:''}</div>`).join('');
 return`<div class="card" id="ifaacard"><span class="kicker">Group score card · IFAA</span><h3 style="margin:2px 0 2px">${SC_NAME}</h3>
 <p class="small ifaa-tpl" id="ifaactpl" style="margin:0 0 4px">${TPL_LINE}</p>
 <p class="small muted" style="margin:0 0 8px">Pick any IFAA round and a 1 or 2 day event, then score up to 5 people on this phone. Works offline.</p>
 <button class="btn alt full" id="ifaastart" data-ifaenew="" data-ifaq="0">Start an IFAA scorecard</button>${evs}</div>`}
function ifaaEvTable(ev){const days=ifaaEv().days.filter(d=>!ev||d.ev==ev),M=new Map();
 days.forEach((d,q)=>d.a.forEach(x=>{const k=ifaaNk(x.nm);if(!M.has(k))M.set(k,{nm:x.nm,day:[],xs:[]});const r=ifaaRun(x.ends,RD(d.round));M.get(k).day[q]=(M.get(k).day[q]||0)+r.day;M.get(k).xs[q]=(M.get(k).xs[q]||0)+r.xday}));
 const R=[...M.values()].map(r=>({...r,tot:r.day.reduce((t,v)=>t+(v||0),0),xtot:r.xs.reduce((t,v)=>t+(v||0),0)}));if(!R.length)return'';
 R.sort((a,b)=>b.tot-a.tot||b.xtot-a.xtot||a.nm.localeCompare(b.nm));
 const n=Math.max(2,days.length),hasX=R.some(r=>r.xtot)||days.some(d=>(RD(d.round)||{}).xs);
 return stTot({cols:[{h:'Archer'},...[...Array(n)].map((_,q)=>({h:'Day '+(q+1)})),{h:'Event',sm:'/'+ifaaEvMax(ev)},...(hasX?[{h:'X'}]:[])],
  rows:R.map(r=>({nm:r.nm,cells:['',...[...Array(n)].map((_,q)=>r.day[q]==null?'-':r.day[q]),`<b>${r.tot}</b>`,...(hasX?[r.xtot||0]:[])]}))})}

function ifaaSetup(opts){opts=opts||{};cur=null;window._ifaav='setup';
 const ev=opts.ev||'',q=+opts.q||0,prevD=ev?ifaaEv().days.filter(d=>d.ev==ev)[0]:null,round0=opts.round||(ev==EV_ID&&DAYS[q]?DAYS[q].round:prevD?prevD.round:'IFAA Field Round');
 let date0=opts.date||(ev==EV_ID&&DAYS[q]?DAYS[q].date:(typeof today=='function'?today():''));
 if(!opts.date&&prevD&&q>0){const x=new Date(prevD.date+'T00:00');if(!isNaN(x)){x.setDate(x.getDate()+q);date0=x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0')}}
 const title=SC_NAME;
 const slots=window._ifaaSlots=window._ifaaSlots||DEF_N;
 const rounds=IFAA_ALL;
 if(opts.round&&rounds.indexOf(opts.round)<0){ifaaSetupForm(title,'',date0,slots,'That link did not name an IFAA round, so nothing was started. Pick a round below.',ev,q);return}
 ifaaSetupForm(title,opts.round&&rounds.indexOf(opts.round)>=0?opts.round:round0,date0,slots,null,ev,q)}
function ifaaSetupForm(title,round,date,slots,err,ev,q){
 const dayLab=ev&&q>0?'Day '+(q+1):ev==EV_ID?'Day '+(q+1):'',nd0=window._ifaaNd||(ev==EV_ID?2:1);
 app.innerHTML=`<div id="ifaaview">${ifaaBack()}<div class="card dark"><span class="kicker">${ifaaEsc(title)}</span><h1>${dayLab?ifaaEsc(dayLab):'New IFAA scorecard'}</h1>
 <p class="small ifaa-tpl" id="ifaastpl" style="margin:2px 0 0">${TPL_LINE}</p>
 <p class="small" style="margin:4px 0 0">Type the names of the archers in your group. You score them all on this phone. 1 to 5 names. IFAA sanctioned marked rounds use groups of 3–4.</p></div>
 <div class="card"><label for="ifaard">Round</label><select id="ifaard">${IFAA_GROUPS.map(([g,L])=>`<optgroup label="${ifaaEsc(g)}">${L.map(r=>`<option value="${ifaaEsc(r)}"${r==round?' selected':''}>${ifaaEsc(r)}</option>`).join('')}</optgroup>`).join('')}</select>
 <p class="small muted" id="ifaardinfo" style="margin:6px 0 0"></p>
 ${ev?`<p class="small muted" id="ifaandtxt" style="margin:6px 0 0">2-day event · Day ${q+1}</p>`:`<label for="ifaand">Event</label><select id="ifaand"><option value="1"${nd0==1?' selected':''}>1-day event</option><option value="2"${nd0==2?' selected':''}>2-day event</option></select>`}
 <label class="h2htk" id="ifaaselfl" style="display:flex;align-items:center;gap:8px;margin:8px 0 4px"><input type="checkbox" id="ifaaself" ${window._ifaaSelf!==false?'checked':''}> I'm shooting too</label>
 <p class="small muted" id="ifaaselfn" style="margin:0 0 8px"${window._ifaaSelf===false?' hidden':''}>You'll be on the card as ${ifaaEsc(((typeof TESTER!=='undefined'&&TESTER&&(TESTER.name||TESTER.n))||(typeof S!=='undefined'&&S.profile)||(typeof myName==='function'&&myName())||'You'))}.</p>
 <label for="ifaadate">Date</label><input id="ifaadate" type="date" value="${ifaaEsc(date||'')}">
 ${[...Array(slots)].map((_,i)=>`<label for="ifaan${i}">Archer ${i+1}</label><input id="ifaan${i}" data-ifaan="${i}" maxlength="40" autocomplete="off" autocapitalize="words" placeholder="Name">
  <div class="row" style="gap:6px;flex-wrap:wrap"><label class="small" style="flex:1">Style (optional)<select data-ifaast="${i}"><option value=""></option>${STYLES.map(s=>`<option>${s}</option>`).join('')}</select></label>
  <label class="small" style="flex:1">Division (optional)<select data-ifaaag="${i}">${AGES.map(s=>`<option${s=='Adult'?' selected':''}>${s}</option>`).join('')}</select></label></div>`).join('')}
 <div class="row" style="gap:6px;flex-wrap:wrap;justify-content:flex-start;margin:8px 0">${slots<MAX_N?'<button class="btn ghost" id="ifaaadd">Add archer</button>':''}${slots>1?'<button class="btn ghost" id="ifaarem">Remove last</button>':''}</div>
 <p class="small muted">A sixth name is not allowed.</p>
 <label for="ifaasc">Scorer (optional)</label><input id="ifaasc" maxlength="40" placeholder="First scorer">
 <label for="ifaact">Counter-scorer (optional)</label><input id="ifaact" maxlength="40" placeholder="Second scorer">
 <p class="small" id="ifaaerr" style="margin:6px 0 0"${err?'':' hidden'}>${ifaaEsc(err||'Type at least one name.')}</p>
 <button class="btn full" id="ifaago" style="margin-top:8px">Start</button></div></div>`;
 const info=()=>{const R=RD($('#ifaard').value),el=$('#ifaardinfo');if(R&&el)el.textContent=`${R.ends} ${rWord(R).toLowerCase()}s · ${R.first?'up to 3 arrows a target, first hit scores':R.ape+' arrow'+(R.ape>1?'s':'')+' a'+(R.word?'n end':' target')} · max ${R.max}. ${ifaaLine(R.ifaa)}`};info();$('#ifaard').onchange=info;
 const keep=()=>({n:[...document.querySelectorAll('[data-ifaan]')].map(x=>x.value),s:[...document.querySelectorAll('[data-ifaast]')].map(x=>x.value),a:[...document.querySelectorAll('[data-ifaaag]')].map(x=>x.value),sc:$('#ifaasc').value,ct:$('#ifaact').value,rd:$('#ifaard').value,dt:$('#ifaadate').value,nd:$('#ifaand')?+$('#ifaand').value:0});
 const re=(cnt,st)=>{window._ifaaSlots=cnt;if(st.nd)window._ifaaNd=st.nd;const box=$('#ifaaself');if(box)window._ifaaSelf=box.checked;ifaaSetupForm(title,st.rd,st.dt,cnt,null,ev,q);st.n.forEach((v,i)=>{const x=$('#ifaan'+i);if(x)x.value=v});st.s.forEach((v,i)=>{const x=document.querySelector(`[data-ifaast="${i}"]`);if(x)x.value=v});st.a.forEach((v,i)=>{const x=document.querySelector(`[data-ifaaag="${i}"]`);if(x)x.value=v});$('#ifaasc').value=st.sc;$('#ifaact').value=st.ct};
 const sf=$('#ifaaself'),sn=$('#ifaaselfn');if(sf)sf.onchange=()=>{window._ifaaSelf=sf.checked;if(sn)sn.hidden=!sf.checked};
 const a=$('#ifaaadd');if(a)a.onclick=()=>{const st=keep();if(st.n.length>=MAX_N)return;re(Math.min(MAX_N,slots+1),st)};
 const r=$('#ifaarem');if(r)r.onclick=()=>re(Math.max(1,slots-1),keep());
 $('#ifaago').onclick=()=>{const st=keep();let names=st.n,styles=st.s.slice(),ages=st.a.slice();if($('#ifaaself')&&$('#ifaaself').checked){const me=((typeof TESTER!=='undefined'&&TESTER&&(TESTER.name||TESTER.n))||(typeof S!=='undefined'&&S.profile)||(typeof myName==='function'&&myName())||'You');if(!names.some(n=>String(n||'').trim().toLowerCase()==me.toLowerCase())){if(names.filter(n=>String(n||'').trim()).length>=MAX_N){$('#ifaaerr').hidden=false;$('#ifaaerr').textContent='That is already '+MAX_N+' names. Uncheck I\'m shooting too, or remove a name.';return}names=[me].concat(names);styles=[''].concat(styles);ages=['Adult'].concat(ages)}}
 const ev2=ev||(st.nd==2?'ifev-'+Date.now().toString(36):''),d=ifaaNewDay({names,styles,ages,round:st.rd,date:st.dt,ev:ev2,nd:2,scorer:st.sc,counter:st.ct});if(!d){$('#ifaaerr').hidden=false;$('#ifaaerr').textContent='Type at least one name, or tick I\'m shooting too.';return}window._ifaaSlots=null;window._ifaaNd=null;window._ifaaSelf=null;ifaaView(d.id);const sc=window.__scroller;if(sc)sc.scrollTop=0;scrollTo(0,0)};
 $('#ifaabk').onclick=()=>{window._ifaaSlots=null;window._ifaaNd=null;window._ifaaSelf=null;ifaaHome()};scrollTo(0,0)}


/* Per-archer score sheet (Nathe t1411u): the same ad-tab / chip table the main Score tab uses
   (#, Scores, End, Prog). Prog restarts at 0 at the first target of each unit. Display only:
   it reads the saved ends, writes nothing. */
/* Display order only (Nathe t1412u): X first, then high to low, Miss last. Never mutates the stored end. */
function ifaaShowArrows(e){const rank=a=>{const t=String(a==null?'':a);if(t=='X'||t=='x')return -999;if(t=='M'||t==='')return 999;const n=+t;return Number.isFinite(n)?-n:0};
 return (e||[]).slice().sort((a,b)=>rank(a)-rank(b))}
function ifaaAdCol(a,round){const v=typeof val==='function'?val(a,{round:round}):(a=='X'||a=='x'?5:a=='M'||a==null||a===''?0:+a);
 return v>=9?'k-y':v>=7?'k-r':v>=5?'k-b':v>=3?'k-k':v>=1?'k-w':'k-m'}
function ifaaFaceLine(R,unitNo,two){const face=typeof faceName==='function'?faceName(R):(R.face||'IFAA face');return two?face+' @ Unit '+unitNo:face}
function ifaaArcherSheet(y,d,q){const R=RD(d.round),ends=y.ends||[],r=ifaaRun(ends,R),u=R.unit||14,two=R.ends>u;
 if(!ends.some(e=>(e||[]).length))return'<p class="small muted">No scores yet</p>';
 const units=[];for(let a=0;a<R.ends;a+=u)units.push([a,Math.min(a+u,R.ends)]);
 const tabs=units.map(([lo,hi],ui)=>{let run=0,any=false,rows='';
  for(let i=lo;i<hi;i++){const E=ends[i]||[],t=r.tgt(i);if(!(E&&E.length)&&t==null)continue;any=true;if(t!=null)run+=t;
   const chips=ifaaShowArrows(E).map(a=>`<span class="adb ${ifaaAdCol(a,d.round)}">${ifaaEsc(String(a))}</span>`).join('');
   rows+=`<tr data-ifaafxs="${q},${i}" style="cursor:pointer"><td>${i+1}</td><td>${chips}</td><td>${t!=null?t:''}</td><td>${t!=null?run:''}</td></tr>`}
  if(!any)return'';
  const sub=`<div style="font-weight:400">${ifaaEsc(ifaaFaceLine(R,ui+1,two))}</div>`;
  return`<table class="ad-tab" data-ifaaunit="${ui+1}"><thead><tr><th>#</th><th>Scores${sub}</th><th>End</th><th>Prog</th></tr></thead><tbody>${rows}</tbody></table>`}).join('');
 const sums=units.map((_,ui)=>{const tot=ui===0?r.u1:r.u2;if(!two&&ui>0)return'';if(two||ui===0)return`<div class="ad-sum" data-ifaaunitotal="${ui+1}">Unit ${ui+1} total <b>${ui===0?r.u1:r.u2}</b></div>`;return''}).join('');
 const xLine=R.xs?`<div class="ad-sum" data-ifaaxcount>X count <b>${r.xday}</b></div>`:'';
 return`<div class="ad-sheet" style="margin:8px 0 0" data-ifaapaper="${q}"><div class="ad-band">${ifaaEsc(d.round)}</div>${tabs||'<p class="small muted">No scores yet</p>'}${sums}${xLine}<div class="ad-sum" data-ifaagrand>Grand total <b class="big">${r.day}</b></div></div>`}
function ifaaView(id){const E=ifaaEv();if(!E.days.length)return ifaaSetup();const d=ifaaDay(id)||E.days[E.days.length-1];E.open=d.id;cur=null;window._ifaav=d.id;
 const R=RD(d.round),ape=R.ape||4,K=rKeys(R),W=rWord(R),hold=d.hold!=null&&d.a[d.hold]?d.hold:null,j=hold!=null?hold:Math.min(d.at||0,d.a.length-1),nxj=Math.min(d.at||0,d.a.length-1),x=d.a[j],run=ifaaRun(x.ends,R),fin=ifaaDone(x,R),sheetMode=!!(d.sheet&&hold==null);
 let ti=(x.ends||[]).findIndex(e=>(e||[]).length<ape);if(ti<0)ti=Math.min((x.ends||[]).length,R.ends-1);const e=(x.ends[ti]||[]),kind=R.ifaa||'field';
 const fixSt=ifaaFixGet()&&d.a[ifaaFixGet().j]?ifaaFixGet():null,fx=fixSt?d.a[fixSt.j]:null;
 const evDays=d.ev?E.days.filter(y=>y.ev==d.ev):[d],dq=evDays.indexOf(d),title=SC_NAME+(d.ev?' · Day '+(dq+1)+' of '+Math.max(evDays.length,d.nd||2):'');
 const am=R.first?((x.am||[])[ti]||0):0,an=am+1,peg=/^(field|hunter|expert|animal|animalu|3dh|3ds)$/.test(kind)?' · '+pegOf(kind)+' peg':'';
 const kcol=k=>k=='M'?'#64748b':k=='X'?'#2563eb':k=='5'||k=='K'||(k==K[0]&&k!='X')?'#ffd84d':k==K[1]||k=='W'||k=='4'?'#334155':'#1e293b';
 const klab=k=>R.first?(k=='K'?`${R.first[am]?R.first[am][0]:''}<div style="font-size:11px;font-weight:700">Kill</div>`:k=='W'?`${R.first[am]?R.first[am][1]:''}<div style="font-size:11px;font-weight:700">Wound</div>`:`Miss<div style="font-size:11px;font-weight:700">${an<R.first.length?'next arrow':'0'}</div>`):R.lab&&R.lab[k]?`${k}<div style="font-size:11px;font-weight:700">${R.lab[k]}</div>`:k;
 const chips=`<div class="row ifaa-chips" style="gap:6px;flex-wrap:wrap;justify-content:flex-start;margin:6px 0 8px">${d.a.map((y,q)=>{const r=ifaaRun(y.ends,R);return`<button class="lc-chip ifaa-chip${q==j?' on':''}" data-ifaaa="${q}" aria-pressed="${q==j}">${ifaaEsc(y.nm)} <span class="small">${ifaaDone(y,R)?'done ':rWord(R)[0]+(ifaaN(y,R)+1)+' · '}${r.day}${R.xs&&r.xday?` · ${r.xday}X`:''}</span></button>`}).join('')}</div>`;
 const tgt=`<div class="small muted" id="ifaatgtinfo">${W} ${ti+1} of ${R.ends}${R.ends>R.unit?` · Unit ${ti<R.unit?1:2}`:''} · ${R.first?'up to 3 arrows, first hit scores':ape+' arrow'+(ape>1?'s':'')}${peg}</div>
 <div class="row" style="justify-content:space-between;align-items:flex-end;margin:2px 0 6px"><b style="font-size:22px" id="ifaatgt">${W} ${ti+1}</b><b id="ifaaarrow">Arrow ${R.first?an+' of '+R.first.length+(am?` <span class="small muted">(arrow ${am} missed)</span>`:''):Math.min(e.length+1,ape)+' of '+ape}</b></div>
 <div class="aba-pad ifaa-pad" style="display:grid;grid-template-columns:repeat(${K.length},1fr);gap:6px">${K.map(k=>`<button class="aba-z" data-ifaak="${k}" style="min-height:60px;font-size:${K.length>5?19:22}px;font-weight:800;border-radius:12px;border:0;background:${kcol(k)};color:${kcol(k)=='#ffd84d'?'#111':'#fff'}" ${fin||e.length>=ape?'disabled':''}>${klab(k)}</button>`).join('')}</div>
 <div class="row" style="gap:6px;margin-top:8px">${(e||[]).map((v,i)=>`<span class="adb" data-ifaaed="${ti},${i}" style="min-width:36px;text-align:center;font-weight:800">${v}</span>`).join('')}${(e||[]).length<ape&&!R.first?`<span class="small muted">Need ${ape-(e||[]).length} more</span>`:''}</div>`;
 const totTbl=stTot({id:'ifaatot',cols:[{h:'Archer'},{h:W=='End'?'End':'Tgt',sm:'/'+run.tMax},{h:run.two?'Unit 1':'Unit',sm:'/'+run.uMax},...(run.two?[{h:'Unit 2',sm:'/'+run.uMax}]:[]),{h:'Day',sm:'/'+run.dayMax},...(R.xs?[{h:'X'}]:[]),...(d.ev?[{h:'Event',sm:'/'+ifaaEvMax(d.ev)},...(R.xs?[{h:'X'}]:[])]:[])],
  rows:d.a.map((y,q)=>{const r=ifaaRun(y.ends,R),t=r.tgt(ti);return{nm:y.nm,lead:q==j,attr:` data-ifaarow="${q}"`,cells:['',t==null?'-':t,r.u1,...(r.two?[r.u2]:[]),`<b>${r.day}</b>`,...(R.xs?[r.xday]:[]),...(d.ev?[`<b>${ifaaEventTot(y.nm,d.ev)}</b>`,...(R.xs?[ifaaEventXs(y.nm,d.ev)]:[])]:[])]}})});
 const ticks=`<div class="row" style="gap:10px;flex-wrap:wrap;flex-direction:column;align-items:stretch;margin-top:8px"><label class="small ifaa-tick" style="display:flex;gap:10px;align-items:center;flex:1 1 100%;margin:0;font-weight:600"><input type="checkbox" id="ifaat1" style="width:22px;height:22px;min-width:22px;min-height:22px;margin:0;padding:0;flex:none;accent-color:#2563eb" ${d.tick1?'checked':''}> Scorer confirms${d.scorer?' ('+ifaaEsc(d.scorer)+')':''}</label>
 <label class="small ifaa-tick" style="display:flex;gap:10px;align-items:center;flex:1 1 100%;margin:0;font-weight:600"><input type="checkbox" id="ifaat2" style="width:22px;height:22px;min-width:22px;min-height:22px;margin:0;padding:0;flex:none;accent-color:#2563eb" ${d.tick2?'checked':''}> Counter-scorer confirms${d.counter?' ('+ifaaEsc(d.counter)+')':''}</label></div>
 <p class="small muted">Optional. A day can be saved without ticks. Clearing a tick does not delete scores.</p>`;
 const ifaaShareBtn=(q,y)=>(y.ends||[]).some(e=>(e||[]).length)?`<div class="row" style="justify-content:flex-start;margin:8px 0"><button type="button" class="btn alt" data-ifaashare="${q}" style="min-height:48px">Share sheet</button></div>`:'';
 const sheetRows=d.a.map((y,q)=>{const r=ifaaRun(y.ends,R);
  return`<div class="card" style="margin:8px 0;padding:10px 12px" data-ifaarch="${q}"><b>${ifaaEsc(y.nm)}</b> <span class="small muted">${r.day} / ${r.dayMax}${R.xs?` · ${r.xday}X`:''} · ${ifaaN(y,R)}/${R.ends} ${W.toLowerCase()}s</span>${ifaaShareBtn(q,y)}${ifaaArcherSheet(y,d,q)}</div>`}).join('');

 const canFix=(y,i)=>{const E=(y.ends||[])[i];return!!(E&&E.length&&(R.first?E.length>=1:E.length===ape))};
 const fixBtn=`<button class="btn full" id="ifaafixopen" style="margin-top:10px;min-height:52px;background:#2563eb;border:0;color:#fff;font-weight:800">Fix a target</button><p class="small muted" style="margin:6px 0 0">Turn a 5 into an X on a target you already finished, without leaving the one you are scoring now.</p>`;
 const fixList=fx?(fx.ends||[]).map((E,i)=>{if(!canFix(fx,i))return'';const t=ifaaRun(fx.ends,R).tgt(i),xn=(E||[]).filter(a=>a=='X'||a=='x').length,on=fixSt.ti===i;
  return`<button type="button" class="btn ghost ifaa-fixrow" data-ifaafxt="${i}" style="width:100%;text-align:left;min-height:56px;margin:4px 0;padding:10px 12px;${on?'border:2px solid #2563eb;background:#eff6ff;':''}"><b>${W} ${i+1}</b> <span style="margin-left:8px;font-weight:800">${(E||[]).map(k=>ifaaEsc(String(k))).join(' · ')}</span><span class="small" style="float:right">${t!=null?t:''}${R.xs&&xn?` · ${xn}X`:''}</span></button>`}).join(''):'';
 const fixArrows=(fixSt&&fixSt.ti!=null&&fx&&fx.ends[fixSt.ti])?`<p class="small" style="margin:8px 0 0">Target ${fixSt.ti+1} · ${ifaaEsc(fx.nm)}. Tap the 5 that should have been an X, then tap X. The score stays the same.</p>
  <div class="row" id="ifaafixarrows" style="gap:8px;margin:10px 0;flex-wrap:wrap">${fx.ends[fixSt.ti].map((v,i)=>`<button type="button" class="aba-z" data-ifaafxa="${i}" style="min-width:56px;min-height:56px;font-size:22px;font-weight:800;border-radius:12px;border:${fixSt.ai===i?'3px solid #0f172a':'0'};background:${kcol(v)};color:${kcol(v)=='#ffd84d'?'#111':'#fff'}">${ifaaEsc(String(v))}</button>`).join('')}</div>
  ${fixSt.ai!=null?`<div class="aba-pad ifaa-fixpad" style="display:grid;grid-template-columns:repeat(${K.length},1fr);gap:6px">${K.map(k=>`<button type="button" class="aba-z" data-ifaafxk="${k}" style="min-height:60px;font-size:${K.length>5?19:22}px;font-weight:800;border-radius:12px;border:0;background:${kcol(k)};color:${kcol(k)=='#ffd84d'?'#111':'#fff'}">${klab(k)}</button>`).join('')}</div>`:''}`:'';
 const fixCard=`<div class="card" id="ifaafix" style="border:2px solid #2563eb"><span class="kicker">Fix a target</span><h2 style="margin:2px 0 6px">Fix a target</h2>
  <p class="small muted">Change an arrow you already entered, including turning a 5 into an X. This does not move you off the target you are scoring now.</p>
  ${d.a.length>1?`<div class="row" style="gap:6px;flex-wrap:wrap;margin:8px 0">${d.a.map((y,q)=>`<button type="button" class="lc-chip ifaa-chip${fixSt&&fixSt.j===q?' on':''}" data-ifaafxj="${q}">${ifaaEsc(y.nm)}</button>`).join('')}</div>`:''}
  ${fixSt?(fixList||'<p class="small muted">No finished targets to fix yet.</p>'):''}
  ${fixArrows}
  <button class="btn full" id="ifaafixdone" style="margin-top:10px;min-height:48px;background:#2563eb;border:0;color:#fff;font-weight:800">Done</button></div>`;
 const scoreCard=sheetMode?`<div class="card" id="ifaasheet"><span class="kicker">Score Sheet</span><h2 style="margin:2px 0 8px">Score Sheet</h2>
 <button class="btn full" id="ifaaaddtop" style="margin-bottom:8px">Add Scores</button>
 ${fixBtn}
 ${sheetRows}
 <div class="row" style="gap:8px;margin-top:12px;flex-wrap:wrap"><button class="btn ghost" id="ifaasheetbk" style="flex:1;min-height:48px">‹ Back</button><button class="btn" id="ifaafin" style="flex:1;min-height:48px">Finished</button><button class="btn alt" id="ifaaadd" style="flex:1;min-height:48px">Add Scores</button></div></div>`:`<div class="card" id="ifaascore"><span class="kicker">Scoring</span>${chips}
 <div class="row" style="justify-content:space-between;align-items:center"><b style="font-size:20px" id="ifaawho">${ifaaEsc(x.nm)}</b><div style="text-align:right"><span class="small muted">Day total</span> <b style="font-size:24px;color:var(--gold)">${run.day}</b><span class="small muted"> / ${run.dayMax}${R.xs?` · ${run.xday}X`:''}</span></div></div>
 ${fin?`<p><b>${ifaaEsc(x.nm)}: round complete, ${run.day} / ${run.dayMax}${R.xs?` · ${run.xday}X`:''}</b></p>`:(hold!=null?`<div class="row" style="justify-content:space-between;align-items:flex-end;margin:2px 0 6px"><b style="font-size:22px">${W} ${ti+1}</b></div>`:tgt)}
 <p class="small muted" style="margin:8px 0 0">${ifaaLine(kind)}</p>
 ${ifaaRef(kind,x.age)}
 ${hold!=null?`<p class="small" id="ifaaendmsg" style="margin:8px 0 0">End complete for ${ifaaEsc(x.nm)}. Tap Next when you are ready.</p><button class="btn full" id="ifaanext" style="margin-top:8px;min-height:56px;font-size:18px">${d.sheet?'Next: Score Sheet':'Next: '+ifaaEsc((d.a[nxj]||x).nm)} <span aria-hidden="true">&rsaquo;</span></button>`:''}
 <div class="row" style="gap:8px;justify-content:flex-start;margin-top:10px"><button class="btn ghost" id="ifaaundo" ${ifaaN(x,R)||(e&&e.length)||am?'':'disabled'}>Undo</button></div>
 ${fixBtn}</div>`;
 app.innerHTML=`<div id="ifaaview">${ifaaBack()}<div class="card dark"><span class="kicker">${ifaaEsc(title)}</span><h1 style="margin:2px 0">${ifaaEsc(d.round)}</h1>
 <p class="small ifaa-tpl" id="ifaavtpl" style="margin:0">${TPL_LINE}</p>
 <p class="small" style="margin:2px 0 0">${ifaaEsc(ifaaDate(d.date))} · ${d.a.length} archer${d.a.length>1?'s':''} · ${R.ends} ${W.toLowerCase()}s · ${R.first?'up to '+R.ends*3+' arrows':R.ends*ape+' arrows'} · max ${R.max}</p></div>
 ${fixSt?fixCard:''}
 ${scoreCard}
 <div class="card"><span class="kicker">Totals</span>
 ${totTbl}<p class="small muted" style="margin:4px 0 0">The most possible is under each heading.${R.xs?" X is the number of X's, used when scores are tied (it still scores 5).":""}</p>
 <p class="small muted" style="margin:6px 0 0">${d.ev?'Event total adds Day 1 and Day 2 for this archer, matched by the typed name.':'A 1-day card has no event total.'}${R.ends>R.unit?'':' This round is one unit.'}</p></div>
 ${d.ev?`<div class="card"><span class="kicker">Event total · ${SC_NAME}</span>${ifaaEvTable(d.ev)}${evDays.length<Math.max(evDays.length,d.nd||2)&&dq==evDays.length-1?`<button class="btn alt full" style="margin-top:8px" data-ifaenew="${ifaaEsc(d.ev)}" data-ifaq="${evDays.length}" id="ifaaday2">Start Day ${evDays.length+1}</button>`:''}</div>`:''}
 ${ifaaAllDone(d)?`<div class="card" id="ifaasavecard"><span class="kicker">Day complete</span><h3 style="margin:2px 0 6px">All targets are scored</h3>
 ${d.saved?`<div class="list-item" style="border-left:4px solid #ffd84d;padding-left:8px"><b>Saved.</b> ${d.saved.a.map(y=>ifaaEsc(y.nm)+' '+y.tot+(y.xs?(' '+y.xs+'X'):'')).join(', ')} on this phone.${(d.saved.pb||[]).map(p=>`<div class="small">${ifaaEsc(p.nm)}: ${ifaaEsc(p.line)}</div>`).join('')}</div>`:`<p class="small">Scores are kept on this phone as you go. Tap Save to confirm the day. A personal best is only offered after you save, and only for a name that already has a profile on this phone.</p>`}
 <div class="row" style="gap:6px;flex-wrap:wrap;justify-content:flex-start;margin:8px 0">${d.a.map((y,q)=>`<button type="button" class="btn alt" data-ifaashare="${q}" style="min-height:48px">Share sheet${d.a.length>1?' · '+ifaaEsc(y.nm):''}</button>`).join('')}</div>
 ${ticks}
 <button class="btn${d.saved?' ghost':''} full" id="ifaasave" style="margin-top:8px;min-height:52px">${d.saved?'Saved. Tap to save again':'Save this day'}</button></div>`:`<div class="card">${ticks}</div>`}
 <div class="card"><button class="btn ghost" id="ifaadel">Delete this card</button></div></div>`;
 if(window.stBack)stBack.note('ifaa',d.id);
 const rr=()=>ifaaView(d.id);
 app.querySelectorAll('[data-ifaashare]').forEach(b=>b.onclick=()=>{const y=d.a[+b.dataset.ifaashare];if(y&&window.ifaaShareSheet)ifaaShareSheet(d,y)});
 const fo=$('#ifaafixopen');if(fo)fo.onclick=()=>{ifaaFixOpen(j,null);rr();const el=$('#ifaafix');if(el)el.scrollIntoView({block:'start'})};
 const fd=$('#ifaafixdone');if(fd)fd.onclick=()=>{ifaaFixClose();rr()};
 app.querySelectorAll('[data-ifaafxj]').forEach(b=>b.onclick=()=>{ifaaFixOpen(+b.dataset.ifaafxj,null);rr()});
 app.querySelectorAll('[data-ifaafxt]').forEach(b=>b.onclick=()=>{const st=ifaaFixGet()||{j:j};ifaaFixOpen(st.j,+b.dataset.ifaafxt);rr()});
 app.querySelectorAll('[data-ifaafxa]').forEach(b=>b.onclick=()=>{const st=ifaaFixGet();if(!st||st.ti==null)return;st.ai=+b.dataset.ifaafxa;rr()});
 app.querySelectorAll('[data-ifaafxk]').forEach(b=>b.onclick=()=>{const st=ifaaFixGet();if(!st||st.ti==null||st.ai==null)return;ifaaEdit(d,st.j,st.ti,st.ai,b.dataset.ifaafxk);st.ai=null;rr()});
 app.querySelectorAll('[data-ifaafxs]').forEach(b=>b.onclick=()=>{const [qj,ti]=b.dataset.ifaafxs.split(',').map(Number);ifaaFixOpen(qj,ti);rr();const el=$('#ifaafix');if(el)el.scrollIntoView({block:'start'})});
 if(!fixSt){
 app.querySelectorAll('[data-ifaaa]').forEach(b=>b.onclick=()=>{d.at=+b.dataset.ifaaa;save();rr()});
 app.querySelectorAll('[data-ifaak]').forEach(b=>b.onclick=()=>{ifaaHit(d,j,b.dataset.ifaak);rr()});
 app.querySelectorAll('[data-ifaaed]').forEach(b=>b.onclick=()=>{const [ti,ai]=b.dataset.ifaaed.split(',').map(Number);const V=ifaaVals(R),nv=prompt('Change this arrow ('+V.join(', ')+')',(d.a[j].ends[ti]||[])[ai]||'');if(nv==null)return;const k=String(nv).trim().toUpperCase();if(V.indexOf(k)<0)return;ifaaEdit(d,j,ti,ai,k);rr()});
 const u=$('#ifaaundo');if(u)u.onclick=()=>{ifaaUndo(d,j);rr()};
 const nb=$('#ifaanext');if(nb)nb.onclick=()=>{delete d.hold;if(!(d.sheet&&d.a.every(y=>ifaaDone(y,R)||ifaaN(y,R)>=ifaaN(x,R))))delete d.sheet;save();rr()};
 }
 const d2=$('#ifaaday2');if(d2)d2.onclick=()=>ifaaSetup({ev:d.ev,q:+d2.dataset.ifaq});
 const add=()=>{delete d.sheet;delete d.hold;save();rr()};
 const atp=$('#ifaaaddtop'),ad=$('#ifaaadd');if(atp)atp.onclick=add;if(ad)ad.onclick=add;
 const sb=$('#ifaasheetbk');if(sb)sb.onclick=ifaaHome;
 const fn=$('#ifaafin');if(fn)fn.onclick=()=>{if(!ifaaAllDone(d)&&!confirm('This card is not finished. Leave and keep the scores?'))return;ifaaHome()};
 const t1=$('#ifaat1');if(t1)t1.onchange=()=>{d.tick1=t1.checked;save()};
 const t2=$('#ifaat2');if(t2)t2.onchange=()=>{d.tick2=t2.checked;save()};
 const sv=$('#ifaasave');if(sv)sv.onclick=()=>{ifaaSave(d);rr()};
 $('#ifaabk').onclick=ifaaHome;
 $('#ifaadel').onclick=()=>{if(!confirm('Delete this IFAA card? Its scores are removed from this group card. Saved personal sessions stay in Past sessions.'))return;E.days=E.days.filter(y=>y!==d);E.open=E.days.length?E.days[E.days.length-1].id:null;save();E.days.length?ifaaView(E.open):ifaaHome()}}

/* ---------- deep link: #score?event=...&date=...&round=... (unknown params ignored; no redirects) ---------- */
function ifaaParseHash(){const h=String(location.hash||'');if(!/^#score(\?|$)/.test(h))return null;
 const q=new URLSearchParams(h.split('?')[1]||'');const ev=q.get('event')||'',date=q.get('date')||'',round=q.get('round')||'';
 return{ev,date,round}}
function ifaaClearHash(){try{if(/^#score(\?|$)/.test(location.hash))history.replaceState(null,'',location.pathname+location.search)}catch(e){}}
function ifaaFromHash(){const p=ifaaParseHash();if(!p)return false;
 if(p.ev&&p.ev!==EV_ID&&!isIfaaR(p.round))return false;/* ignore unknown events without an IFAA round */
 ifaaClearHash();
 const ev=p.ev==EV_ID?EV_ID:'';
 let date=p.date,round=p.round,q=0;
 if(ev){if(date==DAYS[1].date)q=1;else if(date==DAYS[0].date)q=0;else{date='';q=0}/* any other day: pick the day, do not guess the official round */
  if(round&&!isIfaaR(round)){ifaaSetup({ev,date:p.date,round:p.round,q});return true}
  if(!round){if(date==DAYS[0].date)round=DAYS[0].round;else if(date==DAYS[1].date)round=DAYS[1].round;else round=''}
  if(round==DAYS[1].round)q=1;if(round==DAYS[0].round)q=0}
 else if(round&&!isIfaaR(round)){ifaaSetup({ev:'',date,round,q:0});return true}
 ifaaSetup({ev,date:date||p.date,round,q});return true}
/* Just me scoring uses the app's 5-4-3 pad, so only the Field and Hunter rounds start solo */
function ifaaStartSolo(round,date){if(!isIfaaR(round)||typeof ROUNDS=='undefined'||!ROUNDS[round]||!/^IFAA (Field|Hunter) (Round|unit \(14 targets\))$/.test(round))return false;
 S.lastRound=round;const s={id:'s'+Date.now(),date:date||(typeof today=='function'?today():''),round,ends:[[]],pos:[[]],note:'',lcT:1};
 if(typeof cur!='undefined')cur=s;S.sessions=S.sessions||[];S.sessions.push(s);if(typeof save=='function')save();
 if(typeof sv!='undefined')sv='entry';if(typeof score=='function'){score();scrollTo(0,0)}return true}

/* hook the group cards and hash without changing Peel 3D */
const _h2h=window.h2hCard;window.h2hCard=function(){return(_h2h?_h2h.apply(this,arguments):'')+ifaaCard()};
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('#ifaacard [data-ifaad],#ifaacard [data-ifaenew],#ifaagencard [data-ifaenew]');if(!b)return;
 if(b.dataset.ifaad)return ifaaView(b.dataset.ifaad);ifaaSetup({ev:b.dataset.ifaenew||'',q:+b.dataset.ifaq||0})});
const _render=window.render;if(typeof _render=='function'){/* render is not on window; hook hash at the bottom */}
addEventListener('hashchange',()=>{if(ifaaFromHash()){try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}}});
/* initial hash after unlock: handled from a patched render in app.js via window.ifaaFromHash */

Object.assign(window,{
 IFAA_KEYS:KEYS,IFAA_ALL,IFAA_GROUPS,ifaaEvMax,ifaaEvents,ifaaVals,IFAA_EV_ID:EV_ID,IFAA_EV_NAME:EV_NAME,IFAA_DAYS:DAYS,IFAA_ROUNDS,IFAA_UNIT:UNIT,
 isIfaaRound:isIfaaR,ifaaPts,ifaaXcount,ifaaRun,ifaaArcherSheet,ifaaAdCol,ifaaShowArrows,ifaaKnown,ifaaWriteSess,ifaaNewDay,ifaaHit,ifaaUndo,ifaaNext,ifaaSave,ifaaEdit,ifaaFixOpen,ifaaFixClose,ifaaAllDone,ifaaTot,ifaaN,ifaaDone,ifaaEventTot,ifaaEventXs,ifaaEv,ifaaEvTable,ifaaView,ifaaSetup,ifaaCard,ifaaFromHash,ifaaStartSolo,ifaaLine,ifaaRef,ifaaPbLine
});
})();

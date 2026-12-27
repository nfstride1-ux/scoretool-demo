/* Arrow Tune Test (22 Dec 2026). Per-arrow tracking on a target face.
   Moved to Tools, with the tuning (23 Dec 2026, Nathe: "Arrow tune test does not go in scoring. It goes in with the tuning").
   Own screen lab_arrowtune, opened from Tools > Arrow Tune Test or Tools > Tune helper > Arrow Tune Test.
   Tests live in S.arrowTune on this phone (same saved data as before).
   Coordinates are the same normalised face units as Just me plotting (centre 0,0; full-face edge 1). */
(function(){
const E=window.EXTRA_VIEWS=window.EXTRA_VIEWS||{};
const h=t=>String(t??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const MIN_BIAS=3; /* no limit on how many arrows (25 Dec 2026, Nathe: "Some people have more. Just make unlimited") */
const FACES=[
 ['wa40','WA 40 cm',40,'40cm'],
 ['wa60','WA 60 cm',60,'60cm'],
 ['wa80','WA 80 cm',80,'80cm'],
 ['wa122','WA 122 cm',122,'122cm']
];
const COLS=['#2563eb','#dc2626','#059669','#d97706','#0891b2','#be185d','#4f46e5','#65a30d','#ea580c','#0f766e','#1e3a8a','#9f1239'];
const DIRS=['right','high-right','high','high-left','left','low-left','low','low-right'];
const faceOf=id=>FACES.find(f=>f[0]==id)||FACES[0];
/* Arrow colours: the first 12 keep their colours; past 12 each block of 12 gets its own
   lightness/saturation so arrow 13 is not the same colour as arrow 1, and so on. */
function shade(hex,f,mix){const v=parseInt(hex.slice(1),16);let r=v>>16,g=(v>>8)&255,b=v&255;
 if(mix!=null){r=r+(mix-r)*0.35;g=g+(mix-g)*0.35;b=b+(mix-b)*0.35}else{r*=f;g*=f;b*=f}
 return'#'+[r,g,b].map(x=>Math.round(Math.max(0,Math.min(255,x))).toString(16).padStart(2,'0')).join('')}
const colOf=n=>{n=Math.max(1,n);const base=COLS[(n-1)%COLS.length],k=Math.floor((n-1)/COLS.length)%4;
 return k==0?base:k==1?shade(base,0.55):k==2?shade(base,1,255):shade(base,0.3)};
const inkOf=c=>{const v=parseInt(c.slice(1),16),L=(0.299*(v>>16)+0.587*((v>>8)&255)+0.114*(v&255))/255;return L>0.62?'#111':'#fff'};
const unitPref=()=>{
 if(typeof distUnitPref=='function')return distUnitPref();
 return(typeof S!='undefined'&&S&&S.distUnit=='yd')?'yd':'m';
};
const unitNow=()=>unitPref()=='yd'?'yd':'m';
const distLabel=(d,u)=>`${d} ${u=='yd'?'yd':'m'}`;
const todayStr=()=>typeof today=='function'?today():new Date().toISOString().slice(0,10);
const mine=()=>((typeof S!='undefined'&&S&&S.arrowTune)||[]).filter(t=>t&&(!t.archer||t.archer==S.profile));
const byId=id=>mine().find(t=>t.id==id);
function persist(){if(typeof save=='function')save()}
function faceRcm(T){return faceOf(T&&T.face)[2]/2}
function toCm(v,T){return v*faceRcm(T)}
function fmtCm(v){const n=Math.round(v*10)/10;return(n%1?n.toFixed(1):String(n))+' cm'}

/* ---------- calculations (also used by tests) ---------- */
function groupStats(pts){
 const P=(pts||[]).filter(p=>p&&isFinite(p.x)&&isFinite(p.y));
 if(!P.length)return null;
 const cx=P.reduce((a,p)=>a+p.x,0)/P.length,cy=P.reduce((a,p)=>a+p.y,0)/P.length;
 const mr=P.reduce((a,p)=>a+Math.hypot(p.x-cx,p.y-cy),0)/P.length;
 let es=0;P.forEach(a=>P.forEach(b=>{es=Math.max(es,Math.hypot(a.x-b.x,a.y-b.y))}));
 return{n:P.length,cx,cy,mr,spread:mr*2,es,off:Math.hypot(cx,cy)};
}
function dirOf(cx,cy){
 const off=Math.hypot(cx,cy);
 if(off<0.02)return'centre';
 const a=Math.atan2(-cy,cx)*180/Math.PI,s=Math.round(((a+360)%360)/45)%8;
 return DIRS[s];
}
function offsetText(st,T){
 if(!st)return'No shots yet';
 const d=dirOf(st.cx,st.cy);
 if(d=='centre')return'On centre';
 return`${fmtCm(toCm(st.off,T))} ${d}`;
}
function consistentBias(st){
 if(!st||st.n<MIN_BIAS)return null;
 const gate=Math.max(0.04,st.mr);
 if(st.off<=gate)return null;
 const d=dirOf(st.cx,st.cy);
 return d=='centre'?null:d;
}
function analyse(T){
 const shots=(T&&T.shots)||[],n=Math.max(1,+(T&&T.n)||1);
 const arrows=[];
 for(let i=1;i<=n;i++){
  const pts=shots.filter(s=>s.arrow==i);
  const st=groupStats(pts);
  arrows.push({n:i,pts,st,bias:consistentBias(st),colour:colOf(i)});
 }
 const all=groupStats(shots);
 const ranked=arrows.filter(a=>a.st&&a.st.n>=2).slice().sort((a,b)=>a.st.spread-b.st.spread||a.n-b.n);
 const withAvg=arrows.filter(a=>a.st);
 let overall=null;
 if(withAvg.length){
  const ox=withAvg.reduce((s,a)=>s+a.st.cx,0)/withAvg.length,oy=withAvg.reduce((s,a)=>s+a.st.cy,0)/withAvg.length;
  overall={cx:ox,cy:oy};
  const dists=withAvg.map(a=>Math.hypot(a.st.cx-ox,a.st.cy-oy));
  const med=dists.slice().sort((a,b)=>a-b)[Math.floor(dists.length/2)]||0;
  withAvg.forEach((a,i)=>{a.fromAll=dists[i];a.far=withAvg.length>=2&&dists[i]>Math.max(0.22,med*1.35)});
 }
 arrows.forEach(a=>{if(a.far==null)a.far=false});
 return{arrows,all,ranked,overall,shots:shots.length};
}
function reindex(T){
 const c={};
 (T.shots||[]).forEach(s=>{c[s.arrow]=(c[s.arrow]||0)+1;s.order=c[s.arrow]});
}
window.ArrowTune={groupStats,dirOf,consistentBias,analyse,offsetText,FACES,MIN_BIAS,colOf};

/* ---------- drawing ---------- */
function faceFR(T){const f=faceOf(T&&T.face);return{face:f[3]}}
function hitMarks(pts,opt){
 opt=opt||{};
 const last=pts.length-1;
 return pts.map((p,i)=>{
  const fade=opt.fade!==false&&i<last,op=fade?0.28+0.5*(i/Math.max(1,last)):1;
  const fill=opt.colour||'#111',ink=inkOf(fill),two=String(p.order||i+1).length>1;
  const r=opt.small?0.038:0.048;
  return`<g opacity="${op.toFixed(2)}"><circle cx="${p.x}" cy="${p.y}" r="${r}" fill="${fill}" stroke="#111" stroke-width="0.008"/>`+
   `<text x="${p.x}" y="${p.y}" text-anchor="middle" dominant-baseline="central" font-size="${(opt.small?0.042:0.052)*(two?0.8:1)}" font-weight="800" fill="${ink}">${p.order||i+1}</text></g>`;
 }).join('');
}
function avgMark(st,colour){
 if(!st)return'';
 return`<circle cx="${st.cx}" cy="${st.cy}" r="0.028" fill="none" stroke="${colour||'#16a34a'}" stroke-width="0.014"/>`+
  `<path d="M${st.cx-0.04} ${st.cy}H${st.cx+0.04}M${st.cx} ${st.cy-0.04}V${st.cy+0.04}" stroke="${colour||'#16a34a'}" stroke-width="0.012"/>`;
}
function faceHtml(T,pts,id,opt){
 opt=opt||{};
 const extra=hitMarks(pts,opt)+avgMark(opt.avg,opt.avgColour||'#16a34a')+(opt.extra||'');
 const svg=typeof faceSVG=='function'?faceSVG([],id,typeof faceVB=='function'?faceVB(faceFR(T)):'-1.04 -1.04 2.08 2.08',faceFR(T),extra):'';
 return svg.replace('width="100%"','width="100%" height="100%"');
}
function tapXY(svg,ev){
 const q=svg.createSVGPoint();q.x=ev.clientX;q.y=ev.clientY;
 const p=q.matrixTransform(svg.getScreenCTM().inverse());
 return{x:+p.x.toFixed(3),y:+p.y.toFixed(3)};
}

/* ---------- state ---------- */
function curT(){return byId(S._attId)}
function setScr(s){window._attScr=s}
function scr(){return window._attScr||'home'}
function draft(){
 window._attD=window._attD||{n:6,face:'wa40',dist:18,unit:unitNow()};
 if(!window._attD.unit)window._attD.unit=unitNow();
 return window._attD;
}
/* Any whole number of arrows from 1 up, with no upper limit. */
function arrowCount(v,dflt){const x=Math.round(+v);return isFinite(x)&&x>=1?x:(dflt||1)}
function startTest(){
 const D=draft(),n=arrowCount(D.n,6),dist=Math.max(1,Math.round(+D.dist)||18);
 const T={id:'att'+Date.now(),date:todayStr(),n,face:D.face||'wa40',dist,unit:D.unit||unitNow(),shots:[],archer:S.profile,finished:false};
 S.arrowTune=S.arrowTune||[];S.arrowTune.push(T);S._attId=T.id;persist();
 window._attPick=1;window._attEdit=false;window._attPZ={k:1,cx:0,cy:0};setScr('shoot');
}
function openTest(id,screen){
 const T=byId(id);if(!T)return;
 S._attId=T.id;persist();window._attPick=window._attPick||1;window._attEdit=false;
 window._attPZ={k:1,cx:0,cy:0};setScr(screen||((T.shots||[]).length?'overview':'shoot'));
}

/* ---------- screens ---------- */
function backBar(title,backFn,backLbl){
 return`<div class="labbar"><button type="button" class="btn ghost labback" id="attback">‹ ${h(backLbl||'Back')}</button><h1>${h(title)}</h1></div>`;
}
function homeHtml(){
 const L=mine().slice().reverse();
 const D=draft();
 const u=unitNow();
 if(D.unit!=u&&!D._touchedUnit){D.unit=u;if(u=='yd'&&D.dist==18)D.dist=20;if(u=='m'&&D.dist==20)D.dist=18}
 return`<div id="attsetup"><span class="kicker">Arrow Tune Test</span><h2 style="margin:2px 0 8px">Track each numbered arrow</h2>
 <p class="small muted" style="margin:0 0 10px">Shoot the same numbered arrows, tap where each one landed, then compare groups. Saved on this phone.</p>
 <label for="attn">How many arrows</label>
 <input id="attn" type="number" inputmode="numeric" min="1" value="${h(D.n)}" style="max-width:120px">
 <p class="small muted" style="margin:4px 0 8px">Numbered 1 to N.</p>
 <label>Target face</label>
 <div class="labseg" role="group" aria-label="Target face" id="attfaces">${FACES.map(f=>`<button type="button" data-attface="${f[0]}" aria-pressed="${D.face==f[0]}">${h(f[1])}</button>`).join('')}</div>
 <label for="attdist">Distance (${u=='yd'?'yards':'metres'})</label>
 <input id="attdist" type="number" inputmode="numeric" min="1" max="200" value="${h(D.dist)}" style="max-width:120px">
 <p class="small muted" id="attfacedef" style="margin:6px 0 10px">Default is the WA 18 m 40 cm face. Distances are in ${u=='yd'?'yards':'metres'}.</p>
 <button type="button" class="btn alt full" id="attgo">Start test</button></div>
 ${L.length?`<div class="card" id="attpast"><span class="kicker">Past tests</span>${L.map(t=>`<div class="list-item row"><span><b>${h(t.date)}</b><div class="small muted">${t.n} arrow${t.n==1?'':'s'} · ${h(faceOf(t.face)[1])} · ${h(distLabel(t.dist,t.unit))} · ${(t.shots||[]).length} shot${(t.shots||[]).length==1?'':'s'}</div></span><span class="row" style="gap:6px"><button type="button" class="btn ghost" data-attopen="${h(t.id)}">Open</button><button type="button" class="btn ghost" data-attdel="${h(t.id)}">Delete</button></span></div>`).join('')}</div>`:''}`;
}
function shootHtml(T){
 const pick=Math.max(1,Math.min(T.n,window._attPick||1));
 const last=T.shots[T.shots.length-1];
 const shown=T.shots.map(s=>({...s}));
 const hint=window._attEdit?'Tap the face to move the last shot.':'Pick the arrow number, then tap where it landed.';
 return`${backBar('Arrow Tune Test',null,'Arrow Tune Test')}
 <div class="card" id="attshoot"><span class="kicker">${h(faceOf(T.face)[1])} · ${h(distLabel(T.dist,T.unit))}</span>
 <h2 style="margin:2px 0 8px">Shot ${(T.shots.length||0)+ (window._attEdit?0:1)}</h2>
 <p class="small" id="attpicklab" style="margin:0 0 6px;font-weight:700">Arrow number</p>
 <div class="att-nums" role="group" aria-label="Arrow number">${Array.from({length:T.n},(_,i)=>`<button type="button" class="att-num${pick==i+1?' on':''}" data-attnum="${i+1}" aria-pressed="${pick==i+1}">${i+1}</button>`).join('')}</div>
 <p class="small muted" id="atthint" style="margin:8px 0">${hint}</p>
 <div id="attwrap" class="att-face" style="position:relative;overflow:visible;touch-action:none">${faceHtml(T,shown,'attface',{fade:true,colour:colOf(pick)})}<button type="button" class="zcyc" id="attzcycle"></button><div id="attloupe" hidden style="position:absolute;z-index:3;width:110px;height:110px;border-radius:50%;overflow:hidden;border:3px solid #111;box-shadow:0 2px 8px #0006;pointer-events:none;background:#fff"></div></div>
 <div class="row" style="gap:6px;flex-wrap:wrap;margin-top:8px">
  <button type="button" class="btn ghost" id="attundo" ${T.shots.length?'':'disabled'}>↶ Undo</button>
  <button type="button" class="btn ghost" id="attedit" ${T.shots.length?'':'disabled'}>${window._attEdit?'Cancel edit':'Edit last tap'}</button>
  <button type="button" class="btn alt" id="attover">See results</button>
 </div>
 ${last?`<p class="small muted" id="attlast" style="margin:8px 0 0">Last: arrow ${last.arrow}, shot ${last.order}</p>`:''}
 </div>`;
}
function arrowCard(T,A,opt){
 opt=opt||{};
 const st=A.st;
 const bias=A.bias?`<span class="att-flag" id="attbias${A.n}">Consistent bias · ${h(A.bias)}</span>`:'';
 const far=A.far?`<span class="att-flag att-far" id="attfar${A.n}">Far from the others</span>`:'';
 return`<button type="button" class="att-cell" data-attarrow="${A.n}" id="attcell${A.n}">
  <div class="att-cellh"><b style="color:${A.colour}">Arrow ${A.n}</b>${bias}${far}</div>
  <div class="att-mini">${faceHtml(T,A.pts,'attf'+A.n,{fade:true,colour:A.colour,avg:st,avgColour:A.colour,small:true})}</div>
  <div class="small att-meta">${st?`${st.n} shot${st.n==1?'':'s'} · spread ${fmtCm(toCm(st.spread,T))} · ${h(offsetText(st,T))}`:'No shots yet'}</div>
 </button>`;
}
function overviewHtml(T){
 const R=analyse(T);
 const rank=R.ranked.length?`<ol class="att-rank" id="attrank">${R.ranked.map(a=>`<li>Arrow ${a.n} · spread ${fmtCm(toCm(a.st.spread,T))}</li>`).join('')}</ol>`:`<p class="small muted">Shoot each arrow at least twice to rank groups.</p>`;
 const allMarks=T.shots.map(s=>{
  const fade=false;
  return`<g><circle cx="${s.x}" cy="${s.y}" r="0.04" fill="${colOf(s.arrow)}" stroke="#111" stroke-width="0.007"/>
   <text x="${s.x}" y="${s.y}" text-anchor="middle" dominant-baseline="central" font-size="${String(s.arrow).length>1?'0.034':'0.042'}" font-weight="800" fill="${inkOf(colOf(s.arrow))}">${s.arrow}</text></g>`;
 }).join('');
 const legend=R.arrows.map(a=>`<span class="att-leg"><i style="background:${a.colour}"></i>${a.n}</span>`).join('');
 const past=mine().filter(t=>t.id!=T.id&&t.n==T.n);
 const cmp=past.length?`<details class="tipcard" id="attcmp"><summary>Compare arrow numbers with past tests</summary>
  ${past.slice(0,6).map(t=>{const A=analyse(t);return`<p class="small" style="margin:8px 0 4px"><b>${h(t.date)}</b> · ${h(distLabel(t.dist,t.unit))}</p><ul class="att-cmp">${A.arrows.map(a=>`<li>Arrow ${a.n}: ${a.st?h(offsetText(a.st,t))+' · spread '+fmtCm(toCm(a.st.spread,t)):'no shots'}</li>`).join('')}</ul>`}).join('')}
 </details>`:'';
 return`${backBar('Tune results',null,'Arrow Tune Test')}
 <div class="card" id="attoverview"><span class="kicker">${h(T.date)} · ${h(faceOf(T.face)[1])} · ${h(distLabel(T.dist,T.unit))}</span>
 <h2 style="margin:2px 0 8px">${T.n} arrow${T.n==1?'':'s'} · ${T.shots.length} shot${T.shots.length==1?'':'s'}</h2>
 <div class="row" style="gap:6px;flex-wrap:wrap;margin:0 0 10px">
  <button type="button" class="btn alt" id="attshootmore">Keep shooting</button>
  <button type="button" class="btn ghost" id="attshare">Share grid</button>
 </div>
 <h3 style="margin:8px 0">Each arrow</h3>
 <div class="att-grid" id="attgrid">${R.arrows.map(a=>arrowCard(T,a)).join('')}</div>
 <h3 style="margin:14px 0 8px">All arrows together</h3>
 <div class="att-face att-combo" id="attcombo">${faceHtml(T,[],'attall',{extra:allMarks})}</div>
 <div class="att-legs" id="attlegend">${legend}</div>
 <h3 style="margin:14px 0 8px">Tightest to loosest</h3>
 ${rank}
 ${cmp}
 </div>`;
}
function arrowHtml(T,n){
 const R=analyse(T),A=R.arrows.find(a=>a.n==n)||R.arrows[0];
 const st=A.st;
 return`${backBar('Arrow '+A.n,null,'Results')}
 <div class="card" id="attone"><span class="kicker">Arrow ${A.n}</span>
 <h2 style="margin:2px 0 8px">${st?st.n+' shot'+(st.n==1?'':'s'):'No shots yet'}</h2>
 ${A.bias?`<p class="att-flag" id="attbiasone">Consistent bias · ${h(A.bias)}</p>`:''}
 ${A.far?`<p class="att-flag att-far" id="attfarone">Far from the others</p>`:''}
 <div class="att-face">${faceHtml(T,A.pts,'attoneface',{fade:true,colour:A.colour,avg:st,avgColour:A.colour})}</div>
 <div class="list-item row"><span>Average impact</span><b>${st?`${st.cx.toFixed(3)}, ${st.cy.toFixed(3)}`:'—'}</b></div>
 <div class="list-item row"><span>Group spread</span><b>${st?fmtCm(toCm(st.spread,T)):'—'}</b></div>
 <div class="list-item row"><span>Offset from centre</span><b>${st?h(offsetText(st,T)):'—'}</b></div>
 <p class="small muted" style="margin:8px 0 0">Numbers are shot order for this arrow. Older shots are faded. The cross is the average impact point.</p>
 </div>`;
}

function drawFaceCanvas(g,T,pts,x,y,size,opt){
 opt=opt||{};
 const rings=[['#fff','#333'],['#fff','#333'],['#111','#fff'],['#111','#fff'],['#2563eb','#111'],['#2563eb','#111'],['#d62828','#111'],['#d62828','#111'],['#ffd84d','#111'],['#ffd84d','#111']];
 const cx=x+size/2,cy=y+size/2,R=size/2*0.96;
 rings.forEach((c,i)=>{g.beginPath();g.arc(cx,cy,R*(1-i*0.1),0,Math.PI*2);g.fillStyle=c[0];g.fill();g.strokeStyle=c[1];g.lineWidth=1;g.stroke()});
 const map=(px,py)=>[cx+px*R,cy+py*R];
 (pts||[]).forEach((p,i)=>{
  const[px,py]=map(p.x,p.y),fade=opt.fade&&i<pts.length-1;
  g.globalAlpha=fade?0.35:1;
  g.beginPath();g.arc(px,py,Math.max(7,size*0.035),0,Math.PI*2);g.fillStyle=opt.colour||colOf(p.arrow||1);g.fill();
  const cfill=opt.colour||colOf(p.arrow||1),lbl=String(opt.num=='arrow'?p.arrow:(p.order||i+1));
  g.fillStyle=inkOf(cfill);g.font=`700 ${Math.max(10,size*0.045)*(lbl.length>1?0.8:1)}px system-ui,sans-serif`;g.textAlign='center';g.textBaseline='middle';
  g.fillText(String(opt.num=='arrow'?p.arrow:(p.order||i+1)),px,py+0.5);g.globalAlpha=1;
 });
 if(opt.avg){const[ax,ay]=map(opt.avg.cx,opt.avg.cy);g.strokeStyle=opt.colour||'#16a34a';g.lineWidth=2;g.beginPath();g.arc(ax,ay,8,0,Math.PI*2);g.stroke();
  g.beginPath();g.moveTo(ax-10,ay);g.lineTo(ax+10,ay);g.moveTo(ax,ay-10);g.lineTo(ax,ay+10);g.stroke()}
}
function gridCanvas(T){
 const R=analyse(T),n=T.n,cols=Math.min(3,n),rows=Math.ceil(n/cols);
 const cell=280,pad=36,W=pad*2+cols*cell,H=120+rows*(cell+36)+40;
 const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
 g.fillStyle='#0b111b';g.fillRect(0,0,W,H);
 g.fillStyle='#ffc629';g.font='800 28px system-ui,sans-serif';g.fillText('ScoreTool',pad,42);
 g.fillStyle='#f1f5f9';g.font='700 22px system-ui,sans-serif';g.fillText('Arrow Tune Test',pad,74);
 g.fillStyle='#9aa7ba';g.font='16px system-ui,sans-serif';g.fillText(`${T.date} · ${faceOf(T.face)[1]} · ${distLabel(T.dist,T.unit)} · ${n} arrows`,pad,98);
 R.arrows.forEach((A,i)=>{
  const col=i%cols,row=Math.floor(i/cols),x=pad+col*cell,y=120+row*(cell+36);
  g.fillStyle='#f1f5f9';g.font='700 16px system-ui,sans-serif';g.fillText('Arrow '+A.n,x,y+16);
  drawFaceCanvas(g,T,A.pts,x,y+22,cell-16,{fade:true,colour:A.colour,avg:A.st});
 });
 return c;
}
async function shareGrid(T){
 const c=gridCanvas(T),name='scoretool-arrow-tune-'+T.date+'.png';
 if(window.shareCanvas)return shareCanvas(c,name,'Arrow Tune Test',`${T.n} arrows · ${distLabel(T.dist,T.unit)}`);
 const blob=await new Promise(r=>c.toBlob(r,'image/png'));if(!blob)return;
 const u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(u);a.remove()},4000);
}

/* ---------- bind ---------- */
function bindHome(root){
 const D=draft();
 const n=$('#attn');if(n)n.onchange=()=>{D.n=arrowCount(n.value,1);n.value=D.n};
 const d=$('#attdist');if(d)d.onchange=()=>{D.dist=Math.max(1,Math.round(+d.value)||18);d.value=D.dist};
 root.querySelectorAll('[data-attface]').forEach(b=>b.onclick=()=>{D.face=b.dataset.attface;paint()});
 const go=$('#attgo');if(go)go.onclick=()=>{if(n)D.n=arrowCount(n.value,1);if(d)D.dist=Math.max(1,Math.round(+d.value)||18);D.unit=unitNow();startTest();paint()};
 root.querySelectorAll('[data-attopen]').forEach(b=>b.onclick=()=>{openTest(b.dataset.attopen);paint()});
 root.querySelectorAll('[data-attdel]').forEach(b=>b.onclick=()=>{const t=byId(b.dataset.attdel);if(!t)return;if(!confirm('Delete this Arrow Tune Test?'))return;S.arrowTune=(S.arrowTune||[]).filter(x=>x.id!=t.id);if(S._attId==t.id)S._attId=null;persist();paint()});
}
function bindShoot(T){
 const back=$('#attback');if(back)back.onclick=()=>{S._attId=null;persist();setScr('home');paint()};
 app.querySelectorAll('[data-attnum]').forEach(b=>b.onclick=()=>{window._attPick=+b.dataset.attnum;paint()});
 const undo=$('#attundo');if(undo)undo.onclick=()=>{if(!T.shots.length)return;T.shots.pop();reindex(T);window._attEdit=false;persist();paint()};
 const ed=$('#attedit');if(ed)ed.onclick=()=>{window._attEdit=!window._attEdit;if(window._attEdit&&T.shots.length)window._attPick=T.shots[T.shots.length-1].arrow;paint()};
 const ov=$('#attover');if(ov)ov.onclick=()=>{setScr('overview');paint()};
 const svg=$('#attface');if(svg)bindFaceLoupe(T,svg);
}
/* Target face: the same press-and-hold magnifier loupe, crosshair, release-to-place, Z1-Z4 zoom button and
   pinch/pan as the main score-plotting face (app.js #pface). 25 Dec 2026, Nathe: "Zoom. Where is the zoom". */
function attZoom(){return window._attPZ||(window._attPZ={k:1,cx:0,cy:0})}
function bindFaceLoupe(T,f){
 const L=$('#attloupe'),W=$('#attwrap'),Z=attZoom();
 const vb=typeof faceVB=='function'?faceVB(faceFR(T)):'-1.04 -1.04 2.08 2.08';
 const B=vb.split(/[ ,]+/).map(Number),bc=[B[0]+B[2]/2,B[1]+B[3]/2];
 const LV=typeof ZLV!='undefined'?ZLV:[1,2,3,4,5],LB=typeof ZLABELS!='undefined'?ZLABELS:['Z1','Z2','Z3','Z4','Reset'],AR=typeof ZARIA!='undefined'?ZARIA:['Zoom in to 2x','Zoom in to 3x','Zoom in to 4x','Zoom in to 5x','Reset zoom'];
 const step=k=>{if(typeof zStep=='function')return zStep(k);let b=0,bd=Infinity;LV.forEach((v,i)=>{const d=Math.abs(k-v);if(d<bd){bd=d;b=i}});return b};
 const clampZ=()=>{Z.k=Math.min(LV[LV.length-1],Math.max(1,Z.k));const fr=f.getBoundingClientRect(),ar=(fr.width||1)/(fr.height||1),Ew=Math.max(B[2],B[3]*ar),Eh=Math.max(B[3],B[2]/ar);const m=Ew/2*(1-1/Z.k);Z.cx=Math.min(m,Math.max(-m,Z.cx));const my=Eh/2*(1-1/Z.k);Z.cy=Math.min(my,Math.max(-my,Z.cy));if(Z.k==1)Z.cx=Z.cy=0};
 /* the tune face is a square box, so it keeps its size when zoomed (growing its height would leave gaps above and below) */
 const applyZ=()=>{clampZ();const w=B[2]/Z.k,h=B[3]/Z.k;f.setAttribute('viewBox',`${bc[0]+Z.cx-w/2} ${bc[1]+Z.cy-h/2} ${w} ${h}`);const zc=$('#attzcycle');if(zc){const st=step(Z.k);zc.textContent=LB[st];zc.setAttribute('aria-label',AR[st]);zc.classList.toggle('on',st>0)}};
 f.style.touchAction='none';W.style.touchAction='none';W.style.overscrollBehavior='contain';let pan=null;applyZ();
 const zc=$('#attzcycle');if(zc)zc.onclick=ev=>{ev.stopPropagation();const st=step(Z.k);Z.k=LV[(st+1)%LV.length];if(Z.k==1)Z.cx=Z.cy=0;applyZ()};
 const pt=ev=>{const q=f.createSVGPoint();q.x=ev.clientX;q.y=ev.clientY;return q.matrixTransform(f.getScreenCTM().inverse())};
 const pick=Math.max(1,Math.min(T.n,window._attPick||1)),FR=faceFR(T);
 const marks=hitMarks(T.shots.map(s=>({...s})),{fade:true,colour:colOf(pick)});
 const show=ev=>{if(!L)return;const q=pt(ev);if(typeof placeLoupe=='function')placeLoupe(L,ev);else L.hidden=false;const lw=0.24/Z.k;
  const cross=`<path d="M${q.x-lw/6} ${q.y}h${lw/3}M${q.x} ${q.y-lw/6}v${lw/3}" stroke="#39ff14" stroke-width="${0.006/Z.k}"/><circle cx="${q.x}" cy="${q.y}" r="${0.012/Z.k}" fill="none" stroke="#39ff14" stroke-width="${0.004/Z.k}"/>`;
  const hi=typeof faceHi=='function'?faceHi(cross):cross;
  let sc='';try{if(typeof tapScore=='function')sc=tapScore(q,FR,FR).k}catch(e){sc=''}
  L.innerHTML=faceSVG([],'attlf',`${q.x-lw/2} ${q.y-lw/2} ${lw} ${lw}`,FR,marks+hi).replace('width="100%"','width="100%" height="100%"')+(sc!==''?`<b style="position:absolute;bottom:4px;left:0;right:0;text-align:center;font-size:13px;background:#fffc">${h(sc)}</b>`:'')};
 const P=new Map();let pin=null;
 const pinchStart=()=>{const [a,b]=[...P.values()];const q1=pt(a),q2=pt(b);pin={d:Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)||1,k:Z.k,m:{x:(q1.x+q2.x)/2,y:(q1.y+q2.y)/2}}};
 const TAP_PX=10,TAP_MS=300;let hold=null;const clrHold=()=>{if(hold){clearTimeout(hold);hold=null}};
 const plotAt=ev=>{if(L)L.hidden=true;const q=pt(ev),x=+q.x.toFixed(3),y=+q.y.toFixed(3);if(Math.hypot(x,y)>1.08)return;
  if(window._attEdit&&T.shots.length){const last=T.shots[T.shots.length-1];last.x=x;last.y=y;last.t=Date.now();last.arrow=window._attPick||last.arrow;reindex(T);window._attEdit=false}
  else{const arrow=Math.max(1,Math.min(T.n,window._attPick||1));T.shots.push({arrow,order:0,x,y,t:Date.now()});reindex(T)}
  persist();paint()};
 f.onpointerdown=ev=>{try{f.setPointerCapture(ev.pointerId)}catch(e){}P.set(ev.pointerId,ev);if(P.size>=2){clrHold();if(L)L.hidden=true;if(pan)pan.multi=true;if(P.size==2)pinchStart();return}
  pan={x0:ev.clientX,y0:ev.clientY,x:ev.clientX,y:ev.clientY,t:performance.now(),mode:null,multi:false,last:ev};
  clrHold();hold=setTimeout(()=>{hold=null;if(pan&&!pan.mode&&!pan.multi&&P.size==1){pan.mode='aim';show(pan.last)}},TAP_MS)};
 f.onpointermove=ev=>{if(!P.has(ev.pointerId))return;P.set(ev.pointerId,ev);if(pin&&P.size==2){const [a,b]=[...P.values()];Z.k=pin.k*Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)/pin.d;applyZ();
   const mx=(a.clientX+b.clientX)/2,my=(a.clientY+b.clientY)/2,q=f.createSVGPoint();q.x=mx;q.y=my;const n=q.matrixTransform(f.getScreenCTM().inverse());Z.cx+=pin.m.x-n.x;Z.cy+=pin.m.y-n.y;applyZ();return}
  if(!pan||P.size!=1)return;pan.last=ev;
  if(!pan.mode&&Math.hypot(ev.clientX-pan.x0,ev.clientY-pan.y0)>TAP_PX){clrHold();pan.mode=Z.k>1?'pan':'scroll'}
  if(pan.mode=='pan'){const dx=ev.clientX-pan.x,dy=ev.clientY-pan.y,s2=1/f.getScreenCTM().a;Z.cx-=dx*s2;Z.cy-=dy*s2;applyZ()}
  else if(pan.mode=='scroll'){scrollBy(0,pan.y-ev.clientY)}
  else if(pan.mode=='aim')show(ev);
  pan.x=ev.clientX;pan.y=ev.clientY};
 const end=ev=>{P.delete(ev.pointerId);if(pin){if(P.size<2)pin=null;if(L)L.hidden=true;return true}return false};
 f.onpointercancel=ev=>{clrHold();end(ev);if(L)L.hidden=true;if(!P.size)pan=null};
 f.onpointerup=ev=>{clrHold();const pinched=end(ev);if(P.size)return;const g=pan;pan=null;if(L)L.hidden=true;if(pinched||!g||g.multi)return;
  if(g.mode=='aim')return plotAt(ev);
  if(!g.mode&&performance.now()-g.t<TAP_MS&&Math.hypot(ev.clientX-g.x0,ev.clientY-g.y0)<TAP_PX)plotAt(ev)};
}
function bindOverview(T){
 const back=$('#attback');if(back)back.onclick=()=>{S._attId=null;persist();setScr('home');paint()};
 const more=$('#attshootmore');if(more)more.onclick=()=>{setScr('shoot');paint()};
 const sh=$('#attshare');if(sh)sh.onclick=()=>shareGrid(T);
 app.querySelectorAll('[data-attarrow]').forEach(b=>b.onclick=()=>{window._attArrow=+b.dataset.attarrow;setScr('arrow');paint()});
}
function bindArrow(){
 const back=$('#attback');if(back)back.onclick=()=>{setScr('overview');paint()};
}

const VIEW='lab_arrowtune';
/* back target of the setup screen: Tune helper when opened from there, else the Tools list */
function homeBack(){return window._attFrom=='lab_tune'?'lab_tune':'tools'}
function homeBackLbl(){return window._attFrom=='lab_tune'?'Tune helper':'Tools'}

function paint(){
 if(typeof view!='undefined'&&view!=VIEW)return;
 const T=curT();
 if(scr()=='shoot'&&T){app.innerHTML=shootHtml(T);bindShoot(T);scrollTo(0,0);return}
 if(scr()=='overview'&&T){app.innerHTML=overviewHtml(T);bindOverview(T);scrollTo(0,0);return}
 if(scr()=='arrow'&&T){app.innerHTML=arrowHtml(T,window._attArrow||1);bindArrow();scrollTo(0,0);return}
 /* setup sits on its own card, with past tests under it */
 app.innerHTML=`${backBar('Arrow Tune Test',null,homeBackLbl())}<div class="card" id="attcard">${homeHtml()}</div>`;
 const past=$('#attpast');if(past)app.insertAdjacentElement('beforeend',past);
 const card=$('#attcard');bindHome(card);if(past)bindHome(past);
 const back=$('#attback');if(back)back.onclick=()=>nav(homeBack());
 scrollTo(0,0);
}

const _nav=nav;
nav=function(v){
 if(v!=VIEW){window._attScr=window._attScr=='shoot'||window._attScr=='overview'||window._attScr=='arrow'?window._attScr:'home'}
 if(v=='lab_tune')window._attFrom='lab_tune';
 else if(v=='tools')window._attFrom='tools';
 /* old Score-tab mode: Arrow Tune Test is no longer a Score choice */
 return _nav.apply(this,arguments)};

E.lab_arrowtune=function(){paint()};
try{LABSEC.lab_arrowtune='tools'}catch(e){}

/* Tools list: Arrow Tune Test sits right under Tune helper */
if(E.tools){const _tools=E.tools;E.tools=function(){const o=_tools.apply(this,arguments);
 try{const menu=app.querySelector('.labmenu'),tune=menu&&menu.querySelector('[data-go="lab_tune"]');
  if(menu&&tune&&!menu.querySelector('[data-go="lab_arrowtune"]')){
   tune.insertAdjacentHTML('afterend',`<button class="labrow" data-go="lab_arrowtune" id="toolarrowtune"><span class="i" aria-hidden="true">🔢</span><span><b>Arrow Tune Test</b><small>Track each numbered arrow on the target and compare groups</small></span><span class="go" aria-hidden="true">›</span></button>`);
   const b=menu.querySelector('[data-go="lab_arrowtune"]');b.onclick=()=>{window._attFrom='tools';nav('lab_arrowtune')};
  }}catch(e){console.error(e)}
 return o};}

/* Tune helper: Arrow Tune Test button beside Arrow optimizer and Calculators.
   tune.js loads after this file, so hook it once every script has loaded. */
function hookTune(){if(E.lab_tune&&!E.lab_tune._attHook){const _tune=E.lab_tune;E.lab_tune=function(){const o=_tune.apply(this,arguments);
 try{const opt=$('#tnopt');if(opt&&!$('#tnatt')){opt.insertAdjacentHTML('beforebegin','<button type="button" class="btn ghost" id="tnatt">Arrow Tune Test</button>');
  $('#tnatt').onclick=()=>{window._attFrom='lab_tune';nav('lab_arrowtune')}}}
 catch(e){console.error(e)}
 return o};E.lab_tune._attHook=1}}
if(document.readyState=='loading')document.addEventListener('DOMContentLoaded',hookTune);else hookTune();
})();

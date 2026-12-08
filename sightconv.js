/* Sight marks: real Metres / Yards conversion + Paste marks + one-tap import link
   (8 Dec 2026, Nathe t1420u "switching ... to yards ... it's not gonna be five yards", t1421u "switch my setting to match these").
   Stored marks are the SOURCE and are never rewritten by switching units. Each set remembers:
     srcUnit  - the unit its stored marks were entered in (set on the first switch or by an import; before that = the unit shown)
     viewUnit - the unit the table, print card and estimate show.
   Same unit: the stored marks exactly, editable. Other unit: whole distances in the view unit, Vertical and Actual worked out
   from the stored marks by real distance (1 yd = 0.9144 m), straight line between neighbouring stored marks, never past the
   shortest or longest stored mark. Those rows are read-only and shown lighter. Switching back shows the stored marks exactly. */
const YD_M=0.9144;
function unitRec(b,a,make){if(!a||a.id==AS1)return b;if(make)return setRec(a);return (S.arrowSets||[]).find(x=>x.id==a.id&&x.archer==(a.archer||S.profile))||a}
function viewUnit(b,a){const r=unitRec(b,a);if(r&&(r.viewUnit=='m'||r.viewUnit=='yd'))return r.viewUnit;return markUnit(b,a)}
function srcUnit(b,a){const r=unitRec(b,a);if(r&&(r.srcUnit=='m'||r.srcUnit=='yd'))return r.srcUnit;return viewUnit(b,a)}
function writeSrcUnit(b,a,u){const r=unitRec(b,a,1);if(r)r.srcUnit=u=='yd'?'yd':'m'}
function writeViewUnit(b,a,u){u=u=='yd'?'yd':'m';const r=unitRec(b,a,1);if(r)r.viewUnit=u;writeMarkUnit(b,a,u)}
function isConverted(b,a){return !!b&&srcUnit(b,a)!=viewUnit(b,a)}
const toM=(n,u)=>u=='yd'?n*YD_M:n;
const numOf=v=>{const x=parseFloat(String(v??'').replace(',','.'));return isFinite(x)?x:NaN};
const dpOf=s=>{const m=String(s??'').trim().split('.');return m[1]?m[1].length:0};
/* Marks that belong to unit su. If no stored mark is labelled su (an old set switched to Yards whose keys still say m),
   the stored marks are taken to be in su, as the old button showed them. */
function unitOnly(M0,su){const ks=Object.keys(M0||{});const has=ks.some(d=>{const p=parseDist(d);return p&&(p.u||su)==su&&markHas(M0[d])});
 if(!has)return M0||{};const M={};for(const d of ks){const p=parseDist(d);if(p&&p.u&&p.u!=su)continue;M[d]=M0[d]}return M}
function storedOnly(b,a){return unitOnly(peekMarks(b,a)||{},srcUnit(b,a))}
/* stored points in real metres for one field: 'v', 'act', or 'used' (Actual if typed, else Vertical) */
function srcPoints(b,a,field){const M=storedOnly(b,a),su=srcUnit(b,a),P=[];
 for(const d of Object.keys(M)){const p=parseDist(d);if(!p)continue;const m=M[d]||{};
  const raw=field=='used'?markVal(m):String(m[field]||'').trim();const v=numOf(raw);if(!isFinite(v))continue;
  P.push({x:toM(p.n,su),v,t:String(raw).trim(),key:d})}
 P.sort((p,q)=>p.x-q.x);const out=[];for(const p of P){if(out.length&&Math.abs(out[out.length-1].x-p.x)<1e-9)continue;out.push(p)}return out}
/* mark at a real distance x (metres): exact stored text on a stored point, straight line between neighbours, null outside */
function interpAt(P,x){if(!P.length||!isFinite(x))return null;const eps=1e-7;
 if(x<P[0].x-eps||x>P[P.length-1].x+eps)return null;
 for(const p of P)if(Math.abs(p.x-x)<eps)return p.t;
 for(let i=0;i<P.length-1;i++){const A=P[i],B=P[i+1];if(x>A.x&&x<B.x){const t=(x-A.x)/(B.x-A.x),v=A.v+t*(B.v-A.v);const dp=Math.max(2,Math.min(dpOf(A.t),dpOf(B.t)));return v.toFixed(dp)}}
 return null}
/* value of one field at a distance label, worked out from the stored marks; '' outside the stored range */
function convField(b,a,dist,field){const p=parseDist(dist);if(!p)return '';return interpAt(srcPoints(b,a,field),toM(p.n,p.u||viewUnit(b,a)))||''}
/* whole-unit distances in unit u inside the stored range */
function convDists(b,a,u){const P=[...srcPoints(b,a,'v'),...srcPoints(b,a,'act')];if(!P.length)return[];
 const lo=Math.min(...P.map(p=>p.x)),hi=Math.max(...P.map(p=>p.x));const f=u=='yd'?1/YD_M:1;
 const s=Math.ceil(lo*f-1e-7),e=Math.floor(hi*f+1e-7),out=[];for(let n=s;n<=e;n++)if(n>0)out.push(distKey(n,u));return out}
/* rows of the source table, labelled in the source unit (display only; storage untouched) */
function sourceRows(b,a){const su=srcUnit(b,a),M0=peekMarks(b,a)||{},M=unitOnly(M0,su),base=su=='yd'?SIGHT_DISTS_YD:SIGHT_DISTS;
 const src=[...base,...(b.extra||[]),...Object.keys(M0).filter(d=>markHas(M0[d]))];
 const all=[...new Set(src.map(d=>asUnit(d,su)))].sort((x,y)=>parseFloat(x)-parseFloat(y)||x.localeCompare(y));
 return all.map(d=>{const m=markAt(M,d,su)||{};return{d,v:String(m.v||''),act:String(m.act||''),conv:false}})}
/* rows for the table: [{d, v, act, conv}] in the view unit */
function gearRows(b,a){if(!b)return[];const vu=viewUnit(b,a);
 if(!isConverted(b,a))return sourceRows(b,a);
 return convDists(b,a,vu).map(d=>({d,v:convField(b,a,d,'v'),act:convField(b,a,d,'act'),conv:true}))}
function switchUnits(b,a,u){u=u=='yd'?'yd':'m';const cur=viewUnit(b,a);if(cur==u)return;
 const r=unitRec(b,a,1);if(r&&!(r.srcUnit=='m'||r.srcUnit=='yd'))r.srcUnit=cur;writeViewUnit(b,a,u)}
const srcName=(b,a)=>srcUnit(b,a)=='yd'?'yard':'metre';
const unitWord=u=>u=='yd'?'yards':'metres';
function unitNote(b,a){const vu=viewUnit(b,a),su=srcUnit(b,a);
 if(vu==su)return `This set is in ${unitWord(vu)}. Switching to ${vu=='yd'?'Metres':'Yards'} converts each distance properly (1 yard = 0.9144 m) and works out the sight mark for each ${vu=='yd'?'metre':'yard'} from your saved marks. Your saved marks are not changed.`;
 return `Showing ${unitWord(vu)}, worked out from your ${srcName(b,a)} marks (1 yard = 0.9144 m) and shown lighter. Nothing is shown past your shortest or longest mark. Tap ${su=='yd'?'Yards':'Metres'} to see and edit your own marks.`}
/* scoring hint: the end's real distance. Same unit as the stored marks: the stored mark (Actual wins). Other unit: worked out
   by real distance, '' past the stored range. */
function sightForConv(dist){const b=curBow();if(!b||!dist)return'';const a=curSet();const p=parseDist(dist);const su=srcUnit(b,a);
 if(p&&(p.u||su)!=su)return interpAt(srcPoints(b,a,'used'),toM(p.n,p.u))||'';
 return markVal(markAt(storedOnly(b,a),dist,su))}
Object.assign(window,{YD_M,unitRec,viewUnit,srcUnit,writeSrcUnit,writeViewUnit,isConverted,unitOnly,storedOnly,srcPoints,interpAt,convField,convDists,sourceRows,gearRows,switchUnits,srcName,unitNote,sightForConv});
if(!document.getElementById('smconvstyle'))document.head.insertAdjacentHTML('beforeend','<style id="smconvstyle">.smk.smconv{color:var(--muted);font-style:italic;background:transparent}.smconvrow th{color:var(--muted)}</style>');

/* ---- gear table: rows follow the view unit ---- */
(function(){const _rg=window.renderGear;if(typeof _rg!='function')return;
window.renderGear=renderGear=function(){_rg();const el=document.getElementById('gearcard');const b=typeof curBow=='function'&&curBow();if(!el||!b)return;const a=curSet();
 const vu=viewUnit(b,a),conv=isConverted(b,a);
 const bm=el.querySelector('#smunitm'),by=el.querySelector('#smunityd');
 for(const [btn,u] of [[bm,'m'],[by,'yd']]){if(!btn)continue;const on=vu==u;btn.classList.toggle('ghost',!on);btn.setAttribute('aria-pressed',String(on));
  btn.style.background=on?'var(--blue)':'';btn.style.borderColor=on?'var(--blue)':'';btn.style.color=on?'#fff':'';
  btn.onclick=()=>{if(viewUnit(b,a)==u)return;switchUnits(b,a,u);save();gearRedraw()}}
 const note=el.querySelector('#smunitnote');if(note)note.textContent=unitNote(b,a);
 const tb=el.querySelector('.smwrap tbody');if(!tb)return;const GR=gearRows(b,a);
 tb.innerHTML=GR.map(r=>{const d=r.d;return`<tr${r.conv?' class="smconvrow"':''}><th scope="row" style="text-align:left;font-size:18px">${esc(d)}</th>${[['v','vertical mark'],['act','actual mark, what worked']].map(([k,lab])=>`<td style="padding:4px"><input class="smk${r.conv?' smconv':''}" data-d="${esc(d)}" data-k="${k}" value="${esc(r[k]||'')}" inputmode="decimal" aria-label="${esc(d)} ${lab}${r.conv&&r[k]?', worked out from your '+srcName(b,a)+' marks':''}" placeholder="–"${r.conv?' readonly tabindex="-1"':''} style="width:100%;min-height:48px;font-size:18px;text-align:center"></td>`).join('')}</tr>`}).join('');
 const wrap=el.querySelector('.smwrap');
 if(GR.length>14){wrap.style.cssText='max-height:62vh;overflow-y:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:10px;margin-top:10px';wrap.querySelector('table').style.marginTop='0'}
 else{wrap.style.cssText='';wrap.querySelector('table').style.marginTop='10px'}
 if(conv&&!el.querySelector('#smconvlegend'))wrap.insertAdjacentHTML('afterend',`<p class="small muted" id="smconvlegend" style="margin:4px 0 0"><i>Lighter italic</i> = worked out from your ${srcName(b,a)} marks.</p>`);
 /* typing in a converted row never saves */
 if(conv)tb.querySelectorAll('.smk').forEach(i=>{i.onchange=null});
 const nd=el.querySelector('#ndist');if(nd){const row=nd.closest('.row');row.style.display=conv?'none':''}
 let ce=el.querySelector('#smconvedit');if(conv&&!ce&&nd)nd.closest('.row').insertAdjacentHTML('afterend',`<p class="small muted" id="smconvedit" style="margin:6px 0 0">To add or change marks, switch back to ${srcUnit(b,a)=='yd'?'Yards':'Metres'}.</p>`);
 if(!conv&&ce)ce.remove();
 const sc=[...el.querySelectorAll('p.small.muted')].find(p=>/distances\. Scroll the list\./.test(p.textContent));
 if(sc){if(GR.length>14)sc.textContent=`${GR.length} distances. Scroll the list.`;else sc.remove()}
 else if(GR.length>14)wrap.insertAdjacentHTML('afterend',`<p class="small muted" style="margin:4px 0 0">${GR.length} distances. Scroll the list.</p>`);
 /* estimate placeholders (est.) use the same rows */
 if(!conv)tb.querySelectorAll('.smk').forEach(i=>{const d=i.dataset.d,k=i.dataset.k;if(!d)return;
  i.onchange=()=>{const MM=marksOf(b,a),su=srcUnit(b,a);let key=d;if(!MM[d]){const p=parseDist(d);const other=p?distKey(p.n,su=='yd'?'m':'yd'):null;if(other&&MM[other]&&markHas(MM[other]))key=other}
   const m=MM[key]=MM[key]||{},old=m[k]||'',nv=i.value.trim();if(old==nv)return;m[k]=nv;
   S.setup=S.setup||[];S.setup.push({id:'sm'+Date.now(),archer:S.profile,date:today(),cat:'Sight',change:`${a.id!=AS1?a.name+', ':''}${d}${k=='act'?' actual':k=='h'?' horizontal':''}: ${old||'none'} to ${nv||'cleared'}`,reason:'',noticed:'',bow:b.name,...(a.id!=AS1?{arrows:a.name}:{})});save();
   i.style.outline='3px solid '+(CB()?'#5ab0ff':'#16a34a');setTimeout(()=>i.style.outline='',800)}});
}})();

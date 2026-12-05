/* ONE set of scoring screens for every round type (Nathe t1394u, 5 Dec 2026: "Why are you building every score system different.
   We fix one, get it perfect, then when you make another one you mess it all up again.")
   Every scorecard (IFAA, ABA group card, Casual, League, Lingkana, Just me) builds these screens from the functions below.
   A round that differs (targets or ends, units and days, an X column, a pad with other keys) passes CONFIG. It does not get its own layout.
   Totals table ... stTot       Score Sheet block ... stOneSheet     Score End screen ... stEndScreen (+ stEndChips, stKeys)
   Archer chips ... stChips     Header ... stHead     Next button ... stNext     Zone / X pad ... stPad
   tools/shared_layout_test.py fails if a round file builds its own totals table, sheet block or end screen again. */
(function(){
const esc=t=>String(t??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

/* ---- Totals table. cols: [{h:'Day',sm:'/560'}...]; the name column is first (or o.nm). rows: [{nm, cells:[html...], lead, attr}] ----
   The name stays on ONE line (ellipsis if it is too long, full name on tap-and-hold), numbers are right-aligned and never wrap.
   An X column is only passed in by a round that has X's. */
function stTot(o){
  const ni=o.nm||0;
  const th=o.cols.map((c,i)=>`<th${i===ni?' class="st-nm"':''}>${c.h}${c.sm?`<small>${c.sm}</small>`:''}</th>`).join('');
  const tr=o.rows.map(r=>`<tr${r.attr||''}${r.lead?' class="lead"':''}>${r.cells.map((c,i)=>i===ni?`<td class="st-nm" title="${esc(r.title||r.nm)}">${r.nmHtml!=null?r.nmHtml:esc(r.nm)}</td>`:`<td>${c}</td>`).join('')}</tr>`).join('');
  return`<div class="st-tot-wrap"><table class="st-tot"${o.id?` id="${o.id}"`:''}><thead><tr>${th}</tr></thead><tbody>${tr}</tbody></table></div>`;
}

/* ---- One archer's Score Sheet block: # | Scores | End (or Tgt) | Prog, tap an arrow to fix it ----
   o: {sidAttr,id,name,you,band,unit,ends,esOf(i),fixAttr,colFn,styleFn,half,NE,sum,head}
   ends may hold a partly shot end; esOf returns null for an end with no total yet (shown as '-'). */
function stSheetTable(o){
  const E=o.ends||[],half=o.half||0,col=o.colFn||(()=>''),sty=o.styleFn||(()=>'');
  const rows=E.map((z,i)=>{
    const es=o.esOf(i);
    const start=typeof halfRunStart==='function'?halfRunStart(i,half):0;
    let run=0;for(let k=start;k<=i;k++)run+=(o.esOf(k)||0);
    return`<tr><td>${o.numFn?o.numFn(i):i+1}</td><td>${o.plain?esc((z||[]).join(' ')):z.map((a,j)=>{const s=sty(a,i,j);return`<span class="adb ${col(a)}"${s?` style="${s}"`:''} role="button" tabindex="0" ${o.fixAttr}="${o.fixVal?o.fixVal(i,j):esc(o.id)+','+i+','+j}" aria-label="fix ${esc(o.unit||'End').toLowerCase()} ${i+1} arrow ${esc(a)}">${esc(a)}</span>`}).join('')}</td><td>${es==null?'-':es}</td><td>${run}</td></tr>`}).join('');
  let halves='';
  if(half&&E.length){
    const nH=Math.ceil((o.NE||E.length)/half),subs=[];
    for(let h=0;h<nH;h++){const seg=E.slice(h*half,(h+1)*half);if(!seg.length)break;subs.push(seg.reduce((t,_,k)=>t+(o.esOf(h*half+k)||0),0))}
    if(subs.length>1||(subs.length===1&&E.length>=half))halves=`<div class="ad-sum small">${subs.map((v,i)=>`Round ${i+1} score: <b>${v}</b>`).join(' &nbsp; ')}${subs.length>1?` &nbsp; Total: <b>${subs.reduce((a,b)=>a+b,0)}</b>`:''}</div>`;
  }
  return`<table class="ad-tab"><thead><tr><th>#</th><th>Scores${o.head||''}</th><th>${esc(o.unit||'End')}</th><th>Prog</th></tr></thead><tbody>${rows||`<tr><td colspan="4">${o.empty||'No scores yet.'}</td></tr>`}</tbody></table>${halves}`;
}
function stOneSheet(o){
  return`<div class="ad-sheet" ${o.sidAttr}="${esc(o.id)}"><div class="ad-name">${esc(o.name)}${o.you?' (you)':''}</div><div class="ad-band">${o.band}</div>
    ${stSheetTable(o)}
    <div class="ad-sum">${o.sum}</div></div>`;
}

/* ---- Score End screen pieces: the arrows of this end, the key pad, and the whole screen ---- */
function stEndChips(o){
  const n=o.ape,cur=o.cur||[],col=o.colFn||(()=>'');
  return Array.from({length:n},(_,j)=>cur[j]!=null?`<span class="adb ${col(cur[j])}" role="button" tabindex="0" ${o.chipAttr(j)} aria-label="fix arrow ${esc(cur[j])}"${o.fxJ===j?' style="outline:3px solid #3b82f6;outline-offset:2px"':''}>${esc(cur[j])}</span>`:'<span class="adb adb-empty"></span>').join('');
}
function stKeys(o){
  const k=o.keys,col=o.colFn||(()=>'');
  return`<div class="ad-pad lc-pad" style="--cols:${o.cols||(k.length>8?Math.ceil(k.length/2):k.length)}${o.mt?';margin-top:'+o.mt+'px':''}">${k.map(x=>`<button type="button" class="${col(x)}" ${o.attr}="${esc(x)}" aria-label="score ${esc(x)}" ${o.off?'disabled':''}>${o.labFn?o.labFn(x):esc(x)}</button>`).join('')}</div>`;
}
/* o: {id,titlePre,name,nameTitle,you,line2,endTot,prog,endId,progId,chips,undoId,undoOff,extra,hintId,hint,pad,backId,nextId,nextOff} */
function stEndScreen(o){
  return`<div class="ad" id="${o.id}">
    <div class="ad-title">${o.titlePre||''}Score End</div>
    <div class="ad-head"><div class="ad-left">
      <div class="ad-box ad-line"${o.nameTitle?` title="${esc(o.nameTitle)}"`:''}><b>${esc(o.name)}</b>${o.you?' (you)':''}</div>
      <div class="ad-box ad-line">${o.line2}</div>
    </div>
    <div class="ad-right"><div class="ad-num"><span>End</span><b${o.endId?` id="${o.endId}"`:''}>${o.endTot}</b></div><div class="ad-num"><span>Prog</span><b${o.progId?` id="${o.progId}"`:''}>${o.prog}</b></div></div></div>
    <div class="ad-chips" aria-label="Arrows this end">${o.chips}
      <button class="ad-small" id="${o.undoId}" ${o.undoOff?'disabled':''}>↶ Undo</button>
      ${o.extra||''}
    </div>
    ${o.hint!=null?`<p class="small muted" id="${o.hintId}" style="margin:2px 12px">${o.hint}</p>`:''}
    ${o.pad||''}
    <div class="ad-foot"><button class="ad-back" id="${o.backId}">‹ Back</button><button class="ad-go" id="${o.nextId}" ${o.nextOff?'disabled':''}>Next ›</button></div>
  </div>`;
}

/* ---- Group-card parts shared by IFAA and the ABA group card ---- */
/* chips: [{label, sub, on, attr}]  (attr is the whole data attribute, e.g. data-ifaaa="1") */
function stChips(o){
  return`<div class="row st-chips ${o.cls||''}" style="gap:6px;flex-wrap:wrap;justify-content:flex-start;margin:6px 0 8px">${o.chips.map(c=>`<button class="lc-chip st-chip ${o.chipCls||''}${c.on?' on':''}" ${c.attr} aria-pressed="${!!c.on}">${esc(c.label)} <span class="small">${c.sub}</span></button>`).join('')}</div>`;
}
function stHead(o){
  return`<div class="row" style="justify-content:space-between;align-items:center"><b style="font-size:20px" id="${o.id}">${esc(o.name)}</b><div style="text-align:right"><span class="small muted">Day total</span> <b style="font-size:24px;color:var(--gold)"${o.totId?` id="${o.totId}"`:''}>${o.total}</b>${o.max!=null?`<span class="small muted"> / ${o.max}${o.xs?` · ${o.xs}X`:''}</span>`:''}</div></div>`;
}
function stNext(o){
  return`<button class="btn full" id="${o.id}" style="margin-top:8px;min-height:56px;font-size:18px">${o.label} <span aria-hidden="true">&rsaquo;</span></button>`;
}
/* pad: keys [{k, html, bg, fg, attr}] */
function stPad(o){
  return`<div class="aba-pad ${o.cls||''}" style="display:grid;grid-template-columns:repeat(${o.cols||o.keys.length},1fr);gap:6px">${o.keys.map(x=>`<button${x.type===false?'':' type="button"'} class="aba-z" ${x.attr} style="min-height:${o.h||60}px;font-size:${x.fs||o.fs||22}px;font-weight:800;border-radius:12px;border:0;background:${x.bg};color:${x.fg}" ${x.off?'disabled':''}>${x.html}</button>`).join('')}</div>`;
}
window.stTot=stTot;window.stSheetTable=stSheetTable;window.stOneSheet=stOneSheet;window.stEndChips=stEndChips;window.stKeys=stKeys;window.stEndScreen=stEndScreen;window.stChips=stChips;window.stHead=stHead;window.stNext=stNext;window.stPad=stPad;
window.ST_SHARED=['stTot','stSheetTable','stOneSheet','stEndScreen','stEndChips','stKeys','stChips','stHead','stNext','stPad'];
})();

/* Shareable IFAA score sheet (Nathe t1407u, 6 Dec 2026): one PNG per archer, drawn the same way as the ABA 3D share sheet (share.js drawABA):
   dark background, gold 'ScoreTool' and grey 'Score sheet' on top, a full-width gold band, name and date, bordered columns of targets,
   each target = number, arrows, the target score in large gold (white when not the maximum), running total at the right, a gold column
   total, then unit totals and the ROUND TOTAL in large gold. Additive: it only reads the saved card, writes nothing, changes no score.
   It shares through the same shareCanvas() as every other sheet (native share with the PNG, or a download). Name goes through shareWho()
   so an under-16 who matches a tester shows by nickname only, exactly like the ABA sheet. No purple. */
(function(){
const BG='#0b111b',PANEL='#121a27',LINE='#2b3a52',INK='#f1f5f9',MUT='#9aa7ba',GOLD='#ffc629',BLUE='#3b82f6',BLK='#111111';
const W=1080,PAD=40,GAP=12,ROWH=54;
function txt(g,t,x,y,o){o=o||{};g.font=`${o.w||400} ${o.s||28}px system-ui,-apple-system,Segoe UI,Roboto,sans-serif`;g.fillStyle=o.c||INK;g.textAlign=o.a||'left';g.textBaseline='middle';g.fillText(String(t),x,y)}
function box(g,x,y,w,h,f,st){if(f){g.fillStyle=f;g.fillRect(x,y,w,h)}if(st){g.strokeStyle=st;g.lineWidth=2;g.strokeRect(x+1,y+1,w-2,h-2)}}
const RD=r=>(window.ROUNDS&&ROUNDS[r])||(window.IFAA_ROUNDS&&IFAA_ROUNDS[r]);
/* most a target can score: first-hit rounds start at the top of the table, otherwise arrows x the best key (X counts 5) */
function tgtMax(R){if(R.first)return R.first[0][0];const ks=(R.keys||['5','4','3','M']).filter(k=>k!='M').map(k=>ifaaPts(k));return(R.ape||4)*Math.max(...ks)}
/* 7 targets to a column on a 14-target unit (4 columns for a 28-target round, like ABA's 4), otherwise one column a unit */
const blockOf=R=>{const u=R.unit||14;return u==14?7:u};
function lay(R){const u=R.unit||14,b=blockOf(R),cols=[];for(let a=0;a<R.ends;a+=b)cols.push({from:a,to:Math.min(a+b,R.ends,Math.floor(a/u)*u+u)-1,unit:Math.floor(a/u)});return cols}
function ifaaSheetCanvas(d,x){
 const R=RD(d.round)||{ends:28,ape:4,unit:14,max:560},ends=x.ends||[],run=ifaaRun(ends,R),max=tgtMax(R),word=R.word||'Target',xs=!!R.xs;
 const cols=lay(R).filter(c=>c.from<R.ends),n=Math.min(4,cols.length),cw=(W-2*PAD-GAP*(n-1))/n,rowsOf=[];for(let i=0;i<cols.length;i+=4)rowsOf.push(cols.slice(i,i+4));
 const rowHt=r=>60+ROWH*(Math.max(...r.map(c=>c.to-c.from+1))+1)+24,units=[...new Set(cols.map(c=>c.unit))];
 const H=256+rowsOf.reduce((t,r)=>t+rowHt(r),0)+16+64*(units.length+(xs?1:0))+80,cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d');box(g,0,0,W,H,BG);
 const name=window.shareWho?shareWho({pg:1,abaHead:{name:x.nm}}):x.nm,short=String(d.round).replace(/^IFAA /,''),done=run.n,left=R.ends-done;
 const band='IFAA · '+short,meta=[x.style?x.style:'',x.age&&x.age!='Adult'?x.age:'','Max '+R.max,left>0?done+' of '+R.ends+' '+word.toLowerCase()+'s scored':'','Template only, not an official scorecard'].filter(Boolean).join(' · ');
 box(g,0,0,W,84,BG);txt(g,'ScoreTool',PAD,46,{s:30,w:800,c:GOLD});txt(g,'Score sheet',W-PAD,46,{s:26,c:MUT,a:'right'});
 box(g,PAD,84,W-2*PAD,64,GOLD);txt(g,band.length>58?band.slice(0,56)+'…':band,PAD+20,116,{s:28,w:800,c:BLK});
 txt(g,name,PAD,184,{s:34,w:800});txt(g,d.date||'',W-PAD,184,{s:28,c:MUT,a:'right'});txt(g,meta,PAD,226,{s:24,c:MUT});
 let y=256;const unitRun={};
 /* running total restarts each unit; counted only for finished targets, same as ifaaRun */
 rowsOf.forEach(r=>{r.forEach((c,ci)=>{const xx=PAD+ci*(cw+GAP),nn=c.to-c.from+1;box(g,xx,y,cw,60,PANEL,LINE);
   txt(g,(R.ends>R.unit?'Unit '+(c.unit+1)+' · ':'')+(n>2?'':word+'s ')+(c.from+1)+'-'+(c.to+1),xx+cw/2,y+30,{s:n>2?20:24,w:800,a:'center'});
   let sub=0,subX=0;
   for(let j=0;j<nn;j++){const t=c.from+j,yy=y+60+j*ROWH,e=ends[t]||[],tt=run.tgt(t);box(g,xx,yy,cw,ROWH,null,LINE);txt(g,t+1,xx+12,yy+ROWH/2,{s:n>2?18:20,c:MUT});
    if(tt!=null){unitRun[c.unit]=(unitRun[c.unit]||0)+tt;sub+=tt;subX+=run.xt(t)}
    if(R.ape>1&&e.length){let ax=xx+(n>2?60:90);const sz=n>2?18:22,step=n>2?19:(R.ape>4?30:34);(window.ifaaShowArrows?ifaaShowArrows(e):e).forEach(a=>{txt(g,a,ax,yy+ROWH/2+1,{s:sz,w:a=='X'?800:600,c:a=='X'?BLUE:MUT,a:'center'});ax+=step})}
    if(tt!=null){txt(g,tt,xx+cw*(n>2?0.66:0.62),yy+ROWH/2,{s:28,w:800,a:'center',c:tt>=max?GOLD:tt?INK:MUT});txt(g,unitRun[c.unit],xx+cw-14,yy+ROWH/2,{s:22,c:MUT,a:'right'})}}
   const ys=y+60+nn*ROWH;box(g,xx,ys,cw,ROWH,PANEL,LINE);txt(g,(c.from+1)+'-'+(c.to+1),xx+14,ys+ROWH/2,{s:20,c:MUT});txt(g,sub,xx+cw-14,ys+ROWH/2,{s:28,w:800,a:'right',c:GOLD});c.sub=sub});
  y+=rowHt(r)});
 y+=16;units.forEach(u=>{const parts=cols.filter(c=>c.unit==u).map(c=>c.sub);txt(g,(R.ends>R.unit?'Unit '+(u+1):'Round')+' · Total ('+parts.join(' + ')+')',PAD,y+30,{s:28});txt(g,parts.reduce((a,b)=>a+b,0),W-PAD,y+30,{s:32,w:800,a:'right'});y+=64});
 if(xs){txt(g,'X count (X scores 5, used to break ties)',PAD,y+30,{s:28});txt(g,run.xday,W-PAD,y+30,{s:32,w:800,a:'right',c:BLUE});y+=64}
 box(g,PAD,y,W-2*PAD,2,LINE);txt(g,'ROUND TOTAL',PAD,y+40,{s:34,w:800});txt(g,run.day,W-PAD,y+40,{s:44,w:800,a:'right',c:GOLD});return cv}
const slug=t=>String(t||'').replace(/[^A-Za-z0-9]+/g,'-').replace(/^-+|-+$/g,'');
async function ifaaShareSheet(d,x){const nm=window.shareWho?shareWho({pg:1,abaHead:{name:x.nm}}):x.nm,run=ifaaRun(x.ends,RD(d.round));
 return shareCanvas(ifaaSheetCanvas(d,x),('scoretool-'+(d.date||'')+'-'+slug(nm)+'-'+slug(d.round)).slice(0,80)+'.png','Score sheet · '+nm,nm+' · '+d.round+' · '+run.day+(RD(d.round).xs?' · '+run.xday+'X':''))}
window.ifaaSheetCanvas=ifaaSheetCanvas;window.ifaaShareSheet=ifaaShareSheet;
})();

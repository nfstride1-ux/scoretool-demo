/* Back straight into scoring (Nathe t1397u, 5 Dec 2026): leave an IFAA or ABA group card mid-scoring (another tab, My archery > Sight marks,
   app closed) and tap Score or Clubs: you land on the scoring screen at the same archer, target and arrow, not the Score Sheet, not target 1.
   Only a UI marker is stored (own localStorage key, never inside S, never synced, holds no scores). The position itself is the card's own
   saved record (archer, target, stay-until-Next hold), unchanged. The card's own Back button means "I'm done here": it clears the marker. */
(function(){
const KEY='scoretool.rs.back.v1',MAX=12*36e5;
let busy=false;
const get=()=>{try{const o=JSON.parse(localStorage.getItem(KEY)||'null');return o&&o.id&&Date.now()-(o.t||0)<MAX?o:null}catch(e){return null}};
const put=o=>{try{o?localStorage.setItem(KEY,JSON.stringify(o)):localStorage.removeItem(KEY)}catch(e){}};
const note=(kind,id)=>put({kind,id:String(id),t:Date.now()});
const clear=()=>put(null);
const alive=o=>{try{
  if(o.kind==='ifaa'){const d=(window.ifaaEv().days||[]).find(y=>y.id==o.id);return !!(d&&!window.ifaaAllDone(d))}
  if(o.kind==='pg'){const d=(window.pgEv().days||[]).find(y=>y.id==o.id);return !!(d&&!window.pgAllDone(d))}
}catch(e){}return false};
function open(o){busy=true;try{
  const hub=typeof(window.EXTRA_VIEWS||{}).lab_group==='function'?'lab_group':'score';
  nav(hub);(o.kind==='ifaa'?window.ifaaView:window.pgView)(o.id);scrollTo(0,0);
}finally{busy=false}}
document.addEventListener('click',ev=>{
  const t=ev.target&&ev.target.closest?ev.target:null;if(!t)return;
  if(t.closest('#ifaabk,#pgbk')){clear();return}
  const b=t.closest('#tabs button');if(!b||busy)return;
  const v=b.dataset.v;if(v!=='score'&&v!=='clubs')return;
  setTimeout(()=>{const o=get();if(o&&alive(o))open(o)},0);
},false);
window.stBack={note,clear,get};
})();

/* League templates: the start/edit form (1 Dec 2026, Nathe t1281u "matches lingkana but gives people the option to change the
   rules, the targets, the cost to enter, the banners"; t1282u a dropdown of formats). The engine is league.js (lg.tpl).
   Lingkana itself is not touched: its own code, data and passcode stay as they are. */
(function(){
const E=t=>String(t??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const F=()=>window.LGT_F||{};
const iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
const addD=(s,n)=>{const d=new Date(s+'T12:00:00');d.setDate(d.getDate()+n);return iso(d)};
const nextWd=()=>{const d=new Date();d.setDate(d.getDate()+((3-d.getDay()+7)%7||7));return iso(d)};
function defRules(t){const su=+t.su||0;return['Shoot one round each night. Your nights add up on the league table. Ties split on X count.',
 'Score on your own phone, or the host puts your group on one phone. One phone scores an archer\'s night.',
 'A missed night scores nothing for that night.',
 su>=2?`After the last night the top ${su} go to the shoot-up: a ladder final, 3 ends of 3, X = 10. Ties: 1 arrow each, closest to the middle wins (host picks).`:'',
 t.fee?`Entry: ${t.fee}. The host ticks who has paid each night.`:''].filter(Boolean).join('\n')}
const SW=[['royal','Royal blue'],['neon','Neon blue'],['night','Night blue'],['#dc2626','Red'],['#ea580c','Orange'],['#facc15','Yellow'],['#16a34a','Green'],['#0d9488','Teal'],['#7c3aed','Purple'],['#db2777','Pink'],['#92400e','Brown'],['#111827','Black'],['#ffffff','White']];
const hex=c=>({royal:'#1d4ed8',neon:'#0b5fff',night:'#0b1a3a'})[c]||(/^#[0-9a-fA-F]{6}$/.test(c||'')?c.toLowerCase():'#1d4ed8');
const D0={f:'lanc',fc:3,n:6,su:8,lanes:8,per:4,fee:'',venue:'',time:'',rules:'',bn:{c:'royal',h:'',s:''}};
function cur(lg){const t=lg&&lg.tpl?JSON.parse(JSON.stringify(lg.tpl)):JSON.parse(JSON.stringify(D0));t.name=lg?lg.name:'';t.dates=lg?(lg.weeks||[]).slice():[];return t}
/* one form for both: start a league (no lg) and the host's Edit league settings (lg) */
/* crop to a 2.4:1 banner and shrink to a small JPEG (about 20 KB) so it fits on the phone and can go to the other phones */
async function shrink(file){const url=URL.createObjectURL(file);try{const im=new Image();await new Promise((ok,no)=>{im.onload=ok;im.onerror=no;im.src=url});
 const w=im.naturalWidth,h=im.naturalHeight;if(!w||!h)throw new Error('empty');const A=2.4;let sx=0,sy=0,sw=w,sh=h;if(w/h<A){sh=w/A;sy=(h-sh)/2}else{sw=h*A;sx=(w-sw)/2}
 let d='';for(const W of [840,720,600,480,360])for(const qq of [.72,.6,.5,.42]){const c=document.createElement('canvas');c.width=W;c.height=Math.round(W/A);const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(im,sx,sy,sw,sh,0,0,c.width,c.height);d=c.toDataURL('image/jpeg',qq);if(d.length<=26000)return d}
 if(d.length>48000)throw new Error('big');return d}finally{URL.revokeObjectURL(url)}}
window.lgTplForm=function(lg){const t=cur(lg),P=lg?'lte':'ltc',Fm=F(),f=Fm[t.f]||Fm.lanc,first=t.dates[0]||nextWd();
 const ds=[...Array(t.n)].map((_,i)=>t.dates[i]||addD(first,7*i));
 const sel=(id,opts,v)=>`<select id="${P}${id}">${opts.map(o=>`<option value="${o[0]}" ${String(o[0])==String(v)?'selected':''}>${E(o[1])}</option>`).join('')}</select>`;
 return`<div class="lgt-form" data-lgtp="${P}">
 <label for="${P}f">Format</label>${sel('f',Object.entries(Fm).map(([k,v])=>[k,v.n]),t.f)}
 <p class="small muted" id="${P}fi" style="margin:4px 0 0">${E(f.rule)} <a href="${f.url}" target="_blank" rel="noopener">Source: ${E(f.src)}</a></p>
 <label for="${P}fc">Target face</label>${sel('fc',[[3,f.f3+' (10 to 6)'],[1,f.f1+' (10 to 1)']],t.fc)}
 <label for="${P}name">League name</label><input id="${P}name" maxlength="40" value="${E(t.name)}" placeholder="e.g. Tuesday Night League">
 <h3 style="margin:14px 0 2px">Banner</h3>
 <div id="${P}bprev" style="${lgBnCss({bn:t.bn})}border-radius:14px;padding:14px 16px;margin:6px 0"><div style="font-weight:800;font-size:20px" id="${P}bph">${E(t.bn.h||t.name||'Your league')}</div><div id="${P}bps">${E(t.bn.s||'')}</div></div>
 <label for="${P}bh">Headline</label><input id="${P}bh" maxlength="60" value="${E(t.bn.h)}" placeholder="e.g. Tuesday Night League 2027">
 <label for="${P}bs">Second line</label><input id="${P}bs" maxlength="90" value="${E(t.bn.s)}" placeholder="e.g. 6 nights · everyone welcome">
 <label>Photo</label><div class="row" style="gap:8px;justify-content:flex-start;flex-wrap:wrap"><label class="btn ghost" for="${P}img" id="${P}imgb" style="margin:0;cursor:pointer">${t.bn.img?'Change photo':'Add a photo'}</label><input type="file" id="${P}img" accept="image/*" style="display:none"><button type="button" class="btn ghost" id="${P}imgx" ${t.bn.img?'':'hidden'}>Remove photo</button></div>
 <p class="small muted" id="${P}imgmsg" style="margin:4px 0 0">A photo or picture file from your phone or computer. It is cropped to a banner and made smaller so it does not fill your phone.</p>
 <label>Colour</label><div class="row" id="${P}sw" style="gap:6px;justify-content:flex-start;flex-wrap:wrap">${SW.map(([c,n])=>`<button type="button" class="lgt-sw" data-lgtsw="${c}" aria-label="${n}" title="${n}" style="width:34px;height:34px;border-radius:50%;border:2px solid ${c==t.bn.c?'var(--ink,#0f172a)':'rgba(15,23,42,.18)'};background:${hex(c)};padding:0;cursor:pointer"></button>`).join('')}</div>
 <div class="row" style="gap:8px;justify-content:flex-start;align-items:center;margin-top:6px"><input type="color" id="${P}bc" value="${hex(t.bn.c)}" aria-label="Any colour" style="width:52px;height:36px;padding:0;border:0;background:none"><span class="small" id="${P}bcv">Any colour: tap the square to pick</span></div>
 <h3 style="margin:14px 0 2px">Where and when</h3>
 <label for="${P}venue">Venue</label><input id="${P}venue" maxlength="90" value="${E(t.venue)}" placeholder="Club name and address">
 <label for="${P}time">Times</label><input id="${P}time" maxlength="90" value="${E(t.time)}" placeholder="e.g. 6:00 pm sign-in, shooting 6:30 pm">
 <div class="row" style="gap:8px;align-items:flex-end"><div style="flex:1"><label for="${P}n">Nights</label>${sel('n',[...Array(20)].map((_,i)=>[i+1,String(i+1)]),t.n)}</div>
 <div style="flex:1"><label for="${P}gap">Every</label>${sel('gap',[[7,'week'],[14,'2 weeks']],t.gap||7)}</div></div>
 <div id="${P}dates">${ds.map((d,i)=>`<label for="${P}d${i}" class="small" style="margin:6px 0 2px">Night ${i+1}</label><input type="date" id="${P}d${i}" data-lgtd="${i}" value="${d}">`).join('')}</div>
 <h3 style="margin:14px 0 2px">Targets and entry</h3>
 <div class="row" style="gap:8px;align-items:flex-end"><div style="flex:1"><label for="${P}lanes">Targets</label><input id="${P}lanes" inputmode="numeric" value="${t.lanes}"></div>
 <div style="flex:1"><label for="${P}per">Archers a target</label>${sel('per',[[1,'1'],[2,'2'],[3,'3'],[4,'4'],[5,'5'],[6,'6']],t.per)}</div></div>
 <p class="small muted" id="${P}cap" style="margin:4px 0 0">Room for ${t.lanes*t.per} archers.</p>
 <label for="${P}fee">Entry cost</label><input id="${P}fee" maxlength="40" value="${E(t.fee)}" placeholder="e.g. $10 a night (leave empty if free)">
 <label for="${P}su">Shoot-up after the last night</label>${sel('su',[[0,'No shoot-up'],...[2,4,6,8,10,12,16].map(n=>[n,'Top '+n])],t.su)}
 <label for="${P}rules">Rules</label><textarea id="${P}rules" rows="7" maxlength="700">${E(t.rules||defRules(t))}</textarea>
 <p class="small muted" style="margin:4px 0 0">Change these to suit your club. The round's own rules and source are added below them.</p>
 <button class="btn alt full" id="${P}go" style="margin-top:12px">${lg?'Save league settings':'Create league'}</button><p class="small" id="${P}msg" role="alert" style="margin:6px 0 0"></p></div>`};
const ST={};
function read(P){const q=id=>document.getElementById(P+id),n=+q('n').value;
 return{f:q('f').value,fc:+q('fc').value,n,su:+q('su').value,lanes:Math.max(1,Math.min(60,parseInt(q('lanes').value)||1)),per:+q('per').value,fee:q('fee').value.trim(),venue:q('venue').value.trim(),time:q('time').value.trim(),
  rules:q('rules').value.trim(),bn:{c:(ST[P]||{}).c||'royal',h:q('bh').value.trim(),s:q('bs').value.trim(),img:(ST[P]||{}).img||'',_data:(ST[P]||{}).data||''},name:q('name').value.trim(),gap:+q('gap').value,
  dates:[...Array(n)].map((_,i)=>{const e=q('d'+i);return e?e.value:''})}}
window.lgTplBind=function(lg,done){const P=lg?'lte':'ltc',q=id=>document.getElementById(P+id);if(!q('go'))return;
 const redraw=()=>{const t=read(P),f=F()[t.f];
  q('fi').innerHTML=`${E(f.rule)} <a href="${f.url}" target="_blank" rel="noopener">Source: ${E(f.src)}</a>`;
  const fc=q('fc'),v=fc.value;fc.innerHTML=`<option value="3">${E(f.f3)} (10 to 6)</option><option value="1">${E(f.f1)} (10 to 1)</option>`;fc.value=v;
  const B=q('bprev');B.style.cssText=lgBnCss({bn:t.bn})+'border-radius:14px;padding:14px 16px;margin:6px 0';document.querySelectorAll('#'+P+'sw [data-lgtsw]').forEach(b=>b.style.borderColor=b.dataset.lgtsw==t.bn.c?'var(--ink,#0f172a)':'rgba(15,23,42,.18)');q('bph').textContent=t.bn.h||t.name||'Your league';q('bps').textContent=t.bn.s;
  q('cap').textContent='Room for '+t.lanes*t.per+' archers.'};
 const dates=()=>{const t=read(P),first=t.dates[0]||nextWd(),box=q('dates');
  box.innerHTML=[...Array(t.n)].map((_,i)=>`<label for="${P}d${i}" class="small" style="margin:6px 0 2px">Night ${i+1}</label><input type="date" id="${P}d${i}" data-lgtd="${i}" value="${i==0?first:addD(first,t.gap*i)}">`).join('');
  box.querySelector('[data-lgtd="0"]').onchange=dates};
 ['f','fc','per'].forEach(k=>q(k).addEventListener('change',redraw));
 ST[P]={c:lg&&lg.tpl?lg.tpl.bn.c:D0.bn.c,img:lg&&lg.tpl?lg.tpl.bn.img||'':'',data:''};
 document.querySelectorAll('#'+P+'sw [data-lgtsw]').forEach(b=>b.onclick=()=>{ST[P].c=b.dataset.lgtsw;q('bc').value=hex(b.dataset.lgtsw);redraw()});
 q('bc').addEventListener('input',()=>{ST[P].c=q('bc').value.toLowerCase();redraw()});
 q('img').onchange=async()=>{const f=q('img').files&&q('img').files[0],m=q('imgmsg');if(!f)return;if(!/^image\//.test(f.type||'')){m.textContent='That file is not a picture. Pick a photo or picture file (JPG, PNG, WebP).';return}
  m.textContent='Making it smaller…';try{const d=await shrink(f);ST[P].data=d;ST[P].img=lgImgH(d);m.textContent='Photo added ('+Math.round(d.length*.75/1024)+' KB). Save to keep it.';q('imgx').hidden=false;q('imgb').textContent='Change photo';redraw()}catch(e){m.textContent='Could not read that picture. Try another one.'}q('img').value=''};
 q('imgx').onclick=()=>{ST[P].img='';ST[P].data='';q('imgx').hidden=true;q('imgb').textContent='Add a photo';q('imgmsg').textContent='Photo removed. Save to keep the change.';redraw()};['name','bh','bs','lanes'].forEach(k=>q(k).addEventListener('input',redraw));
 q('n').onchange=dates;q('gap').onchange=dates;q('d0').onchange=dates;
 let rulesTouched=!!(lg&&lg.tpl&&lg.tpl.rules);q('rules').addEventListener('input',()=>rulesTouched=true);
 ['su','fee'].forEach(k=>q(k).addEventListener('input',()=>{if(!rulesTouched)q('rules').value=defRules(read(P))}));q('su').addEventListener('change',()=>{if(!rulesTouched)q('rules').value=defRules(read(P))});
 q('go').onclick=()=>{const t=read(P),m=q('msg');
  if(!t.name||t.name.length<2){m.textContent='Give the league a name.';q('name').focus();return}
  if(t.dates.some(d=>!/^\d{4}-\d\d-\d\d$/.test(d))){m.textContent='Pick a date for every night.';return}
  if(t.dates.some((d,i)=>i&&d<=t.dates[i-1])){m.textContent='Each night has to be after the one before.';return}
  if(t.bn._data){try{localStorage.setItem('scoretool.lgimg.'+t.bn.img,t.bn._data)}catch(e){m.textContent='This phone is out of space for the photo. Try a smaller one, or remove it.';return}}
  delete t.bn._data;
  const tpl={f:t.f,fc:t.fc,n:t.n,su:t.su,lanes:t.lanes,per:t.per,fee:t.fee,venue:t.venue,time:t.time,rules:t.rules,bn:t.bn};
  if(lg){if(lg.host!=h2hMe()){m.textContent='Only the host can change this league.';return}
   const T=lgTplClean(Object.assign({},tpl,{t:Date.now()}));lg.tpl=T;lg.name=t.name.slice(0,40);lg.weeks=t.dates.slice(0,T.n);lg.wt=Date.now();lg.dirty=1;save();lgTick(true);if(done)done(lg);return}
  const L=lgCreate(t.name,[],t.dates,tpl);if(!L){m.textContent='Could not start the league on this phone.';return}if(done)done(L)}};
/* Leagues page: start a league from a template, or join one with a code */
window.lgTplCardHTML=function(){if(typeof TESTER=='undefined'||!TESTER)return'';return`<div class="card" id="lgtstartcard"><span class="kicker">Your own league</span><h3 class="st-evh">Start or join a league</h3>${window.lgMine?`<div id="lgtmine" style="margin-bottom:12px">${lgMine()}</div>`:''}<div id="lgtstart">
 <details id="lgtnew"><summary class="btn alt" style="display:inline-block">Start a league</summary><div style="margin-top:10px"><p class="small" style="margin-top:0">Works like the Lingkana League: nights, one round a night, a league table, groups on one phone, and a shoot-up for the top archers. You set the format, rules, targets, entry cost, nights and banner.</p>${lgTplForm(null)}</div></details>
 <div style="margin-top:12px"><label for="lgjc">Join a league</label><div class="row" style="gap:8px"><input id="lgjc" maxlength="9" placeholder="8-character code" style="flex:1;text-transform:uppercase"><button class="btn ghost" id="lgjgo">Join</button></div><p class="small" id="lgjmsg" role="alert" style="margin:4px 0 0"></p></div></div></div>`};
window.lgTplCardBind=function(){document.querySelectorAll('#lgtstartcard [data-lgopen]').forEach(b=>b.onclick=()=>lgView(b.dataset.lgopen));lgTplBind(null,L=>lgView(L.code));const j=document.getElementById('lgjgo');if(j)j.onclick=async()=>{const msg=await lgJoin(document.getElementById('lgjc').value);const e=document.getElementById('lgjmsg');if(e)e.textContent=msg?msg:''}};
/* host: edit the settings from the league screen */
window.lgTplEditHTML=function(lg){if(!lg||!lg.tpl||lg.host!=h2hMe()||lg.fin)return'';return`<div class="card" id="lgtedit"><details><summary class="btn ghost" style="display:inline-block">Edit league settings</summary><div style="margin-top:8px">${lgTplForm(lg)}</div></details></div>`};
})();

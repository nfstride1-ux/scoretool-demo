// Unit checks for the cloud sync merge (sync.js STSYNC_ENGINE). Run: node tools/cloudsync_engine_test.js
global.window={};require('../sync.js');const {extract,plan,applyTo,hash}=window.STSYNC_ENGINE;
let pass=0,fail=0;const ok=(n,c)=>{if(c){pass++;console.log('PASS '+n)}else{fail++;console.log('FAIL '+n)}};
const C=o=>JSON.parse(JSON.stringify(o));
const s=(id,sc)=>({id,date:'2026-11-'+String(10+id).slice(-2),round:'Vegas 300',ends:[[sc]]});
// cloud helper: apply plan uploads to a row map
function cloud(rows,p){const M=new Map(rows.map(r=>[r.type+'\u0001'+r.rid,r]));for(const u of p.up)M.set(u.type+'\u0001'+u.rid,{type:u.type,rid:u.rid,data:u.data,deleted:false});for(const d of p.rdel)M.set(d.type+'\u0001'+d.rid,{type:d.type,rid:d.rid,data:d.data,deleted:true,deleted_at:new Date().toISOString()});return[...M.values()]}
function sync(dev,rows){const p=plan(dev.S,dev.base,rows);applyTo(dev.S,p.set,p.del.map(x=>x.rk));p.del.forEach(x=>delete p.base[x.rk]);p.rdel.forEach(x=>delete p.base[x.rk]);dev.base=p.base;return{p,rows:cloud(rows,p)}}
// 1. phone with data, empty cloud -> everything uploads, nothing local changes
const A={S:{profile:'Nathe',sessions:[s(1,9),s(2,8),s(3,7)],vol:{'2026-11-30':60},hideFace:true},base:{}};
const before=JSON.stringify(A.S);let r=sync(A,[]);let rows=r.rows;
ok('first sync uploads 3 sessions + vol',r.p.up.length===4&&rows.length===4);
ok('first sync changes nothing on the phone',JSON.stringify(A.S)===before);
ok('phone-only settings and profile name are not uploaded',!rows.some(x=>x.type==='hideFace'||x.type==='profile'));
// 2. blank device downloads, never pushes empty over cloud
const B={S:{profile:'Nathe PC',sessions:[],best:[]},base:{}};r=sync(B,rows);rows=r.rows;
ok('blank device downloads all 3 sessions',B.S.sessions.length===3);
ok('blank device uploads nothing over the cloud',r.p.up.length===0&&r.p.rdel.length===0);
ok('blank device keeps its own name',B.S.profile==='Nathe PC');
ok('vol map arrives',B.S.vol&&B.S.vol['2026-11-30']===60);
// 3. new session on B -> A gets it, A keeps its own
B.S.sessions.push(s(4,10));r=sync(B,rows);rows=r.rows;r=sync(A,rows);rows=r.rows;
ok('new session from B arrives on A',A.S.sessions.length===4&&A.S.sessions.some(x=>x.id===4));
// 4. B removes one -> A removes it (unchanged there), listed for undo
B.S.sessions=B.S.sessions.filter(x=>x.id!==2);r=sync(B,rows);rows=r.rows;ok('B upload marks 1 removed',r.p.rdel.length===1);
r=sync(A,rows);rows=r.rows;ok('A applies removal of unchanged item',r.p.del.length===1&&!A.S.sessions.some(x=>x.id===2));
ok('cloud keeps removed item data for undo',rows.some(x=>x.rid==='i:2'&&x.deleted&&x.data));
// 5. removed on B but edited on A -> kept
B.S.sessions=B.S.sessions.filter(x=>x.id!==3);A.S.sessions.find(x=>x.id===3).note='edited';
r=sync(A,rows);rows=r.rows;r=sync(B,rows);rows=r.rows;
ok('removed here but edited elsewhere: kept on B',B.S.sessions.some(x=>x.id===3&&x.note==='edited'));
// 6. edited on both -> conflict, nothing overwritten
A.S.sessions.find(x=>x.id===1).ends=[[1]];B.S.sessions.find(x=>x.id===1).ends=[[2]];
r=sync(A,rows);rows=r.rows;r=sync(B,rows);rows=r.rows;
ok('both edited: conflict reported',r.p.conflicts.length===1&&r.p.conflicts[0].rid==='i:1');
ok('both edited: B keeps its own until picked',B.S.sessions.find(x=>x.id===1).ends[0][0]===2);
// 7. object edited on both sides -> union, nothing lost
A.S.vol['2026-12-01']=30;B.S.vol['2026-12-02']=40;r=sync(A,rows);rows=r.rows;r=sync(B,rows);rows=r.rows;
ok('vol edited on both: union',B.S.vol['2026-12-01']===30&&B.S.vol['2026-12-02']===40&&B.S.vol['2026-11-30']===60);
// 8. identity of untouched items preserved
const keepRef=B.S.sessions[0];const p8=plan(B.S,B.base,rows);applyTo(B.S,p8.set,[]);ok('unchanged items keep identity',B.S.sessions[0]===keepRef);
// 9. many removals counted (guard)
const D={S:{sessions:[s(1,1),s(2,1),s(3,1),s(4,1),s(5,1)]},base:{}};let rr=sync(D,[]).rows;D.S.sessions=[];const p9=plan(D.S,D.base,rr);ok('5 removals are counted for the stop-and-ask',p9.rdel.length===5);
// 10. items without id and duplicate ids are not lost
const F={S:{diary:[{text:'a'},{text:'b'},{id:7,text:'c'},{id:7,text:'dup'}]},base:{}};rr=sync(F,[]).rows;const G={S:{},base:{}};sync(G,rr);
ok('diary without ids and duplicate ids all arrive',G.S.diary&&G.S.diary.length===4);
// 11. device that was never synced, tombstone in cloud -> its copy is uploaded again, not deleted
const H={S:{sessions:[s(2,5)]},base:{}};const p11=plan(H.S,H.base,rows);ok('never-synced device keeps item the cloud marked removed',p11.del.length===0&&p11.up.some(x=>x.rid==='i:2'));
console.log(`\n${pass}/${pass+fail} passed`);process.exit(fail?1:0);

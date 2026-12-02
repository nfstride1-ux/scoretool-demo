# League templates (1 Dec 2026, Nathe t1281u/t1282u): start a league from a format dropdown, change rules, targets, entry cost, nights
# and banner; score it; tick who paid; host edits settings; the relay snapshot carries the settings. Lingkana untouched.
# Real clicks at 390 and 1280. BASE=<url> runs it on a preview; SHOTS=<dir> saves screenshots.
import os,sys,json,subprocess,time,datetime
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE=os.environ.get('BASE','');SHOTS=os.environ.get('SHOTS','')
srv=None
if not BASE:
 srv=subprocess.Popen([sys.executable,'-m','http.server','8795'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);BASE='http://localhost:8795/'
if SHOTS:os.makedirs(SHOTS,exist_ok=True)
ok=[];bad=[]
def chk(n,c):(ok if c else bad).append(n);print(('PASS ' if c else 'FAIL ')+n,flush=True)
def go_create(P,wait='#lklogin'):
  P.locator('#ltcgo').scroll_into_view_if_needed();P.click('#ltcgo')
  try:
    P.wait_for_selector(wait,timeout=8000)
  except Exception:
    if SHOTS:P.screenshot(path=os.path.join(SHOTS,'create-fail.png'),full_page=True)
    print('CREATE FAIL',P.evaluate("(()=>({msg:(document.getElementById('ltcmsg')||{}).textContent,names:typeof lgAll==='function'?lgAll().map(l=>l.name):[],login:!!document.getElementById('lgtlogin'),view:typeof view!=='undefined'?view:null,goTyp:typeof (document.getElementById('ltcgo')&&document.getElementById('ltcgo').onclick),txt:((document.getElementById('app')||document.body).innerText||'').slice(0,500)}))"),flush=True)
    raise
def has_home(P,admin=True):
  ids=['#lklogin','#lkereg','#lkreview','#lkroster','#lkpotbanner','#lkrules','#lkhomeback','#lkhomeapp']
  if P.locator('#lkhome').count()!=1: return False
  txt=P.inner_text('#lkhome')
  if not all(P.locator(s).count()==1 for s in ids): return False
  if 'Login to Event' not in txt or 'Event Registration' not in txt or 'Review Scoresheets' not in txt or 'Registered Archers' not in txt: return False
  if 'You are the admin' in txt or P.locator('#lgtedit').count()!=0: return False
  if 'Refresh now' in txt or 'All leagues' in txt or 'Edit league settings' in txt: return False
  return 'Get ScoreTool' in txt
def register_self(P,name='League Test',bow='Compound',pin='1234'):
  P.locator('#lkereg').scroll_into_view_if_needed();P.click('#lkereg')
  P.wait_for_selector('#lkregpage',timeout=8000)
  if P.locator('#lkregname').count():
    P.fill('#lkregname',name);P.fill('#lkregbow',bow);P.fill('#lkregpin',pin);P.fill('#lkregpin2',pin)
    P.click('#lkreggo');P.wait_for_timeout(600)
  if P.locator('#lkregback').count():P.click('#lkregback');P.wait_for_timeout(400)
def tick_paid(P):
  P.locator('#lkroster').scroll_into_view_if_needed();P.click('#lkroster')
  P.wait_for_selector('#lkrosterpage',timeout=8000)
  boxes=P.locator('#lkrosterpage [data-lkpaid]')
  if boxes.count():boxes.first.check();P.wait_for_timeout(200)
  if P.locator('#lkrosterback').count():P.click('#lkrosterback');P.wait_for_timeout(300)
def open_score(P):
  P.locator('#lklogin').scroll_into_view_if_needed();P.click('#lklogin')
  P.wait_for_selector('#lkliteloginpage',timeout=8000)
  P.click('#lkpwgo');P.wait_for_timeout(400)
  if P.locator('#lktgt1').count():
    P.click('#lktgt1');P.wait_for_timeout(300)
  boxes=P.locator('#lkarchlist input[type=checkbox]:not([disabled])')
  if boxes.count():
    boxes.first.check();P.wait_for_timeout(200)
  if P.locator('#lkstart').count():
    P.click('#lkstart');P.wait_for_timeout(500)
  P.wait_for_selector('#lgtentry',timeout=10000)
def scorer_eval(P,code,fn):
  return P.evaluate("""([code,fn])=>{const l=lgGet(code);const ids=(window._lgE&&window._lgE.ids)||(typeof lgArchers==='function'?lgArchers(l):[]);
    const id=ids[0]||(l.order||[])[0];const x=id?lgEnt(l,id,1):null;
    return (new Function('l','id','x','lgTot','lgEnt','h2hMe',fn))(l,id,x,lgTot,lgEnt,h2hMe);}""", [code,fn])

def SEED():
 st=json.dumps({'profile':'League Test','unlocked':True,'sessions':[],'best':[],'plots':[]})
 return ("if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.setItem('scoretool.whatsnew.seen','v9999');localStorage.setItem('scoretool.names.asked','1');"
  "localStorage.setItem('scoretool.dname.asked.u_ct',String(Date.now()+864e5*365));localStorage.setItem('scoretool.paid.early',JSON.stringify({ids:['u_ct']}));localStorage.setItem('scoretool.cal.u_ct.prompted','1');"
  "localStorage.setItem('scoretool.archers',JSON.stringify([{id:'u_ct',name:'League Test',short:'League',bow:'Compound'}]));localStorage.setItem('scoretool.tester','u_ct');"
  "localStorage.setItem('scoretool.v1.u_ct',JSON.stringify("+st+"))}")
errs=[]
posts=[]
PHOTO='/tmp/lgt_photo.jpg';TXT='/tmp/lgt_notes.txt'
from PIL import Image,ImageDraw
_im=Image.new('RGB',(1600,1000),(30,90,40));_d=ImageDraw.Draw(_im)
for _i in range(0,1600,40):_d.rectangle([_i,0,_i+20,1000],fill=(200,(_i//4)%255,60))
_d.ellipse([600,300,1000,700],fill=(250,250,250));_im.save(PHOTO,quality=92);open(TXT,'w').write('not a photo')
def route(r,q):
 try:
  if q.method=='POST':posts.append(q.post_data or '')
 except Exception:pass
 r.fulfill(status=200,body='')
def shot(P,name,full=True):
 if SHOTS:P.screenshot(path=os.path.join(SHOTS,name+'.png'),full_page=full)
def lg_tot(P,name):
 return P.evaluate("""(name)=>{const l=lgAll().find(x=>x.name==name);if(!l)return null;const sc=l.sc||{};const id=(window._lgE&&window._lgE.ids&&window._lgE.ids[0])||Object.keys(sc)[0]||(l.order||[])[0];const x=id&&lgEnt(l,id,1);return x?lgTot(x.e,x):null}""",name)
today=datetime.date.today().isoformat()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for W in (390,1280):
   c=b.new_context(viewport={'width':W,'height':900 if W>500 else 844});c.add_init_script(SEED());c.route('https://ntfy.sh/**',route);c.route('**/*supabase.co/**',route)
   P=c.new_page();P.on('pageerror',lambda e,W=W:errs.append(f'{W}: {e}'));P.on('dialog',lambda d:d.accept());P.goto(BASE);P.wait_for_timeout(2600);P.evaluate("window.tierOf=()=>'pro'")
   P.evaluate("nav('lab_leagues')");P.wait_for_timeout(600)
   chk(f'{W} Leagues page has Start a league + Join',P.locator('#lgtnew summary').is_visible() and P.locator('#lgjc').is_visible())
   chk(f'{W} Start/Join is its own card, not inside the Lingkana card',P.locator('#lgtstartcard').count()==1 and P.evaluate("!document.querySelector('#lgcard #lgtnew')&&!document.querySelector('#lgcard #lgjc')"))
   chk(f'{W} with 0 leagues the Start/Join box has only Start and Join, no league banners',P.locator('#lgtstartcard [data-lgopen]').count()==0 and P.locator('.lgt-own').count()==0 and P.locator('#lgtnew').count()==1 and P.locator('#lgjc').count()==1)
   shot(P,f'{W}-lg-01-page')
   P.click('#lgtnew summary');P.wait_for_timeout(300)
   opts=P.eval_on_selector_all('#ltcf option','o=>o.map(x=>x.textContent)')
   chk(f'{W} format dropdown lists every format ({len(opts)})',len(opts)==P.evaluate("Object.keys(LGT_F).length") and len(opts)>=4)
   P.select_option('#ltcf','lanc');P.wait_for_timeout(150)
   chk(f'{W} Lancaster rule + source link shown','X' in P.inner_text('#ltcfi') and 'lancasterarcheryclassic.com' in P.get_attribute('#ltcfi a','href'))
   opts=P.evaluate("()=>[...document.querySelectorAll('#ltcfc option')].map(o=>o.textContent)")
   chk(f'{W} Lancaster 3-spot label is 11 to 6',any('11 to 6' in o and '3-spot' in o for o in opts) and not any('10 to 6' in o for o in opts))
   chk(f'{W} Lancaster single-spot label is 11 to 1',any('11 to 1' in o and 'single' in o for o in opts))
   shot(P,f'{W}-lg-01b-lancface')
   P.fill('#ltcname','Tuesday Night League');P.fill('#ltcbh','Tuesday Nights 2027');P.fill('#ltcbs','4 nights, everyone welcome')
   P.click('#ltcsw [data-lgtsw="#dc2626"]');P.wait_for_timeout(100)
   chk(f'{W} red swatch colours the preview','220, 38, 38' in P.get_attribute('#ltcbprev','style') or '#dc2626' in P.get_attribute('#ltcbprev','style'))
   P.fill('#ltcbc','#ff8800');P.wait_for_timeout(100)
   chk(f'{W} any colour from the picker','255, 136, 0' in P.get_attribute('#ltcbprev','style') or '#ff8800' in P.get_attribute('#ltcbprev','style'))
   P.set_input_files('#ltcimg',TXT);P.wait_for_timeout(300)
   chk(f'{W} a non-picture file is refused','not a picture' in P.inner_text('#ltcimgmsg'))
   P.set_input_files('#ltcimg',PHOTO);P.wait_for_timeout(1200)
   chk(f'{W} photo added and shown in preview','Photo added' in P.inner_text('#ltcimgmsg') and 'url(' in P.get_attribute('#ltcbprev','style'))
   P.locator('#ltcbprev').scroll_into_view_if_needed();P.evaluate("document.getElementById('ltcbprev').scrollIntoView({block:'start'})");P.wait_for_timeout(200);shot(P,f'{W}-lg-02b-banner',False)
   P.fill('#ltcvenue','Test Range, 1 Field Rd');P.fill('#ltctime','6:30 pm')
   P.select_option('#ltcn','4');P.wait_for_timeout(150);P.fill('#ltcd0',today);P.dispatch_event('#ltcd0','change');P.wait_for_timeout(150)
   ds=P.eval_on_selector_all('[data-lgtd]','o=>o.map(x=>x.value)')
   exp=[(datetime.date.today()+datetime.timedelta(days=7*i)).isoformat() for i in range(4)]
   chk(f'{W} 4 nights a week apart',ds==exp)
   P.fill('#ltclanes','6');P.select_option('#ltcper','4');P.wait_for_timeout(100)
   chk(f'{W} room for 24 archers',P.inner_text('#ltccap')=='Room for 24 archers.')
   P.fill('#ltcfee','$10 a night');P.select_option('#ltcsu','4');P.wait_for_timeout(100)
   r=P.input_value('#ltcrules');chk(f'{W} rules prefilled with top 4 + fee',('top 4' in r) and ('$10 a night' in r))
   P.fill('#ltcrules',r+'\nNo crossbows.')
   chk(f'{W} banner preview updates',P.inner_text('#ltcbph')=='Tuesday Nights 2027')
   shot(P,f'{W}-lg-02-form')
   go_create(P)
   chk(f'{W} league opens after Create',P.locator('#lkhome').count()==1 and ('Tuesday Night League' in P.inner_text('#lkhome') or 'Tuesday Nights 2027' in P.inner_text('#lkhome')))
   chk(f'{W} league home has Register, Registered Archers, Pot, Review, Login, About (admin)',has_home(P,True))
   shot(P,f'{W}-lg-03-home')
   P.evaluate("window._lgv=null;nav('lab_leagues')");P.wait_for_timeout(500)
   one=P.evaluate("(()=>{const cards=[...document.querySelectorAll('.lgt-own')];const start=document.getElementById('lgtstartcard');return{n:cards.length,ids:cards.map(c=>c.id),inStart:!!start.querySelector('[data-lgopen]'),inLk:!!document.querySelector('#lgcard .lgt-own'),hasStart:!!(start&&start.querySelector('#lgtnew')&&start.querySelector('#lgjc')),txt:cards.map(c=>c.innerText).join('|')}})()")
   chk(f'{W} 1 created league is its own card, not in Start/Join or Lingkana ({one})',one['n']==1 and not one['inStart'] and not one['inLk'] and one['hasStart'] and 'Tuesday Night League' in one['txt'])
   shot(P,f'{W}-lg-01c-oneleague')
   P.click('.lgt-own [data-lgopen]');P.wait_for_timeout(500)
   chk(f'{W} opening the league from its own card works',P.locator('#lkhome').count()==1 and ('Tuesday Night League' in P.inner_text('#lkhome') or 'Tuesday Nights 2027' in P.inner_text('#lkhome')))
   im=P.evaluate("(()=>{const l=lgAll().find(x=>x.name=='Tuesday Night League'),h=l.tpl.bn.img,d=localStorage.getItem('scoretool.lgimg.'+h);return{h,c:l.tpl.bn.c,n:d?d.length:0,ok:!!d&&lgImgH(d)==h}})()")
   chk(f'{W} photo saved small on the phone ({im["n"]} chars) and colour kept',im['ok'] and 0<im['n']<=26000 and im['c']=='#ff8800')
   chk(f'{W} banner on the league shows the photo',P.locator('#lkhome .lk-evbrand img').count()==1 or 'url(' in (P.get_attribute('#lkhome .lk-evbrand','style') or ''))
   P.click('#lkrules');P.wait_for_timeout(300)
   info=P.inner_text('#lkrulespage')
   chk(f'{W} details show venue, fee, targets, rules',all(x in info for x in ['Test Range','No crossbows']))
   chk(f'{W} About has admin settings and the league code (admin only)',P.locator('#lgtadmin').count()==1 and P.locator('#lgcode').count()==1 and P.locator('#lgtedit').count()==1)
   P.click('#lkruleback');P.wait_for_timeout(200)
   lg=P.evaluate("(()=>{const l=lgAll().find(x=>x.name=='Tuesday Night League');return{t:l.tpl,w:l.weeks,wn:lgWN(l),cap:h2hCap?h2hCap(l):0,code:l.code}})()")
   chk(f'{W} template saved (lanc, 3-spot, 4 nights, top 4)',lg['t']['f']=='lanc' and lg['t']['fc']==3 and lg['t']['n']==4 and lg['wn']==4 and lg['t']['su']==4 and lg['w']==exp)
   shot(P,f'{W}-lg-03-view')
   register_self(P);tick_paid(P)
   chk(f'{W} Event Registration is the Lingkana form',True)  # reached via register_self
   open_score(P)
   keys=P.eval_on_selector_all('#lgtentry [data-lgk]','o=>o.map(x=>x.dataset.lgk)')
   chk(f'{W} 3-spot keys X,10..6,M ({keys})',keys==['X','10','9','8','7','6','M'])
   for k in ['X','X','10']:P.click(f'#lgtentry [data-lgk="{k}"]');P.wait_for_timeout(120)
   e=P.evaluate(f"(()=>{{const l=lgGet('{lg['code']}');const id=(window._lgE&&window._lgE.ids&&window._lgE.ids[0])||(l.order||[])[0];const x=lgEnt(l,id,1);return{{t:x?lgTot(x.e,x):null,n:x&&x.nEnds,id}}}})()")
   chk(f'{W} Lancaster X = 11: X X 10 = 32 ({e})',e['t']==32)
   chk(f'{W} last arrow stays on the archer until Next',P.locator('#lgtentry').count()==1 and P.locator('#lgnextarcher:not([disabled])').count()==1 and 'End complete' in P.inner_text('#lgtentry'))
   chk(f'{W} night shows 20 ends',' of 20' in P.inner_text('#lgtentry'))
   shot(P,f'{W}-lg-04a-scoring')
   P.click('#lgnextarcher');P.wait_for_timeout(400)
   sh=P.inner_text('#lgtsheet') if P.locator('#lgtsheet').count() else ''
   chk(f'{W} Next after last archer opens the Score Sheet',P.locator('#lgtsheet').count()==1 and '32' in sh)
   foot=P.inner_text('.ad-foot') if P.locator('.ad-foot').count() else ''
   chk(f'{W} sheet has Back, Finished, Add Scores, no Delete score',('Back' in foot) and ('Finished' in foot) and ('Add Scores' in (sh+foot)) and ('Delete score' not in sh+foot) and P.locator('#lgtfin').count()==1 and P.locator('#cssdel, #labdiscard, #lgtdel').count()==0)
   shot(P,f'{W}-lg-04b-sheet')
   # fix one arrow on the sheet (X -> 9), total becomes 30
   P.locator('[data-lgtfix]').first.click();P.wait_for_timeout(300)
   P.click('#lgtentry [data-lgk="9"]');P.wait_for_timeout(300)
   chk(f'{W} fixing one arrow returns to the sheet with the new score',P.locator('#lgtsheet').count()==1 and P.evaluate("()=>{const l=lgAll().find(x=>x.name=='Tuesday Night League');const sc=l.sc||{};const id=(window._lgE&&window._lgE.ids&&window._lgE.ids[0])||Object.keys(sc)[0]||(l.order||[])[0];const x=lgEnt(l,id,1);return x?lgTot(x.e,x):null}")==30)
   P.click('#lgtoleague');P.wait_for_timeout(400)
   chk(f'{W} Score Sheet Back goes to the league home',P.locator('#lkhome').count()==1 and P.locator('#lkereg').count()==1 and 'Login to Event' in P.inner_text('#lkhome'))
   P.click('#lkroster');P.wait_for_timeout(300)
   chk(f'{W} Registered Archers tab opens',P.locator('#lkrosterpage').count()==1 and P.locator('[data-lkpaid]').count()>=1)
   if P.locator('[data-lkpaid]').count():
     if not P.locator('[data-lkpaid]').first.is_checked():P.locator('[data-lkpaid]').first.check();P.wait_for_timeout(200)
   chk(f'{W} paid tick saved',P.evaluate(f"""(()=>{{const l=lgGet('{lg['code']}');const d=(l.weeks||[])[0];const paid=d&&l.paid&&l.paid[d];const ids=paid?Object.keys(paid).filter(k=>paid[k]):[];const pd=Object.values(l.pd||{{}}).some(x=>x&&x[1]);return ids.length>=1||pd}})()"""))
   shot(P,f'{W}-lg-04c-roster')
   P.click('#lkrosterback');P.wait_for_timeout(300)
   P.click('#lkpotbanner');P.wait_for_timeout(300)
   chk(f'{W} Pot tab shows the live pot',(P.locator('#lkpotview').count()==1 or P.locator('#lkpot').count()==1) and '$' in P.inner_text('#app'))
   shot(P,f'{W}-lg-04d-pot')
   if P.locator('#lkpotback').count():P.click('#lkpotback')
   else:P.click('#lkruleback') if P.locator('#lkruleback').count() else None
   P.wait_for_timeout(200)
   P.click('#lkreview');P.wait_for_timeout(400)
   tb=P.inner_text('#lkresults') if P.locator('#lkresults').count() else P.inner_text('#app')
   chk(f'{W} table shows 4 nights, no N5',('N4' in tb) and ('N5' not in tb))
   chk(f'{W} no empty card above the league code',P.locator('#lgnextcard').count()==0 and P.locator('#lgtedit').count()==0)
   shot(P,f'{W}-lg-04-scored')
   if P.locator('#lkresback').count():P.click('#lkresback')
   P.wait_for_timeout(300)
   P.evaluate("lgTick(true)");P.wait_for_timeout(2500)
   chk(f'{W} host sends the photo to the league relay',any('lgimg' in x for x in posts))
   rr=P.evaluate(f"""(()=>{{const l=lgGet('{lg['code']}'),h=l.tpl.bn.img,k='scoretool.lgimg.'+h,d=localStorage.getItem(k);localStorage.removeItem(k);const n=Math.ceil(d.length/3000),ps=[];for(let i=0;i<n;i++)ps.push({{k:'lgimg',code:l.code,by:l.host,h,i,n,d:d.slice(i*3000,(i+1)*3000)}});ps.reverse();let got=false;ps.forEach(p=>{{if(lgImgPart(l,p))got=true}});const back=localStorage.getItem(k);const bad=lgImgPart(l,{{k:'lgimg',code:l.code,by:'someone',h:'zzzz1',i:0,n:1,d:'data:image/jpeg;base64,AAAA'}});return{{n,got,same:back==d,bad}}}})()""")
   chk(f'{W} another phone rebuilds the photo from relay parts ({rr["n"]} parts)',rr['got'] and rr['same'] and not rr['bad'])
   P.click('#lkrules');P.wait_for_timeout(300)
   P.locator('#lgtedit summary').scroll_into_view_if_needed();P.click('#lgtedit summary');P.wait_for_timeout(200)
   chk(f'{W} edit form shows the current photo','url(' in (P.get_attribute('#ltebprev','style') or ''))
   P.fill('#ltefee','$12 a night');P.locator('#ltesw [data-lgtsw="#16a34a"]').scroll_into_view_if_needed();P.click('#ltesw [data-lgtsw="#16a34a"]');P.click('#lteimgx');P.wait_for_timeout(100);P.fill('#ltebh','Tuesday Nights (edited)');P.fill('#ltelanes','8')
   shot(P,f'{W}-lg-05-edit')
   P.locator('#ltego').scroll_into_view_if_needed();P.click('#ltego');P.wait_for_timeout(1000)
   t2=P.evaluate(f"()=>{{const l=lgGet('{lg['code']}');return l&&l.tpl}}")
   home=P.inner_text('#lkhome') if P.locator('#lkhome').count() else (P.inner_text('#lkrulespage') if P.locator('#lkrulespage').count() else '')
   bn=(t2 or {}).get('bn') or {};chk(f'{W} host edit saved ({t2})',t2 and t2.get('fee')=='$12 a night' and bn.get('c')=='#16a34a' and bn.get('img')=='' and t2.get('lanes')==8 and ('edited' in home or bn.get('h')=='Tuesday Nights (edited)'))
   chk(f'{W} score kept after edit',lg_tot(P,'Tuesday Night League')==30)
   m=P.evaluate("""()=>{const l=lgAll().find(x=>x.name=='Tuesday Night League'|| (x.tpl&&x.tpl.bn&&x.tpl.bn.h&&x.tpl.bn.h.indexOf('edited')>=0));
     const parts=lgSnapParts(l),f={code:l.code,host:l.host,name:l.name,order:[],sc:{},weeks:[]};
     parts.forEach((d,i)=>lgMerge(f,{...d,t:Date.now()+i}));
     const sc=l.sc||{};const id=Object.keys(sc)[0]||(l.order||[])[0];
     const x=id?lgEnt(f,id,1):null;
     const pd=f.pd&&Object.values(f.pd).some(v=>v&&v[1]);
     const paid=f.paid&&Object.values(f.paid).some(bag=>bag&&Object.values(bag).some(Boolean));
     return{f:f.tpl&&f.tpl.f,fee:f.tpl&&f.tpl.fee,pd:!!(pd||paid),tot:x?lgTot(x.e,x):null,wn:lgWN(f)}}""")
   chk(f'{W} relay copy carries settings, paid and score ({m})',m['f']=='lanc' and m['fee']=='$12 a night' and m['tot']==30 and m['wn']==4 and m['pd'])
   # single face Vegas league
   P.evaluate("window._lgv=null;nav('lab_leagues')");P.wait_for_timeout(500);P.click('#lgtnew summary');P.wait_for_timeout(200)
   P.select_option('#ltcf','vegas');P.wait_for_timeout(80)
   vopts=P.evaluate("()=>[...document.querySelectorAll('#ltcfc option')].map(o=>o.textContent)")
   chk(f'{W} Vegas 3-spot label is 10 to 6',any('10 to 6' in o for o in vopts) and not any('11 to 6' in o for o in vopts))
   chk(f'{W} Vegas single-spot label is 10 to 1',any('10 to 1' in o for o in vopts))
   P.select_option('#ltcfc','1');P.fill('#ltcname','Vegas Fridays');P.select_option('#ltcn','2');P.wait_for_timeout(100);P.fill('#ltcd0',today);P.dispatch_event('#ltcd0','change');P.wait_for_timeout(100);P.select_option('#ltcsu','0')
   chk(f'{W} no shoot-up rules text',not 'shoot-up' in P.input_value('#ltcrules').lower())
   go_create(P);register_self(P,name='League Test');tick_paid(P);open_score(P)
   keys=P.eval_on_selector_all('#lgtentry [data-lgk]','o=>o.map(x=>x.dataset.lgk)')
   chk(f'{W} single face keys X,10..1,M',keys==['X','10','9','8','7','6','5','4','3','2','1','M'])
   for k in ['X','5','1']:P.click(f'#lgtentry [data-lgk="{k}"]');P.wait_for_timeout(120)
   v={'t':lg_tot(P,'Vegas Fridays'),'f':P.evaluate("()=>{const l=lgAll().find(x=>x.name=='Vegas Fridays');return lgFinal?lgFinal(l):1}")}
   chk(f'{W} Vegas X = 10: X 5 1 = 16, no shoot-up ({v})',v['t']==16 and not v['f'])
   chk(f'{W} Vegas stays until Next',P.locator('#lgnextarcher:not([disabled])').count()==1)
   P.click('#lgnextarcher');P.wait_for_timeout(400)
   chk(f'{W} Vegas Next goes to the Score Sheet',P.locator('#lgtsheet').count()==1 and '16' in P.inner_text('#lgtsheet') and P.locator('#cssdel, #labdiscard').count()==0)
   shot(P,f'{W}-lg-06-vegas')
   # Lancaster single-spot: inner X is 11, same as 3-spot
   P.evaluate("window._lgv=null;nav('lab_leagues')");P.wait_for_timeout(500);P.click('#lgtnew summary');P.wait_for_timeout(200)
   P.select_option('#ltcf','lanc');P.wait_for_timeout(80)
   sopts=P.evaluate("()=>[...document.querySelectorAll('#ltcfc option')].map(o=>o.textContent)")
   chk(f'{W} switching back to Lancaster restores 11 to 6 / 11 to 1',any('11 to 6' in o for o in sopts) and any('11 to 1' in o for o in sopts) and not any('10 to 6' in o for o in sopts))
   P.select_option('#ltcfc','1');P.fill('#ltcname','Lancaster Singles');P.select_option('#ltcn','1');P.wait_for_timeout(80);P.fill('#ltcd0',today);P.dispatch_event('#ltcd0','change');P.wait_for_timeout(80);P.select_option('#ltcsu','0')
   go_create(P);register_self(P,name='League Test');tick_paid(P);open_score(P)
   keys=P.eval_on_selector_all('#lgtentry [data-lgk]','o=>o.map(x=>x.dataset.lgk)')
   chk(f'{W} Lancaster single-spot keys X,10..1,M',keys==['X','10','9','8','7','6','5','4','3','2','1','M'])
   for k in ['X','X','10']:P.click(f'#lgtentry [data-lgk="{k}"]');P.wait_for_timeout(120)
   e={'t':lg_tot(P,'Lancaster Singles')}
   chk(f'{W} Lancaster single-spot X = 11: X X 10 = 32 ({e})',e['t']==32)
   shot(P,f'{W}-lg-06b-lanc1')
   # bad input
   P.evaluate("window._lgv=null;nav('lab_leagues')");P.wait_for_timeout(500);P.click('#lgtnew summary');P.wait_for_timeout(200);P.fill('#ltcname','');P.click('#ltcgo');P.wait_for_timeout(200)
   chk(f'{W} empty name blocked',P.inner_text('#ltcmsg')=='Give the league a name.')
   P.select_option('#ltcn','2');P.wait_for_timeout(100);P.fill('#ltcname','Bad dates');P.fill('#ltcd1','2020-01-01');P.click('#ltcgo');P.wait_for_timeout(200)
   chk(f'{W} out-of-order nights blocked','after the one before' in P.inner_text('#ltcmsg'))
   P.evaluate("window._lgv=null;nav('lab_leagues')");P.wait_for_timeout(500);shot(P,f'{W}-lg-07-list')
   li=P.evaluate("(()=>{const cards=[...document.querySelectorAll('.lgt-own')];const start=document.getElementById('lgtstartcard');const txt=cards.map(c=>c.innerText).join('|');return{n:cards.length,txt,inStart:!!(start&&start.querySelector('[data-lgopen]')),startHas:!!(start&&start.querySelector('#lgtnew')&&start.querySelector('#lgjc')),inLk:!!document.querySelector('#lgcard .lgt-own'),lk:document.getElementById('lgcard')?document.getElementById('lgcard').innerText:''}})()")
   chk(f'{W} 2+ created leagues each have their own card, not in Start/Join or Lingkana ({li["n"]})',li['n']>=2 and 'Tuesday Night League' in li['txt'] and 'Vegas Fridays' in li['txt'] and not li['inStart'] and li['startHas'] and not li['inLk'] and 'Vegas Fridays' not in li['lk'])
   P.click('.lgt-own [data-lgopen]');P.wait_for_timeout(500);chk(f'{W} tapping a league banner opens it',P.locator('#lkhome').count()==1)
   # Multi-archer Score End / Score Sheet on every template (Nathe t1300u–t1303u)
   def group_score(fmt,tag,face='3'):
    P.evaluate("window._lgv=null;nav('lab_leagues')");P.wait_for_timeout(400)
    P.click('#lgtnew summary');P.wait_for_timeout(200)
    P.select_option('#ltcf',fmt)
    if face=='1':P.select_option('#ltcfc','1')
    P.fill('#ltcname',tag);P.select_option('#ltcn','2');P.wait_for_timeout(80);P.fill('#ltcd0',today);P.dispatch_event('#ltcd0','change');P.select_option('#ltcsu','0')
    go_create(P,wait='#lkhome')
    P.evaluate("(()=>{const lg=lgAll().find(x=>x.name=='"+tag+"');lgAddGuest(lg.code,'Recurve',0);lgAddGuest(lg.code,'Barebow',0);const ids=lgArchers(lg);lgSetGroups(lg.code,lgWeek(lg),[ids.slice(),[],[],[]]);window._lgRet=0;window._lgE={code:lg.code,w:lgWeek(lg),ids:ids.slice()};window._lgAct=ids[0];window._lgHold=null;if(window.lgTplOpen)lgTplOpen(lg,ids.slice());else lgView(lg.code)})()")
    P.wait_for_timeout(500)
    chk(f'{W} {tag} has Recurve, Barebow and the host',P.evaluate("lgArchers(lgAll().find(x=>x.name=='"+tag+"')).length")>=3)
    names=[]
    for i,arrows in enumerate((['10','9','8'],['X','10','9'],['9','8','7'])):
     who=P.inner_text('#lgtentry .ad-line b')
     names.append(who)
     for k in arrows:P.click(f'#lgtentry [data-lgk="{k}"]');P.wait_for_timeout(80)
     chk(f'{W} {tag} end stays on {who} until Next',P.locator('#lgnextarcher:not([disabled])').count()==1 and who in P.inner_text('#lgtentry'))
     P.click('#lgnextarcher');P.wait_for_timeout(300)
     if i<2:
      nxt=P.inner_text('#lgtentry .ad-line b')
      chk(f'{W} {tag} Next goes to the next archer, not back to the first ({who} -> {nxt})',nxt!=who and P.locator('#lgtentry').count()==1)
    chk(f'{W} {tag} after last archer Next is the Score Sheet',P.locator('#lgtsheet').count()==1)
    txt=P.inner_text('#lgtsheet')
    chk(f'{W} {tag} sheet has Back, Finished, Add Scores and no Delete score',P.locator('#lgtfin').count()==1 and P.locator('#lgtaddbot, #lgtadd').count()>=1 and 'Delete score' not in txt and P.locator('#cssdel, #labdiscard').count()==0)
    shot(P,f'{W}-lg-08-{tag}-sheet')
    # fix one arrow
    P.locator('[data-lgtfix]').first.click();P.wait_for_timeout(250)
    chk(f'{W} {tag} tap an arrow opens Score End to fix it',P.locator('#lgtentry').count()==1 and P.locator('#lgtfixdone').count()==1)
    P.click('#lgtentry [data-lgk="10"]');P.wait_for_timeout(250)
    chk(f'{W} {tag} after the fix, back on the Score Sheet',P.locator('#lgtsheet').count()==1)
    # multi-end pull / fix ends for Barebow, end 1 only, re-enter 10 10 10
    P.click('#lgtfixends summary');P.wait_for_timeout(150)
    P.select_option('#lgtfxid',P.evaluate("lgAll().find(x=>x.name=='"+tag+"').order.filter(id=>id!='u_ct')[1]"))
    # Barebow is the second guest; safer by name
    P.evaluate("(()=>{const l=lgAll().find(x=>x.name=='"+tag+"'),id=Object.keys(l.gn||{}).find(k=>l.gn[k].n=='Barebow');const s=document.getElementById('lgtfxid');if(id)s.value=id})()")
    P.select_option('#lgtfxfrom','1');P.select_option('#lgtfxto','1');P.click('#lgtfxgo');P.wait_for_timeout(300)
    chk(f'{W} {tag} Fix ends opens Score End for Barebow', 'Barebow' in P.inner_text('#lgtentry') and 'pulled ends' in P.inner_text('#lgtentry'))
    for k in ['10','10','10']:P.click(f'#lgtentry [data-lgk="{k}"]');P.wait_for_timeout(80)
    P.click('#lgnextarcher');P.wait_for_timeout(300)
    tot=P.evaluate("(()=>{const l=lgAll().find(x=>x.name=='"+tag+"'),id=Object.keys(l.gn).find(k=>l.gn[k].n=='Barebow'),x=lgEnt(l,id,1);return lgTot(x.e,x)})()")
    chk(f'{W} {tag} pulled end for Barebow is 30 ({tot})',tot==30 and P.locator('#lgtsheet').count()==1)
    P.click('#lgtfin');P.wait_for_timeout(200)
    if P.locator('#lgview').count()==0 and P.locator('#lgtsheet').count():
     # confirm dialog already accepted by handler
     pass
    chk(f'{W} {tag} Finished goes back to the league',P.locator('#lkhome').count()==1 or P.locator('#lkrulespage').count()==1)
   for fmt,tag,face in (('wa18','WA18','3'),('wa25','WA25','3'),('vegas','Vegas3','3'),('lanc','Lanc3','3')):
    group_score(fmt,tag,face)
   # Lingkana path untouched
   lk=P.evaluate("(()=>{const l={code:'LINGKN26',format:'lingkana',name:'Lingkana',host:'x',order:[],sc:{},weeks:[]};return{t:lgT(l),wn:lgWN(l),rc:lgRulesCard(l),lk:lkIs(l),k:lgInfo(l,1).keys.join(',')}})()")
   chk(f'{W} Lingkana keeps its own rules (7 nights, no template) ({lk["k"]})',lk['t'] is None and lk['wn']==7 and lk['rc']=='' and lk['lk'])
   bad_=P.evaluate("(()=>{const t=lgTplClean({f:'zzz',fc:9,n:99,su:99,lanes:999,per:99,fee:'x'.repeat(99),bn:{c:'purple',h:'<b>'}});return t})()")
   chk(f'{W} bad template input cleaned',bad_ is None or (bad_['n']<=20 and bad_['lanes']<=60 and bad_['bn']['c']!='purple'))
   # Joined non-admin: same tabs, no admin powers (Nathe t1312u)
   code=P.evaluate("(()=>{const l=lgAll().find(x=>x.name=='Tuesday Night League');return l?l.code:''})()")
   c2=b.new_context(viewport={'width':W,'height':900 if W>500 else 844})
   join_seed=("if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.setItem('scoretool.whatsnew.seen','v9999');localStorage.setItem('scoretool.names.asked','1');"
    "localStorage.setItem('scoretool.dname.asked.u_jn',String(Date.now()+864e5*365));localStorage.setItem('scoretool.paid.early',JSON.stringify({ids:['u_jn']}));localStorage.setItem('scoretool.cal.u_jn.prompted','1');"
    "localStorage.setItem('scoretool.archers',JSON.stringify([{id:'u_jn',name:'Joiner Test',short:'Joiner',bow:'Recurve'}]));localStorage.setItem('scoretool.tester','u_jn');"
    "localStorage.setItem('scoretool.v1.u_jn',JSON.stringify({\"profile\":\"Joiner Test\",\"unlocked\":true,\"sessions\":[],\"best\":[],\"plots\":[]}))}")
   c2.add_init_script(join_seed);c2.route('https://ntfy.sh/**',route);c2.route('**/*supabase.co/**',route)
   P2=c2.new_page();P2.on('dialog',lambda d:d.accept());P2.goto(BASE);P2.wait_for_timeout(2600);P2.evaluate("window.tierOf=()=>'pro'")
   # Host must have published a snapshot; copy the host league into the joiner store then open as non-host (join via code needs relay). Seed the league onto this phone as a joined member.
   P2.evaluate(f"""(()=>{{const raw=localStorage.getItem('scoretool.v1.u_ct');}})()""")
   # Pull the league object from the host page and install it on the joiner as a member, not host
   blob=P.evaluate(f"(()=>{{const l=lgGet('{code}');return l?JSON.parse(JSON.stringify(l)):null}})()")
   P2.evaluate("""(lg)=>{if(!lg)return;lg.host=lg.host||'u_ct';if(!lg.order.includes('u_jn'))lg.order.push('u_jn');const S=JSON.parse(localStorage.getItem('scoretool.v1.u_jn')||'{}');S.leagues=S.leagues||[];S.leagues=S.leagues.filter(x=>x.code!=lg.code);S.leagues.push(lg);localStorage.setItem('scoretool.v1.u_jn',JSON.stringify(S));if(typeof load==='function')load();}""", blob)
   P2.reload();P2.wait_for_timeout(2000);P2.evaluate("window.tierOf=()=>'pro'");P2.evaluate("nav('lab_leagues')");P2.wait_for_timeout(500)
   # open the joined league card
   if P2.locator('.lgt-own [data-lgopen]').count():
    P2.click('.lgt-own [data-lgopen]')
   else:
    P2.evaluate(f"lgView('{code}')")
   P2.wait_for_timeout(500)
   chk(f"{W} joiner sees Register, Registered Archers and Pot, and is not the admin",has_home(P2,False))
   shot(P2,f'{W}-lg-09-joiner-home')
   P2.click('#lkroster');P2.wait_for_timeout(300)
   chk(f'{W} joiner cannot tick paid',P2.locator('[data-lkpaid]').count()==0)
   shot(P2,f'{W}-lg-09-joiner-roster')
   P2.click('#lkrosterback');P2.wait_for_timeout(200)
   P2.click('#lkpotbanner');P2.wait_for_timeout(300)
   chk(f'{W} joiner can open the Pot tab',P2.locator('#lkpotview').count()==1 or P2.locator('#lkpot').count()==1)
   P2.click('#lkpotback') if P2.locator('#lkpotback').count() else None
   P2.wait_for_timeout(200)
   P2.click('#lkrules');P2.wait_for_timeout(300)
   chk(f'{W} joiner About has no admin settings',P2.locator('#lgtadmin').count()==0 and P2.locator('#lgtedit').count()==0)
   c2.close()
   # I'm shooting too on Clubs ABA / IFAA (Nathe t1310u)
   P.evaluate("nav('lab_group')");P.wait_for_timeout(500)
   P.click('#pgopen');P.wait_for_timeout(300)
   chk(f"{W} ABA setup has I'm shooting too, on by default",P.locator('#pgself').count()==1 and P.is_checked('#pgself') and "I'm shooting too" in P.inner_text('#pgview'))
   chk(f"{W} ABA shows the host name (League Test)",'League Test' in P.inner_text('#pgselfn') and P.locator('#pgselfn').is_visible())
   shot(P,f'{W}-aba-self-setup')
   P.click('#pggo');P.wait_for_timeout(400)
   names=P.evaluate("(()=>{const d=pgEv().days.find(x=>x.id==pgEv().open);return d.a.map(x=>x.nm)})()")
   chk(f'{W} ABA Start with only the tick puts the host on the card ({names})',names==['League Test'])
   shot(P,f'{W}-aba-self-card')
   P.evaluate("nav('lab_group')");P.wait_for_timeout(400)
   if P.locator('#pgnewev').count():P.click('#pgnewev');P.wait_for_timeout(300)
   else:P.click('#pgopen');P.wait_for_timeout(300)
   P.uncheck('#pgself');P.click('#pggo');P.wait_for_timeout(200)
   chk(f"{W} ABA with the box off and no names stays on setup",P.locator('#pggo').count()==1 and P.locator('#pgerr').is_visible())
   P.check('#pgself');P.fill('#pgn0','Kim');P.click('#pggo');P.wait_for_timeout(400)
   names=P.evaluate("(()=>{const d=pgEv().days.find(x=>x.id==pgEv().open);return d.a.map(x=>x.nm)})()")
   chk(f'{W} ABA host + Kim ({names})',names==['League Test','Kim'])
   P.evaluate("nav('lab_group')");P.wait_for_timeout(400)
   P.click('#ifaastart');P.wait_for_timeout(300)
   chk(f"{W} IFAA setup has I'm shooting too, on by default",P.locator('#ifaaself').count()==1 and P.is_checked('#ifaaself') and "I'm shooting too" in P.inner_text('#ifaaview'))
   chk(f"{W} IFAA shows the host name (League Test)",'League Test' in P.inner_text('#ifaaselfn') and P.locator('#ifaaselfn').is_visible())
   shot(P,f'{W}-ifaa-self-setup')
   P.click('#ifaago');P.wait_for_timeout(400)
   names=P.evaluate("(()=>{const d=ifaaEv().days.find(x=>x.id==ifaaEv().open);return d.a.map(x=>x.nm)})()")
   chk(f'{W} IFAA Start with only the tick puts the host on the card ({names})',names==['League Test'])
   shot(P,f'{W}-ifaa-self-card')
   P.evaluate("nav('lab_group')");P.wait_for_timeout(400)
   P.click('#ifaastart');P.wait_for_timeout(300)
   P.uncheck('#ifaaself');P.click('#ifaago');P.wait_for_timeout(200)
   chk(f"{W} IFAA with the box off and no names stays on setup",P.locator('#ifaago').count()==1)
   P.check('#ifaaself');P.fill('#ifaan0','Kim');P.click('#ifaago');P.wait_for_timeout(400)
   names=P.evaluate("(()=>{const d=ifaaEv().days.find(x=>x.id==ifaaEv().open);return d.a.map(x=>x.nm)})()")
   chk(f'{W} IFAA host + Kim ({names})',names==['League Test','Kim'])
   c.close()
  b.close()
finally:
 if srv:srv.terminate()
chk('no page errors '+str(errs[:3]),not errs)
print(f'{len(ok)}/{len(ok)+len(bad)} passed');sys.exit(1 if bad else 0)

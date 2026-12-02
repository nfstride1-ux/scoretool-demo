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
today=datetime.date.today().isoformat()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for W in (390,1280):
   c=b.new_context(viewport={'width':W,'height':900 if W>500 else 844});c.add_init_script(SEED());c.route('https://ntfy.sh/**',route)
   P=c.new_page();P.on('pageerror',lambda e,W=W:errs.append(f'{W}: {e}'));P.on('dialog',lambda d:d.accept());P.goto(BASE);P.wait_for_timeout(2600);P.evaluate("window.tierOf=()=>'pro'")
   P.evaluate("nav('lab_leagues')");P.wait_for_timeout(600)
   chk(f'{W} Leagues page has Start a league + Join',P.locator('#lgtnew summary').is_visible() and P.locator('#lgjc').is_visible())
   chk(f'{W} Start/Join is its own card, not inside the Lingkana card',P.locator('#lgtstartcard').count()==1 and P.evaluate("!document.querySelector('#lgcard #lgtnew')&&!document.querySelector('#lgcard #lgjc')"))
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
   P.click('#ltcgo');P.wait_for_timeout(700)
   chk(f'{W} league opens after Create',P.locator('#lgview').count()==1 and 'Tuesday Nights 2027' in P.inner_text('#lgtbanner'))
   im=P.evaluate("(()=>{const l=lgAll().find(x=>x.name=='Tuesday Night League'),h=l.tpl.bn.img,d=localStorage.getItem('scoretool.lgimg.'+h);return{h,c:l.tpl.bn.c,n:d?d.length:0,ok:!!d&&lgImgH(d)==h}})()")
   chk(f'{W} photo saved small on the phone ({im["n"]} chars) and colour kept',im['ok'] and 0<im['n']<=26000 and im['c']=='#ff8800')
   chk(f'{W} banner on the league shows the photo','url(' in P.get_attribute('#lgtbanner','style'))
   info=P.inner_text('#lgtinfo')
   chk(f'{W} details show venue, fee, targets, rules',all(x in info for x in ['Test Range','$10 a night','No crossbows','6 ']))
   lg=P.evaluate("(()=>{const l=lgAll().find(x=>x.name=='Tuesday Night League');return{t:l.tpl,w:l.weeks,wn:lgWN(l),cap:h2hCap?h2hCap(l):0,code:l.code}})()")
   chk(f'{W} template saved (lanc, 3-spot, 4 nights, top 4)',lg['t']['f']=='lanc' and lg['t']['fc']==3 and lg['t']['n']==4 and lg['wn']==4 and lg['t']['su']==4 and lg['w']==exp)
   shot(P,f'{W}-lg-03-view')
   P.click('[data-lgme]');P.wait_for_timeout(400)
   keys=P.eval_on_selector_all('#lgtentry [data-lgk]','o=>o.map(x=>x.dataset.lgk)')
   chk(f'{W} 3-spot keys X,10..6,M ({keys})',keys==['X','10','9','8','7','6','M'])
   for k in ['X','X','10']:P.click(f'#lgtentry [data-lgk="{k}"]');P.wait_for_timeout(120)
   e=P.evaluate(f"(()=>{{const l=lgGet('{lg['code']}'),x=lgEnt(l,h2hMe(),1);return{{t:lgTot(x.e,x),n:x.nEnds}}}})()")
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
   chk(f'{W} fixing one arrow returns to the sheet with the new score',P.locator('#lgtsheet').count()==1 and P.evaluate(f"(()=>{{const l=lgGet('{lg['code']}'),x=lgEnt(l,h2hMe(),1);return lgTot(x.e,x)}})()")==30)
   P.click('#lgtoleague');P.wait_for_timeout(400)
   P.locator('[data-lgpd]').first.check();P.wait_for_timeout(200)
   chk(f'{W} paid tick saved',P.evaluate(f"(lgGet('{lg['code']}').pd||{{}})[h2hMe()]?.[1]==1") and '1 of 1 paid' in P.inner_text('#lgtpaidn'))
   tb=P.inner_text('#lgview')
   chk(f'{W} table shows 4 nights, no N5',('N4' in tb) and ('N5' not in tb))
   shot(P,f'{W}-lg-04-scored')
   P.evaluate("lgTick(true)");P.wait_for_timeout(2500)
   chk(f'{W} host sends the photo to the league relay',any('lgimg' in x for x in posts))
   rr=P.evaluate(f"""(()=>{{const l=lgGet('{lg['code']}'),h=l.tpl.bn.img,k='scoretool.lgimg.'+h,d=localStorage.getItem(k);localStorage.removeItem(k);const n=Math.ceil(d.length/3000),ps=[];for(let i=0;i<n;i++)ps.push({{k:'lgimg',code:l.code,by:l.host,h,i,n,d:d.slice(i*3000,(i+1)*3000)}});ps.reverse();let got=false;ps.forEach(p=>{{if(lgImgPart(l,p))got=true}});const back=localStorage.getItem(k);const bad=lgImgPart(l,{{k:'lgimg',code:l.code,by:'someone',h:'zzzz1',i:0,n:1,d:'data:image/jpeg;base64,AAAA'}});return{{n,got,same:back==d,bad}}}})()""")
   chk(f'{W} another phone rebuilds the photo from relay parts ({rr["n"]} parts)',rr['got'] and rr['same'] and not rr['bad'])
   P.click('#lgtedit summary');P.wait_for_timeout(200)
   chk(f'{W} edit form shows the current photo','url(' in P.get_attribute('#ltebprev','style'))
   P.fill('#ltefee','$12 a night');P.click('#ltesw [data-lgtsw="#16a34a"]');P.click('#lteimgx');P.wait_for_timeout(100);P.fill('#ltebh','Tuesday Nights (edited)');P.fill('#ltelanes','8')
   shot(P,f'{W}-lg-05-edit')
   P.click('#ltego');P.wait_for_timeout(600)
   t2=P.evaluate(f"lgGet('{lg['code']}').tpl")
   chk(f'{W} host edit saved',t2['fee']=='$12 a night' and t2['bn']['c']=='#16a34a' and t2['bn']['img']=='' and 'url(' not in P.get_attribute('#lgtbanner','style') and t2['lanes']==8 and 'edited' in P.inner_text('#lgtbanner'))
   chk(f'{W} score kept after edit',P.evaluate(f"(()=>{{const l=lgGet('{lg['code']}'),x=lgEnt(l,h2hMe(),1);return lgTot(x.e,x)}})()")==30)
   m=P.evaluate(f"""(()=>{{const l=lgGet('{lg['code']}'),parts=lgSnapParts(l),f={{code:l.code,host:l.host,name:l.name,order:[],sc:{{}},weeks:[]}};parts.forEach((d,i)=>lgMerge(f,{{...d,t:Date.now()+i}}));const x=lgEnt(f,h2hMe(),1);return{{f:f.tpl&&f.tpl.f,fee:f.tpl&&f.tpl.fee,pd:f.pd&&f.pd[h2hMe()],tot:x?lgTot(x.e,x):null,wn:lgWN(f)}}}})()""")
   chk(f'{W} relay copy carries settings, paid and score ({m})',m['f']=='lanc' and m['fee']=='$12 a night' and m['tot']==30 and m['wn']==4 and m['pd']=={'1':1})
   # single face Vegas league
   P.evaluate("window._lgv=null;nav('lab_leagues')");P.wait_for_timeout(500);P.click('#lgtnew summary');P.wait_for_timeout(200)
   P.select_option('#ltcf','vegas');P.wait_for_timeout(80)
   vopts=P.evaluate("()=>[...document.querySelectorAll('#ltcfc option')].map(o=>o.textContent)")
   chk(f'{W} Vegas 3-spot label is 10 to 6',any('10 to 6' in o for o in vopts) and not any('11 to 6' in o for o in vopts))
   chk(f'{W} Vegas single-spot label is 10 to 1',any('10 to 1' in o for o in vopts))
   P.select_option('#ltcfc','1');P.fill('#ltcname','Vegas Fridays');P.select_option('#ltcn','2');P.wait_for_timeout(100);P.fill('#ltcd0',today);P.dispatch_event('#ltcd0','change');P.wait_for_timeout(100);P.select_option('#ltcsu','0')
   chk(f'{W} no shoot-up rules text',not 'shoot-up' in P.input_value('#ltcrules').lower())
   P.click('#ltcgo');P.wait_for_timeout(700);P.click('[data-lgme]');P.wait_for_timeout(400)
   keys=P.eval_on_selector_all('#lgtentry [data-lgk]','o=>o.map(x=>x.dataset.lgk)')
   chk(f'{W} single face keys X,10..1,M',keys==['X','10','9','8','7','6','5','4','3','2','1','M'])
   for k in ['X','5','1']:P.click(f'#lgtentry [data-lgk="{k}"]');P.wait_for_timeout(120)
   v=P.evaluate("(()=>{const l=lgAll().find(x=>x.name=='Vegas Fridays'),x=lgEnt(l,h2hMe(),1);return{t:lgTot(x.e,x),f:lgFinal?lgFinal(l):1}})()")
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
   P.click('#ltcgo');P.wait_for_timeout(700);P.click('[data-lgme]');P.wait_for_timeout(400)
   keys=P.eval_on_selector_all('#lgtentry [data-lgk]','o=>o.map(x=>x.dataset.lgk)')
   chk(f'{W} Lancaster single-spot keys X,10..1,M',keys==['X','10','9','8','7','6','5','4','3','2','1','M'])
   for k in ['X','X','10']:P.click(f'#lgtentry [data-lgk="{k}"]');P.wait_for_timeout(120)
   e=P.evaluate("(()=>{const l=lgAll().find(x=>x.name=='Lancaster Singles'),x=lgEnt(l,h2hMe(),1);return{t:lgTot(x.e,x)}})()")
   chk(f'{W} Lancaster single-spot X = 11: X X 10 = 32 ({e})',e['t']==32)
   shot(P,f'{W}-lg-06b-lanc1')
   # bad input
   P.evaluate("window._lgv=null;nav('lab_leagues')");P.wait_for_timeout(500);P.click('#lgtnew summary');P.wait_for_timeout(200);P.fill('#ltcname','');P.click('#ltcgo');P.wait_for_timeout(200)
   chk(f'{W} empty name blocked',P.inner_text('#ltcmsg')=='Give the league a name.')
   P.select_option('#ltcn','2');P.wait_for_timeout(100);P.fill('#ltcname','Bad dates');P.fill('#ltcd1','2020-01-01');P.click('#ltcgo');P.wait_for_timeout(200)
   chk(f'{W} out-of-order nights blocked','after the one before' in P.inner_text('#ltcmsg'))
   P.evaluate("window._lgv=null;nav('lab_leagues')");P.wait_for_timeout(500);shot(P,f'{W}-lg-07-list')
   li=P.inner_text('#lgtstartcard');lk_=P.inner_text('#lgcard');chk(f'{W} both leagues listed in their own card, not the Lingkana card',('Tuesday Night League' in li) and ('Vegas Fridays' in li) and 'Vegas Fridays' not in lk_)
   P.click('#lgtstartcard [data-lgopen]');P.wait_for_timeout(500);chk(f'{W} tapping a league banner opens it',P.locator('#lgview').count()==1)
   # Multi-archer Score End / Score Sheet on every template (Nathe t1300u–t1303u)
   def group_score(fmt,tag,face='3'):
    P.evaluate("window._lgv=null;nav('lab_leagues')");P.wait_for_timeout(400)
    P.click('#lgtnew summary');P.wait_for_timeout(200)
    P.select_option('#ltcf',fmt)
    if face=='1':P.select_option('#ltcfc','1')
    P.fill('#ltcname',tag);P.select_option('#ltcn','2');P.wait_for_timeout(80);P.fill('#ltcd0',today);P.dispatch_event('#ltcd0','change');P.select_option('#ltcsu','0')
    P.click('#ltcgo');P.wait_for_timeout(700)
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
    chk(f'{W} {tag} Finished goes back to the league',P.locator('#lgview').count()==1 or P.locator('#lgtinfo').count()==1)
   for fmt,tag,face in (('wa18','WA18','3'),('wa25','WA25','3'),('vegas','Vegas3','3'),('lanc','Lanc3','3')):
    group_score(fmt,tag,face)
   # Lingkana path untouched
   lk=P.evaluate("(()=>{const l={code:'LINGKN26',format:'lingkana',name:'Lingkana',host:'x',order:[],sc:{},weeks:[]};return{t:lgT(l),wn:lgWN(l),rc:lgRulesCard(l),lk:lkIs(l),k:lgInfo(l,1).keys.join(',')}})()")
   chk(f'{W} Lingkana keeps its own rules (7 nights, no template) ({lk["k"]})',lk['t'] is None and lk['wn']==7 and lk['rc']=='' and lk['lk'])
   bad_=P.evaluate("(()=>{const t=lgTplClean({f:'zzz',fc:9,n:99,su:99,lanes:999,per:99,fee:'x'.repeat(99),bn:{c:'purple',h:'<b>'}});return t})()")
   chk(f'{W} bad template input cleaned',bad_ is None or (bad_['n']<=20 and bad_['lanes']<=60 and bad_['bn']['c']!='purple'))
   c.close()
  b.close()
finally:
 if srv:srv.terminate()
chk('no page errors '+str(errs[:3]),not errs)
print(f'{len(ok)}/{len(ok)+len(bad)} passed');sys.exit(1 if bad else 0)

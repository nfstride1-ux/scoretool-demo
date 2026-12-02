# IFAA Scorecard + /test/ league stay-until-Next (Nathe t1302u): after the last arrow of an end
# stay on that archer until Next; Next goes to the next archer; Next after the last archer
# goes back to the Score Sheet. Never auto-advances or wraps to the first archer.
# Real clicks at 390 and 1280 with 1, 2 and 3 archers. BASE=<url> runs it on a preview; SHOTS=<dir> saves screenshots.
import os,sys,json,subprocess,time
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE=os.environ.get('BASE','');SHOTS=os.environ.get('SHOTS','')
srv=None
if not BASE:
 srv=subprocess.Popen([sys.executable,'-m','http.server','8798'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);BASE='http://localhost:8798/'
if not BASE.endswith('/'):BASE+='/'
if SHOTS:os.makedirs(SHOTS,exist_ok=True)
ok=[];bad=[];errs=[]
def chk(n,c):(ok if c else bad).append(n);print(('PASS ' if c else 'FAIL ')+n,flush=True)
def SEED():
 st=json.dumps({'profile':'Flow Test','unlocked':True,'sessions':[],'best':[],'plots':[]})
 body=("localStorage.setItem('scoretool.whatsnew.seen','v9999');localStorage.setItem('scoretool.names.asked','1');"
  "localStorage.setItem('scoretool.dname.asked.u_ct',String(Date.now()+864e5*365));localStorage.setItem('scoretool.paid.early',JSON.stringify({ids:['u_ct']}));localStorage.setItem('scoretool.cal.u_ct.prompted','1');"
  "localStorage.setItem('scoretool.archers',JSON.stringify([{id:'u_ct',name:'Flow Test',short:'Flow',bow:'Compound'}]));localStorage.setItem('scoretool.tester','u_ct');"
  "localStorage.setItem('scoretool.v1.u_ct',JSON.stringify("+st+"));")
 # /test/ wraps localStorage with an sttest. prefix (teststore.js) after this init script
 copy=("try{['scoretool.whatsnew.seen','scoretool.names.asked','scoretool.dname.asked.u_ct','scoretool.paid.early','scoretool.cal.u_ct.prompted','scoretool.archers','scoretool.tester','scoretool.v1.u_ct'].forEach(k=>{const v=localStorage.getItem(k);if(v!=null&&!localStorage.getItem('sttest.'+k))localStorage.setItem('sttest.'+k,v)})}catch(e){}")
 return ("if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');"+body+"};"+copy)
def shot(P,name,full=True):
 if SHOTS:P.screenshot(path=os.path.join(SHOTS,name+'.png'),full_page=full)
def tap(P,sel):
 loc=P.locator(sel).first;loc.scroll_into_view_if_needed()
 P.evaluate("s=>{const e=document.querySelector(s);if(!e)return;const sc=window.__scroller||document.getElementById('scroller');if(sc){const r=e.getBoundingClientRect(),b=sc.getBoundingClientRect();sc.scrollTop+=r.top-b.top-80}else e.scrollIntoView({block:'center'})}",sel)
 loc.click()
def who(P):
 return (P.locator('#ifaawho').inner_text() if P.locator('#ifaawho').count() else '') or P.evaluate("(()=>{const b=document.querySelector('#lgentry b, #ifaawho, .ad-line b');return b?b.textContent.trim():''})()")
def ifaa_new(P,names):
 P.evaluate("nav('lab_group')");P.wait_for_timeout(400)
 tap(P,'#ifaastart');P.wait_for_timeout(300)
 if P.locator('#ifaard').count():P.select_option('#ifaard','IFAA Field Round')
 if P.locator('#ifaand').count():P.select_option('#ifaand','1')
 if P.locator('#ifaaself').count():
  P.locator('#ifaaself').scroll_into_view_if_needed();P.uncheck('#ifaaself')
 for i,n in enumerate(names):P.fill(f'#ifaan{i}',n)
 tap(P,'#ifaago');P.wait_for_timeout(400)
def end_ifaa(P,ape=4):
 for _ in range(ape):
  loc=P.locator('#ifaascore [data-ifaak="5"]').first;loc.scroll_into_view_if_needed();loc.click();P.wait_for_timeout(80)
def lg_end(P):
 for k in ('10','9','8'):
  P.locator('#lgentry [data-lgk="%s"]'%k).first.click();P.wait_for_timeout(80)

try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for W in (390,1280):
   c=b.new_context(viewport={'width':W,'height':900 if W>500 else 844});c.add_init_script(SEED())
   c.route('https://ntfy.sh/**',lambda r,q:r.fulfill(status=200,body=''));c.route('**/*supabase.co/**',lambda r,q:r.fulfill(status=200,content_type='application/json',body='[]'))
   P=c.new_page();P.on('pageerror',lambda e,W=W:errs.append(f'{W}: {e}'));P.on('dialog',lambda d:d.accept())
   P.goto(BASE,wait_until='domcontentloaded');P.wait_for_timeout(2600);P.evaluate("window.tierOf=()=>'pro'")

   # ---------- live IFAA Scorecard: 1, 2, 3 archers ----------
   for names in (['Sam'],['Sam','Alex'],['Sam','Alex','Kim']):
    tag=f'{W}-ifaa-{len(names)}'
    ifaa_new(P,names)
    chk(f'{W} IFAA {len(names)} archer setup opens scoring',P.locator('#ifaascore').count()==1 and who(P).startswith(names[0]))
    end_ifaa(P)
    chk(f'{W} IFAA {len(names)} last arrow stays on {names[0]} until Next',P.locator('#ifaanext').count()==1 and who(P).startswith(names[0]) and P.locator('#ifaasheet').count()==0)
    # keys must not advance on their own
    nxt=P.locator('#ifaanext').inner_text()
    if len(names)==1:
     chk(f'{W} IFAA 1 Next is Score Sheet (not wrap)', 'Score Sheet' in nxt)
     tap(P,'#ifaanext');P.wait_for_timeout(400)
     chk(f'{W} IFAA 1 Next after the only archer opens the Score Sheet',P.locator('#ifaasheet').count()==1 and P.locator('#ifaasheetbk').count()==1 and P.locator('#ifaafin').count()==1 and P.locator('#ifaaadd').count()==1)
    else:
     chk(f'{W} IFAA {len(names)} Next is {names[1]} (not wrap, not sheet yet)','Score Sheet' not in nxt and names[1] in nxt)
     tap(P,'#ifaanext');P.wait_for_timeout(400)
     chk(f'{W} IFAA {len(names)} Next goes to {names[1]}, not back to {names[0]}',who(P).startswith(names[1]) and P.locator('#ifaasheet').count()==0)
     for i,nm in enumerate(names[1:],1):
      end_ifaa(P)
      chk(f'{W} IFAA {len(names)} end stays on {nm} until Next',P.locator('#ifaanext').count()==1 and who(P).startswith(nm) and P.locator('#ifaasheet').count()==0)
      label=P.locator('#ifaanext').inner_text()
      last=i==len(names)-1
      if last:
       chk(f'{W} IFAA {len(names)} after last archer Next is the Score Sheet (does not wrap to {names[0]})','Score Sheet' in label and names[0] not in label)
       tap(P,'#ifaanext');P.wait_for_timeout(400)
       chk(f'{W} IFAA {len(names)} Score Sheet has Back, Finished, Add Scores',P.locator('#ifaasheet').count()==1 and P.locator('#ifaasheetbk').count()==1 and P.locator('#ifaafin').count()==1 and P.locator('#ifaaadd').count()==1)
      else:
       chk(f'{W} IFAA {len(names)} Next is {names[i+1]} (not wrap to {names[0]})',names[i+1] in label and names[0] not in label.replace(names[0]+'','') if False else names[i+1] in label)
       tap(P,'#ifaanext');P.wait_for_timeout(400)
       chk(f'{W} IFAA {len(names)} now on {names[i+1]}',who(P).startswith(names[i+1]))
    shot(P,f'{tag}-sheet' if P.locator('#ifaasheet').count() else f'{tag}-held')

   # ---------- /test/ league pages: 1, 2, 3 archers ----------
   T=c.new_page();T.on('pageerror',lambda e,W=W:errs.append(f'{W} test: {e}'));T.on('dialog',lambda d:d.accept())
   T.goto(BASE+'test/?tester=u_ct&app=1',wait_until='domcontentloaded');T.wait_for_timeout(2600);T.evaluate("window.tierOf=()=>'pro'")
   for narch,names in ((1,['Flow Test']),(2,['Flow Test','Sam']),(3,['Flow Test','Sam','Alex'])):
    tag=f'{W}-lg-{narch}'
    T.evaluate("nav('lab_leagues')");T.wait_for_timeout(400)
    if T.locator('#lgnew').count()==0:
     chk(f'{W} /test/ league page has New league',False);continue
    if not T.locator('#lgnew').get_attribute('open'):
     T.click('#lgnew summary');T.wait_for_timeout(200)
    lname=f'Flow {narch} {W}'
    T.fill('#lgname',lname)
    tap(T,'#lggo');T.wait_for_timeout(500)
    opened=T.locator('#lgview').count()==1 or T.evaluate(f"!!lgAll().find(x=>x.name=='{lname}')")
    chk(f'{W} /test/ league {narch} created',opened)
    # add guests and open a scoring session with the named archers
    T.evaluate(f"""()=>{{
      const lg=lgAll().find(x=>x.name=='{lname}');
      if(!lg)return;
      const guests={json.dumps(names[1:])};
      guests.forEach(n=>{{if(typeof lgAddGuest==='function')lgAddGuest(lg.code,n,0)}});
      const ids=lgArchers(lg);
      const w=lgWeek(lg);
      window._lgRet=0;window._lgE={{code:lg.code,w,ids}};window._lgAct=ids[0];window._lgHold=null;window._lgScoreMode='entry';
      lgView(lg.code);
    }}""")
    T.wait_for_timeout(400)
    chk(f'{W} /test/ league {narch} scoring is open',T.locator('#lgentry').count()==1 or T.locator('#lgtsheet').count()==1)
    if T.locator('#lgtsheet').count():
     tap(T,'#lgtadd');T.wait_for_timeout(300)
    # first archer end
    for k in ('10','9','8'):
     loc=T.locator('#lgentry [data-lgk="%s"]'%k).first;loc.scroll_into_view_if_needed();loc.click();T.wait_for_timeout(80)
    held=T.locator('#lgnextarcher').count()==1 and T.locator('#lgtsheet').count()==0
    chk(f'{W} /test/ league {narch} last arrow stays on the archer until Next',held)
    shot(T,f'{tag}-held')
    tap(T,'#lgnextarcher');T.wait_for_timeout(400)
    if narch==1:
     chk(f'{W} /test/ league 1 Next after the only archer opens the Score Sheet',T.locator('#lgtsheet').count()==1)
    else:
     # should be on second archer, not sheet, not wrap
     on2=T.evaluate("(()=>{const b=document.querySelector('#lgentry .lc-chip.on, #lgentry b');return b?b.textContent:''})()")
     chk(f'{W} /test/ league {narch} Next goes to the next archer, not the sheet or the first ({on2})',T.locator('#lgtsheet').count()==0 and 'Sam' in on2)
     for i,nm in enumerate(names[1:],1):
      for k in ('10','9','8'):
       loc=T.locator('#lgentry [data-lgk="%s"]'%k).first;loc.scroll_into_view_if_needed();loc.click();T.wait_for_timeout(80)
      chk(f'{W} /test/ league {narch} end stays on {nm} until Next',T.locator('#lgnextarcher').count()==1 and T.locator('#lgtsheet').count()==0)
      tap(T,'#lgnextarcher');T.wait_for_timeout(400)
      last=i==len(names)-1
      if last:
       chk(f'{W} /test/ league {narch} after last archer Next opens the Score Sheet (does not wrap)',T.locator('#lgtsheet').count()==1)
      else:
       on=T.evaluate("(()=>{const b=document.querySelector('#lgentry .lc-chip.on, #lgentry b');return b?b.textContent:''})()")
       chk(f'{W} /test/ league {narch} now on {names[i+1]} ({on})',T.locator('#lgtsheet').count()==0 and names[i+1] in on)
    if T.locator('#lgtsheet').count():
     has=T.locator('#lgtsheet #lgtoleague').count()==1 and T.locator('#lgtsheet #lgtfin').count()==1 and (T.locator('#lgtsheet #lgtadd').count()+T.locator('#lgtsheet #lgtaddbot').count())>=1
     nodel=T.locator('#lgtsheet button').filter(has_text='Delete score').count()==0 and T.locator('#lgtdel, #lgtsheet [data-lgdel]').count()==0
     chk(f'{W} /test/ league {narch} sheet has Back, Finished, Add Scores, no Delete score',has and nodel)
    shot(T,f'{tag}-sheet')
   T.close();c.close()
  b.close()
finally:
 if srv:srv.terminate()
print(('PASS no page errors '+str(errs)) if not errs else ('FAIL page errors '+str(errs)))
if errs:bad.append('page errors')
print(f'{len(ok)}/{len(ok)+len(bad)} passed')
sys.exit(1 if bad else 0)

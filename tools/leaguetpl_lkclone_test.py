# Side-by-side: live-style Lingkana screens vs a template league, at 390 and 1280.
# Read-only on Lingkana (no register, paid ticks, or passcode). SHOTS= dir required.
import os,sys,json,subprocess,time,datetime
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE=os.environ.get('BASE','');SHOTS=os.environ.get('SHOTS','')
if not SHOTS:
  print('Set SHOTS=');sys.exit(2)
os.makedirs(SHOTS,exist_ok=True)
srv=None
if not BASE:
  srv=subprocess.Popen([sys.executable,'-m','http.server','8796'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);BASE='http://localhost:8796/'
ok=[];bad=[]
def chk(n,c):(ok if c else bad).append(n);print(('PASS ' if c else 'FAIL ')+n,flush=True)

def SEED(uid='u_ct',name='League Test',short='League'):
  st=json.dumps({'profile':name,'unlocked':True,'sessions':[],'best':[],'plots':[]})
  return ("if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.setItem('scoretool.whatsnew.seen','v9999');localStorage.setItem('scoretool.names.asked','1');"
   f"localStorage.setItem('scoretool.dname.asked.{uid}',String(Date.now()+864e5*365));localStorage.setItem('scoretool.paid.early',JSON.stringify({{ids:['{uid}']}}));"
   f"localStorage.setItem('scoretool.cal.{uid}.prompted','1');"
   f"localStorage.setItem('scoretool.archers',JSON.stringify([{{id:'{uid}',name:{json.dumps(name)},short:{json.dumps(short)},bow:'Compound'}}]));"
   f"localStorage.setItem('scoretool.tester','{uid}');localStorage.setItem('scoretool.v1.{uid}',JSON.stringify("+st+"))}")

def label_pair(left,right,out,cap_l='Lingkana',cap_r='Template'):
  L=Image.open(left).convert('RGB');R=Image.open(right).convert('RGB')
  h=max(L.height,R.height);w=L.width+R.width+24
  pad=36
  im=Image.new('RGB',(w,h+pad),(248,248,248))
  d=ImageDraw.Draw(im)
  try:font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
  except Exception:font=ImageFont.load_default()
  d.text((8,8),cap_l,fill=(20,20,20),font=font)
  d.text((L.width+32,8),cap_r,fill=(20,20,20),font=font)
  im.paste(L,(0,pad));im.paste(R,(L.width+24,pad))
  im.save(out)

def shot(P,path,full=True):
  P.screenshot(path=path,full_page=full)

def buttons(P,root='#lkhome'):
  return P.evaluate("""(root)=>{const el=document.querySelector(root)||document.querySelector('#app');
    return [...(el||document.body).querySelectorAll('button, a.lk-btn, .lk-btn')].map(b=>(b.innerText||'').replace(/\\s+/g,' ').trim()).filter(Boolean)}""",root)

SCREENS=[
  ('home','#lkhome',['Login to Event','Event Registration','Review Scoresheets','Registered Archers','About','Back to ScoreTool','Get ScoreTool','Prize Pot']),
  ('login','#lkliteloginpage',['Score tonight','Select Event','Shoot night','Scoring passcode','Host or returning archer? Sign in with a PIN','Pick a target']),
  ('register','#lkregpage',['Pick your night','Already registered','New archer','Registration QR','Register']),
  ('review','#lkresults',['Review Scoresheets','Latest scores','League Ladder']),
  ('roster','#lkrosterpage',['Registered Archers']),
  ('about','#lkrulespage',['About']),
  ('pot','#lkpotview',['Prize Pot']),
]

try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for W in (390,1280):
      H=900 if W>500 else 844
      c=b.new_context(viewport={'width':W,'height':H});c.add_init_script(SEED());c.route('https://ntfy.sh/**',lambda r:r.fulfill(status=200,body=''));c.route('**/*supabase.co/**',lambda r:r.fulfill(status=200,content_type='application/json',body='[]'))
      P=c.new_page();P.goto(BASE);P.wait_for_timeout(2400);P.evaluate("window.tierOf=()=>'pro'")
      # Lingkana, read-only
      P.evaluate("lkFlowHome('LINGKN26')");P.wait_for_timeout(600)
      chk(f'{W} Lingkana home has the standard buttons',all(x in P.inner_text('#lkhome') for x in ['Login to Event','Event Registration','Review Scoresheets','Registered Archers','About','Get ScoreTool']))
      shot(P,os.path.join(SHOTS,f'{W}-lk-home.png'))
      P.click('#lklogin');P.wait_for_selector('#lkliteloginpage',timeout=8000);P.wait_for_timeout(200)
      lkt=P.inner_text('#lkliteloginpage').lower();chk(f'{W} Lingkana login is Score tonight','score tonight' in lkt and 'select event' in lkt and 'shoot night' in lkt and P.locator('#lkfulllogin').count()==1 and P.locator('#lkpwgo').count()==1)
      shot(P,os.path.join(SHOTS,f'{W}-lk-login.png'))
      P.click('#lkloginback');P.wait_for_timeout(300)
      P.click('#lkereg');P.wait_for_selector('#lkregpage',timeout=8000);P.wait_for_timeout(200)
      txt=P.inner_text('#lkregpage')
      chk(f'{W} Lingkana registration has pick night + PIN + new archer + QR',all(s in txt.lower() for s in ['pick your night','already registered','new archer','registration qr']))
      shot(P,os.path.join(SHOTS,f'{W}-lk-register.png'))
      P.click('#lkregback');P.wait_for_timeout(300)
      P.click('#lkreview');P.wait_for_selector('#lkresults',timeout=8000);P.wait_for_timeout(200)
      shot(P,os.path.join(SHOTS,f'{W}-lk-review.png'))
      if P.locator('#lkresback').count():P.click('#lkresback')
      P.wait_for_timeout(300)
      P.click('#lkroster');P.wait_for_selector('#lkrosterpage',timeout=8000);P.wait_for_timeout(200)
      shot(P,os.path.join(SHOTS,f'{W}-lk-roster.png'))
      P.click('#lkrosterback');P.wait_for_timeout(300)
      P.click('#lkrules');P.wait_for_selector('#lkrulespage',timeout=8000);P.wait_for_timeout(200)
      shot(P,os.path.join(SHOTS,f'{W}-lk-about.png'))
      P.click('#lkruleback');P.wait_for_timeout(300)
      if P.locator('#lkpotbanner').count():
        P.click('#lkpotbanner');P.wait_for_timeout(400)
        shot(P,os.path.join(SHOTS,f'{W}-lk-pot.png'))
        if P.locator('#lkpotback').count():P.click('#lkpotback');P.wait_for_timeout(300)
      # Leave Lingkana without the #lk-home hash (that would open the public event list).
      P.evaluate("""()=>{window._lkLeftHome=1;window._lkCtx=null;window._lkEvent=null;
        try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}
        if(typeof hideChrome==='function')hideChrome(false);window._lkFlow=false;
        nav('lab_leagues');}""")
      P.wait_for_selector('#lgtnew',timeout=8000);P.wait_for_timeout(300)
      P.click('#lgtnew summary');P.wait_for_timeout(200)
      today=datetime.date.today().isoformat()
      P.fill('#ltcname','Tuesday Clone')
      P.fill('#ltcvenue','Test Range, 1 Field Rd');P.fill('#ltctime','6:30 pm')
      P.select_option('#ltcn','4');P.wait_for_timeout(100);P.fill('#ltcd0',today);P.dispatch_event('#ltcd0','change')
      P.fill('#ltcfee','$10 a night');P.fill('#ltclanes','6')
      P.click('#ltcgo');P.wait_for_selector('#lkhome',timeout=8000);P.wait_for_timeout(400)
      home=P.inner_text('#lkhome')
      chk(f'{W} template home matches Lingkana button list',all(s in home.lower() for s in ['login to event','event registration','review scoresheets','registered archers','about','get scoretool','prize pot']))
      chk(f'{W} template home has no extra settings/code cards','Edit league settings' not in home and 'Refresh now' not in home and 'All leagues' not in home and 'You are the admin' not in home)
      chk(f'{W} template home uses Lingkana flow chrome',P.evaluate("document.body.classList.contains('lk-flow')") and P.locator('#lkhome.lkf, .lkf#lkhome').count()>=1)
      shot(P,os.path.join(SHOTS,f'{W}-tpl-home.png'))
      P.click('#lklogin');P.wait_for_selector('#lkliteloginpage',timeout=8000);P.wait_for_timeout(200)
      ltxt=P.inner_text('#lkliteloginpage')
      chk(f'{W} template login is Score tonight', all(s in ltxt.lower() for s in ['score tonight','select event','shoot night','scoring passcode','host or returning archer','sign in with a pin','pick a target']))
      chk(f'{W} template login is not the old phone-grid page','Who has paid' not in ltxt and 'Phone 1' not in ltxt and 'shared phone' not in ltxt.lower())
      shot(P,os.path.join(SHOTS,f'{W}-tpl-login.png'))
      P.click('#lkloginback');P.wait_for_timeout(300)
      P.click('#lkereg');P.wait_for_selector('#lkregpage',timeout=8000);P.wait_for_timeout(200)
      rtxt=P.inner_text('#lkregpage')
      chk(f'{W} template registration matches Lingkana sections',all(s in rtxt.lower() for s in ['pick your night','already registered','new archer','registration qr','4-digit pin','bow type']))
      shot(P,os.path.join(SHOTS,f'{W}-tpl-register.png'))
      P.click('#lkregback');P.wait_for_timeout(300)
      P.click('#lkreview');P.wait_for_selector('#lkresults',timeout=8000);P.wait_for_timeout(200)
      chk(f'{W} template review is the Lingkana scoresheets page',P.locator('#lkresults').count()==1 and 'Latest scores' in P.inner_text('#lkresults') and 'League Ladder' in P.inner_text('#lkresults'))
      shot(P,os.path.join(SHOTS,f'{W}-tpl-review.png'))
      P.click('#lkresback');P.wait_for_timeout(300)
      P.click('#lkroster');P.wait_for_selector('#lkrosterpage',timeout=8000);P.wait_for_timeout(200)
      chk(f'{W} template roster is the Lingkana Registered Archers page',P.locator('#lkrosterpage').count()==1 and 'registered archers' in P.inner_text('#lkrosterpage').lower())
      # admin can tick
      chk(f'{W} template admin roster can tick paid (or is empty with the table)',P.locator('#lkrosterpage table').count()==1)
      shot(P,os.path.join(SHOTS,f'{W}-tpl-roster.png'))
      P.click('#lkrosterback');P.wait_for_timeout(300)
      P.click('#lkrules');P.wait_for_selector('#lkrulespage',timeout=8000);P.wait_for_timeout(200)
      chk(f'{W} template About is the Lingkana About page with admin settings inside',P.locator('#lkrulespage').count()==1 and P.locator('#lgtadmin').count()==1 and P.locator('#lgcode').count()==1)
      shot(P,os.path.join(SHOTS,f'{W}-tpl-about.png'))
      P.click('#lkruleback');P.wait_for_timeout(300)
      P.click('#lkpotbanner');P.wait_for_timeout(400)
      chk(f'{W} template Prize Pot uses the Lingkana pot page',P.locator('#lkpotview').count()==1 and 'prize pot' in P.inner_text('#lkpotview').lower())
      shot(P,os.path.join(SHOTS,f'{W}-tpl-pot.png'))
      if P.locator('#lkpotback').count():P.click('#lkpotback');P.wait_for_timeout(200)
      # side-by-side
      for name in ('home','login','register','review','roster','about','pot'):
        a=os.path.join(SHOTS,f'{W}-lk-{name}.png');bth=os.path.join(SHOTS,f'{W}-tpl-{name}.png')
        if os.path.exists(a) and os.path.exists(bth):
          label_pair(a,bth,os.path.join(SHOTS,f'{W}-cmp-{name}.png'))
      # joiner, 1 league
      blob=P.evaluate("(()=>{const l=lgAll().find(x=>x.name=='Tuesday Clone');return l?JSON.parse(JSON.stringify(l)):null})()")
      c2=b.new_context(viewport={'width':W,'height':H});c2.add_init_script(SEED('u_jn','Joiner Test','Joiner'));c2.route('https://ntfy.sh/**',lambda r:r.fulfill(status=200,body=''));c2.route('**/*supabase.co/**',lambda r:r.fulfill(status=200,content_type='application/json',body='[]'))
      P2=c2.new_page();P2.goto(BASE);P2.wait_for_timeout(2000);P2.evaluate("window.tierOf=()=>'pro'")
      P2.evaluate("""(lg)=>{if(!lg)return;lg.host=lg.host||'u_ct';const S=JSON.parse(localStorage.getItem('scoretool.v1.u_jn')||'{}');S.leagues=S.leagues||[];S.leagues.push(lg);localStorage.setItem('scoretool.v1.u_jn',JSON.stringify(S));if(typeof load==='function')load();}""",blob)
      P2.reload();P2.wait_for_timeout(1800);P2.evaluate("window.tierOf=()=>'pro'");P2.evaluate("nav('lab_leagues')");P2.wait_for_timeout(500)
      if P2.locator('.lgt-own [data-lgopen]').count():P2.click('.lgt-own [data-lgopen]')
      else:P2.evaluate("(c)=>lkFlowHome(c)",blob['code'] if blob else '')
      P2.wait_for_timeout(500)
      jhome=P2.inner_text('#lkhome') if P2.locator('#lkhome').count() else ''
      chk(f'{W} joiner home matches Lingkana buttons, no admin cards',all(s in jhome for s in ['Login to Event','Event Registration','About','Get ScoreTool']) and 'Edit league settings' not in jhome)
      shot(P2,os.path.join(SHOTS,f'{W}-join-home.png'))
      P2.click('#lklogin');P2.wait_for_selector('#lkliteloginpage',timeout=8000)
      chk(f'{W} joiner login is Score tonight','score tonight' in P2.inner_text('#lkliteloginpage').lower())
      shot(P2,os.path.join(SHOTS,f'{W}-join-login.png'))
      P2.click('#lkloginback');P2.wait_for_timeout(200)
      P2.click('#lkereg');P2.wait_for_selector('#lkregpage',timeout=8000)
      shot(P2,os.path.join(SHOTS,f'{W}-join-register.png'))
      P2.click('#lkregback');P2.wait_for_timeout(200)
      P2.click('#lkroster');P2.wait_for_selector('#lkrosterpage',timeout=8000)
      chk(f'{W} joiner cannot tick paid',P2.locator('#lkrosterpage [data-lkpaid]').count()==0)
      shot(P2,os.path.join(SHOTS,f'{W}-join-roster.png'))
      P2.click('#lkrosterback');P2.wait_for_timeout(200)
      P2.click('#lkrules');P2.wait_for_selector('#lkrulespage',timeout=8000)
      chk(f'{W} joiner About has no admin settings',P2.locator('#lgtadmin').count()==0)
      shot(P2,os.path.join(SHOTS,f'{W}-join-about.png'))
      for name in ('home','login','register','roster','about'):
        a=os.path.join(SHOTS,f'{W}-lk-{name}.png');bth=os.path.join(SHOTS,f'{W}-join-{name}.png')
        if os.path.exists(a) and os.path.exists(bth):
          label_pair(a,bth,os.path.join(SHOTS,f'{W}-cmp-join-{name}.png'),cap_r='Joiner template')
      c2.close();c.close()
    b.close()
finally:
  if srv:srv.terminate()
print(f'{len(ok)}/{len(ok)+len(bad)} passed')
if bad:
  print('FAILS:');[print(' -',x) for x in bad]
sys.exit(1 if bad else 0)

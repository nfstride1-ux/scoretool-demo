# ABA Pick event lists only ABA calendar events (2 Dec 2026, Nathe t1306u / t1308u).
# Real clicks at 390 and 1280: Just me ABA scorecard and a casual ABA shoot.
# Confirms Indoor/Target events from the video are absent, and ABA events on a date that has them are listed.
# BASE=<url> runs it on a preview; SHOTS=<dir> saves screenshots.
import os,sys,json,subprocess,time
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE=os.environ.get('BASE','');SHOTS=os.environ.get('SHOTS','')
PORT=os.environ.get('PORT','8798')
srv=None
if not BASE:
 srv=subprocess.Popen([sys.executable,'-m','http.server',PORT],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);BASE='http://localhost:%s/'%PORT
if SHOTS:os.makedirs(SHOTS,exist_ok=True)
ok=[];bad=[]
def chk(n,c):(ok if c else bad).append(n);print(('PASS ' if c else 'FAIL ')+n,flush=True)
BANNED=('GAC Members','Lingkana League','BAC Wednesday','Wednesday Evening Indoor','Wednesday Night Indoor','Committee Meeting')
ABA_DAY='2026-12-05'
EMPTY_DAY='2026-12-02'
IC='ABA Interclub 3D (40 targets: 3-arrow half, then 1-arrow half)'
def SEED(state=None):
 st=json.dumps(state or {'profile':'Nathaniel','unlocked':True,'sessions':[],'best':[],'plots':[],'casual':[]})
 return ("if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.setItem('scoretool.whatsnew.seen','v9999');localStorage.setItem('scoretool.names.asked','1');"
  "localStorage.setItem('scoretool.dname.asked.nathe',String(Date.now()+864e5*365));localStorage.setItem('scoretool.paid.early',JSON.stringify({ids:['nathe']}));"
  "localStorage.setItem('scoretool.archers',JSON.stringify([{id:'nathe',name:'Nathaniel',short:'Nathe',bow:'Compound',founding:true}]));localStorage.setItem('scoretool.tester','nathe');"
  "localStorage.setItem('scoretool.v1',JSON.stringify("+st+"))}")
errs=[]
def page(b,w):
 c=b.new_context(viewport={'width':w,'height':900 if w>500 else 844});c.add_init_script(SEED());c.route('https://ntfy.sh/**',lambda r,q:r.fulfill(status=200,body=''))
 P=c.new_page();P.on('pageerror',lambda e:errs.append(f'{w}: {e}'));P.on('dialog',lambda d:d.accept())
 P.goto(BASE+'?tester=nathe');P.wait_for_timeout(2800);return c,P
def shot(P,name,full=True):
 if SHOTS:P.screenshot(path=os.path.join(SHOTS,name+'.png'),full_page=full)
def list_text(P):
 if not P.locator('#abaev').count():return ''
 return P.inner_text('#abaev')
def names(P):
 return P.evaluate("(()=>{const ev=document.getElementById('abaev');if(!ev)return [];return [...ev.querySelectorAll('[data-ev]')].map(b=>b.innerText)})()")
def has_banned(t):
 T=t if isinstance(t,str) else '\n'.join(t)
 return [b for b in BANNED if b.lower() in T.lower()]
def list_ready(t,n):
 return 'Loading events' not in t and ('No ABA events' in t or n or "Couldn’t load" in t or "Couldn't load" in t)
def open_pick(P):
 P.wait_for_selector('#abaev',timeout=10000)
 P.locator('#abaev').scroll_into_view_if_needed()
 t=list_text(P)
 if not list_ready(t,names(P)):
  P.click('#abaevpick')
  P.wait_for_function("()=>{const ev=document.getElementById('abaev');if(!ev)return false;const t=ev.innerText;return t.includes('Loading events')===false && (t.includes('No ABA events') || ev.querySelector('[data-ev]') || t.includes('Couldn’t load') || t.includes(\"Couldn't load\"))}",timeout=20000)
  P.wait_for_timeout(300)
def go_score(P):
 P.evaluate("cur=null;sv='sheet';window._csMode=null;window._csv=null;nav('score')")
 P.wait_for_timeout(500)
def start_justme(P,date):
 go_score(P)
 if P.locator('[data-jdisc="3d"]').count():
  P.click('[data-jdisc="3d"]');P.wait_for_timeout(300)
 P.select_option('#rd',IC)
 P.fill('#dt',date)
 P.click('#st');P.wait_for_timeout(600)
def start_casual(P,date):
 go_score(P)
 P.click('[data-cstp="casual"]');P.wait_for_timeout(400)
 P.click('[data-csdisc="3d"]');P.wait_for_timeout(300)
 P.select_option('#cs3t','aba31')
 P.fill('#csdt',date)
 P.fill('#csname','ABA casual test')
 P.click('#csgo');P.wait_for_selector('#csview #abaev',timeout=10000);P.wait_for_timeout(200)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for W in (390,1280):
   c,P=page(b,W)
   # --- Just me, date with Indoor/Target events and no ABA ---
   start_justme(P,EMPTY_DAY)
   chk(f'{W} Just me ABA scorecard opened',P.locator('#abaev').count()==1 and 'Pick event' in list_text(P))
   shot(P,f'{W}-jm-{EMPTY_DAY}-before',False)
   open_pick(P)
   t=list_text(P);n=names(P)
   shot(P,f'{W}-jm-{EMPTY_DAY}-pick')
   chk(f'{W} Just me {EMPTY_DAY}: empty ABA message',f'No ABA events on Archery Calendar on {EMPTY_DAY}' in t)
   chk(f'{W} Just me {EMPTY_DAY}: no Indoor/Target events from the video',not has_banned(t) and n==[])
   # --- Just me, date with ABA events ---
   start_justme(P,ABA_DAY)
   open_pick(P)
   t=list_text(P);n=names(P)
   shot(P,f'{W}-jm-{ABA_DAY}-pick')
   joined='\n'.join(n)
   chk(f'{W} Just me {ABA_DAY}: lists ABA calendar events',len(n)>=1 and 'No ABA events' not in t)
   chk(f'{W} Just me {ABA_DAY}: Peel IFAA State Titles or Playford or Shellharbour present',any(s in joined for s in ('IFAA WA State Titles','Playford','Shellharbour')))
   chk(f'{W} Just me {ABA_DAY}: no Indoor/Target events from the video',not has_banned(t+joined))
   orgs=P.evaluate("(()=>{const ev=document.getElementById('abaev');return [...ev.querySelectorAll('[data-ev] .small')].map(x=>x.innerText)})()")
   chk(f'{W} Just me {ABA_DAY}: listed rows are ABA-tagged',all('Australian Bowhunters Association' in x or 'ABA' in x or 'Branch' in x for x in orgs) if orgs else False)
   # --- Casual ABA, empty day ---
   start_casual(P,EMPTY_DAY)
   chk(f'{W} Casual ABA shoot opened with Event card',P.locator('#csview #abaev').count()==1 and 'Pick event' in list_text(P) and 'casual shoot' in P.inner_text('#csview').lower())
   shot(P,f'{W}-cs-{EMPTY_DAY}-before',False)
   open_pick(P)
   t=list_text(P);n=names(P)
   shot(P,f'{W}-cs-{EMPTY_DAY}-pick')
   chk(f'{W} Casual {EMPTY_DAY}: empty ABA message',f'No ABA events on Archery Calendar on {EMPTY_DAY}' in t)
   chk(f'{W} Casual {EMPTY_DAY}: no Indoor/Target events from the video',not has_banned(t) and n==[])
   # --- Casual ABA, ABA day ---
   start_casual(P,ABA_DAY)
   open_pick(P)
   t=list_text(P);n=names(P)
   shot(P,f'{W}-cs-{ABA_DAY}-pick')
   joined='\n'.join(n)
   chk(f'{W} Casual {ABA_DAY}: lists ABA calendar events',len(n)>=1 and 'No ABA events' not in t)
   chk(f'{W} Casual {ABA_DAY}: Peel IFAA State Titles or Playford or Shellharbour present',any(s in joined for s in ('IFAA WA State Titles','Playford','Shellharbour')))
   chk(f'{W} Casual {ABA_DAY}: no Indoor/Target events from the video',not has_banned(t+joined))
   c.close()
  b.close()
finally:
 if srv:srv.terminate()
print('page errors:',errs or 'none')
print(f'{len(ok)} passed, {len(bad)} failed')
if bad:
 print('FAILED:');
 [print(' -',x) for x in bad]
 sys.exit(1)

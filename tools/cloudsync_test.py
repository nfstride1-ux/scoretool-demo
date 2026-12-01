# Cloud sync (sync.js) real-click check with two simulated devices and a fake Supabase in memory.
# Never talks to the real server. Test data only. Runs the flow twice: phone 390 + PC 1280, then swapped.
# SHOTS=dir saves screenshots.
import subprocess,sys,time,os,json,re,urllib.parse
from playwright.sync_api import sync_playwright
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import guard,freeport
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT=freeport.get();BASE=os.environ.get('BASE') or f"http://localhost:{PORT}/"
srv=None if os.environ.get('BASE') else subprocess.Popen([sys.executable,'-m','http.server',str(PORT)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
import atexit;atexit.register(lambda:srv and srv.poll() is None and srv.terminate())
SHOTS=os.environ.get('SHOTS','');ok=[];bad=[]
def chk(n,c,i=''):(ok if c else bad).append(n);print(('PASS ' if c else 'FAIL ')+n+('' if c else '  '+str(i)[:300]),flush=True)
SB='https://sllsqpfqwckwtljzjxli.supabase.co'
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'GET,POST,PATCH,DELETE,OPTIONS','content-type':'application/json'}
class Fake:
  def __init__(s):s.rows={};s.notready=False;s.uid='u-test-1';s.calls=[]
  def handle(s,route):
    rq=route.request;u=urllib.parse.urlparse(rq.url);q=urllib.parse.parse_qs(u.query);path=u.path;m=rq.method
    if m=='OPTIONS':return route.fulfill(status=204,headers=CORS,body='')
    if path=='/auth/v1/settings':return route.fulfill(status=200,headers=CORS,body=json.dumps({'external':{'google':True,'apple':True}}))
    if path=='/auth/v1/authorize':
      back=q['redirect_to'][0]+'#access_token=tok-'+q['provider'][0]+'&refresh_token=r1&token_type=bearer'
      return route.fulfill(status=200,headers={'content-type':'text/html'},body=f'<script>location.replace({json.dumps(back)})</script>')
    auth=rq.headers.get('authorization','')
    if path=='/auth/v1/user':
      if not auth.startswith('Bearer tok-'):return route.fulfill(status=401,headers=CORS,body='{}')
      return route.fulfill(status=200,headers=CORS,body=json.dumps({'id':s.uid,'email':'archer@example.com'}))
    if path.startswith('/functions/v1/'):return route.fulfill(status=200,headers=CORS,body=json.dumps({'server':True,'valid':False}))
    if path=='/rest/v1/scoretool_sync':
      s.calls.append(m)
      if s.notready:return route.fulfill(status=404,headers=CORS,body=json.dumps({'code':'PGRST205','message':'Could not find the table'}))
      if not auth.startswith('Bearer tok-'):return route.fulfill(status=401,headers=CORS,body='{}')
      def match(r):
        for k,v in q.items():
          if k in('select','order','limit','offset','on_conflict'):continue
          op,val=v[0].split('.',1)
          cur=r.get(k)
          if op=='eq' and str(cur).lower()!=val.lower():return False
          if op=='lt' and not(cur and cur<val):return False
        return r['user_id']==s.uid
      if m=='GET':
        L=[r for r in s.rows.values() if match(r)];off=int(q.get('offset',['0'])[0]);lim=int(q.get('limit',['1000'])[0])
        cols=q.get('select',['*'])[0].split(',');L=[{c:r.get(c) for c in cols} for r in L[off:off+lim]]
        return route.fulfill(status=200,headers=CORS,body=json.dumps(L))
      if m=='POST':
        for r in json.loads(rq.post_data):
          if r.get('user_id')!=s.uid:return route.fulfill(status=403,headers=CORS,body='{}')
          r['updated_at']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime());s.rows[(r['user_id'],r['pid'],r['type'],r['rid'])]=r
        return route.fulfill(status=201,headers=CORS,body='')
      if m=='PATCH':
        b=json.loads(rq.post_data)
        for r in s.rows.values():
          if match(r):r.update(b)
        return route.fulfill(status=204,headers=CORS,body='')
      if m=='DELETE':
        for k in [k for k,r in s.rows.items() if match(r)]:del s.rows[k]
        return route.fulfill(status=204,headers=CORS,body='')
    return route.fulfill(status=404,headers=CORS,body='{}')
  def live(s,t='sessions'):return [r for r in s.rows.values() if r['type']==t and not r['deleted']]
SEED="""()=>{S.unlocked=true;S.sessions=S.sessions||[];const e=[['X','10','10'],['10','9','10'],['X','X','10']];
 for(let i=0;i<4;i++)S.sessions.push({id:'cs'+i,date:'2026-11-2'+i,round:'Vegas 300',finished:true,ends:Array.from({length:10},(_,k)=>e[k%3].slice()),pos:[],note:''});save();return S.sessions.length}"""
N="()=>(S.sessions||[]).length"
def chrome():
  for c in('/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser'):
    if os.path.isfile(c):return c
def run(p,b,wa,wb,tag):
  fake=Fake();errs=[]
  def dev(w,name):
    mob=w<600;ctx=b.new_context(viewport={'width':w,'height':844 if mob else 900},is_mobile=mob,has_touch=mob,service_workers='block')
    ctx.route('**/ntfy.sh/**',lambda r:r.fulfill(status=200,body='{}',headers={'access-control-allow-origin':'*'}));ctx.route('**/clarity.ms/**',lambda r:r.fulfill(status=200,body=''))
    ctx.route(SB+'/**',fake.handle);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(name+': '+str(e)[:200]));pg.on('dialog',lambda d:d.accept());return pg
  def shot(pg,n):
    dismiss(pg)
    if SHOTS:pg.screenshot(path=f'{SHOTS}/{tag}-{n}.png',full_page=True)
  def dismiss(pg):
    for sel in('#wnx','#wnclose','#nmlater','#calNo'):
      try:
        if pg.locator(sel).count() and pg.locator(sel).first.is_visible():pg.locator(sel).first.click();pg.wait_for_timeout(200)
      except Exception:pass
  def openSync(pg):
    pg.locator('.labme').first.click();pg.wait_for_timeout(500);chk(tag+' Me menu has Sync my scores',pg.locator('#syncrow').count()==1)
    if not openSync.done.get(id(pg)):openSync.done[id(pg)]=1;shot(pg,('A' if pg is A else 'B')+'0-me')
    pg.locator('#syncrow').click();pg.wait_for_timeout(600)
  openSync.done={}
  def syncBtn(pg):
    pg.locator('#syncnow').click();pg.wait_for_function("()=>{const b=document.getElementById('syncnow');return !b||!b.disabled}",timeout=8000);pg.wait_for_timeout(500)
  A=dev(wa,'A');B=dev(wb,'B')
  # Device A: existing archer with scores
  A.goto(BASE+'?tester=nathaniel');A.wait_for_timeout(1500);dismiss(A);A.evaluate(SEED);A.reload();A.wait_for_timeout(1200);dismiss(A)
  lk_before=A.evaluate("()=>{const o={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(/lk|lingkana/i.test(k))o[k]=localStorage.getItem(k)}return o}")
  v1_before=A.evaluate("()=>localStorage.getItem('scoretool.v1')")
  openSync(A);chk(tag+' A: Me > Sync my scores opens',A.locator('#synccard').count()==1);shot(A,'A1-signin')
  chk(tag+' A: Google and Apple buttons',A.locator('#syncgoogle').count()==1 and A.locator('#syncapple').count()==1)
  A.locator('#syncgoogle').click();A.wait_for_timeout(2500);dismiss(A)
  chk(tag+' A: back from sign-in lands on Sync, not Plans',A.locator('#synccard').count()==1 and A.locator('#plans').count()==0,A.url)
  chk(tag+' A: sync is off until switched on',not A.locator('#syncon').is_checked() and fake.calls.count('POST')==0)
  A.locator('#syncon').click();A.wait_for_timeout(2000);shot(A,'A2-on')
  chk(tag+' A: 4 shoots uploaded',len(fake.live())==4,len(fake.live()))
  chk(tag+' A: copy kept on the phone before first sync',A.evaluate("()=>{const p=JSON.parse(localStorage.getItem('scoretool.acct.cloud.presync.nathe')||'null');return !!p&&p.data===%s}"%json.dumps(v1_before)))
  chk(tag+' A: phone scores unchanged by first sync',A.evaluate(N)==4)
  chk(tag+' A: status shows last synced','Last synced' in A.locator('#syncstat').inner_text())
  # Device B: blank computer, new profile
  B.goto(BASE);B.wait_for_timeout(1500);dismiss(B);B.locator('#npname').fill('Nathe PC');B.locator('#npc').click();B.wait_for_timeout(1500);dismiss(B)
  chk(tag+' B: blank device starts with no shoots',B.evaluate(N)==0)
  openSync(B);B.locator('#syncgoogle').click();B.wait_for_timeout(2500);dismiss(B);B.locator('#syncon').click();B.wait_for_timeout(1500)
  chk(tag+' B: asks whose scores',B.locator('#syncpick').count()==1);shot(B,'B1-pick')
  chk(tag+' B: nothing uploaded before the answer',len(fake.live())==4 and B.evaluate(N)==0)
  B.locator('[data-syncpid]').first.click();B.wait_for_timeout(2000)
  chk(tag+' B: all 4 shoots arrive',B.evaluate(N)==4,B.evaluate(N));shot(B,'B2-synced')
  B.locator('.labback').first.click();B.wait_for_timeout(400);B.evaluate("nav('home')");B.wait_for_timeout(600);shot(B,'B3-home')
  # B adds a shoot -> A gets it
  B.evaluate("()=>{S.sessions.push({id:'csB',date:'2026-11-30',round:'Vegas 300',finished:true,ends:[['X','X','X']],pos:[],note:''});save()}")
  openSync(B);syncBtn(B);syncBtn(A)
  chk(tag+' A: new shoot from B arrives',A.evaluate(N)==5)
  # B removes one -> A removes it, Recently removed + Put back
  B.evaluate("()=>{S.sessions=S.sessions.filter(s=>s.id!='cs1');save()}");syncBtn(B);syncBtn(A)
  chk(tag+' A: shoot removed on B is removed here',A.evaluate(N)==4)
  chk(tag+' A: Recently removed lists it',A.locator('#syncbin').count()==1 and 'Vegas 300' in A.locator('#syncbin').inner_text());shot(A,'A3-removed')
  A.locator('[data-syncback]').first.click();A.wait_for_timeout(1200)
  chk(tag+' A: Put back restores it',A.evaluate(N)==5 and len(fake.live())==5)
  syncBtn(B);chk(tag+' B: put-back shoot returns on B',B.evaluate(N)==5)
  # big removal stops and asks
  A.evaluate("()=>{S.sessions=S.sessions.slice(0,1);save()}");syncBtn(A)
  chk(tag+' A: 4 removals stop and ask',A.locator('#syncask').count()==1 and len(fake.live())==5);shot(A,'A4-ask')
  A.locator('#synckeep').click();A.wait_for_timeout(1500)
  chk(tag+' A: Keep them all brings them back',A.evaluate(N)==5 and len(fake.live())==5)
  # conflict
  A.evaluate("()=>{S.sessions.find(s=>s.id=='cs0').note='from A';save()}");B.evaluate("()=>{S.sessions.find(s=>s.id=='cs0').note='from B';save()}")
  syncBtn(A);syncBtn(B)
  chk(tag+' B: changed on two devices asks to pick',B.locator('#syncconf').count()==1);shot(B,'B4-conflict')
  chk(tag+' B: keeps its own until picked',B.evaluate("()=>S.sessions.find(s=>s.id=='cs0').note")=='from B')
  B.locator('[data-synckeepr]').first.click();B.wait_for_timeout(800)
  chk(tag+' B: Keep the other device\'s applies it',B.evaluate("()=>S.sessions.find(s=>s.id=='cs0').note")=='from A')
  # server not ready
  fake.notready=True;n0=B.evaluate(N);syncBtn(B)
  chk(tag+' B: server not ready shows a calm message',"switched on yet" in B.locator('#syncstat').inner_text() and B.evaluate(N)==n0)
  fake.notready=False
  # delete cloud copy
  B.locator('#syncdelete').click();B.wait_for_timeout(1200);shot(B,'B5-deleted')
  chk(tag+' B: Delete my cloud copy empties the cloud',len(fake.rows)==0)
  chk(tag+' B: device keeps its shoots, sync off',B.evaluate(N)==5 and not B.locator('#syncon').is_checked())
  lk_after=A.evaluate("()=>{const o={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(/lk|lingkana/i.test(k))o[k]=localStorage.getItem(k)}return o}")
  chk(tag+' A: Lingkana keys untouched',lk_before==lk_after)
  chk(tag+' no page errors',not errs,errs)
  A.context.close();B.context.close()
with sync_playwright() as p:
  ex=chrome();b=p.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'],**({'executable_path':ex} if ex else {}))
  run(p,b,390,1280,'phone390-pc1280');run(p,b,1280,390,'pc1280-phone390');b.close()
print(f'\n{len(ok)}/{len(ok)+len(bad)} passed');sys.exit(1 if bad else 0)

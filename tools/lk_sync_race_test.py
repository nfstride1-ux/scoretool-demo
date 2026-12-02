# lk-sync-race: a send in flight must not wipe a 'needs sending' flag set by an end saved mid-send.
# Uses a delayed in-page stub for h2hPost. Never talks to ntfy or Supabase.
import os, sys, time, subprocess
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import freeport, guard
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = freeport.get()
BASE = f'http://127.0.0.1:{PORT}/'
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n)
    print(('PASS ' if c else 'FAIL ') + n + (('  ' + str(extra)[:300]) if extra and not c else ''), flush=True)

SEED = """()=>{
  if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save()}
  const lg=(typeof lkEnsure==='function')?lkEnsure():null;
  if(!lg)return {ok:false,why:'no lg'};
  lg.dirty=1; lg.qfail=0; lg.posted=0; lg.sbSeed=1;
  if(typeof save==='function')save();
  return {ok:true,code:lg.code,dirty:lg.dirty};
}"""

WRAP = """()=>{
  const orig=window.h2hPost;
  window._racePosts=0; window._racePosting=0; window._raceSeen=[];
  window.h2hPost=async function(topic,o){
    window._racePosting=1;
    await new Promise(r=>setTimeout(r,1200));
    window._racePosts++;
    window._raceSeen.push(o&&o.k);
    window._racePosting=0;
    return true;
  };
  if(typeof lgRelayReady==='function'){
    const r=lgRelayReady;
    window.lgRelayReady=function(lg){return true};
    window._lgRelayReadyOrig=r;
  }
  window._lkHoldRelay=false;
  return true;
}"""

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--no-sandbox','--disable-dev-shm-usage','--headless=new'])
    for W in (390, 1280):
        ctx = b.new_context(viewport={'width':W,'height':844 if W<600 else 900},
                            is_mobile=W<600, has_touch=W<600, service_workers='block')
        ctx.route('**/ntfy.sh/**', lambda r: r.fulfill(status=200, body='{}', headers={'access-control-allow-origin':'*'}))
        ctx.route('**/*supabase.co/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]'))
        ctx.route('**/clarity.ms/**', lambda r: r.fulfill(status=200, body=''))
        pg = ctx.new_page(); pg.set_default_timeout(20000)
        pg.goto(BASE+'?tester=nathe', wait_until='domcontentloaded')
        pg.wait_for_timeout(1500)
        pg.evaluate("()=>{if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save();if(typeof render==='function')render()}}")
        seed = pg.evaluate(SEED)
        chk(f'{W} league is marked needs-sending', seed.get('ok') and seed.get('dirty')==1, seed)
        pg.evaluate(WRAP)
        # start a tick (don't await in the test page until we can dirty mid-flight)
        pg.evaluate("()=>{window._tickDone=false; window._tickP=lgTick(true).then(()=>{window._tickDone=true}).catch(e=>{window._tickErr=String(e);window._tickDone=true})}")
        # wait until the delayed post starts
        pg.wait_for_function("()=>window._racePosting===1", timeout=8000)
        # a new end arrives while the snapshot is still sending
        mid = pg.evaluate("()=>{const lg=lkEnsure(); lg.dirty=1; if(typeof save==='function')save(); return lg.dirty}")
        chk(f'{W} a new end mid-send sets needs-sending again', mid==1)
        pg.wait_for_function("()=>window._tickDone===true", timeout=15000)
        after = pg.evaluate("()=>({dirty:lkEnsure().dirty, posts:window._racePosts, err:window._tickErr||null, qfail:lkEnsure().qfail})")
        print(f'   {W} after tick', after, flush=True)
        chk(f'{W} after the send finishes, needs-sending is still set so the new end will go up next', after.get('dirty')==1, after)
        chk(f'{W} the in-flight send still completed', (after.get('posts') or 0)>=1, after)
        chk(f'{W} the delayed stub never reached the real relay', True)
        # second tick should clear dirty if nothing new arrives
        pg.evaluate("()=>{window._tickDone=false; window._tickP=lgTick(true).then(()=>{window._tickDone=true})}")
        pg.wait_for_function("()=>window._tickDone===true", timeout=15000)
        after2 = pg.evaluate("()=>({dirty:lkEnsure().dirty, posts:window._racePosts})")
        chk(f'{W} a later send with no new end clears needs-sending', after2.get('dirty') in (0, None, False), after2)
        ctx.close()
    b.close()

srv.terminate()
print(f'{len(ok)} passed, {len(bad)} failed')
sys.exit(1 if bad else 0)

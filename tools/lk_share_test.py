# Lingkana Results page: the Share button must send the night's results as text (title, date, venue, round, ranked archer / score / 11s / 10s,
# and the results link), not a generic note. Real clicks at 390 and 1280. navigator.share is mocked (and removed for the clipboard fallback).
# Usage: python3 tools/lk_share_test.py OUTDIR   (env LKBASE to test a preview/live URL)
import os, sys, json, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'tools'))
import freeport
from playwright.sync_api import sync_playwright
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else '/workspace/st-lk-share'); OUT.mkdir(parents=True, exist_ok=True)
ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n); print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(extra)[:600]) if extra and not c else ''), flush=True)
PORT = freeport.get(); BASE = os.environ.get('LKBASE') or f'http://127.0.0.1:{PORT}'
def route_all(r):
    u = r.request.url
    if 'ntfy.sh' in u: return r.fulfill(status=200, content_type='application/x-ndjson', body='') if r.request.method == 'GET' else r.fulfill(status=429, body='{}')
    if 'supabase.co' in u: return r.fulfill(status=200, content_type='application/json', body='[]')
    return r.continue_()
INIT = """if(!localStorage.getItem('scoretool.tester')){const me='steven';localStorage.setItem('scoretool.archers', JSON.stringify([{id:me,name:me,short:me,bow:'Compound'}]));localStorage.setItem('scoretool.tester',me);localStorage.setItem('scoretool.dname.'+me,JSON.stringify({n:'Stevey',nt:Date.now()}));}"""
SHARE_MOCK = "window.__shared=[];navigator.share=async(d)=>{window.__shared.push(d)};"
CLIP_MOCK = "window.__clip=[];Object.defineProperty(navigator,'share',{value:undefined,configurable:true});Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.__clip.push(t)}},configurable:true});"
SEED = """async () => { const lg = lkEnsure(); const ids={};
  for (const [n,bow] of [['Sam Archer','Compound'],['Alex River','Recurve'],['Bo Bowman','Barebow'],['Cy Field','Compound'],['Dee Long','Recurve']]) ids[n]=lkApplyReg({name:n, at:Date.now(), bow, nights:LK_DATES.slice()}, lg).id;
  lg.sc = lg.sc || {}; const put=(n,ends)=>{ (lg.sc[ids[n]]=lg.sc[ids[n]]||{})['2']={e:ends,u:Date.now(),by:'steven',f:'vert'} };
  put('Sam Archer',[['10','9','8']]); put('Alex River',[['X','9','9']]); put('Bo Bowman',[['7','7','7']]); put('Cy Field',[['X','X','X']]);
  put('Dee Long', Array.from({length:20},()=>['10','10','10']));
  lg.dirty=0; save(); return ids; }"""
EXPECT = ["Lingkana League · Night 2 results",
          "Wed, 2 Dec 2026 · Lingkana Archery range, 107 Robinson Ave, Belmont WA 6104",
          "Lancaster 660 · triangular 40 cm 3-spot · values only", "",
          "Rank · Archer · Score · 11s · 10s",
          "1. Dee Long · 600 · 0 · 60",
          "2. Cy Field · 33 · 3 · 0 (still scoring)",
          "3. Alex River · 29 · 1 · 0 (still scoring)",
          "4. Sam Archer · 27 · 0 · 1 (still scoring)",
          "5. Bo Bowman · 21 · 0 · 0 (still scoring)", "",
          "Results: https://nfstride1-ux.github.io/scoretool-demo/#lk-results&n=2"]
def go_results(pg):
    pg.goto(f'{BASE}/', wait_until='domcontentloaded'); pg.wait_for_timeout(1200)
    pg.evaluate("()=>{ if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save();render()} }")
    pg.wait_for_selector('nav [data-v=clubs]', state='visible', timeout=15000)
    pg.evaluate(SEED)
    pg.evaluate("()=>{window._lkLeftHome=0;lkFlowHome('LINGKN26')}"); pg.wait_for_selector('#lkreview'); pg.locator('#lkreview').click(); pg.wait_for_selector('#lkshare'); pg.wait_for_timeout(500)
def run(b, w, mode):
    c = b.new_context(viewport={'width': w, 'height': 844 if w < 600 else 900}, is_mobile=(w < 600), has_touch=(w < 600), service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
    c.route('**/*', route_all); c.add_init_script(INIT + (SHARE_MOCK if mode == 'share' else CLIP_MOCK))
    pg = c.new_page(); pg.set_default_timeout(12000); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    go_results(pg); pg.locator('#lkshare').click(); pg.wait_for_timeout(600)
    pg.screenshot(path=str(OUT / f'share-{mode}-{w}.png'), full_page=True)
    if mode == 'share':
        sh = pg.evaluate("()=>window.__shared"); chk(f'{w} navigator.share called once', len(sh) == 1, sh)
        d = sh[0] if sh else {}; text = d.get('text', '')
        chk(f'{w} share title is the night title', d.get('title') == 'Lingkana League · Night 2 results', d)
        chk(f'{w} shared text is exactly the night\'s results (title, date, venue, round, ranked list, link)', text.split('\n') == EXPECT, text)
        chk(f'{w} no generic ScoreTool note and no separate url field', 'ScoreTool' not in text and 'url' not in d, d)
        chk(f'{w} page says Shared.', 'Shared.' in pg.inner_text('#lksharemsg'))
        print('\n----- SHARED TEXT (' + str(w) + 'px) -----\n' + text + '\n-----', flush=True)
    else:
        cl = pg.evaluate("()=>window.__clip"); chk(f'{w} clipboard fallback copies the same results text', len(cl) == 1 and cl[0].split('\n') == EXPECT, cl)
        chk(f'{w} clipboard fallback tells the scorer it copied', 'copied' in pg.inner_text('#lksharemsg').lower())
    chk(f'{w} {mode}: scores on the page untouched (5 archers listed)', pg.locator('#lknightscores tbody tr').count() == 5)
    chk(f'{w} {mode}: no page errors', not errs, errs); c.close()
srv = None
if not os.environ.get('LKBASE'): srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.7)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', args=['--no-sandbox', '--disable-dev-shm-usage', '--headless=new'])
        for w in (390, 1280):
            for mode in ('share', 'clipboard'):
                try: run(b, w, mode)
                except Exception as e:
                    import traceback; traceback.print_exc(); bad.append(f'{w} {mode} crashed: {e}')
        b.close()
finally:
    if srv: srv.terminate()
print(f'\n{len(ok)} passed, {len(bad)} failed')
for x in bad: print('FAILED:', x)
sys.exit(1 if bad else 0)

# Proof that scores saved BEFORE the update (entered on the old build, plus scores that arrived from another phone) are all still there and shown
# after the update. Old build = origin/main checkout given as argv[1]; new build = this repo. Same port, so the same browser storage is reused.
import sys, time, subprocess, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OLD = Path(sys.argv[1])
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else '/workspace/st-lk-resume'); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / 'tools'))
import freeport
from playwright.sync_api import sync_playwright
ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n); print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(extra)[:400]) if extra and not c else ''), flush=True)
PORT = freeport.get(); BASE = f'http://127.0.0.1:{PORT}'
def serve(d): 
    s = subprocess.Popen([sys.executable,'-m','http.server',PORT], cwd=str(d), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.6); return s
INIT = """if(!localStorage.getItem('scoretool.tester')){localStorage.setItem('scoretool.archers', JSON.stringify([{id:'steven',name:'Steven',short:'Steven',bow:'Compound'}]));localStorage.setItem('scoretool.tester','steven');localStorage.setItem('scoretool.dname.steven',JSON.stringify({n:'Steady',nt:Date.now()}));}"""
def ctx_for(b, w, state=None):
    c = b.new_context(viewport={'width':w,'height':844}, service_workers='block', locale='en-AU', timezone_id='Australia/Perth', storage_state=state, is_mobile=(w<600), has_touch=(w<600))
    c.route('**/ntfy.sh/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]') if r.request.method=='GET' else r.fulfill(status=200, body='{"ok":true}'))
    c.route('**/*supabase.co/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]') if r.request.method=='GET' else r.fulfill(status=200, content_type='application/json', body='null'))
    c.add_init_script(INIT); return c
def opener(pg):
    pg.goto(f'{BASE}/', wait_until='domcontentloaded'); pg.wait_for_timeout(1200)
    pg.evaluate("()=>{ if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save();render()} }")
    pg.wait_for_selector('nav [data-v=clubs]', state='visible')
def to_league(pg):
    pg.click('nav [data-v=clubs]'); pg.wait_for_timeout(400)
    if not pg.locator('[data-evopen]').count(): pg.get_by_text('Leagues', exact=True).first.click(); pg.wait_for_timeout(400)
    pg.locator('[data-evopen]').first.click(); pg.wait_for_timeout(700)
SEED = """async () => { const lg = lkEnsure();
  const mk = async (n) => { const r = lkApplyReg({name:n, at:Date.now(), nights:LK_DATES.slice()}, lg); const salt = lkPinSalt(); lkSetPin(lg, r.id, n, await lkPinHash(n,'1234',salt), salt); return r.id; };
  const sam = await mk('Sam Archer'), alex = await mk('Alex River'), far = await mk('Far Away');
  LK_DATES.forEach(d=>{lg.paid=lg.paid||{};lg.paid[d]={};[sam,alex,far].forEach(i=>lg.paid[d][i]=1)}); lg.paidt=Date.now();
  // scores that arrived from ANOTHER phone (synced): written the way the league merge stores them, attributed to that phone
  lg.sc=lg.sc||{}; lg.sc[far]={1:{e:[['X','10','9'],['8','8','8'],['7','7','M']],nEnds:20,xv:11,lancaster:true,round:'Lancaster 660',u:Date.now()-5000,by:'otherphone'}};
  lg.dirty=0; save(); return {sam,alex,far}; }"""
SC = "()=>JSON.stringify(lkEnsure().sc||{})"
LS = "()=>{const o={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);o[k]=localStorage.getItem(k)}return o}"
def run(w, b):
    print(f'==== {w}px ====')
    s = serve(OLD)
    ctx = ctx_for(b, w); pg = ctx.new_page(); pg.set_default_timeout(12000); pg.on('dialog', lambda d: d.accept())
    opener(pg); ids = pg.evaluate(SEED)
    to_league(pg)
    pg.locator('#lklogin').click(); pg.wait_for_selector('#lkfulllogin'); pg.locator('#lkfulllogin').click(); pg.wait_for_selector('#lkloginpage')
    if pg.locator('#lkshowall').count(): pg.locator('#lkshowall').click(); pg.wait_for_timeout(300)
    pg.evaluate("()=>[...document.querySelectorAll('[data-lkname]')].find(x=>x.dataset.lkname==='Sam Archer').click()")
    pg.fill('#lkpin','1234'); pg.locator('#lkpwgo').click(); pg.wait_for_selector('#lkselect, #lkassigned')
    if pg.locator('[data-lktgt]').count(): pg.locator('[data-lktgt]').first.click(); pg.wait_for_timeout(300)
    for n in ('Sam Archer','Alex River'):
        pg.evaluate("(n)=>{const r=[...document.querySelectorAll('#lkarchlist input[data-lkid]')].find(i=>(i.closest('label')||i.parentElement).textContent.includes(n));if(r&&!r.checked)r.click()}", n)
    pg.locator('#lkstart').click(); pg.wait_for_selector('#lgentry')
    for k in ['10','9','8']: pg.locator(f'[data-lgk="{k}"]').click(); pg.wait_for_timeout(100)
    pg.locator('#enext').click(); pg.wait_for_timeout(300)
    for k in ['X','X','7']: pg.locator(f'[data-lgk="{k}"]').click(); pg.wait_for_timeout(100)
    pg.screenshot(path=str(OUT/f'{w}-compat-old-build.png'))
    before_sc = pg.evaluate(SC); before_ls = pg.evaluate(LS)
    print('   OLD resume key present (ok if old is already #103):', 'scoretool.lk.resume.v1' in before_ls)
    chk(f'{w} OLD build: scores entered locally and one synced from another phone are saved', before_sc.count('otherphone')==1 and '"10","9","8"' in before_sc and '"X","X","7"' in before_sc)
    state = ctx.storage_state(); ctx.close(); s.terminate(); s.wait(); time.sleep(0.5)
    # ---- update: same storage, new build
    s = serve(ROOT)
    ctx = ctx_for(b, w, state); pg = ctx.new_page(); pg.set_default_timeout(12000); pg.on('dialog', lambda d: d.accept())
    opener(pg)
    after_sc = pg.evaluate(SC); after_ls = pg.evaluate(LS)
    chk(f'{w} NEW build: every saved score is identical (local and synced)', after_sc == before_sc)
    same = {k for k in before_ls if before_ls[k]==after_ls.get(k)}
    gone = [k for k in before_ls if k not in after_ls]
    chk(f'{w} NEW build: no stored key was removed', not gone, gone)
    changed = [k for k in before_ls if k in after_ls and before_ls[k]!=after_ls[k]]
    print('   keys that differ after load (informational):', changed)
    lg_changed = [k for k in changed if 'league' in k.lower() or 'lingk' in k.lower() or k=='scoretool.v1']
    to_league(pg); pg.wait_for_timeout(600)
    if pg.locator('#lkhome').count()==0:
        pg.evaluate("()=>{if(typeof lkFlowHome==='function')lkFlowHome('LINGKN26')}")
        pg.wait_for_selector('#lkhome', timeout=8000)
    pg.screenshot(path=str(OUT/f'{w}-compat-new-home.png'))
    chk(f'{w} NEW build: Lingkana opens normally for a session started on the old build', pg.locator('#lkhome').count()==1)
    # Review Scoresheets shows the old and the synced scores
    pg.locator('#lkreview').click(); pg.wait_for_timeout(1200)
    body = pg.inner_text('body'); pg.screenshot(path=str(OUT/f'{w}-compat-new-review.png'))
    chk(f'{w} NEW build: Review Scoresheets shows tonight\'s scores (Alex 29, Sam 27)', 'Sam Archer' in body and 'Alex River' in body and '29' in body and '27' in body, body[:300])
    pg.get_by_text('N1', exact=True).first.click(); pg.wait_for_timeout(900)
    chk(f'{w} NEW build: the score synced from another phone shows on its night (Far Away, 68)', 'Far Away' in pg.inner_text('body') and '68' in pg.inner_text('body'), pg.inner_text('body')[:300])
    pg.screenshot(path=str(OUT/f'{w}-compat-new-review-n1.png'))
    # score sheet for the group shows the old build's arrows
    pg.evaluate("()=>{window._lkLeftHome=0;lkFlowHome('LINGKN26')}"); pg.wait_for_selector('#lkhome')
    pg.locator('#lklogin').click(); pg.wait_for_timeout(1200)
    if pg.locator('#lkfulllogin').count():
        pg.locator('#lkfulllogin').click(); pg.wait_for_selector('#lkloginpage')
        if pg.locator('#lkshowall').count(): pg.locator('#lkshowall').click(); pg.wait_for_timeout(300)
        pg.evaluate("()=>[...document.querySelectorAll('[data-lkname]')].find(x=>x.dataset.lkname==='Sam Archer').click()")
        pg.fill('#lkpin','1234'); pg.locator('#lkpwgo').click()
    pg.wait_for_selector('#lkselect, #lkassigned, #lgentry, #lksheet')
    if pg.locator('#lkselect').count():
        if pg.locator('[data-lktgt]').count(): pg.locator('[data-lktgt]').first.click(); pg.wait_for_timeout(300)
        for n in ('Sam Archer','Alex River'):
            pg.evaluate("(n)=>{const r=[...document.querySelectorAll('#lkarchlist input[data-lkid]')].find(i=>(i.closest('label')||i.parentElement).textContent.includes(n));if(r&&!r.checked)r.click()}", n)
        pg.locator('#lkstart').click(); pg.wait_for_selector('#lgentry, #lksheet')
    if pg.locator('#lkassigned').count() and pg.locator('#lkstart').count(): pg.locator('#lkstart').click(); pg.wait_for_selector('#lgentry, #lksheet')
    pg.wait_for_timeout(400); pg.screenshot(path=str(OUT/f'{w}-compat-new-scoring.png'))
    if pg.locator('#lgentry').count():
        pg.locator('#eback').click(); pg.wait_for_selector('#lksheet')
    pg.wait_for_selector('#lksheet')
    sheet = pg.inner_text('body')
    chk(f'{w} NEW build: Score Sheet still shows the old-build scores (27 for Sam, 29 for Alex)', 'Sam Archer' in sheet and '27' in sheet and '29' in sheet and '10' in sheet, sheet[:300])
    pg.screenshot(path=str(OUT/f'{w}-compat-new-sheet.png'))
    # keep scoring on the new build: old scores untouched
    pg.locator('#sheetnext').click(); pg.wait_for_selector('#lgentry')
    for k in ['9']: pg.locator(f'[data-lgk="{k}"]').click(); pg.wait_for_timeout(100)
    final = json.loads(pg.evaluate(SC)); old = json.loads(before_sc)
    keep = all(all(final[a][wk]['e'][:len(v['e'])]==v['e'] for wk,v in old[a].items()) for a in old)
    chk(f'{w} NEW build: scoring on carries on without changing any earlier arrow', keep)
    chk(f'{w} NEW build: the synced entry from the other phone is untouched', final[ids['far']]==old[ids['far']])
    ctx.close(); s.terminate(); s.wait()
import atexit
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--no-sandbox','--disable-dev-shm-usage','--headless=new'])
    for w in (390, 1280):
        try: run(w, b)
        except Exception as e:
            import traceback; traceback.print_exc(); bad.append(f'{w} crashed: {e}')
            subprocess.run(['pkill','-f',f'http.server {PORT}'])
    b.close()
print(f'\n{len(ok)} passed, {len(bad)} failed')
for x in bad: print('FAILED:', x)
sys.exit(1 if bad else 0)

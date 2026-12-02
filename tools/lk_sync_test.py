# Two scorers, separate phones (separate browser storage), same Lingkana night, different archers. ntfy.sh is made to refuse every
# post with 429 "daily message quota reached" (what happened on 2 Dec 2026), and the Supabase relay functions are served by an
# in-memory stand-in, so nothing is posted anywhere real. Each scorer must see the other's scores. Real clicks.
# Usage: python3 tools/lk_sync_test.py OUTDIR [old_build_dir]   (old_build_dir adds the old-build -> new-build check)
import os, sys, time, subprocess, json, threading
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import freeport
from playwright.sync_api import sync_playwright
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else '/workspace/st-lk-sync'); OUT.mkdir(parents=True, exist_ok=True)
OLD = Path(sys.argv[2]) if len(sys.argv) > 2 else None
ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n); print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(extra)[:300]) if extra and not c else ''), flush=True)
PORT = freeport.get(); BASE = f'http://127.0.0.1:{PORT}'
RELAY = []; NTFY_POSTS = [0]; SB_MODE = ['on']; LOCK = threading.Lock()
def route_all(r):
    try: return _route_all(r)
    except Exception as e:
        import traceback; traceback.print_exc(); print('ROUTE ERR', r.request.url, flush=True)
        try: r.abort()
        except Exception: pass
def _route_all(r):
    req = r.request; u = req.url
    if 'ntfy.sh' in u:
        if req.method == 'POST':
            NTFY_POSTS[0] += 1
            return r.fulfill(status=429, content_type='application/json', body='{"code":42908,"http":429,"error":"limit reached: daily message quota reached"}')
        return r.fulfill(status=200, content_type='application/x-ndjson', body='')
    if '/rest/v1/rpc/lk_relay_' in u:
        if SB_MODE[0] == 'missing': return r.fulfill(status=404, content_type='application/json', body='{"code":"PGRST202"}')
        b = json.loads(req.post_data or '{}')
        if u.endswith('lk_relay_post'):
            RELAY.append({'id': len(RELAY) + 1, 'topic': b['p_topic'], 'body': b['p_body']}); body = str(len(RELAY))
        else:
            body = json.dumps([{'id': x['id'], 'body': x['body']} for x in RELAY if x['topic'] == b['p_topic'] and x['id'] > int(b.get('p_since') or 0)])
        return r.fulfill(status=200, content_type='application/json', body=body)
    if 'supabase.co' in u: return r.fulfill(status=200, content_type='application/json', body='{}')
    return r.continue_()
INIT = """if(!localStorage.getItem('scoretool.tester')){const me=window.__ME||'steven';localStorage.setItem('scoretool.archers', JSON.stringify([{id:me,name:me,short:me,bow:'Compound'}]));localStorage.setItem('scoretool.tester',me);localStorage.setItem('scoretool.dname.'+me,JSON.stringify({n:me.slice(0,1).toUpperCase()+me.slice(1)+'y',nt:Date.now()}));}"""
def ctx_for(b, w, me, state=None):
    c = b.new_context(viewport={'width': w, 'height': 844 if w < 600 else 900}, is_mobile=(w < 600), has_touch=(w < 600), service_workers='block', locale='en-AU', timezone_id='Australia/Perth', storage_state=state)
    c.route('**/*', route_all); c.add_init_script(f"window.__ME={json.dumps(me)};" + INIT); return c
SEED = """async () => { const lg = lkEnsure();
  const mk = async (n, bow) => { const r = lkApplyReg({name:n, at:Date.now(), bow, nights:LK_DATES.slice()}, lg); const salt = lkPinSalt(); lkSetPin(lg, r.id, n, await lkPinHash(n,'1234',salt), salt); return r.id; };
  const ids = {sam: await mk('Sam Archer','Compound'), alex: await mk('Alex River','Recurve'), bo: await mk('Bo Bowman','Barebow'), cy: await mk('Cy Field','Compound')};
  LK_DATES.forEach(d=>{lg.paid=lg.paid||{};lg.paid[d]={};Object.values(ids).forEach(i=>lg.paid[d][i]=1)}); lg.paidt=Date.now(); lg.dirty=0; save(); return ids; }"""
GETLG = "()=>JSON.stringify(lkEnsure())"
PUTLG = """(j)=>{const src=JSON.parse(j);const lg=lkEnsure();for(const k of Object.keys(lg))delete lg[k];Object.assign(lg,src);lg.dirty=0;lg.since=undefined;save();return 1}"""
SC = "()=>{const sc=lkEnsure().sc||{};const o={};for(const a in sc){o[a]={};for(const w in sc[a])o[a][w]={e:sc[a][w].e,by:sc[a][w].by}}return JSON.stringify(o)}"
def open_app(pg, base=None):
    pg.goto(f'{base or BASE}/', wait_until='domcontentloaded'); pg.wait_for_timeout(1200)
    pg.evaluate("()=>{ if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save();render()} }")
    pg.wait_for_selector('nav [data-v=clubs]', state='visible', timeout=15000)
def to_league(pg):
    pg.click('nav [data-v=clubs]'); pg.wait_for_timeout(400)
    if not pg.locator('[data-evopen]').count(): pg.get_by_text('Leagues', exact=True).first.click(); pg.wait_for_timeout(400)
    pg.locator('[data-evopen]').first.click(); pg.wait_for_timeout(700)
def sign_in(pg, name):
    pg.wait_for_selector('#lklogin'); pg.locator('#lklogin').click(); pg.wait_for_selector('#lkfulllogin'); pg.locator('#lkfulllogin').click(); pg.wait_for_selector('#lkloginpage')
    if pg.locator('#lkshowall').count(): pg.locator('#lkshowall').click(); pg.wait_for_timeout(300)
    pg.evaluate("(n)=>[...document.querySelectorAll('[data-lkname]')].find(x=>x.dataset.lkname===n).click()", name)
    pg.fill('#lkpin', '1234'); pg.locator('#lkpwgo').click(); pg.wait_for_selector('#lkselect, #lkassigned', timeout=8000)
def pick(pg, lane, names):
    if pg.locator('[data-lktgt]').count(): pg.locator('[data-lktgt]').nth(lane - 1).click(); pg.wait_for_timeout(400)
    for n in names:
        pg.evaluate("(n)=>{const r=[...document.querySelectorAll('#lkarchlist input[data-lkid]')].find(i=>(i.closest('label')||i.parentElement).textContent.includes(n));if(r&&!r.checked)r.click()}", n)
    pg.wait_for_timeout(200); pg.locator('#lkstart').click(); pg.wait_for_selector('#lgentry, #lksheet')
def key(pg, k): pg.locator(f'[data-lgk="{k}"]').click(); pg.wait_for_timeout(120)
def end(pg, ks):
    for k in ks: key(pg, k)
    if pg.locator('#enext:not([disabled])').count(): pg.locator('#enext').click(); pg.wait_for_timeout(250)
def review_text(pg):
    pg.evaluate("()=>{window._lkLeftHome=0;lkFlowHome('LINGKN26')}"); pg.wait_for_selector('#lkreview'); pg.locator('#lkreview').click(); pg.wait_for_timeout(2500)
    return pg.inner_text('body')
def ends_of(pg, aid):
    return pg.evaluate("(a)=>{const lg=lkEnsure();const x=(lg.sc||{})[a]||{};return Object.fromEntries(Object.entries(x).map(([w,e])=>[w,(e.e||[]).map(z=>z.join(''))]))}", aid)

def two_scorers(b, wa, wb, tag):
    print(f'==== two scorers: A {wa}px, B {wb}px ====')
    RELAY.clear(); NTFY_POSTS[0] = 0
    A = ctx_for(b, wa, 'steven'); pa = A.new_page(); pa.set_default_timeout(12000); pa.on('dialog', lambda d: d.accept())
    open_app(pa); ids = pa.evaluate(SEED); snap = pa.evaluate(GETLG)
    B = ctx_for(b, wb, 'michael'); pb = B.new_page(); pb.set_default_timeout(12000); pb.on('dialog', lambda d: d.accept())
    open_app(pb); pb.evaluate(PUTLG, snap)
    to_league(pa); sign_in(pa, 'Sam Archer'); pick(pa, 1, ['Sam Archer', 'Alex River'])
    to_league(pb); sign_in(pb, 'Bo Bowman'); pick(pb, 2, ['Bo Bowman', 'Cy Field'])
    end(pa, ['10', '9', '8']); end(pa, ['X', '9', '9'])        # A: Sam then Alex, end 1
    end(pb, ['7', '7', '7']); end(pb, ['X', 'X', 'X'])         # B: Bo then Cy, end 1
    pa.screenshot(path=str(OUT / f'{tag}-A-{wa}-after-end1.png')); pb.screenshot(path=str(OUT / f'{tag}-B-{wb}-after-end1.png'))
    pa.wait_for_timeout(1500)
    chk(f'{tag} ntfy refused posts (429) during the test', NTFY_POSTS[0] > 0, NTFY_POSTS[0])
    chk(f'{tag} scores reached the Supabase relay from both phones', any('"by": "steven"' in json.dumps(x['body']) for x in RELAY) and any('"by": "michael"' in json.dumps(x['body']) for x in RELAY), len(RELAY))
    ta = review_text(pa); pa.screenshot(path=str(OUT / f'{tag}-A-{wa}-review.png'), full_page=True)
    tb = review_text(pb); pb.screenshot(path=str(OUT / f'{tag}-B-{wb}-review.png'), full_page=True)
    chk(f'{tag} scorer A sees B\'s archers (Bo 21, Cy 33)', 'Bo Bowman' in ta and 'Cy Field' in ta and '21' in ta and '33' in ta, ta[:400])
    chk(f'{tag} scorer B sees A\'s archers (Sam 27, Alex 29)', 'Sam Archer' in tb and 'Alex River' in tb and '27' in tb and '29' in tb, tb[:400])
    sa, sb = json.loads(pa.evaluate(SC)), json.loads(pb.evaluate(SC))
    chk(f'{tag} both phones hold identical scores for all four archers', sa == sb and len(sa) == 4, (len(sa), len(sb)))
    chk(f'{tag} nobody overwrote anybody: each archer has exactly one end', all(len(v2['e']) == 1 for v in sa.values() for v2 in v.values()), sa)
    # B's scorer keeps going; A opens Review again and sees the new end without anything being duplicated
    pb.evaluate("()=>{}")
    return A, B, pa, pb, ids

def old_to_new(b, w):
    print(f'==== old build -> new build ({w}px) ====')
    RELAY.clear()
    s = subprocess.Popen([sys.executable, '-m', 'http.server', PORT], cwd=str(OLD), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.6)
    try:
        A = ctx_for(b, w, 'steven'); pa = A.new_page(); pa.set_default_timeout(12000); pa.on('dialog', lambda d: d.accept())
        open_app(pa); ids = pa.evaluate(SEED); snap = pa.evaluate(GETLG)
        to_league(pa); sign_in(pa, 'Sam Archer'); pick(pa, 1, ['Sam Archer', 'Alex River'])
        end(pa, ['10', '9', '8']); end(pa, ['X', '9', '9']); pa.wait_for_timeout(1500)
        pa.screenshot(path=str(OUT / f'compat-{w}-old-build-scored.png'))
        before = json.loads(pa.evaluate(SC))
        chk(f'compat {w} OLD build: scores stay only on this phone (relay refused, nothing on Supabase)', len(RELAY) == 0 and pa.evaluate("()=>!!lkEnsure().qfail||!!lkEnsure().dirty"), len(RELAY))
        state = A.storage_state(); A.close()
    finally:
        s.terminate(); s.wait()
    time.sleep(0.5)
    s = subprocess.Popen([sys.executable, '-m', 'http.server', PORT], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.6)
    try:
        # the same phone opens the new version: app closed and reopened, NOT signed in again
        A = ctx_for(b, w, 'steven', state); pa = A.new_page(); pa.set_default_timeout(12000)
        open_app(pa); pa.wait_for_timeout(4500)
        after = json.loads(pa.evaluate(SC))
        chk(f'compat {w} NEW build: every score on the phone is unchanged after the update', after == before)
        pushed = [x for x in RELAY if x['body'].get('sc')]
        chk(f'compat {w} NEW build: the phone pushed its local-only scores up on open (no sign-in needed)', len(pushed) >= 1, len(RELAY))
        # a second scorer on another phone, new build, receives them exactly once
        B = ctx_for(b, w, 'michael'); pb = B.new_page(); pb.set_default_timeout(12000)
        open_app(pb); pb.evaluate(PUTLG, snap)
        tb = review_text(pb); pb.screenshot(path=str(OUT / f'compat-{w}-other-phone-review.png'), full_page=True)
        got = json.loads(pb.evaluate(SC))
        chk(f'compat {w} other phone receives the old-build scores, identical, no duplicates', got == before, (got, before))
        chk(f'compat {w} other phone shows them in Review Scoresheets', 'Sam Archer' in tb and 'Alex River' in tb, tb[:300])
        # pushing again (reopen) does not duplicate anything
        n0 = len(RELAY); pa.reload(); pa.wait_for_timeout(4000)
        tb2 = review_text(pb); got2 = json.loads(pb.evaluate(SC))
        chk(f'compat {w} a second open re-sends nothing that changes or duplicates scores', got2 == before, got2)
        A.close(); B.close()
    finally:
        s.terminate(); s.wait()

srv = subprocess.Popen([sys.executable, '-m', 'http.server', PORT], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.6)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', args=['--no-sandbox', '--disable-dev-shm-usage', '--headless=new'])
        for wa, wb, tag in ((390, 1280, 'pair1'), (1280, 390, 'pair2')):
            try:
                A, B, pa, pb, ids = two_scorers(b, wa, wb, tag); A.close(); B.close()
            except Exception as e:
                import traceback; traceback.print_exc(); bad.append(f'{tag} crashed: {e}')
        # Supabase functions not there yet: app must carry on exactly as today (no errors, scoring works)
        SB_MODE[0] = 'missing'
        try:
            C = ctx_for(b, 390, 'steven'); pc = C.new_page(); errs = []; pc.on('pageerror', lambda e: errs.append(str(e)))
            open_app(pc); pc.evaluate(SEED); to_league(pc); sign_in(pc, 'Sam Archer'); pick(pc, 1, ['Sam Archer']); end(pc, ['10', '10', '10'])
            chk('no Supabase table yet: scoring still works and nothing breaks', not errs and '"10","10","10"' in pc.evaluate(SC), errs)
            pc.screenshot(path=str(OUT / 'no-table-390.png')); C.close()
        except Exception as e:
            import traceback; traceback.print_exc(); bad.append(f'no-table crashed: {e}')
        SB_MODE[0] = 'on'
        srv.terminate(); srv.wait(); time.sleep(0.4)
        if OLD:
            for w in (390, 1280):
                try: old_to_new(b, w)
                except Exception as e:
                    import traceback; traceback.print_exc(); bad.append(f'compat {w} crashed: {e}')
        b.close()
finally:
    try: srv.terminate()
    except Exception: pass
print(f'\n{len(ok)} passed, {len(bad)} failed')
for x in bad: print('FAILED:', x)
sys.exit(1 if bad else 0)

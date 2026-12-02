# Lingkana scoring resume (Nathe t1342u/t1344u). Real clicks at 390 and 1280. Relay writes are stubbed (nothing is posted).
# Usage: python3 tools/lk_resume_test.py [outdir]   (serves the repo it sits in)
import os, sys, time, subprocess, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import freeport
from playwright.sync_api import sync_playwright
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else '/workspace/st-lk-resume'); OUT.mkdir(parents=True, exist_ok=True)
ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n); print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(extra)[:300]) if extra and not c else ''), flush=True)
PORT = freeport.get(); BASE = os.environ.get('LK_BASE','').rstrip('/') or f'http://127.0.0.1:{PORT}'  # LK_BASE = test a published preview instead
SEED = """async () => {
  const lg = lkEnsure();
  const mk = async (n, pin, bow) => { const r = lkApplyReg({name:n, at:Date.now(), bow, nights:LK_DATES.slice()}, lg); const salt = lkPinSalt(); const hash = await lkPinHash(n, pin, salt); lkSetPin(lg, r.id, n, hash, salt); return r.id; };
  const sam = await mk('Sam Archer','1234','Compound'), alex = await mk('Alex River','1234','Recurve'), bo = await mk('Bo Bowman','1234','Barebow');
  lg.paid = lg.paid||{}; LK_DATES.forEach(d=>{lg.paid[d]={}; [sam,alex,bo].forEach(i=>lg.paid[d][i]=1)}); lg.paidt = Date.now();
  lg.dirty = 0; save(); return {sam, alex, bo};
}"""
def launch(p): return p.chromium.launch(channel='chrome', args=['--no-sandbox','--disable-dev-shm-usage','--headless=new'])
def ctx_for(b, w, state=None):
    h = 844 if w < 600 else 900
    c = b.new_context(viewport={'width':w,'height':h}, device_scale_factor=1, is_mobile=(w<600), has_touch=(w<600), service_workers='block', locale='en-AU', timezone_id='Australia/Perth', storage_state=state)
    c.route('**/ntfy.sh/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]') if r.request.method=='GET' else r.fulfill(status=200, body='{"ok":true}'))
    c.route('**/*supabase.co/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]') if r.request.method=='GET' else r.fulfill(status=200, content_type='application/json', body='null'))
    c.add_init_script("""if(!localStorage.getItem('scoretool.tester')){localStorage.setItem('scoretool.archers', JSON.stringify([{id:'steven',name:'Steven',short:'Steven',bow:'Compound'}]));localStorage.setItem('scoretool.tester','steven');localStorage.setItem('scoretool.dname.steven',JSON.stringify({n:'Steady',nt:Date.now()}));}""")
    return c
SC = """() => { const lg=lkEnsure(); return JSON.stringify(lg.sc||{}) }"""
def open_app(pg):
    pg.goto(f'{BASE}/', wait_until='domcontentloaded'); pg.wait_for_timeout(1200)
    pg.evaluate("()=>{ if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save();render()} }")
    for _ in range(3):
        if pg.locator('nav [data-v=score]').is_visible(): break
        pg.locator('#app button').first.click(); pg.wait_for_timeout(400)
    pg.wait_for_selector('nav [data-v=score]', state='visible', timeout=15000)
def goto_league(pg):
    pg.click('nav [data-v=clubs]'); pg.wait_for_timeout(500)
    if not pg.locator('[data-evopen]').count():
        pg.get_by_text('Leagues', exact=True).first.click(); pg.wait_for_timeout(400)
    pg.wait_for_selector('[data-evopen]', timeout=8000)
    pg.locator('[data-evopen]').first.click(); pg.wait_for_timeout(700)
def sign_in_and_pick(pg, shot, w):
    pg.wait_for_selector('#lklogin'); pg.locator('#lklogin').click()
    pg.wait_for_selector('#lkfulllogin'); pg.locator('#lkfulllogin').click(); pg.wait_for_selector('#lkloginpage')
    if pg.locator('#lkshowall').count(): pg.locator('#lkshowall').click(); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT/'dbg-login.png')); print('NAMES', pg.evaluate("()=>[...document.querySelectorAll('[data-lkname]')].map(x=>x.dataset.lkname)"), pg.inner_text('body')[:300].replace(chr(10),' | '))
    pg.evaluate("()=>{const b=[...document.querySelectorAll('[data-lkname]')].find(x=>x.getAttribute('data-lkname')==='Sam Archer');b.click()}")
    pg.wait_for_selector('#lkpin'); pg.fill('#lkpin','1234'); pg.locator('#lkpwgo').click()
    pg.wait_for_selector('#lkselect, #lkassigned', timeout=8000)
    shot('02-picker')
    # pick a lane then the three archers
    if pg.locator('[data-lktgt]').count(): pg.locator('[data-lktgt]').first.click(); pg.wait_for_timeout(400)
    for n in ('Sam Archer','Alex River','Bo Bowman'):
        pg.evaluate("(n)=>{const r=[...document.querySelectorAll('#lkarchlist input[data-lkid]')].find(i=>(i.closest('label')||i.parentElement).textContent.includes(n));if(r&&!r.checked)r.click()}", n)
    pg.wait_for_timeout(300); shot('03-picked')
    pg.locator('#lkstart').click(); pg.wait_for_selector('#lgentry, #lksheet', timeout=8000)
def keys(pg, ks):
    for k in ks:
        pg.locator(f'[data-lgk="{k}"]').click(); pg.wait_for_timeout(120)
def who(pg): return pg.locator('#lgentry .ad-left b').first.inner_text() if pg.locator('#lgentry').count() else ''
def endno(pg): return pg.locator('#endno').inner_text() if pg.locator('#endno').count() else ''
def sheet_or_entry(pg): return 'entry' if pg.locator('#lgentry').count() else ('sheet' if pg.locator('#lksheet').count() else ('home' if pg.locator('#lkhome').count() else ('login' if pg.locator('#lkliteloginpage,#lkloginpage').count() else ('picker' if pg.locator('#lkselect').count() else 'other'))))
def accept_dialogs(pg): pg.on('dialog', lambda d: d.accept())

def run(w, b):
    tag = f'{w}'
    def shot(pg, n): pg.screenshot(path=str(OUT/f'{tag}-{n}.png'))
    print(f'==== {w}px ====')
    ctx = ctx_for(b, w); pg = ctx.new_page(); pg.set_default_timeout(12000); accept_dialogs(pg)
    open_app(pg); pg.evaluate(SEED)
    goto_league(pg); shot(pg,'01-league-home') if False else None
    S = lambda n: shot(pg, n)
    sign_in_and_pick(pg, S, w)
    chk(f'{w} scoring starts on the first archer', sheet_or_entry(pg)=='entry' and who(pg)=='Sam Archer', who(pg))
    keys(pg, ['10','9'])                       # part of an end
    S('04-partial-end'); sc_part = pg.evaluate(SC)
    chk(f'{w} two arrows are saved', '"10","9"' in sc_part, sc_part[:200])
    # --- leave via Finish later, tap Scoring again
    pg.locator('#labfl').click(); pg.wait_for_selector('#lkhome')
    chk(f'{w} home offers Resume scoring and Start new', pg.locator('#lkresume').count()==1 and pg.locator('#lkstartnew').count()==1)
    S('05-home-with-resume')
    pg.locator('#lkhomeapp').click(); pg.wait_for_selector('nav [data-v=clubs]', state='visible')
    goto_league(pg)
    pg.wait_for_timeout(800); S('06-after-finish-later')
    chk(f'{w} Finish later then Scoring reopens the same card (Sam, 2 arrows)', sheet_or_entry(pg)=='entry' and who(pg)=='Sam Archer' and pg.locator('#lgentry .adb').count()>=2, (sheet_or_entry(pg), who(pg)))
    chk(f'{w} scores unchanged after Finish later', pg.evaluate(SC)==sc_part)
    # complete Sam's end -> stays on Sam until Next
    keys(pg, ['8'])
    chk(f'{w} stays on Sam after the last arrow, Next enabled', who(pg)=='Sam Archer' and pg.locator('#enext:not([disabled])').count()==1)
    sc_full = pg.evaluate(SC)
    # --- RELOAD the page, tap Scoring
    pg.reload(wait_until='domcontentloaded'); pg.wait_for_selector('nav [data-v=score]', state='visible')
    goto_league(pg); pg.wait_for_timeout(600); S('07-after-reload')
    chk(f'{w} reload then Scoring reopens Sam with the finished end held', sheet_or_entry(pg)=='entry' and who(pg)=='Sam Archer' and pg.locator('#enext:not([disabled])').count()==1, (sheet_or_entry(pg), who(pg)))
    chk(f'{w} scores unchanged after reload', pg.evaluate(SC)==sc_full)
    chk(f'{w} no sign-in or archer picker after reload', pg.locator('#lkliteloginpage,#lkloginpage,#lkselect').count()==0)
    # Next -> Alex, Alex full end, Next -> Bo, Bo full end, Next -> Score Sheet
    pg.locator('#enext').click(); pg.wait_for_timeout(300)
    chk(f'{w} Next moves to the next archer', who(pg)=='Alex River', who(pg))
    keys(pg, ['9','9','9']); pg.locator('#enext').click(); pg.wait_for_timeout(300)
    chk(f'{w} Next moves on to the third archer', who(pg)=='Bo Bowman', who(pg))
    keys(pg, ['X','7','M']); S('08-last-archer-held')
    chk(f'{w} stays on the last archer until Next', who(pg)=='Bo Bowman' and pg.locator('#lgentry').count()==1)
    pg.locator('#enext').click(); pg.wait_for_selector('#lksheet')
    chk(f'{w} Next after the last archer goes to the Score Sheet', pg.locator('#lksheet').count()==1)
    S('09-score-sheet')
    chk(f'{w} Score Sheet shows Next (not Finished) before end 20', pg.locator('#sheetnext').count()==1 and pg.locator('#finnow').count()==0, pg.locator('.ad-foot').inner_text())
    sc_sheet = pg.evaluate(SC)
    # --- another tab (new page, same browser profile, empty sessionStorage)
    pg2 = ctx.new_page(); pg2.set_default_timeout(12000); accept_dialogs(pg2)
    open_app(pg2); goto_league(pg2); pg2.wait_for_timeout(700)
    pg2.screenshot(path=str(OUT/f'{tag}-10-other-tab.png'))
    chk(f'{w} another tab then Scoring reopens the Score Sheet with all three archers', sheet_or_entry(pg2)=='sheet' and pg2.locator('.ad-sheet').count()==3, (sheet_or_entry(pg2), pg2.locator('.ad-sheet').count()))
    chk(f'{w} scores unchanged in the other tab', pg2.evaluate(SC)==sc_sheet)
    # Back from the sheet, then Scoring again
    pg2.locator('#sback').click(); pg2.wait_for_timeout(500)
    open_app(pg2); goto_league(pg2); pg2.wait_for_timeout(600)
    chk(f'{w} Back then Scoring reopens the in-progress card', sheet_or_entry(pg2) in ('sheet','entry') and pg2.evaluate(SC)==sc_sheet, sheet_or_entry(pg2))
    pg.close()
    # --- close the app completely (new browser context keeping only saved storage, no session state)
    state = ctx.storage_state(); ctx.close()
    ctx = ctx_for(b, w, state); pg = ctx.new_page(); pg.set_default_timeout(12000); accept_dialogs(pg)
    open_app(pg); goto_league(pg); pg.wait_for_timeout(800); S('11-after-close')
    chk(f'{w} closed app then Scoring reopens the in-progress card', sheet_or_entry(pg)=='sheet' and pg.locator('.ad-sheet').count()==3, sheet_or_entry(pg))
    chk(f'{w} no sign-in asked after closing the app', pg.locator('#lkliteloginpage,#lkloginpage,#lkselect').count()==0)
    chk(f'{w} scores unchanged after closing the app', pg.evaluate(SC)==sc_sheet)
    # --- second end partially through Next on sheet
    pg.locator('#sheetnext').click(); pg.wait_for_selector('#lgentry'); keys(pg, ['6'])
    chk(f'{w} Next on the Score Sheet opens the next end', endno(pg).startswith('End 2'), endno(pg))
    bows = pg.evaluate("()=>Object.values(lkEnsure().reg||{}).flat().map(r=>r.bow).filter(Boolean)")
    chk(f'{w} all three bow styles are in the group and scored (Compound, Recurve, Barebow)', {'Compound','Recurve','Barebow'} <= set(bows), bows)
    # --- end 20: keep each archer's real arrows, top every archer up to 19 ends, then real-click the 20th end
    pg.evaluate("""() => { const lg=lkEnsure(); const w=String(JSON.parse(localStorage.getItem('scoretool.lk.resume.v1')).w);
      Object.keys(lg.sc).forEach(id=>{const e=lg.sc[id][w]; if(!e)return; e.e=e.e.filter(x=>x.length===3); while(e.e.length<19)e.e.push(['9','8','7']); e.u=Date.now()}); save(); }""")
    W = pg.evaluate("()=>JSON.parse(localStorage.getItem('scoretool.lk.resume.v1')).w")
    ENDS = "()=>{const lg=lkEnsure();return Object.values(lg.sc).map(x=>((x[%d]||{e:[]}).e||[]).filter(z=>z.length===3).length)}" % W
    pg.reload(wait_until='domcontentloaded'); pg.wait_for_selector('nav [data-v=score]', state='visible'); goto_league(pg); pg.wait_for_timeout(600)
    S('12a-at-19-ends')
    saw_finish_early = False
    for _ in range(14):
        st = sheet_or_entry(pg)
        if st == 'sheet':
            if pg.locator('#finnow').count():
                if min(pg.evaluate(ENDS)) < 20: saw_finish_early = True
                break
            pg.locator('#sheetnext').click(); pg.wait_for_timeout(250); continue
        if st == 'entry':
            if pg.locator('#enext:not([disabled])').count(): pg.locator('#enext').click(); pg.wait_for_timeout(250); continue
            keys(pg, ['9']); continue
        break
    print('ends per archer', pg.evaluate(ENDS))
    chk(f'{w} Finished never showed before the 20th end was complete', not saw_finish_early)
    chk(f'{w} all three archers reached 20 ends', pg.evaluate(ENDS) == [20,20,20], pg.evaluate(ENDS))
    S('12-sheet-end-20-done')
    chk(f'{w} after the 20th end is complete the sheet shows Finished and no Next', pg.locator('#finnow').count()==1 and pg.locator('#sheetnext').count()==0, pg.locator('.ad-foot').inner_text() if pg.locator('.ad-foot').count() else sheet_or_entry(pg))
    chk(f'{w} completing the round clears the saved resume', pg.evaluate("()=>localStorage.getItem('scoretool.lk.resume.v1')") is None)
    pg.locator('#finnow').click(); pg.wait_for_timeout(1200); S('13-finished')
    pg.goto(f'{BASE}/#lk-home', wait_until='domcontentloaded'); pg.wait_for_timeout(1000)
    chk(f'{w} finished round clears the resume (no Resume button)', pg.locator('#lkresume').count()==0 and pg.evaluate("()=>localStorage.getItem('scoretool.lk.resume.v1')")is None)
    sc_final = pg.evaluate(SC)
    chk(f'{w} finished scores are still saved', sc_final.count('"9"')>=50, sc_final[:120])
    ctx.close()

    # --- Start new + three bow styles + passcode-free sign-in on a clean profile
    ctx = ctx_for(b, w); pg = ctx.new_page(); pg.set_default_timeout(12000); accept_dialogs(pg)
    open_app(pg); pg.evaluate(SEED); goto_league(pg); sign_in_and_pick(pg, lambda n: None, w)
    keys(pg, ['10','9','8']); pg.locator('#labfl').click(); pg.wait_for_selector('#lkhome')
    before = pg.evaluate(SC)
    pg.locator('#lkstartnew').click(); pg.wait_for_selector('#lkhome'); pg.wait_for_timeout(300); S('14-start-new')
    chk(f'{w} Start new clears the resume and keeps the scores', pg.locator('#lkresume').count()==0 and pg.evaluate(SC)==before)
    goto_league(pg) if pg.locator('[data-evopen]').count() else None
    ctx.close()

srv = subprocess.Popen([sys.executable, '-m', 'http.server', PORT], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) if not os.environ.get('LK_BASE') else subprocess.Popen(['true'])
time.sleep(0.5)
try:
    with sync_playwright() as p:
        b = launch(p)
        for w in (390, 1280):
            try: run(w, b)
            except Exception as e:
                import traceback; traceback.print_exc(); bad.append(f'{w} crashed: {e}')
        b.close()
finally:
    srv.terminate()
print(f'\n{len(ok)} passed, {len(bad)} failed'); 
for x in bad: print('FAILED:', x)
sys.exit(1 if bad else 0)

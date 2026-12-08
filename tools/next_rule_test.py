#!/usr/bin/env python3
"""Next-button rule test (Nathe, 8 Dec 2026). Runs inside safety-smoke.

The rule, for EVERY score entry (every round, solo or group, tapped on the face or on the keypad):
  after the last arrow of an end (or the target / the match arrow) the screen STAYS on that end and that archer, and Next lights up;
  Next goes to the next archer; it never wraps round to the first archer; after the last archer (or solo) it goes to the Score Sheet.
  Nothing ever moves on by itself.

Real clicks at phone size (390x844) on a local copy of the app. `python3 tools/next_rule_test.py --wide` also runs the five
paths fixed on 8 Dec at 1280x800. NEXT_RULE_SHOTS=<dir> saves a screenshot of Next lit after the last arrow on each path.
Nothing here reads or prints a passcode.
"""
import os, re, sys, time, socket, subprocess, pathlib, json
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import guard  # noqa: E402  stubs the relays, blocks the service worker
from playwright.sync_api import sync_playwright

WIDE = '--wide' in sys.argv
SHOTS = os.environ.get('NEXT_RULE_SHOTS', '')
ok, bad = [], []

def chk(name, cond, extra=''):
    (ok if cond else bad).append(name)
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(extra)[:260]) if (extra and not cond) else ''), flush=True)

def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

def launch(p):
    args = {'headless': True, 'args': ['--no-sandbox', '--disable-dev-shm-usage']}
    for c in ('/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser'):
        if os.path.isfile(c):
            args['executable_path'] = c; break
    return p.chromium.launch(**args)

CUSTOM = [
    {'name': 'NR Custom10', 'ape': 10, 'xs': True, 'disc': 'target', 'blocks': [{'dist': 50, 'unit': 'm', 'size': 122, 'type': 'full', 'ends': 6}]},
    {'name': 'NR Custom6', 'ape': 6, 'xs': True, 'disc': 'target', 'blocks': [{'dist': 30, 'unit': 'm', 'size': 80, 'type': 'full', 'ends': 6}]},
    {'name': 'NR Clout', 'ape': 6, 'xs': False, 'disc': 'clout', 'blocks': [{'dist': 120, 'unit': 'yd', 'type': 'clout', 'ends': 6}]}]

def dismiss(pg):
    for sel in ('#wnx', '#wnclose', '#nmlater', '#calNo'):
        try:
            if pg.locator(sel).count() and pg.locator(sel).first.is_visible():
                pg.locator(sel).first.click(); pg.wait_for_timeout(120)
        except Exception:
            pass
    try:
        t = pg.get_by_text('Not now')
        if t.count() and t.first.is_visible():
            t.first.click(); pg.wait_for_timeout(120)
    except Exception:
        pass

def boot(b, base, wide=False):
    vp = {'width': 1280, 'height': 800} if wide else {'width': 390, 'height': 844}
    ctx = b.new_context(viewport=vp, is_mobile=not wide, has_touch=not wide, locale='en-AU', timezone_id='Australia/Perth', device_scale_factor=2 if not wide else 1)
    pg = ctx.new_page(); pg.set_default_timeout(15000)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:150])); pg.on('dialog', lambda d: d.accept())
    pg.goto(base + '?tester=nathe', wait_until='domcontentloaded'); pg.wait_for_timeout(1200)
    pg.evaluate("()=>{S.unlocked=true;if(!S.profile)S.profile='Tester';try{localStorage.setItem('scoretool.whatsnew.seen','v9999');localStorage.setItem('scoretool.names.asked','1')}catch(e){}save()}")
    pg.evaluate("(C)=>{S.customRounds=C;save()}", CUSTOM)
    pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(1500); dismiss(pg)
    return ctx, pg, errs

def shot(pg, name):
    if SHOTS:
        dismiss(pg); pg.evaluate("()=>{const b=document.querySelector('#enext,#csentnext,#abanext,#pgnext,#sunextturn');if(b)b.scrollIntoView({block:'center'})}"); pg.wait_for_timeout(250)
        os.makedirs(SHOTS, exist_ok=True); pg.screenshot(path=os.path.join(SHOTS, name + ('-1280' if WIDE else '-390') + '.png'))

# ---------- Just me (app.js): keypad and tapped on the face ----------
def jm_state(pg):
    return pg.evaluate("""()=>{const n=document.querySelector('#enext');return {ends:cur?cur.ends.length:-1,e0:cur&&cur.ends[0]?cur.ends[0].length:-1,sv:sv,endno:(document.querySelector('#endno')||{}).textContent||'',nextDis:n?n.disabled:null,hasNext:!!n}}""")

def justme(pg, name, mode):
    pg.evaluate("()=>{cur=null;sv='sheet';nav('score')}"); pg.wait_for_timeout(250)
    pg.evaluate("(n)=>{if(typeof jmSelectRound==='function')jmSelectRound(n)}", name)
    pg.select_option('#rd', name); pg.wait_for_timeout(150)
    pg.click('#st'); pg.wait_for_timeout(450); dismiss(pg)
    ape = pg.evaluate("()=>endLen(ROUNDS[cur.round],0)")
    for i in range(ape):
        if mode == 'pad':
            keys = pg.evaluate("()=>[...document.querySelectorAll('.ad-pad button[data-k]')].filter(x=>!x.disabled).map(x=>x.dataset.k)")
            if not keys:
                return False, 'no pad key at arrow %d' % i
            pg.locator('.ad-pad button[data-k="%s"]' % keys[min(2, len(keys) - 1)]).first.click(force=True); pg.wait_for_timeout(60)
        else:
            q = pg.evaluate("""(i)=>{const f=document.querySelector('#pface');if(!f)return null;const r=f.getBoundingClientRect();return [r.left+r.width*(0.45+0.02*(i%5)),r.top+r.height*(0.45+0.02*(i%3))]}""", i)
            if not q:
                return None, 'no face'
            pg.mouse.click(q[0], q[1]); pg.wait_for_timeout(260)
    pg.wait_for_timeout(300); s = jm_state(pg)
    stay = s['ends'] == 1 and s['e0'] == ape and s['hasNext'] and s['nextDis'] is False and s['sv'] != 'sheet'
    if not stay:
        return False, 'after the last arrow: %s' % s
    if mode == 'plot':
        shot(pg, 'justme-plotted-' + re.sub(r'\W+', '_', name))
    pg.click('#enext'); pg.wait_for_timeout(450); s2 = jm_state(pg)
    if not (s2['sv'] == 'sheet' and not s2['hasNext']):
        return False, 'Next did not go to the Score Sheet: %s' % s2
    return True, ''

JM_ROUNDS = ['NR Custom10', 'WA 720 (70m)', 'Indoor WA 18m', 'WA Field 24 Marked', 'NR Clout']

# ---------- Casual group screen (casual.js): keypad ----------
def cs_scr(pg):
    return pg.evaluate("""()=>{const e=document.querySelector('#csentryscreen'),n=document.querySelector('#csentnext');return {entry:!!e,sheet:!!document.querySelector('#cssheet'),who:e?(e.querySelector('.ad-line b')||{}).textContent:'',endno:(document.querySelector('#csendno')||{}).textContent||'',nextOn:n?!n.disabled:null}}""")

def casual(pg, rnd, N):
    names = ['Ann', 'Ben', 'Cal'][:N - 1]
    code = pg.evaluate("([r,n])=>csCreate({round:r,self:true,ppl:n.map(x=>({n:x}))}).code", [rnd, names])
    pg.evaluate("(c)=>{window._csMode='casual';csGroupSheet(c)}", code); pg.wait_for_timeout(450)
    pg.locator('#csaddtop,#csaddbot').first.click(); pg.wait_for_timeout(450)
    ape = pg.evaluate("(c)=>csR(csGet(c)).ape", code); order = []
    for a in range(N):
        s0 = cs_scr(pg); who = s0['who']; order.append(who)
        for i in range(ape):
            keys = pg.evaluate("()=>[...document.querySelectorAll('#csentryscreen [data-csentk]')].filter(x=>!x.disabled).map(x=>x.dataset.csentk)")
            if not keys:
                return False, 'no key at arrow %d' % i
            pg.locator('#csentryscreen [data-csentk="%s"]' % keys[min(2, len(keys) - 1)]).first.click(force=True); pg.wait_for_timeout(60)
        pg.wait_for_timeout(250); s1 = cs_scr(pg)
        if not (s1['entry'] and s1['who'] == who and s1['nextOn'] and s1['endno'] == s0['endno']):
            return False, 'archer %d after the last arrow: %s (was %s)' % (a + 1, s1, s0['endno'])
        if a == 0:
            shot(pg, 'casual-group-' + re.sub(r'\W+', '_', rnd))
        pg.locator('#csentnext').click(); pg.wait_for_timeout(450); s2 = cs_scr(pg)
        if a < N - 1:
            if not (s2['entry'] and s2['who'] != who and s2['who'] not in order):
                return False, 'Next after archer %d did not go to the next archer: %s' % (a + 1, s2)
        elif not (s2['sheet'] and not s2['entry']):
            return False, 'Next after the last archer did not go to the Score Sheet: %s' % s2
    return True, ''

# ---------- Casual 3D (casual.js csEntryCard) ----------
def c3d_st(pg):
    return pg.evaluate("""()=>{const c=document.querySelector('#csentry');return {entry:!!c,on:(document.querySelector('#csentry .lc-chip.on')||{dataset:{}}).dataset.csid||'',head:((c||{innerText:''}).innerText||'').match(/Target \\d+/)?(c.innerText.match(/Target \\d+/)||[''])[0]:'',next:(()=>{const b=document.querySelector('#csentnext');return b?!b.disabled:null})(),padOn:[...document.querySelectorAll('#csentry [data-csk]')].filter(x=>!x.disabled).length,pad:document.querySelectorAll('#csentry [data-csk]').length,add:!!document.querySelector('#csaddtop3')}}""")

def casual3d(pg, N):
    n = pg.evaluate("()=>{const n=cs3dName('aba3',5);cs3dReg(n);return n}")
    names = ['Ann', 'Ben', 'Cal'][:N - 1]
    code = pg.evaluate("([r,n])=>csCreate({round:r,self:true,ppl:n.map(x=>({n:x}))}).code", [n, names])
    pg.evaluate("(c)=>{window._csMode='casual';csView(c)}", code); pg.wait_for_timeout(500)
    seen = []
    for a in range(N):
        s0 = c3d_st(pg)
        if not s0['entry']:
            return False, 'no 3D card'
        seen.append(s0['on'])
        pg.locator('#csentry [data-csk="20"]').first.click(); pg.wait_for_timeout(400); s1 = c3d_st(pg)
        if not (s1['next'] and s1['padOn'] == 0 and s1['head'] == s0['head'] and s1['on'] == s0['on']):
            return False, 'archer %d after the target: before %s after %s' % (a + 1, s0, s1)
        if a == 0:
            shot(pg, 'casual-3d')
        pg.locator('#csentnext').click(); pg.wait_for_timeout(450); s2 = c3d_st(pg)
        if a < N - 1:
            if not (s2['entry'] and s2['on'] not in seen and s2['padOn'] > 0):
                return False, 'Next after archer %d: %s' % (a + 1, s2)
        else:
            if not (s2['add'] and s2['padOn'] == 0):
                return False, 'Next after the last archer did not go to the Score Sheet: %s' % s2
            pg.locator('#csaddtop3').click(); pg.wait_for_timeout(400); s3 = c3d_st(pg)
            if not (s3['padOn'] > 0 and s3['head'] != s0['head'] and s3['on'] == seen[0]):
                return False, 'Add Scores did not start the next target at the first archer: %s' % s3
    return True, ''

# ---------- Just me ABA 3D (aba.js) ----------
def abajm(pg):
    name = pg.evaluate("()=>Object.keys(ROUNDS).find(r=>ROUNDS[r].aba&&!ROUNDS[r].legacy&&!ROUNDS[r].retired&&/Interclub/.test(r))")
    pg.evaluate("()=>{cur=null;sv='sheet';nav('score')}"); pg.wait_for_timeout(250)
    pg.evaluate("(n)=>{if(typeof jmSelectRound==='function')jmSelectRound(n)}", name)
    pg.select_option('#rd', name); pg.wait_for_timeout(150); pg.click('#st'); pg.wait_for_timeout(500); dismiss(pg)
    st = lambda: pg.evaluate("()=>({tg:(document.querySelector('#abatg')||{}).textContent||'',next:(()=>{const b=document.querySelector('#abanext');return b?!b.disabled:null})(),zOn:[...document.querySelectorAll('[data-z]')].filter(x=>!x.disabled).length,sheet:!!document.querySelector('#abapaper')})")
    s0 = st(); pg.locator('[data-z="A"]').first.click(); pg.wait_for_timeout(350); s1 = st()
    if not (s1['next'] and s1['zOn'] == 0 and s1['tg'] == s0['tg']):
        return False, 'after the hit: %s -> %s' % (s0, s1)
    shot(pg, 'justme-aba3d')
    pg.click('#abanext'); pg.wait_for_timeout(400); s2 = st()
    if not (s2['sheet'] and s2['next'] is None):
        return False, 'Next did not go to the Score sheet: %s' % s2
    pg.locator('[data-abv="score"]').first.click(); pg.wait_for_timeout(350); s3 = st()
    if not (s3['zOn'] > 0 and s3['tg'] != s0['tg']):
        return False, 'Score tab did not show the next target: %s' % s3
    return True, ''

# ---------- Peel (peel.js) ----------
def peel(pg, N):
    NAMES = ['Ann Archer', 'Ben Bowman', 'Cal Compound']
    pg.evaluate("cur=null;sv='sheet';nav('lab_group')"); pg.wait_for_timeout(450)
    pg.click('#pgopen'); pg.wait_for_timeout(250)
    for i, n in enumerate(NAMES[:N]):
        if pg.locator('#pgn%d' % i).count() == 0 and pg.locator('#pgadd').count():
            pg.click('#pgadd'); pg.wait_for_timeout(150)
        pg.fill('#pgn%d' % i, n)
    if pg.locator('#pgself').count():
        try: pg.uncheck('#pgself')
        except Exception: pass
    pg.click('#pggo'); pg.wait_for_timeout(450)
    st = lambda: pg.evaluate("()=>({who:(document.querySelector('#pgwho')||{}).textContent||'',next:(()=>{const b=document.querySelector('#pgnext');return b?!b.disabled:null})(),zones:[...document.querySelectorAll('[data-pgz]')].filter(x=>!x.disabled).length,add:!!document.querySelector('#pgadd')})")
    order = []
    for a in range(N):
        s0 = st(); order.append(s0['who'])
        pg.locator('[data-pgz="A"]').first.click(); pg.wait_for_timeout(300); s1 = st()
        if not (s1['who'] == s0['who'] and s1['next'] and s1['zones'] == 0):
            return False, 'archer %d after the target: %s -> %s' % (a + 1, s0, s1)
        if a == 0:
            shot(pg, 'peel')
        pg.locator('#pgnext').click(); pg.wait_for_timeout(400); s2 = st()
        if a < N - 1:
            if not (s2['who'] != s0['who'] and s2['who'] not in order and s2['zones'] > 0):
                return False, 'Next after archer %d: %s' % (a + 1, s2)
        else:
            if not (s2['add'] and s2['zones'] == 0):
                return False, 'Next after the last archer did not go to the Score Sheet: %s' % s2
            pg.locator('#pgadd').click(); pg.wait_for_timeout(350); s3 = st()
            if not (s3['zones'] > 0 and s3['who'] == order[0]):
                return False, 'Add Scores did not start the next target at the first archer: %s' % s3
    return True, ''

# ---------- Match play ladder (shootup.js) ----------
def matchplay(pg):
    r = pg.evaluate("""()=>{const cs=csCreate({name:'NR match',round:'Indoor WA 18m',face3:'vert',date:today(),self:true,ppl:[{n:'Ann'}],mp:true});
      const R=csR(cs);for(const p of cs.ppl)for(let e=0;e<R.ends;e++)for(let a=0;a<R.ape;a++)csKey(cs.code,p.id,'9');
      csMpStart(cs.code,true);return cs.code}""")
    pg.evaluate("(c)=>{window._csMode='casual';csView(c)}", r); pg.wait_for_timeout(500); dismiss(pg)
    pg.click('#csmpopen'); pg.wait_for_timeout(500); dismiss(pg)
    pg.locator('[data-sui]').first.click(); pg.wait_for_timeout(500); dismiss(pg)
    pg.get_by_text('Both on this phone').first.click(); pg.wait_for_timeout(400); dismiss(pg)
    st = lambda: pg.evaluate("()=>({who:(document.querySelector('.su-panel.shoot')||{dataset:{}}).dataset.suid||'',cs:(document.querySelector('#sucs')||{}).textContent||'',next:(()=>{const b=document.querySelector('#sunextturn');return b?!b.disabled:null})(),keys:[...document.querySelectorAll('[data-suk]')].filter(x=>!x.disabled).length,add:!!document.querySelector('#suadd')})")
    s = st()
    if not s['keys']:
        return False, 'no keys at the start: %s' % s
    who0 = s['who']; last = None
    for turn in range(1, 7):  # an end is 3 arrows each, shot one at a time
        before = st()
        dismiss(pg); pg.locator('[data-suk="9"]:not([disabled])').first.click(); pg.wait_for_timeout(300); after = st()
        if not (after['who'] == before['who'] and after['next'] and after['keys'] == 0):
            return False, 'arrow %d did not stay on the archer with Next lit: %s -> %s' % (turn, before, after)
        if turn == 1:
            shot(pg, 'match-play')
        dismiss(pg); pg.locator('#sunextturn').click(timeout=5000); pg.wait_for_timeout(300); n2 = st()
        if turn < 6:
            if not (n2['who'] != before['who'] and n2['keys'] > 0 and not n2['add']):
                return False, 'Next after arrow %d did not go to the other archer: %s' % (turn, n2)
        else:
            if not (n2['add'] and n2['keys'] == 0):
                return False, 'Next after the last arrow of the end did not go to the match score sheet: %s' % n2
            pg.locator('#suadd').click(); pg.wait_for_timeout(300); n3 = st()
            if not (n3['keys'] > 0 and 'End 2' in n3['cs']):
                return False, 'Add Scores did not start end 2: %s' % n3
    return True, ''

# ---------- Lingkana league (lkflow.js, league.js) ----------
def lingkana(pg, base, N):
    names = ['Nate', 'Nathe', 'Kim'][:N]
    pg.goto(base + '?tester=steven#lk-home', wait_until='domcontentloaded'); pg.wait_for_timeout(1300)
    pg.evaluate("()=>{S.unlocked=true;if(!S.profile)S.profile='Sam Archer';save();localStorage.setItem('scoretool.whatsnew.seen','v2099')}")
    pg.evaluate("""async (names) => {
      const lg = lkEnsure(); const ids = [];
      for (const name of names) { const r = lkApplyReg({name, at: Date.now() + ids.length}, lg); ids.push(r.id); const salt = lkPinSalt(); const hash = await lkPinHash(name, '1234', salt); lkSetPin(lg, r.id, name, hash, salt); }
      const wk = lgWeek(lg) || 1; const night = (typeof LK_DATES !== 'undefined' && LK_DATES[wk-1]) || '2026-11-18';
      lg.paid = lg.paid || {}; lg.paid[night] = {}; ids.forEach(id => { lg.paid[night][id] = 1 });
      lg.grp = lg.grp || {}; lg.grp[wk] = {t: Date.now(), g: [ids.slice()]}; lg.sc = {}; lg.dirty = 1; save();
      sessionStorage.setItem('scoretool.lk.auth', 'LINGKN26'); sessionStorage.setItem('scoretool.lk.scorerId', ids[0]); sessionStorage.setItem('scoretool.lk.scorer', names[0]); sessionStorage.setItem('scoretool.lk.night', String(wk));
      window._lkAuthed = 'LINGKN26'; window._lkFlowNight = wk; window._lkScoreIds = ids.slice(); window._lkPicked = ids.slice();
      window._lgE = {code: lg.code, w: wk, ids: ids.slice()}; window._lgAct = ids[0]; window._lgHold = null; window._lkScoreMode = null; window._csFx = null;
    }""", names)
    pg.evaluate("()=>{window._lgHold=null;window._csFx=null;window._lkScoreMode=null;lkFlowScore()}"); pg.wait_for_timeout(550)
    who = lambda: pg.evaluate("()=>{const b=document.querySelector('#lgentry .ad-left .ad-box b');return b?b.textContent.trim():''}")
    endno = lambda: pg.evaluate("()=>(document.querySelector('#endno')||{}).textContent||''")
    nextOn = lambda: pg.evaluate("()=>{const b=document.querySelector('#enext');return b?!b.disabled:null}")
    order = []
    for a in range(N):
        pg.wait_for_selector('#lgentry', timeout=5000)
        w = who(); e0 = endno(); order.append(w)
        for k in ('10', '9', '8'):
            pg.locator('#lgentry [data-lgk="%s"]' % k).click(force=True); pg.wait_for_timeout(100)
        pg.wait_for_timeout(250)
        if not (who() == w and endno() == e0 and nextOn()):
            return False, 'archer %d after the last arrow: %r %r nextLit=%s' % (a + 1, who(), endno(), nextOn())
        pg.locator('#enext').click(); pg.wait_for_timeout(450)
        if a < N - 1:
            w2 = who()
            if not (w2 and w2 != w and w2 not in order):
                return False, 'Next after archer %d went to %r' % (a + 1, w2)
        elif not (pg.locator('#addsc,#lksheet').count() > 0 and pg.locator('#lgentry').count() == 0):
            return False, 'Next after the last archer did not reach the sheet'
    return True, ''

# ---------- League template entry (leaguetpl.js) ----------
def leaguetpl(pg, N):
    ids = ['nathe', 'logan', 'steven'][:N]
    code = pg.evaluate("(ids)=>lgCreate('NR league',['nathe','logan','steven','joseph'],[]).code", ids)
    pg.evaluate("([c,ids])=>{lgSetGroups(c,1,[ids]);window._csMode='league';lgView(c)}", [code, ids]); pg.wait_for_timeout(550)
    if pg.locator('[data-lgsg="0"]').count():
        pg.locator('[data-lgsg="0"]').first.click(); pg.wait_for_timeout(550)
    if pg.locator('#lgtentry').count() == 0:
        return False, 'no entry card'
    act = lambda: pg.evaluate("()=>String(window._lgAct||'')+'|'+((document.querySelector('#lgtentry .ad-line b')||{}).textContent||'').trim()")  # the id too: unknown ids all show as 'Archer'
    info = lambda: pg.evaluate("()=>({endno:(document.querySelector('#lgtendno')||{}).textContent||'',next:(()=>{const b=document.querySelector('#lgnextarcher');return b?!b.disabled:null})(),entry:!!document.querySelector('#lgtentry')})")
    order = []
    for a in range(N):
        w = act(); order.append(w)
        for i in range(3):
            k = pg.evaluate("()=>[...document.querySelectorAll('#lgtentry [data-lgk]')].filter(x=>!x.disabled).map(x=>x.dataset.lgk)")
            if not k:
                return False, 'archer %d: no key at arrow %d' % (a + 1, i + 1)
            pg.locator('#lgtentry [data-lgk="%s"]' % k[min(2, len(k) - 1)]).first.click(force=True); pg.wait_for_timeout(100)
        pg.wait_for_timeout(250); s = info()
        if not (s['entry'] and act() == w and s['next']):
            return False, 'archer %d after the 3rd arrow: now %r, Next lit=%s' % (a + 1, act(), s['next'])
        pg.locator('#lgnextarcher').click(); pg.wait_for_timeout(450)
        if a < N - 1:
            if not (info()['entry'] and act() not in order):
                return False, 'Next after archer %d went to %r' % (a + 1, act())
        elif info()['entry']:
            return False, 'Next after the last archer stayed on an entry card'
    return True, ''

def run(label, fn, b, base, *a, wide=False, fresh=True):
    ctx, pg, errs = boot(b, base, wide)
    try:
        r, why = fn(pg, *a)
    except Exception as e:
        r, why = False, 'error ' + str(e)[:200]
    if r is not None:
        chk(label, r and not errs, why or ('page error: ' + '; '.join(errs[:2]) if errs else ''))
    ctx.close()

def main():
    port = free_port(); base = 'http://127.0.0.1:%d/' % port
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1'], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.4); t0 = time.time()
    try:
        with sync_playwright() as p:
            b = launch(p)
            if WIDE:
                # the five paths fixed on 8 Dec 2026, at desktop width
                run('wide Just me plotted (custom 10 arrows)', lambda pg: justme(pg, 'NR Custom10', 'plot'), b, base, wide=True)
                run('wide Just me plotted (WA 720 70m)', lambda pg: justme(pg, 'WA 720 (70m)', 'plot'), b, base, wide=True)
                run('wide Just me ABA 3D', abajm, b, base, wide=True)
                run('wide Casual 3D, 2 archers', lambda pg: casual3d(pg, 2), b, base, wide=True)
                run('wide Peel, 2 archers', lambda pg: peel(pg, 2), b, base, wide=True)
                run('wide Match play ladder', matchplay, b, base, wide=True)
            else:
                ctx, pg, errs = boot(b, base)
                for rn in JM_ROUNDS:
                    for mode in ('pad', 'plot'):
                        try:
                            r, why = justme(pg, rn, mode)
                        except Exception as e:
                            r, why = False, 'error ' + str(e)[:200]
                            try: pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(1000); dismiss(pg)
                            except Exception: pass
                        if r is not None:
                            chk('Just me %s, %s' % ('keypad' if mode == 'pad' else 'tapped on the face', rn), r, why)
                ctx.close()
                for rn in ('WA 720 (70m)', 'WA Field 24 Marked', 'NR Custom10'):
                    ctx, pg, errs = boot(b, base)
                    for N in (1, 2, 3):
                        try:
                            r, why = casual(pg, rn, N)
                        except Exception as e:
                            r, why = False, 'error ' + str(e)[:200]
                        chk('Casual group %s, %d archer(s)' % (rn, N), r, why)
                    ctx.close()
                for N in (1, 2):
                    run('Casual 3D, %d archer(s)' % N, lambda pg, N=N: casual3d(pg, N), b, base)
                run('Just me ABA 3D', abajm, b, base)
                for N in (1, 3):
                    run('Peel, %d archer(s)' % N, lambda pg, N=N: peel(pg, N), b, base)
                run('Match play ladder, 2 archers on one phone', matchplay, b, base)
                for N in (1, 3):
                    run('Lingkana, %d archer(s)' % N, lambda pg, N=N: lingkana(pg, base, N), b, base)
                    run('League template, %d archer(s)' % N, lambda pg, N=N: leaguetpl(pg, N), b, base)
            b.close()
    finally:
        srv.terminate()
    print('\n%d passed, %d failed in %.0fs' % (len(ok), len(bad), time.time() - t0))
    if bad:
        print('FAILED: ' + '; '.join(bad)); sys.exit(1)

if __name__ == '__main__':
    main()

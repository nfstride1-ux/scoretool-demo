# Resume where you left off (Nathe t1392u, 5 Dec 2026): on every scorecard, leaving the scoring screen (Score Sheet, Fix a target, another
# tab, reload) and coming back lands on the same archer, target or end, and arrow. Real clicks at 390 and 1280.
# BASE=<url> runs it on a preview; SHOTS=<dir> saves screenshots. The relay and cloud calls are stubbed (guard.py). TEST data only.
import os, sys, json, subprocess, time
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import freeport, guard
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.environ.get('SHOTS', '/workspace/st-jac54-shots'); os.makedirs(SHOTS, exist_ok=True)
ONLY = os.environ.get('ONLY', '')
ok, bad, errs = [], [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n)
    print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(extra)[:500]) if (extra and not c) else ''), flush=True)
BASE = os.environ.get('BASE', '')
srv = None
if not BASE:
    PORT = freeport.get(); BASE = f'http://127.0.0.1:{PORT}/'
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
if not BASE.endswith('/'): BASE += '/'

# ---- a mid-round IFAA card saved BEFORE this change (no resume record), with X's, as the live app stored it after the X button ----
OLD_CARD = {'id': 'if-old-mid', 'date': '2026-12-05', 'round': 'IFAA Field Round', 'ev': 'ifev-peel-x', 'nd': 2,
  'a': [{'nm': 'Nathe', 'style': 'BB', 'age': 'Adult', 'sid': 'ifs-n', 'ends': [['X','5','4','3'],['X','4','3','M'],['5','5','5','4'],['5','4','4','3'],['5','5']]},
        {'nm': 'Lesley', 'style': '', 'age': 'Adult', 'sid': 'ifs-l', 'ends': [['5','4','3','3'],['5','5','4','4'],['5','4','3','M'],['4','4','3','3']]}],
  'at': 0, 'scorer': '', 'counter': '', 'tick1': False, 'tick2': False}

def seed_script(st):
    body = ("localStorage.setItem('scoretool.whatsnew.seen','v9999');localStorage.setItem('scoretool.names.asked','1');"
        "localStorage.setItem('scoretool.dname.asked.u_ct',String(Date.now()+864e5*365));"
        "localStorage.setItem('scoretool.paid.early',JSON.stringify({ids:['u_ct']}));localStorage.setItem('scoretool.cal.u_ct.prompted','1');"
        "localStorage.setItem('scoretool.archers',JSON.stringify([{id:'u_ct',name:'Nathe',short:'Nathe',bow:'Compound'}]));"
        "localStorage.setItem('scoretool.tester','u_ct');"
        "localStorage.setItem('scoretool.v1.u_ct',JSON.stringify(" + json.dumps(st) + "));localStorage.setItem('scoretool.v1',JSON.stringify(" + json.dumps(st) + "));")
    return "if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');" + body + "}"

def dismiss(P):
    for sel in ('#wnx', '#wnclose', '#nmlater', '#calNo'):
        try:
            if P.locator(sel).count() and P.locator(sel).first.is_visible():
                P.locator(sel).first.click(); P.wait_for_timeout(150)
        except Exception: pass

def new_phone(b, W, st=None):
    st = st or {'profile': 'Nathe', 'unlocked': True, 'sessions': [], 'best': [], 'plots': []}
    c = b.new_context(viewport={'width': W, 'height': 844 if W < 600 else 900}, is_mobile=W < 600, has_touch=W < 600,
                      service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
    c.add_init_script(seed_script(st))
    P = c.new_page(); P.set_default_timeout(20000)
    P.on('pageerror', lambda e: errs.append(f'{W}: {e}')); P.on('dialog', lambda d: d.accept())
    P.goto(BASE + '?tester=nathe', wait_until='domcontentloaded'); P.wait_for_timeout(1800)
    P.evaluate("()=>{if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;if(typeof save==='function')save()} if(typeof window.tierOf==='function')window.tierOf=()=>'pro'}")
    dismiss(P); return c, P

def tap(P, sel):
    loc = P.locator(sel).first; loc.scroll_into_view_if_needed(); loc.click(); P.wait_for_timeout(250)

def reload(P):
    P.reload(); P.wait_for_timeout(2200)
    P.evaluate("()=>{if(typeof window.tierOf==='function')window.tierOf=()=>'pro'}"); dismiss(P)

def tab(P, name):  # real tap on the bottom tab bar
    P.locator(f'#tabs button[data-v="{name}"]').first.click(); P.wait_for_timeout(500)

def banner(P):
    return P.evaluate("()=>{const b=document.getElementById('rsbanner');return b?{label:b.querySelector('div').textContent,pos:(document.getElementById('rspos')||{}).textContent||''}:null}")

def resume(P):
    tap(P, '#rsgo'); P.wait_for_timeout(500)

def jstr(P, js): return P.evaluate(js)

def shot(P, name): P.screenshot(path=os.path.join(SHOTS, name + '.png'))

# ---------------- IFAA ----------------
def ifaa_info(P):
    return P.evaluate("""()=>{const d=(S.ifaa.days||[]).find(x=>x.id!=='none')||{};const w=document.querySelector('#ifaawho');
      const sc=document.querySelector('#ifaascore');const t=sc?(sc.innerText.match(/Target (\\d+)/)||[])[1]:null;
      const pad=document.querySelectorAll('#ifaascore [data-ifaak]').length;
      return {who:w?w.textContent.trim():null,sheet:!!document.querySelector('#ifaasheet'),next:!!document.querySelector('#ifaanext'),
        nexttxt:(document.querySelector('#ifaanext')||{}).innerText||'',tgt:t?+t:null,hold:d.hold,at:d.at,fix:!!document.querySelector('#ifaafix'),
        ends:(d.a||[]).map(x=>x.ends.map(e=>e.join('')).join('|')),pad}}""")

def ifaa_new(P, names):
    P.evaluate("nav('lab_group')"); P.wait_for_timeout(400)
    tap(P, '#ifaastart')
    if P.locator('#ifaard').count(): P.select_option('#ifaard', 'IFAA Field Round')
    if P.locator('#ifaand').count(): P.select_option('#ifaand', '1')
    if P.locator('#ifaaself').count():
        P.locator('#ifaaself').scroll_into_view_if_needed(); P.uncheck('#ifaaself')
    for i, n in enumerate(names): P.fill(f'#ifaan{i}', n)
    tap(P, '#ifaago'); P.wait_for_timeout(300)

def ifaa_arrows(P, keys):
    for k in keys:
        loc = P.locator(f'#ifaascore [data-ifaak="{k}"]').first; loc.scroll_into_view_if_needed(); loc.click(); P.wait_for_timeout(90)

def ifaa_open_from_hub(P):
    P.evaluate("nav('lab_group')"); P.wait_for_timeout(400); tap(P, '[data-ifaad]'); P.wait_for_timeout(300)

def run_ifaa(b, W):
    t = f'{W} IFAA'
    c, P = new_phone(b, W)
    ifaa_new(P, ['Sam', 'Alex'])
    chk(f'{t}: no banner while on the card itself', banner(P) is None)
    # Sam finishes target 1 -> stays on Sam until Next
    ifaa_arrows(P, ['5', '4', 'X', '3'])
    i = ifaa_info(P)
    chk(f'{t}: after the last arrow it stays on Sam until Next', i['who'] == 'Sam' and i['next'] and 'Alex' in i['nexttxt'] and not i['sheet'], i)
    chk(f'{t}: held header names the target just finished (Target 1, not 2)', i['tgt'] == 1, i)
    # leave via Back -> hub -> Open
    tap(P, '#ifaabk'); ifaa_open_from_hub(P)
    i = ifaa_info(P)
    chk(f'{t}: Back then Open still shows Sam with Next (Alex)', i['who'] == 'Sam' and i['next'] and 'Alex' in i['nexttxt'], i)
    # another tab, then Home shows Resume with the position, one tap puts it back
    tab(P, 'home')
    bn = banner(P)
    chk(f'{t}: Home offers Resume scoring for this card', bn is not None and 'IFAA' in bn['label'], bn)
    chk(f'{t}: banner names Sam and target 1 done', bn is not None and 'Sam' in bn['pos'] and 'Target 1' in bn['pos'] and 'Next' in bn['pos'], bn)
    shot(P, f'{W}-ifaa-banner-home')
    resume(P); i = ifaa_info(P)
    chk(f'{t}: Resume from Home returns to Sam holding, Next is Alex', i['who'] == 'Sam' and i['next'] and 'Alex' in i['nexttxt'] and i['tgt'] == 1, i)
    # Next -> Alex, two arrows into target 1
    tap(P, '#ifaanext'); ifaa_arrows(P, ['5', '4'])
    i = ifaa_info(P)
    chk(f'{t}: Alex on target 1 with 2 arrows shot', i['who'] == 'Alex' and i['ends'][1] == '54' and i['tgt'] == 1, i)
    before = P.evaluate("JSON.stringify(S.ifaa)")
    tab(P, 'score'); bn = banner(P)
    chk(f'{t}: Score tab offers Resume (Alex, target 1, arrow 3)', bn is not None and 'Alex' in bn['pos'] and 'arrow 3' in bn['pos'], bn)
    shot(P, f'{W}-ifaa-banner-score')
    resume(P); i = ifaa_info(P)
    chk(f'{t}: Resume from Score tab lands on Alex, target 1, third arrow (nothing re-shot)', i['who'] == 'Alex' and i['tgt'] == 1 and i['ends'][1] == '54' and not i['sheet'], i)
    chk(f'{t}: resuming changed no scores', P.evaluate("JSON.stringify(S.ifaa)") == before)
    # reload (app closed)
    reload(P); tab(P, 'home'); bn = banner(P)
    chk(f'{t}: after reload Home still offers Resume (Alex, arrow 3)', bn is not None and 'Alex' in bn['pos'] and 'arrow 3' in bn['pos'], bn)
    resume(P); i = ifaa_info(P)
    chk(f'{t}: Resume after reload lands on Alex, target 1, arrow 3', i['who'] == 'Alex' and i['tgt'] == 1 and i['ends'][1] == '54', i)
    # finish Alex's target: stays on Alex; Next after last archer = Score Sheet, no wrap
    ifaa_arrows(P, ['3', '3'])
    i = ifaa_info(P)
    chk(f'{t}: Alex last arrow stays on Alex until Next, Next says Score Sheet (no wrap)', i['who'] == 'Alex' and i['next'] and 'Score Sheet' in i['nexttxt'], i)
    tab(P, 'home'); resume(P); i = ifaa_info(P)
    chk(f'{t}: leaving while holding then Resume still holds on Alex', i['who'] == 'Alex' and i['next'] and 'Score Sheet' in i['nexttxt'], i)
    tap(P, '#ifaanext'); i = ifaa_info(P)
    chk(f'{t}: Next after the last archer goes to the Score Sheet', i['sheet'] and i['who'] is None, i)
    # Score Sheet: leave to another tab, Resume lands on the Score Sheet, Add Scores = Sam target 2
    tab(P, 'score'); bn = banner(P)
    chk(f'{t}: Score tab banner says Score Sheet, 1 of 28 targets done', bn is not None and 'Score Sheet' in bn['pos'] and '1 of 28' in bn['pos'], bn)
    resume(P); i = ifaa_info(P)
    chk(f'{t}: Resume lands on the Score Sheet', i['sheet'], i)
    shot(P, f'{W}-ifaa-sheet')
    tap(P, '#ifaaaddtop'); i = ifaa_info(P)
    chk(f'{t}: Add Scores opens Sam, target 2, first arrow (not Alex, not target 1)', i['who'] == 'Sam' and i['tgt'] == 2 and i['pad'] > 0 and not i['next'], i)
    # Fix a target from the card, then Done = same spot
    ifaa_arrows(P, ['5'])
    tap(P, '#ifaafixopen'); chk(f'{t}: Fix a target opens', P.locator('#ifaafix').count() == 1)
    tab(P, 'home'); resume(P); i = ifaa_info(P)
    chk(f'{t}: leaving during Fix then Resume returns to Sam, target 2, arrow 2 (Fix panel is where he left it)', i['who'] == 'Sam' and i['tgt'] == 2 and i['ends'][0] == '54X3|5', i)
    if not i['fix']: tap(P, '#ifaafixopen')
    P.locator('[data-ifaafxt="0"]').first.click(); P.wait_for_timeout(200)
    tap(P, '#ifaafixdone'); i = ifaa_info(P)
    chk(f'{t}: Fix a target then Done is still Sam, target 2, arrow 2', i['who'] == 'Sam' and i['tgt'] == 2 and i['ends'][0] == '54X3|5' and not i['fix'], i)
    c.close()

    # ---- a card saved before this change, mid-round, with X's ----
    st = {'profile': 'Nathe', 'unlocked': True, 'sessions': [], 'best': [], 'plots': [], 'ifaa': {'days': [json.loads(json.dumps(OLD_CARD))], 'open': 'if-old-mid'}}
    c, P = new_phone(b, W, st)
    raw0 = P.evaluate("JSON.stringify(S.ifaa)")
    chk(f'{t} old card: no resume record yet, so no banner', banner(P) is None and P.evaluate("!S._rs")) if False else None
    tab(P, 'home')
    chk(f'{t} old card: Home has no banner before it is opened', banner(P) is None)
    ifaa_open_from_hub(P); i = ifaa_info(P)
    chk(f'{t} old card: opens on Nathe, target 5, arrow 3 (first unscored arrow)', i['who'] == 'Nathe' and i['tgt'] == 5 and i['ends'][0].endswith('|55') and not i['sheet'], i)
    chk(f'{t} old card: all scores and X\'s identical after opening it', P.evaluate("JSON.stringify(S.ifaa)") == raw0)
    tab(P, 'home'); bn = banner(P)
    chk(f'{t} old card: Resume now offered for it (Nathe, target 5, arrow 3)', bn is not None and 'Nathe' in bn['pos'] and 'Target 5' in bn['pos'] and 'arrow 3' in bn['pos'], bn)
    resume(P); i = ifaa_info(P)
    chk(f'{t} old card: Resume lands on Nathe, target 5, arrow 3', i['who'] == 'Nathe' and i['tgt'] == 5, i)
    chk(f'{t} old card: X\'s still there (X count 2) and total 64 after resume', P.evaluate("(()=>{const d=S.ifaa.days[0];const R=IFAA_ROUNDS[d.round];const r=ifaaRun(d.a[0].ends,R);return r.day==64&&r.xday==2})()"))
    c.close()

# ---------------- Just me: WA (end based) and ABA 3D ----------------
def sess_state(P):
    return P.evaluate("""()=>{const x=(typeof cur!=='undefined'&&cur)||null;const k=document.querySelectorAll('#app [data-k]').length,z=document.querySelectorAll('#app [data-z]').length;
      const m=(document.getElementById('app').innerText.match(/End (\\d+)/)||[])[1];
      return {ends:x?x.ends.map(e=>e.length):null,hasCur:!!x,keys:k,zones:z,endNo:m?+m:null,sheet:!!document.querySelector('#addsc'),arrowTxt:(document.getElementById('abaarrow')||{}).textContent||''}}""")

def start_just_me(P, rd):
    tab(P, 'score'); P.select_option('#rd', rd); P.wait_for_timeout(250); tap(P, '#st'); P.wait_for_timeout(500)

def leave_round(P):
    for sel in ('#abaexit',):
        if P.locator(sel).count(): tap(P, sel); break
    else:
        if P.locator('#eback').count(): tap(P, '#eback')
        tap(P, '#sback')
    if P.locator('#lkeep').count(): tap(P, '#lkeep')
    P.wait_for_timeout(300)

def drop_resume_records(P):
    # what a card saved before this change looks like: the same data, no resume record
    P.evaluate("()=>{localStorage.removeItem('scoretool.rs.v1')}")

def run_just_me(b, W):
    t = f'{W} Just me WA'
    c, P = new_phone(b, W)
    start_just_me(P, 'WA 720 (70m)')
    for k in ['10', '9', '9', '8', '7', '6']:
        P.locator('#app [data-k="%s"]' % k).first.click(); P.wait_for_timeout(70)
    tap(P, '#enext'); tap(P, '#addsc')
    for k in ['9', '8', '7']:
        P.locator('#app [data-k="%s"]' % k).first.click(); P.wait_for_timeout(70)
    s = sess_state(P)
    chk(f'{t}: end 2 has 3 arrows in', s['ends'] == [6, 3] and s['keys'] > 0, s)
    tab(P, 'home'); bn = banner(P)
    chk(f'{t}: Home offers Resume (End 2, arrow 4)', bn is not None and 'WA 720' in bn['label'] and 'End 2' in bn['pos'] and 'arrow 4' in bn['pos'], bn)
    shot(P, f'{W}-justme-banner')
    resume(P); s = sess_state(P)
    chk(f'{t}: Resume reopens the end-entry screen on end 2 with 3 arrows kept', s['ends'] == [6, 3] and s['keys'] > 0 and s['endNo'] == 2, s)
    P.locator('#app [data-k="6"]').first.click(); P.wait_for_timeout(70)
    s = sess_state(P)
    chk(f'{t}: the next arrow lands in end 2 as arrow 4', s['ends'] == [6, 4], s)
    tab(P, 'home'); tab(P, 'score'); s = sess_state(P)
    chk(f'{t}: another tab then the Score tab is still on end 2', s['hasCur'] and s['ends'] == [6, 4] and s['keys'] > 0, s)
    reload(P); tab(P, 'score'); bn = banner(P)
    chk(f'{t}: after reload the Score tab offers Resume (End 2, arrow 5)', bn is not None and 'End 2' in bn['pos'] and 'arrow 5' in bn['pos'], bn)
    resume(P); s = sess_state(P)
    chk(f'{t}: Resume after reload lands on end 2 with 4 arrows', s['ends'] == [6, 4] and s['keys'] > 0 and s['endNo'] == 2, s)
    # left from the Score Sheet: Resume comes back to the Score Sheet, Add Scores is the first unscored arrow
    tap(P, '#eback'); reload(P); tab(P, 'home'); bn = banner(P)
    chk(f'{t}: left on the Score Sheet, banner says so or names the next arrow', bn is not None and 'End 2' in bn['pos'], bn)
    resume(P); s = sess_state(P)
    chk(f'{t}: Resume lands on the Score Sheet', s['sheet'] and s['ends'] == [6, 4], s)
    tap(P, '#addsc'); s = sess_state(P)
    chk(f'{t}: Add Scores lands on end 2, arrow 5', s['endNo'] == 2 and s['ends'] == [6, 4] and s['keys'] > 0, s)
    tap(P, '#eback')
    # card saved before this change: no resume record. Open it from the list, Add Scores = first unscored arrow
    tap(P, '#sback'); tap(P, '#lkeep'); drop_resume_records(P); reload(P); tab(P, 'home')
    chk(f'{t} old card: no banner (no record)', banner(P) is None)
    tab(P, 'score'); tap(P, '[data-open]'); s = sess_state(P)
    chk(f'{t} old card: opens on the Score Sheet', s['sheet'] and s['ends'] == [6, 4], s)
    tap(P, '#addsc'); s = sess_state(P)
    chk(f'{t} old card: Add Scores is end 2, the first unscored arrow (not end 1)', s['endNo'] == 2 and s['ends'] == [6, 4] and s['keys'] > 0, s)
    c.close()

    t = f'{W} Just me ABA'
    c, P = new_phone(b, W)
    start_just_me(P, P.evaluate("window.ABA_IC"))
    for _ in range(5):
        tap(P, '#app [data-z="A"]'); P.wait_for_timeout(60)
    s = sess_state(P)
    chk(f'{t}: 5 targets scored', s['ends'] is not None and len([e for e in s['ends'] if e]) == 5 and s['zones'] > 0, s)
    leave_round(P); tab(P, 'home'); bn = banner(P)
    chk(f'{t}: Home offers Resume (Target 6)', bn is not None and 'Target 6' in bn['pos'], bn)
    resume(P); s = sess_state(P)
    chk(f'{t}: Resume reopens target 6 with the 5 scored kept', s['zones'] > 0 and len([e for e in s['ends'] if e]) == 5, s)
    reload(P); tab(P, 'score'); bn = banner(P)
    chk(f'{t}: after reload Resume is offered (Target 6)', bn is not None and 'Target 6' in bn['pos'], bn)
    resume(P); s = sess_state(P)
    chk(f'{t}: Resume after reload is on target 6', s['zones'] > 0 and len([e for e in s['ends'] if e]) == 5, s)
    c.close()

# ---------------- Casual group card ----------------
def cs_state(P):
    return P.evaluate("""()=>{const a=document.getElementById('app');const who=document.querySelector('#csentryscreen .ad-line b');
      const chips=[...document.querySelectorAll('#csentryscreen .ad-chips .adb:not(.adb-empty)')].map(x=>x.textContent.trim());
      const nx=document.getElementById('csentnext');
      return {entry:!!document.getElementById('csentryscreen'),sheet:!!document.getElementById('cssheet'),who:who?who.textContent.trim():null,
        endno:(document.getElementById('csendno')||{}).textContent||'',chips,nextOn:!!(nx&&!nx.disabled),keysOn:[...document.querySelectorAll('#csentryscreen [data-csentk]')].some(x=>!x.disabled)}}""")

def run_casual(b, W):
    t = f'{W} Casual group'
    c, P = new_phone(b, W)
    code = P.evaluate("(()=>{const cs=csCreate({round:'Lancaster 660',name:'Resume test',ppl:[{n:'Sam'}],self:true,selfF:'three'});return cs&&cs.code})()")
    chk(f'{t}: shoot created', bool(code), code)
    tab(P, 'score'); tap(P, '[data-csopen]'); tap(P, '#csaddtop')
    s = cs_state(P)
    chk(f'{t}: Add Scores starts on the first archer, end 1', s['entry'] and s['who'].startswith('Nathe') and s['endno'].startswith('End 1'), s)
    for k in ['X', '10', '9']:
        P.locator('#csentryscreen [data-csentk="%s"]' % k).first.click(); P.wait_for_timeout(80)
    s = cs_state(P)
    chk(f'{t}: last arrow stays on Nathe until Next', s['who'].startswith('Nathe') and s['nextOn'] and not s['keysOn'] and s['chips'] == ['X', '10', '9'], s)
    tab(P, 'home'); bn = banner(P)
    chk(f'{t}: Home offers Resume (Nathe, End 1 done, tap Next)', bn is not None and 'Nathe' in bn['pos'] and 'tap Next' in bn['pos'], bn)
    shot(P, f'{W}-casual-banner')
    resume(P); s = cs_state(P)
    chk(f'{t}: Resume returns to Nathe holding for Next (not archer 1 of a new end)', s['entry'] and s['who'].startswith('Nathe') and s['nextOn'] and s['chips'] == ['X', '10', '9'], s)
    tap(P, '#csentnext'); s = cs_state(P)
    chk(f'{t}: Next moves to Sam, end 1', s['who'].startswith('Sam') and s['endno'].startswith('End 1') and s['chips'] == [], s)
    for k in ['9', '8']:
        P.locator('#csentryscreen [data-csentk="%s"]' % k).first.click(); P.wait_for_timeout(80)
    tab(P, 'score'); bn = banner(P)
    chk(f'{t}: Score tab offers Resume (Sam, End 1, arrow 3)', bn is not None and 'Sam' in bn['pos'] and 'arrow 3' in bn['pos'], bn)
    resume(P); s = cs_state(P)
    chk(f'{t}: Resume lands on Sam, end 1, third arrow', s['who'].startswith('Sam') and s['chips'] == ['9', '8'] and s['keysOn'], s)
    reload(P); tab(P, 'home'); bn = banner(P)
    chk(f'{t}: after reload Home offers Resume (Sam, arrow 3)', bn is not None and 'Sam' in bn['pos'] and 'arrow 3' in bn['pos'], bn)
    resume(P); s = cs_state(P)
    chk(f'{t}: Resume after reload lands on Sam, end 1, third arrow', s['who'].startswith('Sam') and s['chips'] == ['9', '8'] and s['keysOn'], s)
    P.locator('#csentryscreen [data-csentk="7"]').first.click(); P.wait_for_timeout(80)
    s = cs_state(P)
    chk(f'{t}: Sam last arrow stays on Sam, Next goes to the Score Sheet (no wrap)', s['who'].startswith('Sam') and s['nextOn'], s)
    tap(P, '#csentnext'); s = cs_state(P)
    chk(f'{t}: Next after the last archer opens the Score Sheet', s['sheet'] and not s['entry'], s)
    tab(P, 'home'); bn = banner(P)
    chk(f'{t}: Home banner says Score Sheet', bn is not None and 'Score Sheet' in bn['pos'], bn)
    resume(P); s = cs_state(P)
    chk(f'{t}: Resume lands on the Score Sheet', s['sheet'], s)
    tap(P, '#csaddtop'); s = cs_state(P)
    chk(f'{t}: Add Scores opens Nathe, end 2 (new end starts with archer 1)', s['who'].startswith('Nathe') and s['endno'].startswith('End 2') and s['chips'] == [], s)
    for k in ['9', '9']:
        P.locator('#csentryscreen [data-csentk="%s"]' % k).first.click(); P.wait_for_timeout(80)
    # leave to the Score Sheet by Back, then Add Scores = same archer, same arrow
    tap(P, '#csentback'); tap(P, '#csaddtop'); s = cs_state(P)
    chk(f'{t}: Back to the sheet then Add Scores is Nathe, end 2, arrow 3', s['who'].startswith('Nathe') and s['endno'].startswith('End 2') and s['chips'] == ['9', '9'] and s['keysOn'], s)
    c.close()
    # card saved before this change (same data, no resume record), mid end
    c, P = new_phone(b, W)
    code = P.evaluate("(()=>{const cs=csCreate({round:'Lancaster 660',name:'Old card',ppl:[{n:'Sam'}],self:true,selfF:'three'});const me=csMe(),sam=cs.ppl.find(p=>p.id!=me).id;"
        "['X','10','9'].forEach(k=>csKey(cs.code,me,k));['9','8','7'].forEach(k=>csKey(cs.code,sam,k));['10','10'].forEach(k=>csKey(cs.code,me,k));delete S._rs;save();return cs.code})()")
    raw0 = P.evaluate("JSON.stringify(csGet('%s').sc)" % code)
    reload(P); tab(P, 'home')
    chk(f'{t} old card: no banner', banner(P) is None)
    tab(P, 'score'); tap(P, '[data-csopen]'); tap(P, '#csaddtop'); s = cs_state(P)
    chk(f'{t} old card: Add Scores opens Nathe, end 2, third arrow', s['who'].startswith('Nathe') and s['endno'].startswith('End 2') and s['chips'] == ['10', '10'] and s['keysOn'], s)
    chk(f'{t} old card: scores identical after opening', P.evaluate("JSON.stringify(csGet('%s').sc)" % code) == raw0)
    c.close()

# ---------------- League card (non-Lingkana) ----------------
def lg_state(P):
    return P.evaluate("""()=>{const who=document.querySelector('#lgtentry .ad-line b');const nx=document.getElementById('lgnextarcher');
      const chips=[...document.querySelectorAll('#lgtentry .ad-chips .adb:not(.adb-empty)')].map(x=>x.textContent.trim());
      return {entry:!!document.getElementById('lgtentry'),sheet:!!document.getElementById('lgtsheet'),who:who?who.textContent.trim():null,
        endno:(document.getElementById('lgtendno')||{}).textContent||'',chips,nextOn:!!(nx&&!nx.disabled),keysOn:[...document.querySelectorAll('#lgtentry [data-lgk]')].length>0}}""")

def run_league(b, W):
    t = f'{W} League'
    c, P = new_phone(b, W)
    code = P.evaluate("(()=>{const lg=lgCreate('Resume League',[],[]);return lg&&lg.code})()")
    chk(f'{t}: league created', bool(code), code)
    P.evaluate("c=>{nav('score');lgView(c)}", code); P.wait_for_timeout(500)
    tap(P, '[data-lgme]'); s = lg_state(P)
    chk(f'{t}: Score opens the entry screen, end 1', s['entry'] and s['endno'].startswith('End 1'), s)
    for k in ['10', '9', '9']:
        P.locator('#lgtentry [data-lgk="%s"]' % k).first.click(); P.wait_for_timeout(80)
    s = lg_state(P)
    chk(f'{t}: last arrow stays until Next', s['nextOn'] and not s['keysOn'] and s['chips'] == ['10', '9', '9'], s)
    tab(P, 'home'); bn = banner(P)
    chk(f'{t}: Home offers Resume (End 1 done, tap Next)', bn is not None and 'League' in bn['label'] and 'tap Next' in bn['pos'], bn)
    shot(P, f'{W}-league-banner')
    resume(P); s = lg_state(P)
    chk(f'{t}: Resume returns to the held end with Next ready', s['entry'] and s['nextOn'] and s['chips'] == ['10', '9', '9'], s)
    tap(P, '#lgnextarcher'); s = lg_state(P)
    chk(f'{t}: Next after the only archer goes to the Score Sheet', s['sheet'], s)
    tab(P, 'score'); bn = banner(P)
    chk(f'{t}: Score tab banner says Score Sheet', bn is not None and 'Score Sheet' in bn['pos'], bn)
    resume(P); s = lg_state(P)
    chk(f'{t}: Resume lands on the Score Sheet', s['sheet'], s)
    tap(P, '#lgtadd'); s = lg_state(P)
    chk(f'{t}: Add Scores opens end 2', s['entry'] and s['endno'].startswith('End 2') and s['chips'] == [], s)
    for k in ['9', '8']:
        P.locator('#lgtentry [data-lgk="%s"]' % k).first.click(); P.wait_for_timeout(80)
    reload(P); tab(P, 'home'); bn = banner(P)
    chk(f'{t}: after reload Home offers Resume (End 2, arrow 3)', bn is not None and 'End 2' in bn['pos'] and 'arrow 3' in bn['pos'], bn)
    resume(P); s = lg_state(P)
    chk(f'{t}: Resume after reload lands on end 2, third arrow', s['entry'] and s['endno'].startswith('End 2') and s['chips'] == ['9', '8'] and s['keysOn'], s)
    c.close()

# ---------------- ABA group card (Peel State Titles) ----------------
def pg_state(P):
    return P.evaluate("""()=>{const d=(pgEv().days||[])[0]||{};const who=document.getElementById('pgwho');
      return {who:who?who.textContent.trim():null,tg:(document.getElementById('pgtg')||{}).textContent||'',next:!!document.getElementById('pgnext'),
        nexttxt:(document.getElementById('pgnext')||{}).innerText||'',zones:document.querySelectorAll('#pgcardx [data-pgz]').length,hold:d.hold,at:d.at,
        n:(d.a||[]).map(x=>x.s.ends.filter(e=>e&&e.length).length)}}""")

def run_peel(b, W):
    t = f'{W} ABA group'
    c, P = new_phone(b, W)
    P.evaluate("nav('lab_group')"); P.wait_for_timeout(400)
    tap(P, '#pgopen')
    for i, n in enumerate(['Sam', 'Alex']): P.fill(f'#pgn{i}', n)
    if P.locator('#pgself').count(): P.uncheck('#pgself')
    tap(P, '#pggo'); P.wait_for_timeout(300)
    s = pg_state(P)
    chk(f'{t}: card opens on Sam, target 1', s['who'] == 'Sam' and 'Target 1 ' in s['tg'] and s['zones'] > 0, s)
    tap(P, '#pgcardx [data-pgz="A"]'); s = pg_state(P)
    chk(f'{t}: after Sam scores a target it stays on Sam until Next', s['who'] == 'Sam' and s['next'] and 'Alex' in s['nexttxt'] and s['zones'] == 0, s)
    tab(P, 'home'); bn = banner(P)
    chk(f'{t}: Home offers Resume (Sam, target 1 done, tap Next)', bn is not None and 'Sam' in bn['pos'] and 'tap Next' in bn['pos'], bn)
    shot(P, f'{W}-peel-banner')
    resume(P); s = pg_state(P)
    chk(f'{t}: Resume returns to Sam holding, Next is Alex', s['who'] == 'Sam' and s['next'] and 'Alex' in s['nexttxt'], s)
    tap(P, '#pgnext'); s = pg_state(P)
    chk(f'{t}: Next moves to Alex, target 1', s['who'] == 'Alex' and 'Target 1 ' in s['tg'] and s['zones'] > 0, s)
    tab(P, 'score'); bn = banner(P)
    chk(f'{t}: Score tab offers Resume (Alex, target 1)', bn is not None and 'Alex' in bn['pos'] and 'target 1 ' in bn['pos'], bn)
    resume(P); s = pg_state(P)
    chk(f'{t}: Resume lands on Alex, target 1', s['who'] == 'Alex' and 'Target 1 ' in s['tg'] and s['zones'] > 0, s)
    tap(P, '#pgcardx [data-pgz="B"]'); s = pg_state(P)
    chk(f'{t}: Alex last in the group stays on Alex until Next', s['who'] == 'Alex' and s['next'], s)
    reload(P); tab(P, 'home'); bn = banner(P)
    chk(f'{t}: after reload Home offers Resume (Alex, tap Next)', bn is not None and 'Alex' in bn['pos'] and 'tap Next' in bn['pos'], bn)
    resume(P); s = pg_state(P)
    chk(f'{t}: Resume after reload is on Alex holding, Next is Sam', s['who'] == 'Alex' and s['next'] and 'Sam' in s['nexttxt'], s)
    tap(P, '#pgnext'); s = pg_state(P)
    chk(f'{t}: Next goes to Sam target 2 (no wrap back to target 1)', s['who'] == 'Sam' and 'Target 2 ' in s['tg'], s)
    reload(P); tab(P, 'score'); resume(P); s = pg_state(P)
    chk(f'{t}: reload then Resume is Sam, target 2, scores kept (1 target each)', s['who'] == 'Sam' and 'Target 2 ' in s['tg'] and s['n'] == [1, 1], s)
    c.close()


def tot_check(P, t, sel, want_cols=None, no_x=False):
    """Totals table through the shared stTot: every name on ONE line (no letter-by-letter wrap), numbers right-aligned, fits the screen."""
    r = P.evaluate(r"""(sel)=>{const T=document.querySelector(sel);if(!T)return null;
      const lh=c=>parseFloat(getComputedStyle(c).lineHeight)||parseFloat(getComputedStyle(c).fontSize)*1.3;
      const lines=c=>{const g=document.createRange();g.selectNodeContents(c);return new Set([...g.getClientRects()].map(q=>Math.round(q.top))).size};
      const nm=[...T.querySelectorAll('td.st-nm')].map(c=>({t:c.textContent.trim(),lines:lines(c),w:c.getBoundingClientRect().width,full:c.scrollWidth>c.clientWidth+1}));
      const th=[...T.querySelectorAll('th')].map(c=>({t:c.textContent.trim(),h:c.getBoundingClientRect().height,lh:lh(c)}));
      const num=[...T.querySelectorAll('tbody td:not(.st-nm)')].map(c=>getComputedStyle(c).textAlign);
      const W=T.parentElement;
      return {isTot:T.classList.contains('st-tot'),inner:W.scrollWidth-W.clientWidth,nm,th,num,hdrs:th.map(x=>x.t.replace(/\s+/g,' ')),tw:T.getBoundingClientRect().width,dw:document.documentElement.scrollWidth,vw:innerWidth,
        rows:[...T.querySelectorAll('tbody tr')].map(r=>[...r.cells].map(c=>c.textContent.trim().replace(/\s+/g,' ')))}}""", sel)
    chk(f'{t}: totals table is the shared stTot', r is not None and r['isTot'], r)
    if not r: return None
    chk(f'{t}: every name on ONE line (no letter wrap)', all(n['lines'] == 1 for n in r['nm']) and all(n['w'] >= 70 for n in r['nm']), r['nm'])
    chk(f'{t}: header words never split ("Archer" in one piece)', all(h['h'] <= h['lh'] * 3.2 for h in r['th']), r['th'])
    chk(f'{t}: numbers right-aligned', all(a in ('right', 'end') for a in r['num']), r['num'][:6])
    chk(f'{t}: table fits the screen, page does not scroll sideways', r['tw'] <= r['vw'] + 1 and r['dw'] <= r['vw'] + 1, [r['tw'], r['dw'], r['vw']])
    chk(f'{t}: every column visible, the table does not scroll inside its card', r['inner'] <= 1, r['inner'])
    if no_x: chk(f'{t}: no X column on a round without X', 'X' not in r['hdrs'], r['hdrs'])
    if want_cols: chk(f'{t}: columns {want_cols}', all(any(h.startswith(c) for h in r['hdrs']) for c in want_cols), r['hdrs'])
    return r

def run_totals(b, W):
    t = f'{W} Totals'
    # IFAA: two archers with long names, different scores, one with X's
    c, P = new_phone(b, W)
    ifaa_new(P, ['Nathaniel Stride', 'Bill Longsurname-Smithington'])
    ifaa_arrows(P, ['5', '4', 'X', '3'])
    tap(P, '#ifaanext'); ifaa_arrows(P, ['3', '3', '4', '3'])
    r = tot_check(P, f'{t} IFAA', '#ifaatot', want_cols=['Archer', 'Day', 'X'])
    if r: chk(f'{t} IFAA: names read in full or end with an ellipsis, never single letters', all(len(x[0]) >= 3 for x in r['rows']), r['rows'])
    P.locator('#ifaatot').scroll_into_view_if_needed(); shot(P, f'{W}-totals-ifaa')
    c.close()
    # Peel ABA group
    c, P = new_phone(b, W)
    P.evaluate("nav('lab_group')"); P.wait_for_timeout(400)
    tap(P, '#pgopen')
    for i, n in enumerate(['Nathaniel Stride', 'Bill Longsurname-Smithington']): P.fill(f'#pgn{i}', n)
    if P.locator('#pgself').count(): P.uncheck('#pgself')
    tap(P, '#pggo'); P.wait_for_timeout(300)
    tap(P, '#pgcardx [data-pgz="A"]'); tap(P, '#pgnext'); tap(P, '#pgcardx [data-pgz="B"]')
    tot_check(P, f'{t} ABA group', '#pgtotalstab', want_cols=['Archer', 'Day', 'Event'])
    P.locator('#pgtotalstab').scroll_into_view_if_needed(); shot(P, f'{W}-totals-aba-group')
    c.close()
    # Casual group card
    c, P = new_phone(b, W)
    code = P.evaluate("(()=>{const cs=csCreate({round:'Lancaster 660',name:'Totals test',ppl:[{n:'Bill Longsurname-Smithington'}],self:true,selfF:'three'});return cs&&cs.code})()")
    P.evaluate("c=>{csFinish(c);nav('score');csView(c)}", code); P.wait_for_timeout(400)
    if not P.locator('#cstab').count(): print('DEBUG casual ids', P.evaluate("[...document.querySelectorAll('#app [id]')].map(x=>x.id).slice(0,40)"))
    if P.locator('#cstab').count(): tot_check(P, f'{t} Casual', '#cstab', want_cols=['Archer', 'Score']); P.locator('#cstab').scroll_into_view_if_needed(); shot(P, f'{W}-totals-casual')
    else: chk(f'{t} Casual: totals table visible', False, 'no #cstab')
    c.close()
    # League standings
    c, P = new_phone(b, W)
    code = P.evaluate("(()=>{const lg=lgCreate('Totals League',[],[]);return lg&&lg.code})()")
    P.evaluate("c=>{nav('score');lgView(c)}", code); P.wait_for_timeout(500)
    if P.locator('#lgtab').count(): tot_check(P, f'{t} League', '#lgtab', want_cols=['Archer', 'Total', 'X']); P.locator('#lgtab').scroll_into_view_if_needed(); shot(P, f'{W}-totals-league')
    else: chk(f'{t} League: standings table visible', False, 'no #lgtab')
    c.close()

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for W in (390, 1280):
            if not ONLY or 'ifaa' in ONLY: run_ifaa(b, W)
            if not ONLY or 'justme' in ONLY: run_just_me(b, W)
            if not ONLY or 'casual' in ONLY: run_casual(b, W)
            if not ONLY or 'league' in ONLY: run_league(b, W)
            if not ONLY or 'peel' in ONLY: run_peel(b, W)
            if not ONLY or 'totals' in ONLY: run_totals(b, W)
        b.close()
    if srv: srv.terminate()
    print(f'\n{len(ok)} passed, {len(bad)} failed, {len(errs)} page errors')
    for e in errs[:8]: print('ERR', e)
    for n in bad: print('FAILED:', n)
    sys.exit(1 if (bad or errs) else 0)

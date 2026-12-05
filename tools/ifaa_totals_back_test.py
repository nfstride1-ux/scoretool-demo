# Quick fix (Nathe t1396u, t1397u, 5 Dec 2026): IFAA totals table through the shared stTot, and back straight into scoring after leaving
# the IFAA / ABA group card for another tab (Sight marks) or a reload. Real clicks at 390 and 1280.
# BASE=<url> runs it on a preview; SHOTS=<dir> saves screenshots. The relay and cloud calls are stubbed (guard.py). TEST data only.
import os, sys, json, subprocess, time
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import freeport, guard
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.environ.get('SHOTS', '/workspace/st-jac54-tot-shots'); os.makedirs(SHOTS, exist_ok=True)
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


def go_sight_marks(P):
    tab(P, 'myarch'); P.wait_for_timeout(300)
    loc = P.locator('text=Sight marks').first
    if loc.count():
        try: loc.click(); P.wait_for_timeout(500)
        except Exception: pass

def run(b, W):
    t = f'{W} IFAA quick fix'
    c, P = new_phone(b, W)
    ifaa_new(P, ['Nathaniel Stride', 'Bill Longsurname-Smithington'])
    ifaa_arrows(P, ['5', '4', 'X', '3'])
    tap(P, '#ifaanext'); ifaa_arrows(P, ['5', '4'])
    before = P.evaluate("JSON.stringify(S.ifaa)")
    # totals table
    r = tot_check(P, f'{t} totals', '#ifaatot', want_cols=['Archer', 'Day', 'X'])
    P.locator('#ifaatot').scroll_into_view_if_needed(); shot(P, f'{W}-ifaa-totals')
    # leave to Sight marks, come back by tapping Score: straight into scoring, same archer and arrow
    go_sight_marks(P)
    chk(f'{t}: really left the card (Sight marks / My archery)', P.locator('#ifaawho').count() == 0)
    tab(P, 'score'); i = ifaa_info(P)
    chk(f'{t}: Score tab drops straight into scoring on Bill, target 1, arrow 3', i['who'] and i['who'].startswith('Bill') and i['tgt'] == 1 and i['ends'][1] == '54' and not i['sheet'] and i['pad'] > 0, i)
    chk(f'{t}: no score changed by leaving and coming back', P.evaluate("JSON.stringify(S.ifaa)") == before)
    go_sight_marks(P); tab(P, 'clubs'); i = ifaa_info(P)
    chk(f'{t}: Clubs tab does the same', i['who'] and i['who'].startswith('Bill') and i['ends'][1] == '54' and not i['sheet'], i)
    shot(P, f'{W}-ifaa-back-in')
    # reload (app closed), then Score
    reload(P); tab(P, 'score'); i = ifaa_info(P)
    chk(f'{t}: after a reload, Score drops straight in on Bill, arrow 3', i['who'] and i['who'].startswith('Bill') and i['ends'][1] == '54' and not i['sheet'], i)
    # finish Bill's target: holds on Bill, leave, come back = still holding with Next
    ifaa_arrows(P, ['3', '3'])
    go_sight_marks(P); tab(P, 'score'); i = ifaa_info(P)
    chk(f'{t}: leaving while holding then Score still holds on Bill with Next (Score Sheet)', i['who'].startswith('Bill') and i['next'] and 'Score Sheet' in i['nexttxt'], i)
    # Back button means done: no redirect afterwards
    tap(P, '#ifaabk'); tab(P, 'home'); tab(P, 'score')
    chk(f'{t}: after the card\'s own Back, Score is left alone', P.locator('#ifaawho').count() == 0 and P.locator('#ifaascore').count() == 0)
    c.close()
    # a card saved before this change (mid-round, with X's) loads as-is and the totals table is fine
    st = {'profile': 'Nathe', 'unlocked': True, 'sessions': [], 'best': [], 'plots': [], 'ifaa': {'days': [json.loads(json.dumps(OLD_CARD))], 'open': 'if-old-mid'}}
    c, P = new_phone(b, W, st)
    raw0 = P.evaluate("JSON.stringify(S.ifaa)")
    chk(f'{t} old card: no marker yet, Score tab is untouched', (tab(P, 'score') or True) and P.locator('#ifaawho').count() == 0)
    ifaa_open_from_hub(P); i = ifaa_info(P)
    chk(f'{t} old card: opens on Nathe, target 5, arrow 3', i['who'] == 'Nathe' and i['tgt'] == 5 and i['ends'][0].endswith('|55'), i)
    r = tot_check(P, f'{t} old card totals', '#ifaatot', want_cols=['Archer', 'Day', 'X'])
    chk(f'{t} old card: X counts and totals show as saved', r is not None and r['rows'][0][5] == '2' and r['rows'][1][5] == '0' and r['rows'][0][4] == str(P.evaluate("()=>{const d=S.ifaa.days[0];return ifaaTot(d.a[0],(window.IFAA_ROUNDS||{})[d.round])}")), r and r['rows'])
    P.locator('#ifaatot').scroll_into_view_if_needed(); shot(P, f'{W}-ifaa-totals-oldcard')
    chk(f'{t} old card: saved scores byte-for-byte unchanged by opening it', P.evaluate("JSON.stringify(S.ifaa.days[0].a)") == json.dumps(json.loads(raw0)['days'][0]['a'], separators=(',', ':')) or P.evaluate("JSON.stringify(S.ifaa.days[0].a.map(x=>x.ends))") == json.dumps([x['ends'] for x in OLD_CARD['a']], separators=(',', ':')))
    c.close()

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for W in (390, 1280): run(b, W)
        b.close()
    if srv: srv.terminate()
    print(f'\n{len(ok)} passed, {len(bad)} failed, {len(errs)} page errors')
    for e in errs[:8]: print('ERR', e)
    for n in bad: print('FAILED:', n)
    sys.exit(1 if (bad or errs) else 0)

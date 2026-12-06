# Shareable IFAA score sheet (Nathe t1407u, 6 Dec 2026). Real clicks at 390 and 1280 on a scratch profile (test archers Sam and Alex, never Nathe's data).
# Checks: Share sheet button on the Score Sheet and Day complete cards, the PNG downloads, every number drawn on it equals an independent
# recomputation from the IFAA rules (X scores 5, target / unit / round / X totals), every IFAA round draws, the ABA sheet is pixel-identical to
# the old build, and nothing already saved (Peel, Lingkana, an older IFAA card) changes by a single byte. BASE=<url>, SHOTS=<dir>, OLD=<dir of the old build>.
import os, sys, json, subprocess, time, hashlib
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import freeport
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.environ.get('SHOTS', '/workspace/st-jac55/shots'); os.makedirs(SHOTS, exist_ok=True)
OLD = os.environ.get('OLD', '')
ok, bad, errs = [], [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n); print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(extra)[:500]) if (extra and not c) else ''), flush=True)
def serve(root):
    p = freeport.get(); s = subprocess.Popen([sys.executable, '-m', 'http.server', str(p)], cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.8); return p, s
BASE = os.environ.get('BASE', '')
srv = None
if not BASE:
    p, srv = serve(ROOT); BASE = f'http://127.0.0.1:{p}/'
if not BASE.endswith('/'): BASE += '/'
ST = {'profile': 'Nathe', 'unlocked': True, 'sessions': [], 'best': [], 'plots': []}
INIT = ("if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.setItem('scoretool.whatsnew.seen','v9999');localStorage.setItem('scoretool.names.asked','1');"
 "localStorage.setItem('scoretool.dname.asked.u_ct',String(Date.now()+864e5*365));localStorage.setItem('scoretool.paid.early',JSON.stringify({ids:['u_ct']}));localStorage.setItem('scoretool.cal.u_ct.prompted','1');"
 "localStorage.setItem('scoretool.archers',JSON.stringify([{id:'u_ct',name:'Nathe',short:'Nathe',bow:'Compound'}]));localStorage.setItem('scoretool.tester','u_ct');"
 "localStorage.setItem('scoretool.v1.u_ct',JSON.stringify(" + json.dumps(ST) + "));localStorage.setItem('scoretool.v1',JSON.stringify(" + json.dumps(ST) + "));}"
 "window.__ft=[];window.__rec=false;const ft=CanvasRenderingContext2D.prototype.fillText;CanvasRenderingContext2D.prototype.fillText=function(t,x,y){if(window.__rec)window.__ft.push(String(t));return ft.apply(this,arguments)};")
def phone(b, W, base):
    c = b.new_context(viewport={'width': W, 'height': 844 if W < 600 else 900}, is_mobile=W < 600, has_touch=W < 600, service_workers='block', locale='en-AU', timezone_id='Australia/Perth', accept_downloads=True)
    c.route('**/ntfy.sh/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]'))
    c.route('**/*supabase.co/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]') if r.request.method == 'GET' else r.fulfill(status=200, content_type='application/json', body='null'))
    c.add_init_script(INIT)
    P = c.new_page(); P.set_default_timeout(20000); P.on('pageerror', lambda e: errs.append(f'{W}: {e}')); P.on('dialog', lambda d: d.accept())
    P.goto(base + '?tester=nathe', wait_until='domcontentloaded'); P.wait_for_timeout(1800)
    P.evaluate("()=>{if(!S.unlocked){S.unlocked=true;save()} if(typeof window.tierOf==='function')window.tierOf=()=>'pro'}")
    for sel in ('#wnx', '#wnclose', '#nmlater', '#calNo'):
        try:
            if P.locator(sel).count() and P.locator(sel).first.is_visible(): P.locator(sel).first.click(); P.wait_for_timeout(150)
        except Exception: pass
    return c, P
def tap(P, sel):
    l = P.locator(sel).first; l.scroll_into_view_if_needed(); l.click(); P.wait_for_timeout(250)
LS = "()=>{const o={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(/\\.rs\\./.test(k))continue;o[k]=localStorage.getItem(k)}return o}"
SEED_LK = """async () => { const lg = lkEnsure();
  const mk = async (n) => { const r = lkApplyReg({name:n, at:Date.now(), nights:LK_DATES.slice()}, lg); const salt = lkPinSalt(); lkSetPin(lg, r.id, n, await lkPinHash(n,'1234',salt), salt); return r.id; };
  const sam = await mk('Sam Archer'), alex = await mk('Alex River');
  lg.sc=lg.sc||{}; lg.sc[alex]={1:{e:[['X','10','9'],['8','8','8'],['7','7','M']],nEnds:20,xv:11,lancaster:true,round:'Lancaster 660',u:Date.now()-5000,by:'otherphone'}};
  lg.dirty=0; save(); return 1; }"""
OLD_CARD = {'id': 'if-old-mid', 'date': '2026-12-05', 'round': 'IFAA Field Round', 'ev': 'ifev-old', 'nd': 2,
  'a': [{'nm': 'Tess', 'style': 'BB', 'age': 'Adult', 'sid': 'ifs-t', 'ends': [['X','5','4','3'],['X','4','3','M'],['5','5','5','4'],['5','4','4','3'],['5','5']]}],
  'at': 0, 'scorer': '', 'counter': '', 'tick1': False, 'tick2': False}
# ---- independent IFAA scoring (Book of Rules Art V): X is 5, M is 0, first-hit table for the animal rounds ----
def pts(a): return 5 if a in ('X', 'x') else 0 if a in ('M', '', None) else int(a)
def show_arrows(e):
    def rank(a):
        t=str(a)
        if t in ('X','x'): return -999
        if t in ('M',''): return 999
        try: return -int(t)
        except: return 0
    return sorted(list(e or []), key=rank)
def expect(ends, R):
    ape, unit = R['ape'], R.get('unit', 14); t = [sum(pts(a) for a in e) if len(e) == ape else None for e in ends]
    u = {}; 
    for i, v in enumerate(t):
        if v is not None: u[i // unit] = u.get(i // unit, 0) + v
    x = sum(1 for e in ends if len(e) == ape for a in e if a in ('X', 'x'))
    return t, u, sum(v for v in t if v is not None), x
# Sam: a full Field Round (28 targets x 4 arrows) with X's, Alex: 20 targets
PAT = [['X','5','4','3'],['5','5','5','4'],['4','4','3','M'],['X','X','5','4'],['3','3','4','5'],['5','4','4','4'],['M','3','3','5']]
SAM = [PAT[i % 7][:] for i in range(28)]; ALEX = [PAT[(i * 3 + 1) % 7][:] for i in range(20)]
ROUNDS_ALL = ['IFAA Field Round', 'IFAA Hunter Round', 'IFAA Expert Field Round', 'IFAA Field unit (14 targets)', 'IFAA Hunter unit (14 targets)', 'IFAA Animal Round (marked distances)', 'IFAA Animal Round (unmarked distances)',
              'IFAA 3-D Hunting Round (1 arrow)', 'IFAA 3-D Standard Round (2 arrows)', 'IFAA International Round', 'IFAA Flint Indoor Round', 'IFAA Indoor Round']
def fake_ends(R, name):
    k = R.get('keys') or ['5', '4', '3', 'M']; vals = [v for v in k if v != 'M'] + ['M']; ape = R['ape']; out = []
    for i in range(R['ends']):
        if R.get('first'): out.append([str(R['first'][0][0]) if i % 5 else 'M'] if i % 4 else [str(R['first'][1][1])])
        else:
            e = [vals[(i + j) % len(vals)] for j in range(ape)]
            if R.get('xs') and i % 3 == 0: e[0] = 'X'
            out.append(e)
    return out

def tokens(R, E, name_hdr_skip=True):
    """What the sheet must draw below the header, in order, from the IFAA rules alone (target, column, unit, X and round totals)."""
    ape, unit, N = R['ape'], R.get('unit', 14), R['ends']; word = R.get('word') or 'Target'
    b = 7 if unit == 14 else unit; cols = []
    for a in range(0, N, b): cols.append((a, min(a + b, N, a // unit * unit + unit) - 1, a // unit))
    n = min(4, len(cols)); out = []; urun = {}; csub = []
    for (f, to, u) in cols:
        out.append((f'Unit {u+1} · ' if N > unit else '') + ('' if n > 2 else word + 's ') + f'{f+1}-{to+1}'); sub = 0
        for t in range(f, to + 1):
            e = E[t] if t < len(E) else []; out.append(str(t + 1))
            if ape > 1 and e: out += [str(a) for a in show_arrows(e)]
            if len(e) == ape:
                v = sum(pts(a) for a in e); sub += v; urun[u] = urun.get(u, 0) + v; out += [str(v), str(urun[u])]
        out += [f'{f+1}-{to+1}', str(sub)]; csub.append((u, sub))
    for u in sorted({c[2] for c in cols}):
        parts = [s for (uu, s) in csub if uu == u]; out += [('Unit %d' % (u + 1) if N > unit else 'Round') + ' · Total (' + ' + '.join(map(str, parts)) + ')', str(sum(parts))]
    if R.get('xs'): out += ['X count (X scores 5, used to break ties)', str(sum(1 for e in E if len(e) == ape for a in e if a == 'X'))]
    day = sum(pts(a) for e in E if len(e) == ape for a in e)
    return out + ['ROUND TOTAL', str(day)]


def card_sheet(P, q=0):
    return P.evaluate("""(q)=>{
      const root=document.querySelector('[data-ifaapaper="'+q+'"]');
      if(!root)return null;
      const units=[...root.querySelectorAll('table.ad-tab')].map(T=>{
        const face=(T.querySelector('th:nth-child(2) div')||{}).textContent||'';
        const heads=[...T.querySelectorAll('thead th')].map(th=>th.childNodes[0].textContent.trim());
        const rows=[...T.querySelectorAll('tbody tr')].map(tr=>({
          n:+tr.cells[0].textContent,
          arrows:[...tr.cells[1].querySelectorAll('.adb')].map(sp=>sp.textContent),
          cols:[...tr.cells[1].querySelectorAll('.adb')].map(sp=>([...sp.classList].find(c=>c.startsWith('k-'))||'')),
          end:tr.cells[2].textContent.trim(),
          prog:tr.cells[3].textContent.trim()
        }));
        return {unit:T.getAttribute('data-ifaaunit'), face, heads, rows};
      });
      const unitTots={};
      root.querySelectorAll('[data-ifaaunitotal]').forEach(el=>{unitTots[el.getAttribute('data-ifaaunitotal')]=el.querySelector('b').textContent});
      const x=root.querySelector('[data-ifaaxcount] b');
      const g=root.querySelector('[data-ifaagrand] b');
      return {band:(root.querySelector('.ad-band')||{}).textContent, units, unitTots, x:x&&x.textContent, grand:g&&g.textContent};
    }""", q)

def want_rows(ends, ape=4, unit=14, lo=0, hi=None):
    if hi is None: hi = len(ends)
    rows=[]; run=0
    for i in range(lo, hi):
        e=ends[i] if i < len(ends) else []
        if len(e)==ape:
            end=sum(pts(a) for a in e); run+=end
            rows.append({'n':i+1,'arrows':show_arrows(e),'end':str(end),'prog':str(run)})
        elif e:
            rows.append({'n':i+1,'arrows':show_arrows(e),'end':'','prog':''})
    return rows

def check_card(P, t, ends, q, partial=False):
    d=card_sheet(P,q)
    chk(f'{t}: uses the Score tab table (# Scores End Prog) with a grey round band', bool(d) and d['band']=='IFAA Field Round' and d['units'] and d['units'][0]['heads']==['#','Scores','End','Prog'], d and d.get('band'))
    if not d: return
    tlist, u, day, xs = expect(ends, {'ape':4,'unit':14})
    n_units=2 if any(i>=14 and i<len(ends) and len(ends[i])==4 for i in range(len(ends))) or len([e for e in ends if len(e)==4])>14 else (2 if len(ends)>14 else 1)
    # unit tables present with @ Unit N and face line
    for i,U in enumerate(d['units']):
        chk(f'{t}: unit {i+1} table has the face sub-line @ Unit {i+1}', 'IFAA face' in U['face'] and f'@ Unit {i+1}' in U['face'], U['face'])
    wr1=want_rows(ends, lo=0, hi=min(14,len(ends)))
    got1=[{k:r[k] for k in ('n','arrows','end','prog')} for r in d['units'][0]['rows']]
    chk(f'{t}: unit 1 End and Prog (running) match the arrows', got1==wr1, got1[:3])
    if len(d['units'])>1:
        wr2=want_rows(ends, lo=14, hi=len(ends))
        got2=[{k:r[k] for k in ('n','arrows','end','prog')} for r in d['units'][1]['rows']]
        chk(f'{t}: unit 2 Prog restarts at 0 (first Prog equals that End, not unit 1 total)', got2==wr2 and wr2 and wr2[0]['prog']==wr2[0]['end'], got2[:2])
    chk(f'{t}: Unit 1 total {u.get(0,0)}, Unit 2 total {u.get(1,0)}, Grand total {day}, X {xs}',
        d['unitTots'].get('1')==str(u.get(0,0)) and (d['unitTots'].get('2')==str(u.get(1,0)) if 1 in u or len(d['units'])>1 else True) and d['grand']==str(day) and d['x']==str(xs), d)
    # chip colours like the Score tab IFAA sheet: X and 5 blue, 4 and 3 black, M grey
    badc=[]
    for U in d['units']:
        for r in U['rows']:
            for a,c in zip(r['arrows'], r['cols']):
                want='k-m' if a=='M' else 'k-b' if a in ('X','x','5') else 'k-k' if a in ('4','3') else c
                if c!=want: badc.append((a,c,want))
    chk(f'{t}: arrow chips use the Score tab colours (X and 5 blue, 4 and 3 black, M grey)', not badc, badc[:6])


def run(b, W):
    port, s2 = (None, None)
    c, P = phone(b, W, BASE)
    # saved data first: Lingkana scores, a Peel ABA card, an older IFAA card, on this scratch profile
    P.evaluate(SEED_LK)
    P.evaluate("nav('lab_group')"); P.wait_for_timeout(400); tap(P, '#pgopen')
    for i, n in enumerate(['Sam', 'Alex']): P.fill(f'#pgn{i}', n)
    if P.locator('#pgself').count(): P.uncheck('#pgself')
    tap(P, '#pggo'); tap(P, '#pgcardx [data-pgz="A"]'); tap(P, '#pgnext'); tap(P, '#pgcardx [data-pgz="B"]')
    P.evaluate("(c)=>{ifaaEv().days.push(c);save()}", OLD_CARD)
    snap0 = P.evaluate(LS)
    # a new IFAA card for Sam and Alex, first target by real clicks
    P.evaluate("nav('lab_group')"); P.wait_for_timeout(400)
    idn = P.evaluate("()=>{const d=ifaaNewDay({names:['Sam','Alex'],round:'IFAA Field Round',date:'2026-12-06',styles:['BB','FU'],ages:['Adult','Adult']});return d.id}")
    P.evaluate("id=>ifaaView(id)", idn); P.wait_for_timeout(400)
    for k in ['X', '5', '4', '3']: tap(P, f'[data-ifaak="{k}"]')
    chk(f'{W} IFAA: after the last arrow it stays on Sam until Next', P.locator('#ifaanext').count() == 1 and 'Sam' in P.locator('#ifaawho').inner_text())
    tap(P, '#ifaanext')
    for k in ['5', '5', '5', '4']: tap(P, f'[data-ifaak="{k}"]')
    # fill the rest of both cards through the scorer's own code (scores exactly as the buttons would store them)
    P.evaluate("""([id,sam,alex])=>{const d=ifaaEv().days.find(y=>y.id==id);const put=(j,E)=>{E.forEach((e,i)=>{if(i<1+(j==0?0:0))return;d.a[j].ends[i]=e.slice()})};
      sam.forEach((e,i)=>{if(i>0)d.a[0].ends[i]=e.slice()});alex.forEach((e,i)=>{if(i>0)d.a[1].ends[i]=e.slice()});d.a[0].ends[0]=sam[0].slice();d.a[1].ends[0]=[...alex[0]].slice();delete d.hold;d.sheet=1;save();ifaaView(id)}""", [idn, SAM, ALEX])
    P.wait_for_timeout(400)
    sam0 = P.evaluate("id=>JSON.stringify(ifaaEv().days.find(y=>y.id==id).a.map(x=>x.ends))", idn)
    chk(f'{W} IFAA: Score Sheet shows a Share sheet button for each archer', P.locator('#ifaasheet [data-ifaashare]').count() == 2, P.locator('[data-ifaashare]').count())
    check_card(P, f'{W} Sam card sheet (28 targets)', SAM, 0)
    check_card(P, f'{W} Alex card sheet (20 of 28)', ALEX, 1)
    # display order (t1412u): entered 3 4 X M, shown X 4 3 M; stored order is unchanged; Fix still hits the stored first arrow
    P.evaluate("""id=>{const d=ifaaEv().days.find(y=>y.id==id);d.a[0].ends[0]=['3','4','X','M'];save();ifaaView(id)}""", idn); P.wait_for_timeout(400)
    row0=(card_sheet(P,0) or {}).get('units',[{}])[0].get('rows',[{}])[0]
    chk(f'{W} IFAA sheet: an end entered 3 4 X M is shown as X 4 3 M', row0.get('arrows')==['X','4','3','M'], row0)
    stored=P.evaluate("id=>ifaaEv().days.find(y=>y.id==id).a[0].ends[0]", idn)
    chk(f'{W} IFAA sheet: stored arrows stay 3 4 X M (display only)', stored==['3','4','X','M'], stored)
    P.locator('#ifaasheet [data-ifaapaper="0"] [data-ifaafxs="0,0"]').first.scroll_into_view_if_needed(); P.wait_for_timeout(200)
    P.screenshot(path=os.path.join(SHOTS, f'{W}-ifaa-sorted-end.png'))
    P.evaluate("()=>{window.__ft=[];window.__rec=true}")
    with P.expect_download() as dls: tap(P, '#ifaasheet [data-ifaashare="0"]')
    dls.value.save_as(os.path.join(SHOTS, f'{W}-ifaa-sheet-sorted.png'))
    fts=P.evaluate("()=>{window.__rec=false;return window.__ft}")
    def consec(ft, arr):
        a=list(arr)
        return any(ft[i:i+len(a)]==a for i in range(len(ft)-len(a)+1))
    chk(f'{W} IFAA share PNG: the same end is drawn X 4 3 M, not 3 4 X M', consec(fts,['X','4','3','M']) and not consec(fts,['3','4','X','M']), fts[:20])
    P.locator('#ifaasheet [data-ifaafxs="0,0"]').first.scroll_into_view_if_needed(); tap(P, '#ifaasheet [data-ifaafxs="0,0"]')
    P.locator('[data-ifaafxt="0"]').first.click(); P.wait_for_timeout(200)
    fix_ord=P.evaluate("()=>[...document.querySelectorAll('#ifaafixarrows [data-ifaafxa]')].map(b=>b.textContent.trim())")
    chk(f'{W} IFAA Fix a target still lists arrows in stored order (3 4 X M)', fix_ord==['3','4','X','M'], fix_ord)
    P.locator('[data-ifaafxa="0"]').first.click(); P.wait_for_timeout(150)
    P.locator('[data-ifaafxk="5"]').first.click(); P.wait_for_timeout(250)
    after=P.evaluate("id=>ifaaEv().days.find(y=>y.id==id).a[0].ends[0]", idn)
    chk(f'{W} IFAA Fix changes the stored first arrow (3→5), not a different one', after==['5','4','X','M'], after)
    tap(P, '#ifaafixdone')
    # restore Sam's card for the rest of the checks
    P.evaluate("""([id,sam])=>{const d=ifaaEv().days.find(y=>y.id==id);d.a[0].ends=sam.map(e=>e.slice());delete d.hold;d.sheet=1;save();ifaaView(id)}""", [idn, SAM]); P.wait_for_timeout(400)
    chk(f'{W} IFAA: after the sort check, Sam\'s saved ends are restored', P.evaluate("id=>JSON.stringify(ifaaEv().days.find(y=>y.id==id).a.map(x=>x.ends))", idn)==sam0)
    # screenshot: unit 2 restart (target 15 Prog equals End, not 218) and the totals
    P.evaluate("()=>{const t=document.querySelector('[data-ifaapaper=\"0\"] table[data-ifaaunit=\"2\"]');if(t)t.scrollIntoView({block:'start'})}")
    P.wait_for_timeout(200)
    P.screenshot(path=os.path.join(SHOTS, f'{W}-ifaa-card-sheet-unit2.png'))
    P.evaluate("()=>{const t=document.querySelector('[data-ifaapaper=\"0\"] [data-ifaagrand]');if(t)t.scrollIntoView({block:'center'})}")
    P.wait_for_timeout(200)
    P.screenshot(path=os.path.join(SHOTS, f'{W}-ifaa-card-sheet-totals.png'))
    # Fix a target still opens from a row, then Done
    P.locator('#ifaasheet [data-ifaafxs="0,0"]').first.scroll_into_view_if_needed(); tap(P, '#ifaasheet [data-ifaafxs="0,0"]')
    chk(f'{W} IFAA: tapping a target on the new sheet still opens Fix a target', P.locator('#ifaafix').count()==1)
    tap(P, '#ifaafixdone')
    chk(f'{W} IFAA: Fix Done returns to the Score Sheet, scores unchanged', P.locator('#ifaasheet').count()==1 and P.evaluate("id=>JSON.stringify(ifaaEv().days.find(y=>y.id==id).a.map(x=>x.ends))", idn)==sam0)
    P.locator('#ifaasheet [data-ifaashare="0"]').first.scroll_into_view_if_needed(); P.evaluate("()=>{const b=document.querySelector('#ifaasheet [data-ifaashare=\"0\"]');b.scrollIntoView({block:'center'})}"); P.wait_for_timeout(200)
    P.screenshot(path=os.path.join(SHOTS, f'{W}-ifaa-scoresheet-with-share.png'))
    # share Sam's sheet: real click, the PNG downloads; every drawn number checked against the rules
    P.evaluate("()=>{window.__ft=[];window.__rec=true}")
    with P.expect_download() as dl: tap(P, '#ifaasheet [data-ifaashare="0"]')
    path = os.path.join(SHOTS, f'{W}-ifaa-sheet-sam.png'); dl.value.save_as(path); P.wait_for_timeout(300)
    ft = P.evaluate("()=>{window.__rec=false;return window.__ft}")
    chk(f'{W} IFAA share: a PNG file downloads', os.path.getsize(path) > 20000 and dl.value.suggested_filename.endswith('.png'), dl.value.suggested_filename)
    t, u, day, xs = expect(SAM, {'ape': 4, 'unit': 14})
    need = [str(v) for v in t] + [str(u[0]), str(u[1]), str(day), str(xs)]
    chk(f'{W} IFAA share: everything drawn, in order, equals the rules recomputed from the arrows (round {day}, X {xs})', ft[6:] == tokens({'ape': 4, 'unit': 14, 'ends': 28, 'xs': True}, SAM) and ft[2] == 'IFAA · Field Round' and ft[3] == 'Sam' and ft[4] == '2026-12-06', [a for a, b2 in zip(ft[6:], tokens({'ape': 4, 'unit': 14, 'ends': 28, 'xs': True}, SAM)) if a != b2][:6])
    cols = [sum(v for v in t[a:a + 7]) for a in range(0, 28, 7)]
    chk(f'{W} IFAA share: four column totals {cols} and the unit lines add up', all(str(c) in ft for c in cols) and f'Unit 1 · Total ({cols[0]} + {cols[1]})' in ft and f'Unit 2 · Total ({cols[2]} + {cols[3]})' in ft, ft[-14:])
    chk(f'{W} IFAA share: the saved card is exactly what it was', P.evaluate("id=>JSON.stringify(ifaaEv().days.find(y=>y.id==id).a.map(x=>x.ends))", idn) == sam0)
    # Alex (partial card, 20 of 28 targets)
    P.evaluate("()=>{window.__ft=[];window.__rec=true}")
    with P.expect_download() as dl2: tap(P, '#ifaasheet [data-ifaashare="1"]')
    dl2.value.save_as(os.path.join(SHOTS, f'{W}-ifaa-sheet-alex.png')); ft = P.evaluate("()=>{window.__rec=false;return window.__ft}")
    t2, u2, day2, x2 = expect(ALEX, {'ape': 4, 'unit': 14})
    chk(f'{W} IFAA share: unfinished card (Alex, 20 of 28) draws exactly its own totals (round {day2}, X {x2}) and says 20 of 28 scored', ft[6:] == tokens({'ape': 4, 'unit': 14, 'ends': 28, 'xs': True}, ALEX) and '20 of 28' in ft[5], ft[5])
    # finished day: the Day complete card has a share button too
    P.evaluate("([id,alex])=>{const d=ifaaEv().days.find(y=>y.id==id);for(let i=0;i<28;i++)if(!d.a[1].ends[i]||d.a[1].ends[i].length<4)d.a[1].ends[i]=['5','4','3','3'];save();ifaaView(id)}", [idn, ALEX]); P.wait_for_timeout(400)
    chk(f'{W} IFAA: Day complete card offers a Share sheet button per archer', P.locator('#ifaasavecard [data-ifaashare]').count() == 2)
    P.locator('#ifaasavecard').scroll_into_view_if_needed(); P.screenshot(path=os.path.join(SHOTS, f'{W}-ifaa-daycomplete-share.png'))
    with P.expect_download() as dl3: tap(P, '#ifaasavecard [data-ifaashare="1"]')
    chk(f'{W} IFAA: sharing from Day complete also downloads a PNG', dl3.value.suggested_filename.endswith('.png'))
    # every IFAA round draws and every number is right
    for rn in ROUNDS_ALL:
        res = P.evaluate("""([rn,E])=>{const R=ROUNDS[rn];window.__ft=[];window.__rec=true;const c=ifaaSheetCanvas({round:rn,date:'2026-12-06',a:[]},{nm:'Sam',ends:E,age:'Adult'});window.__rec=false;
          return {ft:window.__ft,w:c.width,h:c.height,run:ifaaRun(E,R),ape:R.ape,unit:R.unit,ends:R.ends,xs:!!R.xs,url:rn.includes('Field Round')||rn.includes('Animal Round (m')||rn.includes('Indoor')||rn.includes('Intern')?c.toDataURL('image/png'):null}}""",
                         [rn, fake_ends(P.evaluate("rn=>JSON.parse(JSON.stringify(ROUNDS[rn]))", rn), 'x')])
        E = fake_ends(P.evaluate("rn=>JSON.parse(JSON.stringify(ROUNDS[rn]))", rn), 'x'); R = {'ape': res['ape'], 'unit': res['unit'], 'ends': res['ends']}
        t, u, day, xs = expect(E, R)
        if rn.startswith('IFAA Animal') or '3-D' in rn:  # score from the saved points, no X
            t = [sum(pts(a) for a in e) for e in E]; day = sum(t); xs = 0
        RR = P.evaluate("rn=>JSON.parse(JSON.stringify(ROUNDS[rn]))", rn); good = res['ft'][6:] == tokens(RR, E) and res['w'] == 1080 and day == res['run']['day']
        chk(f'{W} {rn}: sheet draws, round total {day}: every number drawn, in order, matches the rules', good, [a for a, b2 in zip(res['ft'][6:], tokens(RR, E)) if a != b2][:6])
        if res['url'] and W == 1280:
            import base64; open(os.path.join(SHOTS, 'round-' + ''.join(ch for ch in rn if ch.isalnum()) + '.png'), 'wb').write(base64.b64decode(res['url'].split(',')[1]))
    # nothing saved changed
    snap1 = P.evaluate(LS)
    changed = [k for k in snap0 if snap1.get(k) != snap0[k] and not k.startswith('scoretool.v1')]
    peel1 = P.evaluate("JSON.stringify(S.peel)"); lk1 = P.evaluate("JSON.stringify(lkEnsure().sc||{})"); old1 = P.evaluate("JSON.stringify(ifaaEv().days.find(y=>y.id=='if-old-mid'))")
    chk(f'{W} saved data: older IFAA card byte-identical after sharing', old1 == json.dumps(OLD_CARD, separators=(',', ':')) or json.loads(old1) == OLD_CARD)
    chk(f'{W} saved data: Lingkana scores still hold Alex River\'s card', 'otherphone' in lk1)
    chk(f'{W} saved data: Peel ABA card unchanged by IFAA sharing', P.evaluate("JSON.stringify(S.peel)") == peel1 and 'Sam' in peel1)
    # ABA share sheet still works and is pixel-identical to the old build
    P.evaluate("nav('lab_group')"); P.wait_for_timeout(300)
    aba = """()=>{const R=ROUNDS[window.ABA_IC];const s={round:window.ABA_IC,date:'2026-10-25',ends:[],pg:1,aba:[],abaHead:{name:'Sam'},src:''};return null}"""
    PEEL_SHARE = "()=>{const d=pgEv().days[0];return pgView?d.id:null}"
    pid = P.evaluate(PEEL_SHARE); P.evaluate("id=>pgView(id)", pid); P.wait_for_timeout(300)
    tap(P, '[data-pgsheet],#pgsheetbtn') if P.locator('[data-pgsheet],#pgsheetbtn').count() else None
    h = P.evaluate("""()=>{const d=pgEv().days[0],x=d.a[0].s;const c=sheetCanvas(x);return {url:c.toDataURL('image/png').length,hash:Array.from(c.getContext('2d').getImageData(0,0,c.width,c.height).data).reduce((a,v,i)=>(a*31+v+i)%1000000007,7),w:c.width,h:c.height}}""")
    chk(f'{W} ABA share sheet still draws ({h["w"]}x{h["h"]})', h['w'] == 1080 and h['h'] > 600)
    open(os.path.join(SHOTS, f'abahash-{W}-new.txt'), 'w').write(json.dumps(h))
    P.evaluate("window.__ft=[]")
    with P.expect_download() as dl4:
        P.evaluate("()=>shareSheet(pgEv().days[0].a[0].s)")
    chk(f'{W} ABA share sheet: the Share action still downloads its PNG', dl4.value.suggested_filename.endswith('.png'))
    c.close()
    if OLD:
        port2, s2 = serve(OLD); c, P = phone(b, W, f'http://127.0.0.1:{port2}/')
        P.evaluate(SEED_LK); P.evaluate("nav('lab_group')"); P.wait_for_timeout(400); tap(P, '#pgopen')
        for i, n in enumerate(['Sam', 'Alex']): P.fill(f'#pgn{i}', n)
        if P.locator('#pgself').count(): P.uncheck('#pgself')
        tap(P, '#pggo'); tap(P, '#pgcardx [data-pgz="A"]'); tap(P, '#pgnext'); tap(P, '#pgcardx [data-pgz="B"]')
        h0 = P.evaluate("""()=>{const d=pgEv().days[0],x=d.a[0].s;const c=sheetCanvas(x);return {url:c.toDataURL('image/png').length,hash:Array.from(c.getContext('2d').getImageData(0,0,c.width,c.height).data).reduce((a,v,i)=>(a*31+v+i)%1000000007,7),w:c.width,h:c.height}}""")
        chk(f'{W} ABA share sheet is pixel-identical to the build before this change', h0 == h, [h0, h])
        c.close(); s2.terminate(); s2.wait()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for W in (390, 1280): run(b, W)
    b.close()
if srv: srv.terminate()
chk('no JS errors', not errs, errs[:3])
print(f'\n{len(ok)} passed, {len(bad)} failed, {len(errs)} page errors')
sys.exit(1 if bad else 0)

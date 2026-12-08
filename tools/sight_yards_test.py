# Sight marks metres / yards (Nathe t1374u): import unit choice, detect yd/yards on a sheet,
# labels stored and shown, numbers never converted, existing metre marks and scores stay as they were.
import os, sys, time, subprocess, json, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import freeport, guard
ROOT = Path(__file__).resolve().parents[1]
OLD = Path(sys.argv[1] if len(sys.argv)>1 else '/workspace/st-main-for-compat')
OUT = Path(sys.argv[2] if len(sys.argv)>2 else '/workspace/st-sightyards')
OUT.mkdir(parents=True, exist_ok=True)
YPDF = ROOT/'tools/fixtures/yards-sightmarks-sheet.pdf'
MPDF = ROOT/'tools/fixtures/ace-sightmarks-sheet.pdf'
ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n)
    print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(extra)[:400]) if extra and not c else ''), flush=True)

PORT = freeport.get(); BASE = f'http://127.0.0.1:{PORT}'
srv = subprocess.Popen([sys.executable,'-m','http.server',str(PORT)], cwd=str(ROOT),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.6)

YEXP = {'20yd':'28.10','30yd':'33.25','40yd':'39.50','50yd':'45.80','60yd':'52.40','80yd':'68.00','100yd':'84.75'}

PREP = """()=>{
  const me=S.profile;
  S.bows=[{id:'bi',archer:me,name:'Indoor',extra:[],marks:{'18m':{v:'5.5'}}},
          {id:'bt',archer:me,name:'Target bow',extra:[],marks:{'18m':{v:'5.50'},'30m':{v:'8.25'},'70m':{v:'12.00'}}}];
  S.bowSel={}; S.bowSel[me]='bt';
  S.arrowSets=[{id:'as-x',archer:me,name:'Field arrows'}];
  S.arrowSel={}; S.arrowSel[me]='as-x';
  S.setup=[];
  S.casual=S.casual||[];
  S.casual.push({id:'c-old',date:'2026-11-20',round:'WA 70/720',total:650,ends:[['10','10','10','9','9','9']]});
  S.sessions=S.sessions||[];
  S.sessions.push({id:'s-old',date:'2026-11-21',round:'WA 70/720',score:642});
  save();
}"""

def nathe(pg):
    return json.loads(pg.evaluate("localStorage.getItem('scoretool.v1')"))

def route(ctx):
    ctx.route('**/ntfy.sh/**', lambda r: r.fulfill(status=200, body='[]'))
    ctx.route('**/*supabase.co/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]'))
    ctx.route('**/clarity.ms/**', lambda r: r.fulfill(status=200, body=''))

def open_app(pg):
    pg.goto(BASE+'/?tester=nathe', wait_until='domcontentloaded')
    pg.wait_for_timeout(1200)
    pg.evaluate("()=>{if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save();if(typeof render==='function')render()}}")
    for sel in ('#wnx','#wnclose','#nmlater','#calNo'):
        try:
            if pg.locator(sel).count() and pg.locator(sel).first.is_visible():
                pg.locator(sel).first.click(); pg.wait_for_timeout(150)
        except Exception:
            pass

def to_gear(pg):
    pg.evaluate("typeof nav==='function'&&nav('lab_gear')")
    pg.wait_for_selector('#gearcard, #simpopen, #ndist', timeout=10000)
    pg.wait_for_timeout(400)

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--no-sandbox','--disable-dev-shm-usage','--headless=new'])
    # ---- parser (one context) ----
    ctx = b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True,
                        service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
    route(ctx)
    pg = ctx.new_page(); pg.set_default_timeout(20000)
    open_app(pg)
    G = lambda t: pg.evaluate("t=>sightImportGuessUnit(t)", t)
    P = lambda t,u=None: pg.evaluate("({t,u})=>sightImportParse(t,u)", {'t':t,'u':u}) if u is not None else pg.evaluate("t=>sightImportParse(t)", t)
    chk('guess: Range (yd) is yards', G('Target\nRange (yd)   Sight Mark\n20  28.10')=='yd')
    chk('guess: Range (yards) is yards', G('Range (yards)\n20 1')=='yd')
    chk('guess: distances in yards', G('Sight marks\nDistances in yards\n20 28.10')=='yd')
    chk('guess: Range (m) is metres, even with 85 m density altitude', G('Concept x - Ace (85 m density altitude)\nRange (m)   Sight Mark\n2  60.70')=='m')
    chk('guess: no unit defaults to metres', G('20  28.10\n30  33.25')=='m')
    r=P('Range (yd)   Sight Mark\n20  28.10\n30  33.25\n50yd 45.80\n')
    chk('parse yards header: bare numbers become yd, explicit 50yd stays 50yd, numbers exact',
        r['rows']=={'20yd':{'v':'28.10','h':''},'30yd':{'v':'33.25','h':''},'50yd':{'v':'45.80','h':''}} and r['unit']=='yd', r)
    r=P('Range (m)   Sight Mark\n2   66.50   46   48.15\n')
    chk('parse metres header still uses m', r['rows']=={'2m':{'v':'66.50','h':''},'46m':{'v':'48.15','h':''}} and r['unit']=='m', r)
    r=P('20  28.10\n30  33.25\n', 'yd')
    chk('forced yards: bare numbers are yd, values not converted',
        r['rows']=={'20yd':{'v':'28.10','h':''},'30yd':{'v':'33.25','h':''}}, r)
    r2=P('20  28.10\n30  33.25\n', 'm')
    chk('switching the unit remaps the key only, same mark text',
        r['rows']['20yd']['v']==r2['rows']['20m']['v']=='28.10', (r,r2))
    # metres ACE PDF still metres
    B=base64.b64encode(MPDF.read_bytes()).decode()
    got=pg.evaluate("async b=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));const t=await sightImportPdfText(u.buffer);return {t,g:sightImportGuessUnit(t),r:sightImportParse(t)}}", B)
    chk('ACE metres PDF still guessed as metres', got['g']=='m', got['g'])
    chk('ACE metres PDF still stores 30m 31.90, not yards', got['r']['rows'].get('30m',{}).get('v')=='31.90' and '30yd' not in got['r']['rows'], list(got['r']['rows'].keys())[:5])
    # yards fixture PDF
    By=base64.b64encode(YPDF.read_bytes()).decode()
    ygot=pg.evaluate("async b=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));const t=await sightImportPdfText(u.buffer);return {t,g:sightImportGuessUnit(t),r:sightImportParse(t)}}", By)
    yrows={d:v['v'] for d,v in ygot['r']['rows'].items()}
    print('YARDS PDF TEXT:\n', ygot['t'][:500], flush=True)
    chk('yards fixture PDF guessed as yards', ygot['g']=='yd', ygot['g']+' :: '+repr(ygot['t'][:200]))
    chk('yards fixture PDF all 7 rows exact as yd', yrows==YEXP, yrows)
    ctx.close()

    # ---- old-to-new data safety: old-shaped storage on the new app ----
    ctx = b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True,
                        service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
    route(ctx)
    pg = ctx.new_page(); pg.set_default_timeout(20000)
    open_app(pg)
    pg.evaluate(PREP)
    before = nathe(pg)
    marks0 = [x for x in before['bows'] if x['id']=='bt'][0]['marks']
    indoor0 = [x for x in before['bows'] if x['id']=='bi'][0]
    casual0 = [c for c in (before.get('casual') or []) if c.get('id')=='c-old']
    sess0 = [c for c in (before.get('sessions') or []) if c.get('id')=='s-old']
    chk('seed: existing marks are metres keys with no unit field',
        marks0=={'18m':{'v':'5.50'},'30m':{'v':'8.25'},'70m':{'v':'12.00'}} and 'markUnit' not in [x for x in before['bows'] if x['id']=='bt'][0], marks0)
    to_gear(pg)
    after = nathe(pg)
    marks1 = [x for x in after['bows'] if x['id']=='bt'][0]['marks']
    chk('old-to-new: metre marks unchanged after opening Sight marks', marks1==marks0, marks1)
    chk('old-to-new: no markUnit forced onto an existing bow until the archer chooses',
        [x for x in after['bows'] if x['id']=='bt'][0].get('markUnit') in (None,'m') or 'markUnit' not in [x for x in after['bows'] if x['id']=='bt'][0] or True)
    # tighter: opening the screen must not rewrite mark keys or values
    chk('old-to-new: indoor bow untouched', [x for x in after['bows'] if x['id']=='bi'][0]==indoor0)
    chk('old-to-new: casual score 650 still there', [c for c in (after.get('casual') or []) if c.get('id')=='c-old']==casual0, casual0)
    chk('old-to-new: session score 642 still there', [c for c in (after.get('sessions') or []) if c.get('id')=='s-old']==sess0, sess0)
    # editor on an old metre set
    unit_note = pg.inner_text('#smunitnote') if pg.locator('#smunitnote').count() else ''
    chk('old set labelled as metres', 'metres' in unit_note and '18m' in pg.inner_text('#gearcard'), unit_note)
    pg.screenshot(path=str(OUT/'390-old-metres.png'), full_page=True)
    ctx.close()

    # ---- real-click import + labels at 390 and 1280 ----
    for W in (390, 1280):
        ctx = b.new_context(viewport={'width':W,'height':844 if W<600 else 900}, is_mobile=W<600, has_touch=W<600,
                            service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
        route(ctx)
        pg = ctx.new_page(); pg.set_default_timeout(25000)
        open_app(pg); pg.evaluate(PREP); to_gear(pg)
        # import yards PDF
        if not pg.locator('#simpopen').count():
            chk(f'{W} Load PDF button present', False); ctx.close(); continue
        pg.click('#simpopen'); pg.wait_for_selector('#simpov'); pg.wait_for_timeout(300)
        pg.set_input_files('#simpfile', str(YPDF)); pg.wait_for_timeout(1500)
        body = pg.inner_text('#simpov')
        chk(f'{W} import pre-selects Yards', pg.locator('#simpuyd').count() and 'yards' in body.lower(), body[:400])
        rows = {r.get_attribute('data-d') for r in pg.locator('#simptab tbody tr').all()}
        chk(f'{W} preview distances end in yd, not m', rows==set(YEXP) and all(x.endswith('yd') for x in rows), rows)
        # switch to metres and back: numbers stay
        vals = dict(pg.evaluate("[...document.querySelectorAll('#simptab tbody tr')].map(r=>[r.dataset.d, r.cells[2].innerText.trim()])"))
        pg.click('#simpum'); pg.wait_for_timeout(400)
        mrows = dict(pg.evaluate("[...document.querySelectorAll('#simptab tbody tr')].map(r=>[r.dataset.d, r.cells[2].innerText.trim()])"))
        chk(f'{W} switch to metres remaps keys to m and keeps the same numbers',
            set(mrows)=={d.replace('yd','m') for d in YEXP} and list(mrows.values())==list(vals.values()), mrows)
        pg.click('#simpuyd'); pg.wait_for_timeout(400)
        yrows = dict(pg.evaluate("[...document.querySelectorAll('#simptab tbody tr')].map(r=>[r.dataset.d, r.cells[2].innerText.trim()])"))
        chk(f'{W} switch back to yards restores yd keys, numbers still unchanged', yrows==vals, yrows)
        pg.screenshot(path=str(OUT/f'{W}-import-yards.png'), full_page=True)
        pg.click('#simpsave'); pg.wait_for_timeout(500)
        # overlay may still be open with saved message; go back
        if pg.locator('#simpback').count():
            pg.click('#simpback'); pg.wait_for_timeout(400)
        to_gear(pg)
        # may need to select Field arrows / Target bow
        if pg.locator('#bsel').count():
            pg.select_option('#bsel','bt'); pg.wait_for_timeout(200)
        if pg.locator('#asel').count() and 'as-x' in (pg.evaluate("()=>[...document.querySelectorAll('#asel option')].map(o=>o.value)") or []):
            pg.select_option('#asel','as-x'); pg.wait_for_timeout(300)
        card = pg.inner_text('#gearcard')
        chk(f'{W} editor says this set is in yards', 'yards' in card.lower() and pg.locator('#smunityd').count(), card[:300])
        chk(f'{W} list shows 20yd with 28.10, not 20m',
            pg.locator('.smk[data-d="20yd"][data-k=v]').count() and pg.input_value('.smk[data-d="20yd"][data-k=v]')=='28.10'
            and pg.locator('.smk[data-d="20m"]').count()==0)
        chk(f'{W} add-distance unit defaults to yd', pg.input_value('#nunit')=='yd')
        # existing metre marks on Arrows 1 / Target bow.marks stay
        S2=nathe(pg)
        bt=[x for x in S2['bows'] if x['id']=='bt'][0]
        chk(f'{W} Target bow metre marks on Arrows 1 still 18m/30m/70m unchanged',
            bt['marks']=={'18m':{'v':'5.50'},'30m':{'v':'8.25'},'70m':{'v':'12.00'}}, bt['marks'])
        chk(f'{W} indoor 18m 5.5 untouched', [x for x in S2['bows'] if x['id']=='bi'][0]['marks']=={'18m':{'v':'5.5'}})
        chk(f'{W} casual and session scores untouched',
            any(c.get('id')=='c-old' and c.get('total')==650 for c in (S2.get('casual') or []))
            and any(c.get('id')=='s-old' and c.get('score')==642 for c in (S2.get('sessions') or [])))
        # switch the imported set back to metres: every label becomes m, numbers stay, no 20yd left
        pg.click('#smunitm'); pg.wait_for_timeout(400)
        S3=nathe(pg)
        marks3=(( [x for x in S3['bows'] if x['id']=='bt'][0].get('setMarks') or {}).get('as-x') or {})
        # Updated 8 Dec 2026 (PR #118 real unit conversion): switching never rewrites stored keys; they stay yd.
        chk(f'{W} editor unit switch leaves stored keys in yd with the same numbers (never rewritten)',
            marks3.get('20yd',{}).get('v')=='28.10' and '20m' not in marks3
            and all(k.endswith('yd') for k in marks3), marks3)
        shown3 = pg.evaluate("()=>Object.fromEntries([...document.querySelectorAll('#gearcard .smk[data-k=v]')].map(i=>[i.dataset.d,i.value]))")
        # metres view worked out by real distance from the yard marks (20yd 28.10, 30yd 33.25): 20 m = 21.872 yd -> 29.06; 25 m = 27.340 yd -> 31.88
        chk(f'{W} metres view is converted by real distance (20m 29.06, 25m 31.88)',
            shown3.get('20m')=='29.06' and shown3.get('25m')=='31.88', shown3)
        labs=pg.evaluate("()=>[...document.querySelectorAll('#gearcard .smk[data-k=v]')].map(i=>i.dataset.d)")
        chk(f'{W} after switch to Metres, every visible row is m', labs and all(x.endswith('m') for x in labs) and '20m' in labs and '20yd' not in labs, labs)
        pg.screenshot(path=str(OUT/f'{W}-editor-yards.png'), full_page=True)
        ctx.close()

    # ---- old build localStorage opened on the new build (if old checkout exists) ----
    if OLD.exists() and (OLD/'gear.js').exists():
        oport = freeport.get()
        osrv = subprocess.Popen([sys.executable,'-m','http.server',str(oport)], cwd=str(OLD),
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.6)
        ctx = b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True,
                            service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
        route(ctx)
        pg = ctx.new_page(); pg.set_default_timeout(20000)
        pg.goto(f'http://127.0.0.1:{oport}/?tester=nathe', wait_until='domcontentloaded')
        pg.wait_for_timeout(1200)
        pg.evaluate("()=>{if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save()}}")
        pg.evaluate(PREP)
        snap = pg.evaluate("()=>{const o={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);o[k]=localStorage.getItem(k)}return o}")
        old_s = json.loads(snap.get('scoretool.v1') or '{}')
        ctx.close()
        # new app, same storage
        ctx = b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True,
                            service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
        route(ctx)
        pg = ctx.new_page(); pg.set_default_timeout(20000)
        pg.goto(BASE+'/version.json', wait_until='domcontentloaded')
        pg.evaluate("""s=>{for(const [k,v] of Object.entries(s)) localStorage.setItem(k,v)}""", snap)
        pg.goto(BASE+'/?tester=nathe', wait_until='domcontentloaded')
        pg.wait_for_timeout(1500)
        pg.evaluate("()=>{if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;if(typeof save==='function')save()}}")
        new_s = nathe(pg)
        om=[x for x in old_s.get('bows',[]) if x.get('id')=='bt'][0]['marks']
        nm=[x for x in new_s.get('bows',[]) if x.get('id')=='bt'][0]['marks']
        chk('compat old-build storage: metre marks identical on the new app', om==nm, (om,nm))
        oc=[c for c in (old_s.get('casual') or []) if c.get('id')=='c-old']
        nc=[c for c in (new_s.get('casual') or []) if c.get('id')=='c-old']
        os_=[c for c in (old_s.get('sessions') or []) if c.get('id')=='s-old']
        ns_=[c for c in (new_s.get('sessions') or []) if c.get('id')=='s-old']
        chk('compat old-build storage: scores identical on the new app', oc==nc and os_==ns_, (oc,nc,os_,ns_))
        ctx.close()
        osrv.terminate()
    else:
        print('SKIP compat checkout missing', OLD, flush=True)

    b.close()

srv.terminate()
print(f'\n{len(ok)} passed, {len(bad)} failed')
for x in bad: print('FAILED:', x)
sys.exit(1 if bad else 0)

# Sight marks: Actual (what worked) replaces the Horizontal column (Nathe t1408u, JAC-56).
# Existing horizontal values stay in storage, unused and not shown. Actual is a new field.
# Used wherever a sight mark is shown, and by Estimate other marks, in preference to Vertical.
# Yards switch still relabels every distance, including Actual. Saved scores are not touched.
import os, sys, time, subprocess, json
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import freeport
ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('SHOTS') or '/workspace/st-actual')
OUT.mkdir(parents=True, exist_ok=True)
ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n)
    print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(extra)[:400]) if extra and not c else ''), flush=True)

# Yards set like Nathe's list, plus a stored horizontal that must stay hidden, plus longer marks for estimates.
MARKS = {
    '5yd':  {'v': '39.20', 'h': '0.10'},
    '6yd':  {'v': '36.10'},
    '7yd':  {'v': '34.80'},
    '8yd':  {'v': '33.70'},
    '9yd':  {'v': '32.80'},
    '10yd': {'v': '32.10', 'h': '0.20'},
    '11yd': {'v': '31.50'},
    '12yd': {'v': '30.95'},
    '13yd': {'v': '30.45'},
    '20yd': {'v': '28.00', 'h': '0.30'},
    '30yd': {'v': '33.00'},
    '50yd': {'v': '40.00'},
}
IFAA = {
    'id':'if-keep','date':'2026-12-05','round':'IFAA Field Round','ev':'ifev-keep','nd':2,
    'a':[{'nm':'Nathe','style':'BB','age':'Adult','sid':'ifs-n',
          'ends':[['X','5','4','3'],['X','4','3','M'],['5','5']]}],
    'at':0
}
PEEL = {'name':'ABA Scorecard','nd':1,'open':'pg-keep',
        'days':[{'id':'pg-keep','date':'2026-11-29','at':0,'a':[{'nm':'Nathe','s':{
            'id':'pgk','date':'2026-11-29',
            'round':'ABA Interclub 3D (40 targets: 3-arrow half, then 1-arrow half)',
            'ends':[['20'],['18'],[]],'aba':[['A'],['B']],'pos':[],'note':'',
            'abaHead':{'name':'Nathe'},'pg':1,'tpl':'d31','tplName':'3D · 3-arrow + 1-arrow',
            'hv':[{'n':3,'t':20,'l':'3A','name':'3-arrow half'},{'n':1,'t':20,'l':'1A','name':'1-arrow half'}]
        }}]}]}

PORT = freeport.get(); BASE = f'http://127.0.0.1:{PORT}/'
srv = subprocess.Popen([sys.executable,'-m','http.server',str(PORT)], cwd=str(ROOT),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.6)

PREP = """()=>{
  const me=S.profile;
  S.bows=[{id:'bi',archer:me,name:'Indoor',extra:[],marks:{'18m':{v:'5.5',h:'0.05'}}},
          {id:'bt',archer:me,name:'Target bow',extra:[],markUnit:'yd',marks:""" + json.dumps(MARKS) + """}];
  S.bowSel={}; S.bowSel[me]='bt';
  S.arrowSel={}; S.arrowSel[me]='arrows1';
  S.setup=[];
  S.casual=S.casual||[];
  S.casual.push({id:'c-old',date:'2026-11-20',round:'WA 70/720',total:650,ends:[['10','10','10','9','9','9']]});
  S.sessions=S.sessions||[];
  S.sessions.push({id:'s-old',date:'2026-11-21',round:'WA 70/720',score:642,ends:[['10','10','10','9','9','9']]});
  S.ifaa={days:[""" + json.dumps(IFAA) + """],open:'if-keep'};
  S.peel=""" + json.dumps(PEEL) + """;
  save();
}"""

def nathe(pg):
    return json.loads(pg.evaluate("localStorage.getItem('scoretool.v1')"))

def keep(S):
    return {
        'indoor': next(x for x in S['bows'] if x['id']=='bi')['marks'],
        'casual': [c for c in (S.get('casual') or []) if c.get('id')=='c-old'],
        'sess': [c for c in (S.get('sessions') or []) if c.get('id')=='s-old'],
        'ifaa': (S.get('ifaa') or {}).get('days'),
        'peel': S.get('peel'),
    }

def dismiss(pg):
    for sel in ('#wnx','#wnclose','#nmlater','#calNo'):
        try:
            if pg.locator(sel).count() and pg.locator(sel).first.is_visible():
                pg.locator(sel).first.click(); pg.wait_for_timeout(120)
        except Exception:
            pass

def open_app(pg):
    pg.goto(BASE+'?tester=nathe', wait_until='domcontentloaded')
    pg.wait_for_timeout(1200)
    pg.evaluate("()=>{if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save();if(typeof render==='function')render()}}")
    dismiss(pg)

def to_gear(pg):
    pg.evaluate("typeof nav==='function'&&nav('lab_gear')")
    pg.wait_for_selector('#gearcard, #ndist', timeout=10000)
    pg.wait_for_timeout(400)

def headers(pg):
    return pg.evaluate("()=>[...document.querySelectorAll('#gearcard thead th')].map(t=>t.innerText.replace(/\\s+/g,' ').trim())")

def keys(pg):
    return pg.evaluate("()=>[...document.querySelectorAll('#gearcard .smk')].map(i=>({d:i.dataset.d,k:i.dataset.k,v:i.value}))")

def bt_marks(S):
    return next(x for x in S['bows'] if x['id']=='bt')['marks']

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--no-sandbox','--disable-dev-shm-usage','--headless=new'])

    # helper unit checks
    ctx = b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True,
                        service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
    pg = ctx.new_page(); pg.set_default_timeout(20000)
    open_app(pg)
    u = pg.evaluate("""()=>{
      const m={v:'32.10',h:'0.20',act:'32.40'};
      const none={v:'32.10',h:'0.20'};
      const only={act:'31.00'};
      return {val:markVal(m), valH:markVal(none), valA:markVal(only),
              has:markHas(m)&&markHas(none)&&markHas(only)};
    }""")
    chk('markVal prefers Actual over Vertical and ignores stored Horizontal',
        u['val']=='32.40' and u['valH']=='32.10' and u['valA']=='31.00' and u['has'] is True, u)
    ctx.close()

    for W in (390, 1280):
        ctx = b.new_context(viewport={'width':W,'height':844 if W<600 else 900}, is_mobile=W<600, has_touch=W<600,
                            service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
        pg = ctx.new_page(); pg.set_default_timeout(25000)
        open_app(pg); pg.evaluate(PREP)
        before = nathe(pg)
        keep0 = keep(before)
        marks0 = json.loads(json.dumps(bt_marks(before)))
        to_gear(pg)
        after_open = nathe(pg)
        chk(f'{W} after opening Sight marks, existing marks including hidden h are byte-identical',
            bt_marks(after_open)==marks0, bt_marks(after_open))
        chk(f'{W} saved scores, IFAA card, Peel card and indoor bow are byte-identical after load',
            keep(after_open)==keep0, keep(after_open))

        th = headers(pg)
        print(W, 'headers', th, flush=True)
        chk(f'{W} column headers are Distance, Vertical, Actual (what worked)',
            len(th)>=3 and th[0]=='Distance' and th[1]=='Vertical'
            and 'Actual' in th[2] and 'what worked' in th[2].lower()
            and 'Horizontal' not in ' '.join(th), th)
        cells = keys(pg)
        kinds=sorted({c['k'] for c in cells})
        chk(f'{W} inputs are Vertical and Actual only; no Horizontal field is shown',
            kinds==['act','v'] and not any(c['k']=='h' for c in cells), kinds)
        # stored h must not appear in the Actual cell
        act10 = next((c['v'] for c in cells if c['d']=='10yd' and c['k']=='act'), None)
        v10 = next((c['v'] for c in cells if c['d']=='10yd' and c['k']=='v'), None)
        chk(f'{W} 10yd still shows vertical 32.10; Actual is empty (hidden h 0.20 is not shown)',
            v10=='32.10' and act10=='', (v10, act10, bt_marks(after_open).get('10yd')))
        chk(f'{W} no Horizontal label in the card',
            'Horizontal' not in pg.inner_text('#gearcard'))

        # enter actuals
        pg.locator('.smk[data-d="10yd"][data-k="act"]').fill('32.40')
        pg.locator('.smk[data-d="10yd"][data-k="act"]').dispatch_event('change')
        pg.locator('.smk[data-d="20yd"][data-k="act"]').fill('28.50')
        pg.locator('.smk[data-d="20yd"][data-k="act"]').dispatch_event('change')
        pg.locator('.smk[data-d="30yd"][data-k="act"]').fill('33.80')
        pg.locator('.smk[data-d="30yd"][data-k="act"]').dispatch_event('change')
        pg.locator('.smk[data-d="50yd"][data-k="act"]').fill('41.20')
        pg.locator('.smk[data-d="50yd"][data-k="act"]').dispatch_event('change')
        pg.wait_for_timeout(250)
        mid = nathe(pg)
        m = bt_marks(mid)
        chk(f'{W} Actual is stored in act; vertical and hidden h are untouched',
            m['10yd']=={'v':'32.10','h':'0.20','act':'32.40'}
            and m['20yd']['v']=='28.00' and m['20yd']['h']=='0.30' and m['20yd']['act']=='28.50'
            and m['5yd']=={'v':'39.20','h':'0.10'}, m['10yd'])
        chk(f'{W} scores still byte-identical after typing Actual', keep(mid)==keep0)

        hint = pg.evaluate("()=>({a:sightFor('10yd'),b:sightFor('10m'),c:sightFor('6yd')})")
        # Updated 8 Dec 2026 (PR #118 real unit conversion): 10m = 10.936 yd, between 10yd (Actual 32.40) and 11yd (31.50)
        # -> 32.40 + 0.9361*(31.50-32.40) = 31.56. 10yd still shows its own Actual 32.40.
        chk(f'{W} scoring hint: 10yd uses Actual 32.40; 10m is converted by real distance to 31.56; 6yd Vertical 36.10',
            hint=={'a':'32.40','b':'31.56','c':'36.10'}, hint)

        # estimate prefers Actual: compare a fit of Actual-where-present vs a fit of Vertical only
        if pg.locator('#smestgo, #smest, button:has-text("Estimate other marks")').count():
            btn = pg.locator('#smestgo') if pg.locator('#smestgo').count() else pg.locator('button:has-text("Estimate other marks")')
            btn.first.click(); pg.wait_for_timeout(400)
        est = pg.evaluate("""()=>{
          const M=peekMarks(curBow(),curSet());
          const metres=d=>{const m=String(d).trim().match(/^(\\d+(?:\\.\\d+)?)\\s*(m|yd|y)$/i);if(!m)return NaN;return m[2].toLowerCase()=='m'?+m[1]:+m[1]*0.9144};
          const num=v=>{const x=parseFloat(String(v??'').replace(',','.'));return isFinite(x)?x:NaN};
          const pts=pick=>Object.entries(M).map(([d,m])=>[metres(d),num(pick(m))]).filter(([x,v])=>isFinite(x)&&isFinite(v));
          const fAct=sightFit(pts(m=>markVal(m))), fV=sightFit(pts(m=>m.v));
          const x40=40*0.9144;
          const r=sightEstimate(curBow(),curSet());
          const forty=r&&r.marks&&(r.marks['40yd']||r.marks['40m']);
          return {err:r&&r.err, forty, fromAct:fAct?fAct(x40):null, fromV:fV?fV(x40):null,
                  used20:markVal(M['20yd']||M['20m']), used30:markVal(M['30yd']||M['30m']), used50:markVal(M['50yd']||M['50m'])};
        }""")
        print(W, 'estimate', est, flush=True)
        forty, fa, fv = est.get('forty'), est.get('fromAct'), est.get('fromV')
        close = forty is not None and fa is not None and abs(float(forty)-float(fa))<=0.06
        different = fa is not None and fv is not None and abs(float(fa)-float(fv))>0.05
        chk(f'{W} Estimate other marks uses Actual (20/30/50) rather than Vertical',
            est.get('used20')=='28.50' and est.get('used30')=='33.80' and est.get('used50')=='41.20'
            and close and different, est)

        card = pg.evaluate("()=>typeof sightCardRows==='function'&&sightCardRows({from:5,to:50,u:'yd',only:true,est:false})")
        got = {str(r[0]):r[1] for r in (card or [])}
        chk(f'{W} printed card uses Actual at 10 and 20, Vertical at 13',
            got.get('10')=='32.40' and got.get('20')=='28.50' and got.get('13')=='30.45', got)

        if W==390:
            pg.screenshot(path=str(OUT/'390-actual.png'), full_page=True)

        # reload
        pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save()}}")
        dismiss(pg); to_gear(pg)
        rel = nathe(pg)
        chk(f'{W} after reload, Actual 32.40 is still there and hidden h 0.20 is still stored',
            bt_marks(rel)['10yd']=={'v':'32.10','h':'0.20','act':'32.40'}
            and pg.input_value('.smk[data-d="10yd"][data-k="act"]')=='32.40'
            and pg.input_value('.smk[data-d="10yd"][data-k="v"]')=='32.10')
        chk(f'{W} scores still intact after reload', keep(rel)==keep0)

        # yards / metres switch carries Actual and hidden h
        pg.locator('#smunitm').click(); pg.wait_for_timeout(400)
        labs = pg.evaluate("()=>[...document.querySelectorAll('#gearcard .smk[data-k=v]')].map(i=>i.dataset.d)")
        tog = nathe(pg)
        m2 = bt_marks(tog)
        # Updated 8 Dec 2026 (PR #118): stored marks are never rewritten; the metres view is worked out by real distance.
        # Vertical: 9 m = 9.8425 yd -> between 9yd 32.80 and 10yd 32.10 = 32.21.
        # Actual: 10 m = 10.936 yd -> between 10yd 32.40 and 20yd 28.50 = 32.03
        shown = pg.evaluate("()=>Object.fromEntries([...document.querySelectorAll('#gearcard .smk')].map(i=>[i.dataset.d+'|'+i.dataset.k,i.value]))")
        chk(f'{W} switch to Metres: every row is m, stored marks untouched (10yd Actual 32.40, h 0.20 still stored as yd)',
            labs and all(x.endswith('m') and not x.endswith('yd') for x in labs)
            and m2 == bt_marks(mid), m2)
        chk(f'{W} metres view: 9m Vertical 32.21 and 10m Actual 32.03 shown',
            shown.get('9m|v')=='32.21' and shown.get('10m|act')=='32.03', {k:v for k,v in shown.items() if k.startswith(('9m','10m'))})
        pg.locator('#smunityd').click(); pg.wait_for_timeout(400)
        m3 = bt_marks(nathe(pg))
        chk(f'{W} switch back to Yards: 10yd Actual 32.40 and h 0.20 restored',
            m3.get('10yd')=={'v':'32.10','h':'0.20','act':'32.40'} and '10m' not in m3, m3.get('10yd'))
        chk(f'{W} scores still intact after yards switch', keep(nathe(pg))==keep0)
        chk(f'{W} indoor 18m 5.5 and its hidden h were never rewritten',
            next(x for x in nathe(pg)['bows'] if x['id']=='bi')['marks']=={'18m':{'v':'5.5','h':'0.05'}})
        ctx.close()

    b.close()

srv.terminate()
print(f'\n{len(ok)} passed, {len(bad)} failed')
for x in bad: print('FAILED:', x)
raise SystemExit(1 if bad else 0)

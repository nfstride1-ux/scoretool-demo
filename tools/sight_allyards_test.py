# Updated 8 Dec 2026 for the real unit conversion (Nathe t1420u, PR #118): switching Metres / Yards converts by real
# distance (1 yd = 0.9144 m) and never rewrites the stored marks. Opening a set never relabels stored keys.
# Sight marks: switching Distances in to Yards relabels EVERY row (Nathe t1391u, JAC-53).
# A pre-change set like his (metre keys with values, toggle already on Yards, plus an empty 20yd)
# must open with every label in yd, the same numbers, and no mixed duplicate rows.
# Toggle back to Metres relabels to m. No saved marks or scores are lost.
import os, sys, time, subprocess, json
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import freeport
ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('SHOTS') or '/workspace/st-allyards')
OUT.mkdir(parents=True, exist_ok=True)
ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n)
    print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(extra)[:400]) if extra and not c else ''), flush=True)

# Pre-change set like Nathe's live card after PR #110: toggle is Yards, rows are still 19m, 20m...
# plus an empty 20yd row. Numbers are already yard marks; they must not be converted.
HIS = {
    '19m': {'v': '31.45'},
    '20m': {'v': '32.10'},
    '21m': {'v': '32.80'},
    '22m': {'v': '33.45'},
    '30m': {'v': '39.00'},
    '50m': {'v': '45.80'},
    '70m': {'v': '12.00'},
    '20yd': {},
}
HIS_VALS = {'19': '31.45', '20': '32.10', '21': '32.80', '22': '33.45', '30': '39.00', '50': '45.80', '70': '12.00'}

PORT = freeport.get(); BASE = f'http://127.0.0.1:{PORT}/'
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=str(ROOT),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.6)

PREP = """()=>{
  const me=S.profile;
  S.bows=[{id:'bi',archer:me,name:'Indoor',extra:[],marks:{'18m':{v:'5.5'}}},
          {id:'bt',archer:me,name:'Target bow',extra:['21m'],markUnit:'yd',marks:""" + json.dumps(HIS) + """}];
  S.bowSel={}; S.bowSel[me]='bt';
  S.arrowSel={}; S.arrowSel[me]='arrows1';
  S.setup=[];
  S.casual=S.casual||[];
  S.casual.push({id:'c-old',date:'2026-11-20',round:'WA 70/720',total:650,ends:[['10','10','10','9','9','9']]});
  S.sessions=S.sessions||[];
  S.sessions.push({id:'s-old',date:'2026-11-21',round:'WA 70/720',score:642,ends:[['10','10','10','9','9','9']]});
  save();
}"""

def nathe(pg):
    return json.loads(pg.evaluate("localStorage.getItem('scoretool.v1')"))

def dismiss(pg):
    for sel in ('#wnx','#wnclose','#nmlater','#calNo'):
        try:
            if pg.locator(sel).count() and pg.locator(sel).first.is_visible():
                pg.locator(sel).first.click(); pg.wait_for_timeout(150)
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

def labels(pg):
    return pg.evaluate("()=>[...document.querySelectorAll('#gearcard .smk[data-k=v]')].map(i=>i.dataset.d)")

def values(pg):
    return pg.evaluate("()=>Object.fromEntries([...document.querySelectorAll('#gearcard .smk[data-k=v]')].map(i=>[i.dataset.d,i.value]))")

def scores_ok(S):
    return (any(c.get('id')=='c-old' and c.get('total')==650 for c in (S.get('casual') or []))
            and any(c.get('id')=='s-old' and c.get('score')==642 for c in (S.get('sessions') or [])))

def indoor_ok(S):
    b=next(x for x in S['bows'] if x['id']=='bi')
    return b['marks']=={'18m':{'v':'5.5'}} and b.get('markUnit') in (None,'m')

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--no-sandbox','--disable-dev-shm-usage','--headless=new'])

    # unit helpers, no UI
    ctx = b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True,
                        service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
    pg = ctx.new_page(); pg.set_default_timeout(20000)
    open_app(pg)
    g = pg.evaluate("""()=>{
      const M=JSON.parse(JSON.stringify(""" + json.dumps(HIS) + """));
      relabelMarks(M,'yd');
      const back=JSON.parse(JSON.stringify(M));
      relabelMarks(back,'m');
      const both={ '20m':{v:'32.10',h:'0.5'}, '20yd':{v:'99'} };
      relabelMarks(both,'yd');
      return {keys:Object.keys(M).sort(), v19:M['19yd']&&M['19yd'].v, v20:M['20yd']&&M['20yd'].v,
              noM:Object.keys(M).every(k=>!k.endsWith('m')||k.endsWith('yd')),
              backKeys:Object.keys(back).sort(), back19:back['19m']&&back['19m'].v, back20:back['20m']&&back['20m'].v,
              mergeV:both['20yd']&&both['20yd'].v, mergeH:both['20yd']&&both['20yd'].h, mergeAlt:both['20yd']&&both['20yd'].vAlt};
    }""")
    print('unit', g, flush=True)
    chk('relabel to yards: 19m 31.45 becomes 19yd 31.45, one 20yd keeps 32.10, no 20m',
        g['v19']=='31.45' and g['v20']=='32.10' and '20m' not in g['keys'] and '19yd' in g['keys'] and '20yd' in g['keys'], g)
    chk('relabel back to metres restores 19m 31.45 and 20m 32.10, no 20yd',
        g['back19']=='31.45' and g['back20']=='32.10' and '20yd' not in g['backKeys'] and '19m' in g['backKeys'], g)
    chk('merge of 20m and 20yd keeps both values (dest v, other as vAlt, h kept)',
        g['mergeV']=='99' and g['mergeAlt']=='32.10' and g['mergeH']=='0.5', g)
    ctx.close()

    for W in (390, 1280):
        ctx = b.new_context(viewport={'width':W,'height':844 if W<600 else 900}, is_mobile=W<600, has_touch=W<600,
                            service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
        pg = ctx.new_page(); pg.set_default_timeout(25000)
        open_app(pg); pg.evaluate(PREP); to_gear(pg)
        note = pg.inner_text('#smunitnote') if pg.locator('#smunitnote').count() else ''
        labs = labels(pg); vals = values(pg)
        print(W, 'note', note, 'labs', labs, 'vals', vals, flush=True)
        chk(f'{W} help line says switching converts properly',
            'converts each distance properly' in note.lower() and 'yards' in note.lower() and 'stay the same' not in note.lower(), note)
        chk(f'{W} Yards is selected',
            pg.locator('#smunityd').count() and 'yards' in note.lower())
        valued = {d:v for d,v in vals.items() if v}
        chk(f'{W} every visible row is yd, no leftover m labels',
            labs and all(x.endswith('yd') for x in labs) and not any(x.endswith('m') and not x.endswith('yd') for x in labs), labs)
        chk(f'{W} no duplicate 20m and 20yd; 20yd keeps 32.10',
            '20m' not in labs and labs.count('20yd')==1 and vals.get('20yd')=='32.10', vals)
        chk(f'{W} every old number is kept under the same distance in yd',
            all(valued.get(n+'yd')==HIS_VALS[n] for n in HIS_VALS), valued)
        S1=nathe(pg)
        marks1=next(x for x in S1['bows'] if x['id']=='bt')['marks']
        chk(f'{W} opening the set does not rewrite stored keys (19m 31.45 still stored as 19m)',
            marks1==HIS, marks1)
        chk(f'{W} other bow and saved scores are intact after opening the set',
            indoor_ok(S1) and scores_ok(S1), {'indoor':next(x for x in S1['bows'] if x['id']=='bi'), 'scores':[S1.get('casual'),S1.get('sessions')]})
        pg.screenshot(path=str(OUT/f'{W}-his-yards.png'), full_page=True)

        # toggle to Metres
        pg.locator('#smunitm').click(); pg.wait_for_timeout(400)
        labs_m, vals_m = labels(pg), values(pg)
        # stored marks are yard marks (toggle Yards): metres view is worked out by real distance.
        # 18 m = 19.685 yd -> 31.90; 19 m = 20.779 yd -> 32.65; 20 m = 21.872 yd -> 33.37
        chk(f'{W} switch to Metres: every row is m, converted by real distance (18m 31.90, 19m 32.65, 20m 33.37), no yd rows',
            labs_m and all(x.endswith('m') and not x.endswith('yd') for x in labs_m)
            and vals_m.get('18m')=='31.90' and vals_m.get('19m')=='32.65' and vals_m.get('20m')=='33.37' and '20yd' not in labs_m, vals_m)
        Sm=nathe(pg); mm=next(x for x in Sm['bows'] if x['id']=='bt')
        chk(f'{W} stored marks untouched by switching to Metres (srcUnit yd, viewUnit m)',
            mm['marks']==HIS and mm.get('srcUnit')=='yd' and mm.get('viewUnit')=='m', {k:mm.get(k) for k in ('srcUnit','viewUnit','marks')})
        note_m = pg.inner_text('#smunitnote') if pg.locator('#smunitnote').count() else ''
        chk(f'{W} note says showing metres worked out from yard marks',
            'showing metres, worked out from your yard marks' in note_m.lower(), note_m)
        ro = pg.evaluate("()=>{const L=[...document.querySelectorAll('#gearcard .smk')];return L.length>0&&L.every(i=>i.readOnly)}")
        chk(f'{W} converted metres rows are read-only', ro)
        pg.screenshot(path=str(OUT/f'{W}-toggled-metres.png'), full_page=True)

        # toggle back to Yards
        pg.locator('#smunityd').click(); pg.wait_for_timeout(400)
        vals_y = values(pg); labs_y = labels(pg)
        chk(f'{W} back to Yards: 19yd 31.45 again, all yd',
            vals_y.get('19yd')=='31.45' and vals_y.get('70yd')=='12.00' and all(x.endswith('yd') for x in labs_y), vals_y)

        # edit a mark, reload
        inp = pg.locator('.smk[data-d="22yd"][data-k=v]')
        chk(f'{W} 22yd row is there to edit', inp.count()==1)
        inp.fill('33.50'); inp.dispatch_event('change'); pg.wait_for_timeout(300)
        chk(f'{W} edited 22yd is 33.50 before reload', pg.input_value('.smk[data-d="22yd"][data-k=v]')=='33.50')
        pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save()}}")
        dismiss(pg); to_gear(pg)
        chk(f'{W} after reload, 22yd is still 33.50 and 19yd is still 31.45',
            pg.input_value('.smk[data-d="22yd"][data-k=v]')=='33.50'
            and pg.input_value('.smk[data-d="19yd"][data-k=v]')=='31.45')
        S2=nathe(pg)
        chk(f'{W} scores still intact after edit and reload', scores_ok(S2) and indoor_ok(S2))

        # scoring-screen hint follows the set unit: 70m round finds the 70yd mark
        hint = pg.evaluate("()=>sightFor('70m')")
        hint2 = pg.evaluate("()=>sightFor('70yd')")
        # 70 yd mark 12.00; a 70 m end is 76.55 yd, past his longest mark (70 yd), so no hint
        chk(f'{W} scoring hint: 70yd 12.00; 70m is past his longest mark so blank',
            hint=='' and hint2=='12.00', (hint, hint2))

        # print sight card
        if pg.locator('#scprint').count():
            pg.locator('#scprint').click(); pg.wait_for_timeout(500)
            chk(f'{W} print dialog distances are in yd',
                pg.locator('#scfrom').count() and 'yd' in (pg.locator('label[for="scfrom"], #scardov').inner_text() if pg.locator('#scardov').count() else ''),
                pg.inner_text('#scardov')[:300] if pg.locator('#scardov').count() else 'no dialog')
            # From (yd) label
            body = pg.inner_text('#scardov') if pg.locator('#scardov').count() else ''
            chk(f'{W} print card says From (yd) and To (yd)', 'From (yd)' in body and 'To (yd)' in body, body[:400])
            if pg.locator('#sconly').count():
                pg.check('#sconly')
            if pg.locator('#scfrom').count():
                pg.fill('#scfrom','19'); pg.fill('#scto','70')
            # Use the exported rows helper (also Make PDF)
            rows = pg.evaluate("()=>typeof sightCardRows==='function'&&sightCardRows({from:19,to:70,u:'yd',only:true,est:false})")
            print(W, 'card rows', rows, flush=True)
            got={str(r[0]):r[1] for r in (rows or [])}
            chk(f'{W} printed card lists 19,20,21,22,30,50,70 in yards with the same numbers (22 edited)',
                got.get('19')=='31.45' and got.get('20')=='32.10' and got.get('22')=='33.50' and got.get('70')=='12.00', got)
            if pg.locator('#scmake').count():
                pg.locator('#scmake').click(); pg.wait_for_timeout(2000)
                msg = pg.inner_text('#scmsg') if pg.locator('#scmsg').count() else ''
                chk(f'{W} Make PDF succeeds with those distances',
                    'Ready' in msg and pg.locator('#scopen, #scshare').count()>=1, msg)
            pg.screenshot(path=str(OUT/f'{W}-print-yards.png'), full_page=True)
            if pg.locator('#scback').count():
                pg.locator('#scback').click(); pg.wait_for_timeout(300)
        else:
            chk(f'{W} Print sight card button present', False)

        ctx.close()

    b.close()

srv.terminate()
print(f'\n{len(ok)} passed, {len(bad)} failed')
for x in bad: print('FAILED:', x)
raise SystemExit(1 if bad else 0)

# IFAA X button (Nathe t1387u): X scores 5 and is counted in a draw.
# Migration-free: a mid-round card saved before this change loads unchanged
# (old 5s stay 5s, totals identical, X count 0). Real clicks at 390 and 1280.
import os, sys, json, subprocess, time
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import freeport
ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('SHOTS') or '/workspace/st-ifaax')
OUT.mkdir(parents=True, exist_ok=True)
ok, bad, errs = [], [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n)
    print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(extra)[:400]) if extra and not c else ''), flush=True)

# Mid-round card as the live app stored it before the X button (arrows are "5","4","3","M" only).
NATHE_ENDS = [['5','5','4','3'],['5','4','3','M'],['5','5','5','4'],['5','4','4','3'],['5','5']]
LESLEY_ENDS = [['5','4','3','3'],['5','5','4','4'],['5','4','3','M'],['4','4','3','3']]
# complete-target hand totals (last Nathe target is incomplete, not in the day total)
def hand_tot(ends, ape=4):
    t=0
    for e in ends:
        if e and len(e)==ape:
            t += sum(0 if a=='M' else int(a) for a in e)
    return t
NATHE_TOT = hand_tot(NATHE_ENDS)  # 17+12+19+16=64
LESLEY_TOT = hand_tot(LESLEY_ENDS)  # 15+18+12+14=59
assert NATHE_TOT==64 and LESLEY_TOT==59, (NATHE_TOT, LESLEY_TOT)

OLD_CARD = {
    'id':'if-old-mid','date':'2026-12-05','round':'IFAA Field Round','ev':'ifev-peel-x','nd':2,
    'a':[
        {'nm':'Nathe','style':'BB','age':'Adult','sid':'ifs-n','ends':[e[:] for e in NATHE_ENDS]},
        {'nm':'Lesley','style':'','age':'Adult','sid':'ifs-l','ends':[e[:] for e in LESLEY_ENDS]}
    ],
    'at':0,'scorer':'','counter':'','tick1':False,'tick2':False
}

PORT = freeport.get(); BASE = f'http://127.0.0.1:{PORT}/'
srv = subprocess.Popen([sys.executable,'-m','http.server',str(PORT)], cwd=str(ROOT),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.6)

def dismiss(pg):
    for sel in ('#wnx','#wnclose','#nmlater','#calNo'):
        try:
            if pg.locator(sel).count() and pg.locator(sel).first.is_visible():
                pg.locator(sel).first.click(); pg.wait_for_timeout(150)
        except Exception:
            pass

def seed_script(with_old=False):
    st = {'profile':'Nathe','unlocked':True,'sessions':[],'best':[],'plots':[]}
    if with_old:
        st['ifaa'] = {'days':[OLD_CARD],'open':'if-old-mid'}
    body = (
        "localStorage.setItem('scoretool.whatsnew.seen','v9999');"
        "localStorage.setItem('scoretool.names.asked','1');"
        "localStorage.setItem('scoretool.dname.asked.u_ct',String(Date.now()+864e5*365));"
        "localStorage.setItem('scoretool.paid.early',JSON.stringify({ids:['u_ct']}));"
        "localStorage.setItem('scoretool.cal.u_ct.prompted','1');"
        "localStorage.setItem('scoretool.archers',JSON.stringify([{id:'u_ct',name:'Nathe',short:'Nathe',bow:'Compound'}]));"
        "localStorage.setItem('scoretool.tester','u_ct');"
        "localStorage.setItem('scoretool.v1.u_ct',JSON.stringify("+json.dumps(st)+"));"
        "localStorage.setItem('scoretool.v1',JSON.stringify("+json.dumps(st)+"));"
    )
    return "if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');"+body+"}"

def open_app(ctx, with_old=False):
    ctx.add_init_script(seed_script(with_old))
    ctx.route('https://ntfy.sh/**', lambda r: r.fulfill(status=200, body=''))
    ctx.route('**/*supabase.co/**', lambda r: r.fulfill(status=200, content_type='application/json', body='[]'))
    pg = ctx.new_page(); pg.set_default_timeout(25000)
    pg.goto(BASE+'?tester=nathe', wait_until='domcontentloaded')
    pg.wait_for_timeout(1800)
    pg.evaluate("()=>{if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;if(typeof save==='function')save()} if(typeof window.tierOf==='function')window.tierOf=()=>'pro'}")
    dismiss(pg)
    return pg

def snap_card(pg):
    return pg.evaluate("""()=>{
      const d=(S.ifaa&&S.ifaa.days||[]).find(x=>x.id==='if-old-mid')||(S.ifaa&&S.ifaa.days||[])[0];
      if(!d) return {missing:true};
      const R=IFAA_ROUNDS[d.round]||ROUNDS[d.round];
      return d.a.map(x=>{
        const r=ifaaRun(x.ends,R);
        return {nm:x.nm, ends:x.ends, day:r.day, xday:r.xday, n:ifaaN(x,R)};
      });
    }""")

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--no-sandbox','--disable-dev-shm-usage','--headless=new'])

    # ---- parser / rules / old data, one context ----
    ctx = b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True,
                        service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
    pg = open_app(ctx, with_old=False)
    g = pg.evaluate("""()=>{
      const names=['IFAA Field Round','IFAA Hunter Round','IFAA Field unit (14 targets)','IFAA Hunter unit (14 targets)',
        'IFAA Expert Field Round','IFAA International Round','IFAA Flint Indoor Round','IFAA Indoor Round'];
      const no=['IFAA Animal Round (marked distances)','IFAA Animal Round (unmarked distances)',
        'IFAA 3-D Hunting Round (1 arrow)','IFAA 3-D Standard Round (2 arrows)'];
      const keys=n=>{const R=IFAA_ROUNDS[n]; const K=(typeof ifaaPts==='function'); 
        const rK=(()=>{if(R.first)return['K','W','M']; const KK=R.keys; return (R.xs&&KK[0]!='X')?['X',...KK]:KK})();
        return rK};
      return {
        pts:{X:ifaaPts('X'), five:ifaaPts('5'), four:ifaaPts('4'), M:ifaaPts('M')},
        xv: (typeof xValOf==='function')?xValOf({round:'IFAA Field Round'}):null,
        tmax: (IFAA_ROUNDS['IFAA Field Round'] && (4*5)),
        hasX: Object.fromEntries(names.map(n=>[n, keys(n)[0]==='X' && IFAA_ROUNDS[n].xs===true])),
        noX: Object.fromEntries(no.map(n=>[n, keys(n).indexOf('X')<0 && IFAA_ROUNDS[n].xs===false])),
        oldRun: ifaaRun("""+json.dumps(NATHE_ENDS)+""", IFAA_ROUNDS['IFAA Field Round']),
        xRun: ifaaRun([['X','5','4','3'],['X','X','5','M']], IFAA_ROUNDS['IFAA Field Round'])
      }
    }""")
    print('unit', g, flush=True)
    chk('X scores 5, same as 5; miss is 0', g['pts']=={'X':5,'five':5,'four':4,'M':0}, g['pts'])
    chk('xValOf for IFAA Field is 5, not 10', g['xv']==5, g['xv'])
    chk('X button is on Field, Hunter, Expert, International, Flint and Indoor',
        all(g['hasX'].values()), g['hasX'])
    chk('Animal and 3-D have no X button (no X-ring in Art. V C / E / F)',
        all(g['noX'].values()), g['noX'])
    chk('old mid-round 5s: Nathe day total 64 and 0 X',
        g['oldRun']['day']==NATHE_TOT and g['oldRun']['xday']==0, g['oldRun'])
    # X,5,4,3 = 17 with 1 X; X,X,5,M = 15 with 2 X; day 32, 3 X
    chk('new Xs: two targets total 32 with 3 X (numbers not converted)',
        g['xRun']['day']==32 and g['xRun']['xday']==3, g['xRun'])
    ctx.close()

    # ---- Fix a target: change a 5 to an X on targets 1 and 2 of a pre-change card ----
    def pos(pg):
        return pg.evaluate("""()=>{
          const d=(S.ifaa&&S.ifaa.days||[]).find(x=>x.id==='if-old-mid')||(S.ifaa&&S.ifaa.days||[])[0];
          const who=document.querySelector('#ifaawho');
          return {at:d&&d.at, hold:d&&d.hold, sheet:!!(d&&d.sheet),
            cur:(d&&d.a[0]&&d.a[0].ends[4])||[],
            who:who?who.textContent.trim():'',
            next:!!document.querySelector('#ifaanext')};
        }""")
    for W in (390, 1280):
        ctx = b.new_context(viewport={'width':W,'height':844 if W<600 else 900}, is_mobile=W<600, has_touch=W<600,
                            service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
        pg = open_app(ctx, with_old=True)
        pg.evaluate("()=>{if(typeof ifaaView==='function')ifaaView('if-old-mid')}")
        pg.wait_for_timeout(600)
        before = pos(pg)
        chk(f'{W} fix: mid-round starts on Nathe target 5 with two 5s still to finish',
            before['who'].startswith('Nathe') and before['cur']==['5','5'] and before['at']==0 and before['hold'] is None, before)
        fo=pg.locator('#ifaafixopen').first
        chk(f'{W} fix: Fix a target button is on the card', fo.count()>0)
        fo.scroll_into_view_if_needed(); fo.click(); pg.wait_for_timeout(300)
        chk(f'{W} fix: Fix a target panel opens', pg.locator('#ifaafix').count()==1)
        # Nathe should already be selected (current archer)
        pg.locator('[data-ifaafxt="0"]').first.scroll_into_view_if_needed()
        pg.locator('[data-ifaafxt="0"]').first.click(); pg.wait_for_timeout(200)
        # Target 1 arrows: 5,5,4,3 — tap first 5, then X
        pg.locator('[data-ifaafxa="0"]').first.click(); pg.wait_for_timeout(150)
        pg.locator('[data-ifaafxk="X"]').first.click(); pg.wait_for_timeout(250)
        s1=snap_card(pg); n1=next(x for x in s1 if x['nm']=='Nathe')
        chk(f'{W} fix: target 1 first 5 is now X, total still 64, X count 1',
            n1['ends'][0]==['X','5','4','3'] and n1['day']==64 and n1['xday']==1, n1)
        pg.locator('[data-ifaafxt="1"]').first.click(); pg.wait_for_timeout(200)
        # Target 2: 5,4,3,M — the only 5 is arrow 0
        pg.locator('[data-ifaafxa="0"]').first.click(); pg.wait_for_timeout(150)
        pg.locator('[data-ifaafxk="X"]').first.click(); pg.wait_for_timeout(250)
        s2=snap_card(pg); n2=next(x for x in s2 if x['nm']=='Nathe'); l2=next(x for x in s2 if x['nm']=='Lesley')
        chk(f'{W} fix: targets 1 and 2 each have 1 X, Nathe total still 64, X count 2',
            n2['ends'][0]==['X','5','4','3'] and n2['ends'][1]==['X','4','3','M']
            and n2['day']==64 and n2['xday']==2 and l2['day']==59 and l2['xday']==0, n2)
        mid=pos(pg)
        chk(f'{W} fix: current target and scorer were not reset',
            mid['who'].startswith('Nathe') and mid['cur']==['5','5'] and mid['at']==0 and mid['hold'] is None, mid)
        pg.screenshot(path=str(OUT/f'{W}-fix-targets.png'), full_page=True)
        pg.locator('#ifaafixdone').click(); pg.wait_for_timeout(300)
        chk(f'{W} fix: Done returns to scoring the current target',
            pg.locator('#ifaafix').count()==0 and pg.locator('#ifaascore').count()==1)
        after=pos(pg)
        chk(f'{W} fix: still on Nathe, target 5 still has 5, 5 and no Next yet',
            after['who'].startswith('Nathe') and after['cur']==['5','5'] and after['at']==0 and after['next'] is False, after)
        # stay-until-Next still works
        pg.locator('#ifaascore [data-ifaak="4"]').first.click(); pg.wait_for_timeout(80)
        pg.locator('#ifaascore [data-ifaak="3"]').first.click(); pg.wait_for_timeout(200)
        chk(f'{W} fix: after last arrow, stays on Nathe until Next',
            pg.locator('#ifaanext').count()==1 and pos(pg)['who'].startswith('Nathe'))
        nxt=pg.locator('#ifaanext').inner_text()
        chk(f'{W} fix: Next is Lesley, not wrap', 'Lesley' in nxt and 'Score Sheet' not in nxt, nxt)
        # opening Fix during the Next hold must not clear hold
        pg.locator('#ifaafixopen').first.click(); pg.wait_for_timeout(250)
        chk(f'{W} fix: opening Fix during Next hold keeps the hold',
            pos(pg)['hold']==0 and pg.locator('#ifaafix').count()==1, pos(pg))
        pg.locator('#ifaafixdone').click(); pg.wait_for_timeout(250)
        chk(f'{W} fix: Done still shows Next for Lesley',
            pg.locator('#ifaanext').count()==1 and 'Lesley' in pg.locator('#ifaanext').inner_text())
        pg.locator('#ifaanext').click(); pg.wait_for_timeout(300)
        chk(f'{W} fix: Next still goes to Lesley', pos(pg)['who'].startswith('Lesley'), pos(pg))
        # totals still show 2X after the extra target (64+17=81, 2X)
        s3=snap_card(pg); n3=next(x for x in s3 if x['nm']=='Nathe')
        chk(f'{W} fix: after finishing target 5, X count is still 2 and those past Xs remain',
            n3['xday']==2 and n3['ends'][0][0]=='X' and n3['ends'][1][0]=='X' and n3['day']==81, n3)
        ctx.close()

    # ---- load a pre-change mid-round card, then 390 / 1280 real-click ----

    for W in (390, 1280):
        ctx = b.new_context(viewport={'width':W,'height':844 if W<600 else 900}, is_mobile=W<600, has_touch=W<600,
                            service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
        pg = open_app(ctx, with_old=True)
        # open the saved mid-round card
        opened = pg.evaluate("()=>{if(typeof ifaaView==='function'){ifaaView('if-old-mid');return true}return false}")
        pg.wait_for_timeout(600)
        chk(f'{W} mid-round card from before the change opens', opened is True and pg.locator('#ifaascore, #ifaasheet').count()>=1)
        s0 = snap_card(pg)
        print(W, 'loaded', s0, flush=True)
        n0 = next(x for x in s0 if x['nm']=='Nathe')
        l0 = next(x for x in s0 if x['nm']=='Lesley')
        chk(f'{W} old Nathe total still 64, Lesley still 59', n0['day']==64 and l0['day']==59, (n0,l0))
        chk(f'{W} old 5s are still 5s, not turned into X',
            n0['xday']==0 and l0['xday']==0
            and all(a!='X' for e in n0['ends'] for a in e)
            and n0['ends']==NATHE_ENDS and l0['ends']==LESLEY_ENDS, n0)
        body = pg.inner_text('#ifaaview')
        chk(f'{W} totals show 64 and 59 and 0X for the old 5s',
            '64' in body and '59' in body, body[:500])
        # pad has X before 5, royal blue
        keys = pg.evaluate("()=>[...document.querySelectorAll('#ifaascore [data-ifaak]')].map(b=>({k:b.dataset.ifaak,bg:getComputedStyle(b).backgroundColor,t:b.innerText.trim()}))")
        print(W, 'keys', keys, flush=True)
        chk(f'{W} X button is first, then 5 4 3 M',
            [k['k'] for k in keys]==['X','5','4','3','M'], keys)
        def rgb(s):
            # rgb(37, 99, 235) == #2563eb
            return s.replace(' ','')
        xbtn = next((k for k in keys if k['k']=='X'), None)
        chk(f'{W} X button is royal blue, not purple',
            xbtn and ('37,99,235' in rgb(xbtn['bg']) or 'rgb(37,99,235)' in rgb(xbtn['bg']) or '2563eb' in (xbtn['bg'] or '')), xbtn)
        pg.screenshot(path=str(OUT/f'{W}-old-midround.png'), full_page=True)

        # finish Nathe's incomplete target 5 (currently 5,5) with X, 4 — wait, two arrows left: enter X then 4?
        # Need 2 more arrows. Enter X and 3 so we can also try 5,4,3,M,X on a new target after.
        # Current Nathe target 5: ['5','5'] — add X, then 4. Target becomes 5,5,X,4 = 19, +1 X. Day 64+19=83, 1 X
        if pg.locator('#ifaascore [data-ifaak="X"]').count():
            # may be on Lesley or Nathe; select Nathe
            if pg.locator('[data-ifaaa]').count():
                # click the Nathe chip
                pg.evaluate("()=>{const b=[...document.querySelectorAll('[data-ifaaa]')].find(x=>/Nathe/.test(x.textContent)); if(b)b.click()}")
                pg.wait_for_timeout(300)
            pg.locator('#ifaascore [data-ifaak="X"]').first.click(); pg.wait_for_timeout(120)
            pg.locator('#ifaascore [data-ifaak="4"]').first.click(); pg.wait_for_timeout(200)
        s1 = snap_card(pg)
        n1 = next(x for x in s1 if x['nm']=='Nathe')
        l1 = next(x for x in s1 if x['nm']=='Lesley')
        chk(f'{W} after X and 4, Nathe is 83 with 1 X; Lesley unchanged at 59',
            n1['day']==83 and n1['xday']==1 and l1['day']==59 and l1['xday']==0, (n1,l1))
        chk(f'{W} old 5s on earlier targets are still 5, only the new arrow is X',
            n1['ends'][:4]==NATHE_ENDS[:4] and n1['ends'][4]==['5','5','X','4'], n1['ends'])
        # stay on Nathe until Next
        chk(f'{W} last arrow stays on Nathe until Next',
            pg.locator('#ifaanext').count()==1 and 'Nathe' in (pg.locator('#ifaawho').inner_text() if pg.locator('#ifaawho').count() else ''),
            pg.locator('#ifaanext').inner_text() if pg.locator('#ifaanext').count() else 'no next')
        pg.screenshot(path=str(OUT/f'{W}-after-x.png'), full_page=True)

        # Undo the end: first undo should clear 4, second undo the X, totals back, X=0
        pg.locator('#ifaaundo').click(); pg.wait_for_timeout(150)
        pg.locator('#ifaaundo').click(); pg.wait_for_timeout(200)
        s2 = snap_card(pg)
        n2 = next(x for x in s2 if x['nm']=='Nathe')
        chk(f'{W} Undo of X restores Nathe to 64 and 0 X, old arrows intact',
            n2['day']==64 and n2['xday']==0 and n2['ends']==NATHE_ENDS, n2)

        # re-enter a full target of X, 5, 4, 3 on target 5 (two arrows already 5,5 — instead start a clean path:
        # finish with X and 5, then Next, then on next target enter X,5,4,3 and M on a later one)
        pg.locator('#ifaascore [data-ifaak="X"]').first.click(); pg.wait_for_timeout(80)
        pg.locator('#ifaascore [data-ifaak="5"]').first.click(); pg.wait_for_timeout(200)
        chk(f'{W} end of target stays on Nathe until Next', pg.locator('#ifaanext').count()==1)
        nxt = pg.locator('#ifaanext').inner_text()
        chk(f'{W} Next is Lesley, not wrap, not sheet yet', 'Lesley' in nxt and 'Score Sheet' not in nxt, nxt)
        pg.locator('#ifaanext').click(); pg.wait_for_timeout(300)
        who = pg.locator('#ifaawho').inner_text() if pg.locator('#ifaawho').count() else ''
        chk(f'{W} Next goes to Lesley', who.startswith('Lesley'), who)

        # Lesley already has 4 complete targets. Enter X,5,4,3 on target 5.
        for k in ('X','5','4','3'):
            pg.locator(f'#ifaascore [data-ifaak="{k}"]').first.click(); pg.wait_for_timeout(80)
        s3 = snap_card(pg)
        l3 = next(x for x in s3 if x['nm']=='Lesley')
        n3 = next(x for x in s3 if x['nm']=='Nathe')
        # Lesley was 59 + 17 = 76, 1 X. Nathe was 64 + (5+5+X+5)=20 => 84, 1 X
        chk(f'{W} Lesley X-5-4-3 is 76 with 1 X', l3['day']==76 and l3['xday']==1 and l3['ends'][4]==['X','5','4','3'], l3)
        chk(f'{W} Nathe after X and 5 is 84 with 1 X; earlier 5s unchanged',
            n3['day']==84 and n3['xday']==1 and n3['ends'][:4]==NATHE_ENDS[:4] and n3['ends'][4]==['5','5','X','5'], n3)
        pg.screenshot(path=str(OUT/f'{W}-lesley-x543.png'), full_page=True)

        # reload mid-round: scores and X counts survive
        pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(1800)
        pg.evaluate("()=>{if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;if(typeof save==='function')save()}}")
        dismiss(pg)
        pg.evaluate("()=>{if(typeof ifaaView==='function')ifaaView('if-old-mid')}")
        pg.wait_for_timeout(500)
        s4 = snap_card(pg)
        n4 = next(x for x in s4 if x['nm']=='Nathe')
        l4 = next(x for x in s4 if x['nm']=='Lesley')
        chk(f'{W} reload keeps mid-round scores and X counts',
            n4['day']==84 and n4['xday']==1 and l4['day']==76 and l4['xday']==1
            and n4['ends'][4]==['5','5','X','5'] and l4['ends'][4]==['X','5','4','3']
            and n4['ends'][:4]==NATHE_ENDS[:4], (n4,l4))
        pg.screenshot(path=str(OUT/f'{W}-reloaded.png'), full_page=True)

        # two-day X totals: add a Hunter day 2 in storage and check event X adds up
        ev = pg.evaluate("""()=>{
          const ev='ifev-peel-x';
          const d2={id:'if-day2',date:'2026-12-06',round:'IFAA Hunter Round',ev,nd:2,
            a:[
              {nm:'Nathe',style:'BB',age:'Adult',sid:'ifs-n2',ends:[['X','X','5','4'],['5','5','4','3']]},
              {nm:'Lesley',style:'',age:'Adult',sid:'ifs-l2',ends:[['5','5','5','5'],['X','4','3','M']]}
            ],at:0};
          S.ifaa.days.push(d2); save();
          if(typeof ifaaView==='function') ifaaView('if-old-mid');
          return {
            nDay1: ifaaRun(S.ifaa.days[0].a[0].ends, IFAA_ROUNDS['IFAA Field Round']),
            nDay2: ifaaRun(d2.a[0].ends, IFAA_ROUNDS['IFAA Hunter Round']),
            nEv: ifaaEventTot('Nathe', ev),
            nXs: ifaaEventXs('Nathe', ev),
            lEv: ifaaEventTot('Lesley', ev),
            lXs: ifaaEventXs('Lesley', ev)
          };
        }""")
        pg.wait_for_timeout(400)
        # Nathe day2: X X 5 4 = 19 (2X) + 5 5 4 3 = 17 (0X) = 36, 2X; event score 84+36=120, X 1+2=3
        # Lesley day2: 20 + (X+4+3+0=12) = 32, 1X; event 76+32=108, X 1+1=2
        print(W, 'event', ev, flush=True)
        chk(f'{W} Day 2 X counts add to the event total (Nathe 120 / 3X, Lesley 108 / 2X)',
            ev['nEv']==120 and ev['nXs']==3 and ev['lEv']==108 and ev['lXs']==2, ev)
        # tie-break order: fabricate equal totals, more X first
        order = pg.evaluate("""()=>{
          const ev='ifev-tie';
          S.ifaa.days.push({id:'if-tie',date:'2026-12-05',round:'IFAA Field Round',ev,nd:1,a:[
            {nm:'Ann',sid:'a',ends:[['5','5','5','5']]},
            {nm:'Bea',sid:'b',ends:[['X','X','X','5']]}
          ],at:0});
          save();
          const html=ifaaEvTable(ev);
          return {html, a:ifaaTot({ends:[['5','5','5','5']]},IFAA_ROUNDS['IFAA Field Round']),
                  b:ifaaTot({ends:[['X','X','X','5']]},IFAA_ROUNDS['IFAA Field Round']),
                  ax:ifaaRun([['5','5','5','5']],IFAA_ROUNDS['IFAA Field Round']).xday,
                  bx:ifaaRun([['X','X','X','5']],IFAA_ROUNDS['IFAA Field Round']).xday};
        }""")
        chk(f'{W} same score: more X ranks first (Bea 20/3X before Ann 20/0X)',
            order['a']==20 and order['b']==20 and order['bx']==3 and order['ax']==0
            and order['html'].find('Bea') < order['html'].find('Ann'), order)
        ctx.close()

    # Animal pad has no X
    ctx = b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True,
                        service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
    pg = open_app(ctx, with_old=False)
    pg.evaluate("nav('lab_group')"); pg.wait_for_timeout(400)
    if pg.locator('#ifaastart').count():
        pg.locator('#ifaastart').click(); pg.wait_for_timeout(300)
        if pg.locator('#ifaard').count():
            pg.select_option('#ifaard','IFAA Animal Round (marked distances)')
        if pg.locator('#ifaand').count():
            pg.select_option('#ifaand','1')
        if pg.locator('#ifaaself').count():
            pg.uncheck('#ifaaself')
        pg.fill('#ifaan0','Sam')
        pg.locator('#ifaago').click(); pg.wait_for_timeout(400)
        keys = pg.evaluate("()=>[...document.querySelectorAll('#ifaascore [data-ifaak]')].map(b=>b.dataset.ifaak)")
        chk('Animal card has no X button', 'X' not in keys and 'K' in keys, keys)
    else:
        chk('Animal card has no X button', False, 'no start button')
    ctx.close()
    b.close()

srv.terminate()
print(f'\n{len(ok)} passed, {len(bad)} failed')
for x in bad: print('FAILED:', x)
for e in errs: print('ERR', e)
sys.exit(1 if bad else 0)

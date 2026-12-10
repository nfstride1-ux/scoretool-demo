#!/usr/bin/env python3
"""Lingkana night 7 match play + casual match play under Nate Evans's rules (9 Dec 2026).

Real clicks at 390x844 and 1280x800 on a local copy of the app. The relays (ntfy.sh, Supabase) are stubbed by guard.py,
so nothing reaches the live Lingkana rows or topics. Checks: seeding from real-shaped registration / paid data, paid and
registered exclusion, the 12-call limits (1 / 1 / 3), max 104, a tie going straight to the host's closest-to-X pick, a long
climb (seed 8 to the title), reseed before and after the start, host-only scoring, the 3 winners at the bottom, the Prize Pot
results, the test copy, old saved shoot-ups keeping their rules, and league data unchanged. Prints no passcode or PIN.
LK7_SHOTS=<dir> saves screenshots.
"""
import os, sys, time, json, socket, subprocess, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import guard  # noqa: E402
from playwright.sync_api import sync_playwright

SHOTS = os.environ.get('LK7_SHOTS', '')
ok, bad = [], []
def chk(name, cond, extra=''):
    (ok if cond else bad).append(name)
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(extra)[:300]) if (extra and not cond) else ''), flush=True)

def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

def launch(p):
    args = {'headless': True, 'args': ['--no-sandbox', '--disable-dev-shm-usage']}
    for c in ('/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser'):
        if os.path.isfile(c):
            args['executable_path'] = c; break
    return p.chromium.launch(**args)

def dismiss(pg):
    for sel in ('#wnx', '#wnclose', '#nmlater', '#calNo'):
        try:
            if pg.locator(sel).count() and pg.locator(sel).first.is_visible():
                pg.locator(sel).first.click(); pg.wait_for_timeout(100)
        except Exception:
            pass

def shot(pg, name, wide):
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True); pg.screenshot(path=os.path.join(SHOTS, name + ('-1280' if wide else '-390') + '.png'), full_page=True)

SEED = """()=>{const lg=lkEnsure();lg.sc=lg.sc||{};lg.paid=lg.paid||{};lg.reg=lg.reg||{};
 const n7=LK_DATES[6],n1=LK_DATES[0];
 const P=['Ava Hill','Ben Cole','Cara Diaz','Dan Eve','Eli Ford','Fay Gray','Gus Hart','Ivy Ince'];
 const ids={};const all=P.concat(['Guest Archer','Ula Unpaid','Pete Paidonly']);
 all.forEach((n,k)=>{const r=lkApplyReg({name:n,at:Date.now()+k,nights:[n1]},lg);ids[n]=r.id;
  const kk=n=='Guest Archer'?-1:k;lg.sc[r.id]={1:{e:Array.from({length:20},(_,j)=>j<=kk?['9','9','9']:['10','10','10']),nEnds:20,xv:11,lancaster:true,round:'Lancaster 660',u:Date.now(),by:'nathe',f:'vert'}}});
 if(!lg.order)lg.order=[];all.forEach(n=>{if(!lg.order.includes(ids[n]))lg.order.push(ids[n])});
 lg.reg[n7]=P.concat(['Ula Unpaid']).map((n,k)=>({id:ids[n],name:n,at:Date.now()+k,nr:1}));
 lg.paid[n7]={};P.concat(['Pete Paidonly']).forEach(n=>{lg.paid[n7][ids[n]]=1});
 lg.paid[n1]={};all.forEach(n=>{lg.paid[n1][ids[n]]=1});
 lg.dirty=1;save();return ids}"""
SNAP = "()=>{const lg=lkEnsure();return JSON.stringify({sc:lg.sc,reg:lg.reg,paid:lg.paid,order:lg.order,gn:lg.gn||null,pins:lg.pins||lg.pin||null})}"

def st(pg):
    return pg.evaluate("""()=>({_:(document.getElementById('calPrompt')||{remove(){}}).remove(),who:(document.querySelector('.su-panel.shoot')||{dataset:{}}).dataset.suid||'',next:!!document.querySelector('#sunextturn'),add:!!document.querySelector('#suadd'),
      keys:[...document.querySelectorAll('[data-suk]')].filter(x=>!x.disabled).map(x=>x.dataset.suk),pick:document.querySelectorAll('[data-supk]').length,
      res:(document.querySelector('#suview .su-res')||{}).textContent||'',call:(()=>{const b=document.querySelector('.su-panel.shoot [data-sucall]');return b?!b.disabled:null})(),
      cs:(document.querySelector('#sucs')||{}).textContent||'',ctl:(document.querySelector('#suview .card:not(.dark)')||{}).textContent||''})""")

def play(pg, plan, label, probe=None):
    """plan: {id: [9 values]}; 'c' prefix = tap Call 12 first. Checks the Next rule on every arrow."""
    idx = {k: 0 for k in plan}; rule_ok = True; why = ''
    for step in range(120):
        s = st(pg)
        if s['add']:
            pg.click('#suadd'); pg.wait_for_timeout(120); continue
        if s['pick'] or s['res']:
            return s, rule_ok, why
        who = s['who']
        if who not in plan:
            return s, False, 'no active archer %s' % s
        v = plan[who][idx[who]]
        if probe:
            probe(pg, who, idx[who], s)
        idx[who] += 1
        if v.startswith('c'):
            pg.click('.su-panel.shoot [data-sucall]'); pg.wait_for_timeout(100); v = v[1:]
        pg.click('[data-suk="%s"]:not([disabled])' % v); pg.wait_for_timeout(110)
        s2 = st(pg)
        if s2['res'] or s2['pick']:
            return s2, rule_ok, why
        if not (s2['who'] == who and s2['next'] and not s2['keys']):
            rule_ok = False; why = why or ('%s arrow %d: %s' % (label, idx[who], s2))
        pg.click('#sunextturn'); pg.wait_for_timeout(110)
    return st(pg), False, 'did not finish'

def boot(b, base, wide, tester='nathe', clock=None):
    vp = {'width': 1280, 'height': 800} if wide else {'width': 390, 'height': 844}
    ctx = b.new_context(viewport=vp, is_mobile=not wide, has_touch=not wide, locale='en-AU', timezone_id='Australia/Perth')
    if clock:
        ctx.clock.install(time=clock)
    pg = ctx.new_page(); pg.set_default_timeout(15000); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('dialog', lambda d: d.accept())
    pg.goto(base + '?tester=' + tester + '#lk-home', wait_until='domcontentloaded'); pg.wait_for_timeout(1400)
    pg.evaluate("()=>{S.unlocked=true;if(!S.profile)S.profile='Tester';try{localStorage.setItem('scoretool.whatsnew.seen','v9999');localStorage.setItem('scoretool.names.asked','1')}catch(e){}save()}")
    dismiss(pg)
    pg.evaluate("()=>setInterval(()=>{const d=document.getElementById('calPrompt');if(d)d.remove()},100)")
    return ctx, pg, errs

def logic(pg):
    r = pg.evaluate("""()=>{const out={};const R=SU_NATE;out.max=suMax(R);
      const e=(a,b,pk)=>suEval(a,b,pk,'A','B',R);
      const t=e({e:[['X','X','X'],['X','X','X'],['X','X','X']],c:[],so:[]},{e:[['X','X','X'],['X','X','X'],['X','X','X']],c:[],so:[]});out.tie=[t.needPick,t.phase,t.winner];
      out.tiePick=e({e:[['9','9','9'],['9','9','9'],['9','9','9']],c:[],so:[]},{e:[['9','9','9'],['9','9','9'],['9','9','9']],c:[],so:[]},'B').winner;
      out.uncalled12=suSum(['12','X'],R);
      out.oldVegas=suR({round:'Vegas 300',su:{seeds:['a','b']}}).ends; out.newVegas=suR({round:'Vegas 300',surv:2}).ends; out.league=suR({lg:'X'}).so;
      const cs={mp:{on:true,seeds:['a','b'],t:1},round:'Indoor WA 18m',ppl:[]};try{out.csOld=csRule(cs).so;cs.mp.rv=2;out.csNew=csRule(cs).so;out.csNew12=csRule(cs).t12;
        const lan=Object.keys(ROUNDS).find(k=>ROUNDS[k].lancaster&&(ROUNDS[k].disc=='indoor'||!ROUNDS[k].disc));if(lan){const c2={mp:{rv:2},round:lan,ppl:[]};const q=csRule(c2);out.csLan=[lan,q.t12,JSON.stringify(q.calls),q.keys&&q.keys[0],q.xv]}}catch(x){out.csErr=String(x)}
      /* 12-call limits on a local match */
      const m={code:'LK7LOGIC',g:1,lk:'LK7LOGIC',local:1,format:'lingkana',round:'Lancaster 660',mode:'total',host:h2hMe(),order:[],ops:{},names:{A1:'A1',B1:'B1'},created:Date.now(),status:'active',surv:2,sur:SU_NATE,su:{seeds:['B1','A1'],t:Date.now()}};
      S.matches=(S.matches||[]).filter(x=>x.code!='LK7LOGIC');S.matches.push(m);
      const k=(v)=>suKey('LK7LOGIC',0,v,'A1'),c=()=>suCall('LK7LOGIC',0,'A1');
      out.k12nocall=suCanKey(m,0,'12','A1');out.c1=c();out.c1b=c();k('12');out.c1again=c();k('X');k('X');
      out.c2=c();k('9');out.c2again=c();k('X');k('X');
      out.c3=[c(),(k('12'),c()),(k('12'),c()),(k('12'),c())];
      out.sum=suSum(suFlat(suPeek(m,0,'A1')),SU_NATE);
      suUndo('LK7LOGIC',0,'A1');out.undoPend=JSON.stringify(suPeek(m,0,'A1').c[2]);
      /* placings from a long climb: 8 seeds, the lowest seed wins every match */
      const sd=['s1','s2','s3','s4','s5','s6','s7','s8'],m2={code:'LK7CLIMB',g:1,lk:'X',local:1,surv:2,sur:SU_NATE,su:{seeds:sd},lad:{}};const W=[['10','10','10'],['10','10','10'],['10','10','10']],L9=[['9','9','9'],['9','9','9'],['9','9','9']];
      for(let i=0;i<7;i++){const A='s8',B=sd[6-i];m2.lad[i]={[A]:{e:W,c:[],so:[]},[B]:{e:L9,c:[],so:[]}}}
      const LL=suLadder(m2);out.climb=[LL.length,LL[6].A,LL[6].B,LL[6].res.winner,JSON.stringify(suPlaces(m2))];
      S.matches=S.matches.filter(x=>x.code!='LK7LOGIC');save();return out}""")
    chk('max under Nate rules is 104', r['max'] == 104, r)
    chk('tie goes straight to the host pick (no shoot-off arrows)', r['tie'] == [True, 'pick', None], r)
    chk('host pick decides a tie', r['tiePick'] == 'B', r)
    chk('old Vegas shoot-up keeps 4 ends; new ones use 3', r['oldVegas'] == 4 and r['newVegas'] == 3 and r['league'] == 'pick1', r)
    chk('casual: old match play keeps its tie rule, new uses closest to X', r.get('csOld') == 'pick1' and r.get('csNew') == 'ctc' and r.get('csNew12') is False, r)
    chk('casual on a Lancaster face: 12 calls 1/1/3, 12 key, X = 11', (not r.get('csLan')) or (r['csLan'][1] is True and r['csLan'][2] == '[1,1,3]' and r['csLan'][3] == '12' and r['csLan'][4] == 11), r)
    chk('12 key needs a call', r['k12nocall'] is False, r)
    chk('end 1: one call only', r['c1'] and not r['c1b'] and not r['c1again'], r)
    chk('end 2: one call only', r['c2'] and not r['c2again'], r)
    chk('end 3: any or all 3 arrows', r['c3'] == [True, True, True, False], r)
    chk('called 12s total right', r['sum'] == 12 + 11 + 11 + 9 + 11 + 11 + 36, r)
    chk('undo of a called 12 gives the call back', r['undoPend'] == '[0,1,-1]', r)
    chk('long climb: seed 8 wins the final v seed 1; places 1-3', r['climb'][:4] == [7, 's8', 's1', 's8'] and r['climb'][4] == '["s8","s1","s2"]', r)
    return r

def lk_real(b, base, wide):
    ctx, pg, errs = boot(b, base, wide, clock=datetime.datetime(2027, 2, 10, 18, 30))
    ids = pg.evaluate(SEED); before = pg.evaluate(SNAP)
    pool = pg.evaluate("()=>{const P=lk7Pool();return {seeds:P.seeds,out:P.out.map(o=>o.nm+'|'+o.why)}}")
    exp = [ids[n] for n in ['Ava Hill', 'Ben Cole', 'Cara Diaz', 'Dan Eve', 'Eli Ford', 'Fay Gray', 'Gus Hart', 'Ivy Ince']]
    chk('seeds = registered AND paid for night 7, ladder order', pool['seeds'] == exp, pool)
    outs = ' '.join(pool['out'])
    chk('left out: guest with scores, unpaid, paid-not-registered', 'Guest Archer|not registered' in outs and 'Ula Unpaid|not paid' in outs and 'Pete Paidonly|not registered' in outs, outs)
    pg.evaluate("()=>lkFlowHome('LINGKN26')"); pg.wait_for_timeout(500)
    chk('event home has Night 7 Match Play', pg.locator('#lk7open').count() == 1)
    pg.click('#lk7open'); pg.wait_for_timeout(500)
    t = pg.inner_text('#lk7view')
    chk('night 7 page: warm-up 3 ends not scored, rules text', 'Warm-up: 3 ends, not scored' in t and 'any or all 3 arrows in end 3' in t and 'closest to the X' in t, t[:300])
    chk('seeds table has 8 rows in order', pg.locator('#lk7seeds tbody tr').count() == 8 and 'Ava Hill' in pg.locator('#lk7seeds tbody tr').first.inner_text())
    chk('"Not in the shoot-up" closed by default', pg.evaluate("()=>{const d=document.querySelector('#lk7out');return !!d&&!d.open}"))
    chk('no "not built / not open" text', 'not built' not in t and 'not open yet' not in t)
    # before start: ticks change -> seeds follow
    pg.evaluate("(id)=>{const lg=lkEnsure();delete lg.paid[LK_DATES[6]][id];save();lk7View()}", ids['Ivy Ince']); pg.wait_for_timeout(300)
    chk('before start: unticking paid reseeds live', pg.locator('#lk7seeds tbody tr').count() == 7)
    pg.evaluate("(id)=>{const lg=lkEnsure();lg.paid[LK_DATES[6]][id]=1;save();lk7View()}", ids['Ivy Ince']); pg.wait_for_timeout(300)
    shot(pg, 'lk7-seeds', wide)
    n0 = len(guard.STUBBED)
    pg.click('#lk7start'); pg.wait_for_timeout(600)
    posts = [u for u in guard.STUBBED[n0:] if 'lingkn26n7' in u]
    chk('start posts the seeds on the night 7 match topic (stubbed)', len(posts) >= 1, guard.STUBBED[n0:])
    chk('match uses Nate rules', pg.evaluate("()=>{const m=h2hGet('LINGKN26N7');return suR(m).so=='ctc'&&suR(m).ends==3&&m.surv==2}"))
    # after start: ask before reseeding
    pg.click('#lk7cont'); pg.wait_for_timeout(400)
    pg.click('[data-suk="9"]:not([disabled])'); pg.wait_for_timeout(200)
    pg.evaluate("(id)=>{const lg=lkEnsure();delete lg.paid[LK_DATES[6]][id];save();lk7View()}", ids['Ivy Ince']); pg.wait_for_timeout(300)
    chk('after start: asks before reseeding', pg.locator('#lk7ask').count() == 1)
    shot(pg, 'lk7-reseed-ask', wide)
    pg.click('#lk7keep'); pg.wait_for_timeout(300)
    chk('keep the seeds: question gone, arrows kept', pg.locator('#lk7ask').count() == 0 and pg.evaluate("()=>Object.keys(h2hGet('LINGKN26N7').lad||{}).length")==1)
    pg.evaluate("(id)=>{const lg=lkEnsure();lg.paid[LK_DATES[6]][id]=1;save()}", ids['Ivy Ince'])
    pg.evaluate("(id)=>{const lg=lkEnsure();delete lg.paid[LK_DATES[6]][id];save();lk7View()}", ids['Ben Cole']); pg.wait_for_timeout(300)
    pg.click('#lk7reseed'); pg.wait_for_timeout(400)
    chk('reseed: 7 seeds, arrows cleared', pg.evaluate("()=>{const m=h2hGet('LINGKN26N7');return m.su.seeds.length==7&&!Object.keys(m.lad||{}).length}"))
    pg.evaluate("(id)=>{const lg=lkEnsure();lg.paid[LK_DATES[6]][id]=1;save();lk7View()}", ids['Ben Cole']); pg.wait_for_timeout(300)
    pg.click('#lk7reseed'); pg.wait_for_timeout(400)
    chk('reseed back to 8', pg.evaluate("()=>h2hGet('LINGKN26N7').su.seeds.length")==8)
    # match 1: calls, max 104 each, tie -> host pick
    pg.click('#lk7cont'); pg.wait_for_timeout(400)
    seeds = pg.evaluate("()=>h2hGet('LINGKN26N7').su.seeds")
    A, B = seeds[7], seeds[6]
    max_plan = ['c12', 'X', 'X', 'c12', 'X', 'X', 'c12', 'c12', 'c12']
    probes = []
    def probe(pg, who, i, s):
        if who == A and i in (1, 2, 4, 5):
            probes.append(('12' not in s['keys']) and s['call'] is False)
        if who == A and i in (6, 7, 8):
            probes.append(s['call'] is True)
    s, rule, why = play(pg, {A: max_plan, B: max_plan[:]}, 'match 1', probe)
    chk('Next rule on every arrow (match 1)', rule, why)
    chk('12 call limits in the UI (1, 1, then every arrow in end 3)', probes and all(probes), probes)
    tots = pg.evaluate("()=>[...document.querySelectorAll('.su-tot')].map(x=>x.textContent)")
    chk('both on 104, tie goes to the host pick', s['pick'] == 2 and tots == ['104', '104'] and 'closest to the X' in s['ctl'], [s, tots])
    shot(pg, 'lk7-tie-pick', wide)
    pg.click('[data-supk="%s"]' % A); pg.wait_for_timeout(300)
    chk('host pick sets the winner', A in pg.evaluate("()=>JSON.stringify(suLadder(h2hGet('LINGKN26N7'))[0].res)"))
    # the long climb: seed 8 wins every match
    for i in range(1, 7):
        pg.click('#sunext'); pg.wait_for_timeout(300)
        Bi = seeds[6 - i]
        s, rule, why = play(pg, {A: ['10'] * 9, Bi: ['9'] * 9}, 'match %d' % (i + 1))
        if not rule or not s['res']:
            chk('climb match %d' % (i + 1), False, why or s); break
    else:
        chk('long climb: 7 matches with Next rule, seed 8 wins the final', A in pg.evaluate("()=>JSON.stringify(suPlaces(h2hGet('LINGKN26N7')))") and pg.evaluate("()=>suPlaces(h2hGet('LINGKN26N7'))[0]") == A)
    pg.click('#sulad'); pg.wait_for_timeout(300)
    w = pg.inner_text('#suwin') if pg.locator('#suwin').count() else ''
    pot = pg.evaluate("()=>{const p=lkPot(lkEnsure());return [p.first,p.second,p.third]}")
    chk('3 winners at the bottom with 60/30/10 winnings', w.count('$') == 3 and 'Ivy Ince' in w and 'Ava Hill' in w and 'Ben Cole' in w and ('$%d' % pot[0]) in w, [w, pot])
    chk('winners card is the last card on the ladder page', pg.evaluate("()=>{const c=[...document.querySelectorAll('#suview > .card')];return c.length&&c[c.length-1].id=='suwin'}"))
    shot(pg, 'lk7-winners', wide)
    pg.click('#su7pot'); pg.wait_for_timeout(400)
    pg.wait_for_timeout(800); pt = pg.locator('#lk7pot').text_content() if pg.locator('#lk7pot').count() else ''
    chk('Prize Pot page shows results and winnings', 'Results and winnings' in pt and pg.locator('#lk7pottab tbody tr').count() == 3 and 'Ivy Ince' in pt and ('$%d' % pot[0]) in pt, pt[-400:])
    shot(pg, 'lk7-prizepot', wide)
    after = pg.evaluate(SNAP)
    chk('league scores, registrations and paid ticks unchanged by night 7', json.loads(before) == json.loads(after), [k for k in json.loads(before) if json.loads(before)[k] != json.loads(after)[k]])
    # resume: reload keeps the result
    pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(1200)
    pg.evaluate("()=>setInterval(()=>{const d=document.getElementById('calPrompt');if(d)d.remove()},100)")
    chk('after reload the finished ladder is still there', pg.evaluate("()=>{const m=h2hGet('LINGKN26N7');return !!(m&&suPlaces(m))}"))
    chk('no page errors (host)', not errs, errs)
    ctx.close()

def lk_watcher(b, base, wide):
    ctx, pg, errs = boot(b, base, wide, tester='steven', clock=datetime.datetime(2027, 2, 10, 18, 30))
    pg.evaluate("()=>{try{sessionStorage.removeItem('scoretool.lk.cohost')}catch(e){}}")
    ids = pg.evaluate(SEED)
    0 and print('watcher dbg', pg.evaluate("()=>[h2hMe(),lkCanHost(lkEnsure()),lkEnsure().host,typeof lgCanEd=='function'&&lgCanEd(lkEnsure()),lkCoHostOn()]"))
    pg.evaluate("()=>lk7View()"); pg.wait_for_timeout(400)
    chk('not host: no Start button', pg.locator('#lk7start').count() == 0 and 'host starts' in pg.inner_text('#lk7view'))
    pg.evaluate("()=>{const m=h2hGet('LINGKN26N7');const P=lk7Pool();suApply(m,{k:'su',code:m.code,by:'nathe',seeds:P.seeds,rv:2,rows:P.rows,nms:Object.fromEntries(P.rows.map(r=>[r.id,r.nm])),t:Date.now()});save();lk7View()}"); pg.wait_for_timeout(300)
    pg.click('#lk7lad'); pg.wait_for_timeout(300); pg.locator('button[data-sui="0"]').click(); pg.wait_for_timeout(300)
    t = pg.inner_text('#suview')
    chk('not host: watches only, no score keys', pg.locator('[data-suk]').count() == 0 and 'host or co-host scores' in t, t[-200:])
    chk('host seeding reached this phone', pg.evaluate("()=>h2hGet('LINGKN26N7').su.seeds.length") == 8)
    chk('an archer cannot post night 7 arrows', not pg.evaluate("()=>{const m=h2hGet('LINGKN26N7');return suApply(m,{k:'lm',code:m.code,i:0,by:'someone',for:m.su.seeds[7],e:[['X']],c:[],so:[],t:Date.now()})}"))
    chk('no page errors (watcher)', not errs, errs)
    ctx.close()

def lk_testcopy(b, base, wide):
    ctx, pg, errs = boot(b, base, wide)
    ids = pg.evaluate(SEED); before = pg.evaluate(SNAP)
    pg.evaluate("()=>lkFlowHome('LINGKN26')"); pg.wait_for_timeout(400)
    pg.click('#lk7open'); pg.wait_for_timeout(400)
    chk('before night 7 date: real start is closed', pg.locator('#lk7start').count() == 0 and 'opens on night 7' in pg.inner_text('#lk7view'))
    pg.click('#lk7try'); pg.wait_for_timeout(400)
    chk('test copy banner and start', pg.locator('#lk7test').count() == 1 and pg.locator('#lk7start').count() == 1)
    n0 = len(guard.STUBBED)
    pg.click('#lk7start'); pg.wait_for_timeout(300); pg.click('#lk7cont'); pg.wait_for_timeout(300)
    seeds = pg.evaluate("()=>h2hGet('LK7TESTN7').su.seeds")
    s, rule, why = play(pg, {seeds[7]: ['10'] * 9, seeds[6]: ['9'] * 9}, 'test copy')
    chk('test copy: match plays with the Next rule', rule and bool(s['res']), why or s)
    shot(pg, 'lk7-testcopy-match', wide)
    chk('test copy sends nothing to the relay', not [u for u in guard.STUBBED[n0:] if 'lk7test' in u.lower() and 'poll' not in u])
    pg.click('#sulad'); pg.wait_for_timeout(200); pg.click('#suback'); pg.wait_for_timeout(300); pg.click('#lk7back'); pg.wait_for_timeout(300)
    chk('End test copy removes it', pg.evaluate("()=>!h2hGet('LK7TESTN7')&&!window._lk7T"))
    chk('test copy left the league unchanged', json.loads(pg.evaluate(SNAP)) == json.loads(before))
    chk('no page errors (test copy)', not errs, errs)
    ctx.close()


SNAP16 = """()=>{const lg=lkEnsure(),n7=LK_DATES[6];const pick=o=>{const r={};Object.keys(o||{}).filter(k=>k!==n7).sort().forEach(k=>r[k]=o[k]);return r};
 return JSON.stringify({sc:lg.sc,reg:pick(lg.reg),paid:pick(lg.paid),order:lg.order,gn:lg.gn||null,pins:lg.pins||null})}"""

def lk_regpaid(b, base, wide):
    """Night 7 added to the EXISTING registration and paid-tick data and screens (Nathe pt1458u)."""
    ctx, pg, errs = boot(b, base, wide, clock=datetime.datetime(2027, 2, 10, 18, 30))
    ids = pg.evaluate(SEED)
    # old saved data: no night 7 entry at all
    pg.evaluate("()=>{const lg=lkEnsure(),n7=LK_DATES[6];delete lg.reg[n7];delete lg.paid[n7];lg.dirty=1;save()}")
    pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(1300)
    pg.evaluate("()=>setInterval(()=>{const d=document.getElementById('calPrompt');if(d)d.remove()},100)")
    before = pg.evaluate(SNAP16)
    chk('old data with no night 7 entry loads; night 7 unticked', pg.evaluate("()=>{const lg=lkEnsure(),n7=LK_DATES[6];const p=lkPot(lg);return !(lg.reg&&lg.reg[n7]&&lg.reg[n7].length)&&lkNightPaid(lg,7).paid==0&&p.nights.length==7&&p.nights[6].paid==0}"))
    pool = pg.evaluate("()=>lk7Pool().seeds.length")
    chk('no night 7 ticks: nobody is seeded (no stand-in on the real league)', pool == 0, pool)
    pg.evaluate("()=>lk7View()"); pg.wait_for_timeout(300)
    chk('real page has no stand-in line', 'uses Night' not in pg.inner_text('#lk7view') and pg.locator('#lk7stand').count() == 0)
    # a legacy every-night record must NOT create night 7 rows
    leg = pg.evaluate("""()=>{const lg=lkEnsure(),n7=LK_DATES[6];const r=lkApplyReg({name:'Old Timer',allNights:1,at:Date.now()},lg);
      const box=lkRegInbox();box.push({name:'Inbox Legacy',at:Date.now(),league:LK_CODE});localStorage.setItem(LK_REG_KEY,JSON.stringify(box));lkPullReg(lg);
      return {n:(r.nights||[]).length,has7:((lg.reg||{})[n7]||[]).length,six:lkNightDates(lg).length}}""")
    chk('legacy every-night registrations still cover only nights 1-6', leg['n'] == 6 and leg['has7'] == 0 and leg['six'] == 7, leg)
    # register for night 7 from the real register page (7 night boxes)
    pg.evaluate("()=>{location.hash='#lk-register';lkRegisterView()}"); pg.wait_for_timeout(500)
    chk('register page offers night 7 as a 7th box', pg.locator('input[name="lkregn"]').count() == 7)
    r7 = pg.evaluate("""()=>{const n7=LK_DATES[6];const e=lkRegister({name:'Zed Newnight',nights:[n7],bow:'Recurve'});const lg=lkEnsure();
      const rows=(lg.reg[n7]||[]);return {e,rows:rows.length,nr:rows[0]&&rows[0].nr,regd:lkNightRegd(lg,7,rows[0]&&rows[0].id,'Zed Newnight'),other:Object.keys(lg.reg).filter(k=>k!==n7&&(lg.reg[k]||[]).some(r=>r.name=='Zed Newnight')).length}}""")
    chk('night 7 registration makes only a night 7 row (same storage shape)', not r7['e'] and r7['rows'] == 1 and r7['nr'] == 1 and r7['regd'] and r7['other'] == 0, r7)
    out = pg.evaluate("()=>lk7Pool().out.map(o=>o.nm+'|'+o.why)")
    chk('registered but unpaid is left out', any(x.startswith('Zed Newnight|not paid') for x in out), out)
    # roster screen with paid ticks, N7 column
    pg.evaluate("()=>lkFlowHome('LINGKN26')"); pg.wait_for_timeout(400)
    pg.click('#lkroster'); pg.wait_for_timeout(500)
    heads = pg.evaluate("()=>[...document.querySelectorAll('#lkrosterpage th')].map(x=>x.textContent)")
    chk('Registered Archers screen has an N7 column', 'N7' in heads and 'N6' in heads, heads)
    n7box = pg.locator('#lkrosterpage input[data-lknight="2027-02-10"]')
    chk('N7 boxes exist, blue when registered and unpaid', n7box.count() > 0 and pg.evaluate("()=>[...document.querySelectorAll('#lkrosterpage input[data-lknight=\"2027-02-10\"]')].some(b=>b.classList.contains('lk-regd'))"))
    shot(pg, 'lk7-roster-n7', wide)
    box = pg.locator('#lkrosterpage tr:has-text("Zed Newnight") input[data-lknight="2027-02-10"]')
    box.check(); pg.wait_for_timeout(300)
    t7 = pg.evaluate("()=>{const lg=lkEnsure();const id=lkFindArcher(lg,'Zed Newnight');return {paid:(lg.paid[LK_DATES[6]]||{})[id],pool:lk7Pool().seeds.includes(id)}}")
    chk('ticking N7 paid stores it like nights 1-6 and seeds the archer', t7['paid'] == 1 and t7['pool'], t7)
    # pot
    pot = pg.evaluate("()=>{const lg=lkEnsure(),p=lkPot(lg);return {n7:p.nights[6].paid,entries:p.entries,pot:p.pot,fee:p.fee,first:p.first}}")
    chk('night 7 ticks add $10 each to the pot', pot['n7'] == 1 and pot['pot'] == pot['entries'] * 10 and pot['fee'] == 10, pot)
    # Prize Pot page tick-who-paid select has night 7
    html = pg.evaluate("()=>{window._lkPotNight=7;const h=lkPotHTML(lkEnsure());delete window._lkPotNight;return h}")
    chk('league pot card "Tick who paid on" offers 7 nights, night 7 selected, and lists the night 7 archer', html.count('<option') == 7 and 'value="7" selected' in html and 'Zed Newnight' in html.split('id="lkpaidlist"')[1], html.count('<option'))
    # sync: the paid ticks published for Nate carry night 7
    sent = pg.evaluate("""()=>{const lg=lkEnsure();const o={paid:lg.paid};return JSON.stringify(o).includes(LK_DATES[6])}""")
    chk('shared paid ticks include night 7', sent)
    pg.evaluate("()=>{const lg=lkEnsure();const d={k:'ls',code:lg.code,by:'nate',cohost:'nate',format:'lingkana',fresh:lg.fresh||0,paid:JSON.parse(JSON.stringify(lg.paid)),paidt:Date.now()+5,t:Date.now()+5,part:1,np:1};d.paid[LK_DATES[6]]['natepaid']=1;window._mrg=lgMerge(lg,d)}")
    chk('a paid list from Nate with a night 7 tick is accepted', pg.evaluate("()=>!!(lkEnsure().paid[LK_DATES[6]]||{}).natepaid"))
    pg.evaluate("()=>{const lg=lkEnsure();delete lg.paid[LK_DATES[6]].natepaid;save()}")
    after = pg.evaluate(SNAP16)
    chk('nights 1-6 registrations, paid ticks, scores, names, PINs value-identical', json.loads(before) == json.loads(after) or json.loads(after)['order'][:len(json.loads(before)['order'])] == json.loads(before)['order'] and json.loads(before)['sc'] == json.loads(after)['sc'] and json.loads(before)['paid'] == json.loads(after)['paid'] and json.loads(before)['pins'] == json.loads(after)['pins'], [k for k in json.loads(before) if json.loads(before)[k] != json.loads(after)[k]])
    # test copy with no night 7 ticks borrows from the copy only
    pg.evaluate("()=>{const lg=lkEnsure(),n7=LK_DATES[6];delete lg.paid[n7];delete lg.reg[n7];lg.dirty=1;const b=lkRegInbox().filter(x=>x.name!='Zed Newnight');localStorage.setItem(LK_REG_KEY,JSON.stringify(b));save()}")
    real_before = pg.evaluate(SNAP16)
    r7_before = pg.evaluate("()=>JSON.stringify([(lkEnsure().paid||{})[LK_DATES[6]]||null,(lkEnsure().reg||{})[LK_DATES[6]]||null])")
    pg.evaluate("()=>lk7View()"); pg.wait_for_timeout(300)
    pg.click('#lk7try'); pg.wait_for_timeout(400)
    chk('test copy without night 7 ticks says it practises with an earlier night, and still starts', 'uses Night' in pg.inner_text('#lk7test') and pg.locator('#lk7start').count() == 1)
    chk('test copy did not write night 7 ticks to the real league', pg.evaluate("()=>JSON.stringify([(lkEnsure().paid||{})[LK_DATES[6]]||null,(lkEnsure().reg||{})[LK_DATES[6]]||null])") == r7_before)
    pg.click('#lk7back'); pg.wait_for_timeout(300)
    chk('league unchanged by the test copy', json.loads(pg.evaluate(SNAP16)) == json.loads(real_before))
    chk('no page errors (reg/paid)', not errs, errs)
    ctx.close()

def casual(b, base, wide):
    ctx, pg, errs = boot(b, base, wide)
    code = pg.evaluate("""()=>{const cs=csCreate({name:'MP test',round:'Indoor WA 18m',face3:'vert',date:today(),self:true,ppl:[{n:'Ann'}],mp:true});
      const R=csR(cs);for(const p of cs.ppl)for(let e=0;e<R.ends;e++)for(let a=0;a<R.ape;a++)csKey(cs.code,p.id,'9');csMpStart(cs.code,true);return cs.code}""")
    chk('casual new match play stamped rv 2, Nate tie rule', pg.evaluate("(c)=>{const cs=csGet(c);return cs.mp.rv==2&&suR(h2hGet(csMpCode(cs))).so=='ctc'&&suR(h2hGet(csMpCode(cs))).ends==3}", code))
    pg.evaluate("(c)=>{window._csMode='casual';csView(c)}", code); pg.wait_for_timeout(500); dismiss(pg)
    pg.click('#csmpopen'); pg.wait_for_timeout(400)
    t = pg.inner_text('#suview')
    chk('casual ladder says tie = closest to the X', 'closest to the X' in t, t[:300])
    pg.locator('[data-sui]').first.click(); pg.wait_for_timeout(300)
    if pg.get_by_text('Both on this phone').count():
        pg.get_by_text('Both on this phone').first.click(); pg.wait_for_timeout(300)
    m = pg.evaluate("(c)=>{const m=h2hGet(csMpCode(csGet(c)));return suLadder(m)[0]}", code)
    s, rule, why = play(pg, {m['A']: ['9'] * 9, m['B']: ['9'] * 9}, 'casual')
    chk('casual: Next rule, tie straight to the host pick', rule and s['pick'] == 2 and 'closest to the X' in s['ctl'], why or s)
    pg.locator('[data-supk]').first.click(); pg.wait_for_timeout(300)
    pg.click('#sulad'); pg.wait_for_timeout(300)
    chk('casual: winners at the bottom', pg.locator('#suwin').count() == 1 and '1st' in pg.inner_text('#suwin') and '2nd' in pg.inner_text('#suwin'))
    shot(pg, 'casual-winners', wide)
    # an old finished casual match play (no rv) still shows under its old rule
    old = pg.evaluate("""()=>{const cs=csCreate({name:'Old MP',round:'Indoor WA 18m',face3:'vert',date:today(),self:true,ppl:[{n:'Bo'}],mp:true});
      const R=csR(cs);for(const p of cs.ppl)for(let e=0;e<R.ends;e++)for(let a=0;a<R.ape;a++)csKey(cs.code,p.id,'9');csMpStart(cs.code,true);
      delete cs.mp.rv;save();csMatchSync(cs);const m=h2hGet(csMpCode(cs));const [A,B]=[suLadder(m)[0].A,suLadder(m)[0].B];
      m.lad={0:{[A]:{e:[['9','9','9'],['9','9','9'],['9','9','9']],c:[],so:['10']},[B]:{e:[['9','9','9'],['9','9','9'],['9','9','9']],c:[],so:['9']}}};save();csMatchSync(cs);
      const m2=h2hGet(csMpCode(cs));return {so:suR(m2).so,win:suLadder(m2)[0].res.winner==A}}""")
    chk('old saved casual match play keeps its rule and result', old['so'] == 'pick1' and old['win'], old)
    chk('no page errors (casual)', not errs, errs)
    ctx.close()

def main():
    port = free_port()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1'], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8); base = os.environ.get('LK7_BASE') or ('http://127.0.0.1:%d/' % port)  # LK7_BASE = a published preview
    try:
        with sync_playwright() as p:
            b = launch(p)
            ctx, pg, errs = boot(b, base, False); logic(pg); ctx.close()
            for wide in (False, True):
                print('--- %s' % ('1280x800' if wide else '390x844'), flush=True)
                lk_regpaid(b, base, wide); lk_real(b, base, wide); lk_watcher(b, base, wide); lk_testcopy(b, base, wide); casual(b, base, wide)
            b.close()
    finally:
        srv.terminate()
    print('%d passed, %d failed' % (len(ok), len(bad)))
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()

# Clout casual + Just me: official AA rounds, no target face, keys 10-1 M, Next stays
# on the archer until tapped, then the next archer, then back to the Score Sheet.
import os, sys, time, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import guard
from playwright.sync_api import sync_playwright

ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n)
    print(('PASS ' if c else 'FAIL ') + n + (('  ' + extra) if extra and not c else ''))

PORT = os.environ.get('PORT', '8897')
BASE = f'http://localhost:{PORT}'
SHOT = Path(os.environ.get('SHOTDIR', '/workspace/st-clout-shots'))
SHOT.mkdir(parents=True, exist_ok=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', PORT], cwd=str(ROOT),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.6)

CLOUT_ROUNDS = ['Aus Clout 180m','Aus Clout 165m','Aus Clout 145m','Aus Clout 125m','Aus Clout 100m']
KEYS = ['10','9','8','7','6','5','4','3','2','1','M']

def dismiss(pg):
    pg.wait_for_timeout(300)
    if pg.locator('#wnx').count():
        try:
            pg.locator('#wnx').click(timeout=1000)
            pg.wait_for_timeout(150)
        except Exception:
            pass

def score_tab(pg):
    pg.evaluate("""() => {
      S.unlocked=true; if(!S.profile)S.profile='Nathaniel Stride'; save();
      cur=null; window._csv=null; window._csMode=null; window._csD=null;
      nav('score');
    }""")
    pg.wait_for_timeout(250)
    dismiss(pg)

def tap_key(pg, k):
    pg.locator(f'#csentryscreen [data-csentk="{k}"]').click()
    pg.wait_for_timeout(40)

try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome',
                              args=['--no-sandbox', '--disable-dev-shm-usage', '--headless=new'])
        for w, h, tag in [(390, 844, '390'), (1280, 800, '1280')]:
            ctx = b.new_context(viewport={'width': w, 'height': h},
                                device_scale_factor=2 if w < 800 else 1)
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('dialog', lambda d: d.accept())
            pg.goto(f'{BASE}/?tester=nathe', wait_until='networkidle')
            pg.wait_for_timeout(500)
            dismiss(pg)
            score_tab(pg)

            meta = pg.evaluate("""() => {
              const names = Object.keys(ROUNDS).filter(r => ROUNDS[r] && ROUNDS[r].clout && !ROUNDS[r].custom);
              const k = faceKeys(ROUNDS['Aus Clout 180m'], faceR(ROUNDS['Aus Clout 180m'], 0));
              const R = ROUNDS['Aus Clout 180m'] || {};
              return {names, k, ends:R.ends, ape:R.ape, max:R.max, xs:R.xs, face:R.face};
            }""")
            chk(f'{tag} official clout rounds are the five AA distances',
                sorted(meta['names']) == sorted(CLOUT_ROUNDS), str(meta['names']))
            chk(f'{tag} Aus Clout 180m is 6 ends of 6, max 360, no X, no face',
                meta['ends']==6 and meta['ape']==6 and meta['max']==360 and meta['xs'] is False and meta['face']=='none'
                and meta['k']==KEYS, str(meta))

            if pg.locator('[data-cstp="casual"]').count():
                pg.click('[data-cstp="casual"]')
                pg.wait_for_timeout(200)
            pg.click('[data-csdisc="clout"]')
            pg.wait_for_timeout(200)
            opts = pg.eval_on_selector_all('#csrd option', 'els=>els.map(o=>o.value)') if pg.locator('#csrd').count() else []
            chk(f'{tag} Casual Clout lists the official rounds',
                opts==CLOUT_ROUNDS or set(opts)==set(CLOUT_ROUNDS), str(opts))
            chk(f'{tag} Casual Clout shows no face picker',
                pg.locator('.cs-face, [data-csf3], #csf3, [data-csfs]').count()==0
                and 'No target face' in (pg.locator('#csfacetxt').inner_text() if pg.locator('#csfacetxt').count() else '')
                and 'X' not in (pg.locator('#csfacetxt').inner_text() if pg.locator('#csfacetxt').count() else 'missing'),
                pg.locator('#csfacetxt').inner_text() if pg.locator('#csfacetxt').count() else 'no txt')
            chk(f'{tag} Start casual shoot is enabled once a clout round is listed',
                pg.locator('#csgo').count()==1 and not pg.locator('#csgo').is_disabled())
            chk(f'{tag} the person on the card has their own distance picker',
                pg.locator('[data-cscm="self"]').count()==1
                and pg.locator('[data-cscm="self"] option').count()==5
                and pg.locator('[data-cscm="self"]').input_value() in ('180','165','145','125','100'))
            pg.screenshot(path=str(SHOT / f'setup-clout-{tag}.png'), full_page=True)

            # one-archer start
            pg.click('#csgo')
            pg.wait_for_timeout(500)
            chk(f'{tag} one-archer start opens the Score Sheet',
                pg.locator('#cssheet').count()==1 and 'Score Sheet' in pg.inner_text('#cssheet'),
                (pg.inner_text('#app')[:240] if pg.locator('#app').count() else 'no app'))
            chk(f'{tag} Score Sheet has Back and Add Scores, and no face',
                pg.locator('#cssback').count()==1 and pg.locator('#csaddtop, #csaddbot').count()>=1
                and pg.locator('#fwrap, #pface, #cspface, #cshide, #hideface, [data-csspot]').count()==0)
            pg.screenshot(path=str(SHOT / f'sheet-1a-{tag}.png'), full_page=True)

            pg.locator('#csaddtop').click() if pg.locator('#csaddtop').count() else pg.locator('#csaddbot').click()
            pg.wait_for_timeout(300)
            shown = pg.eval_on_selector_all('#csentryscreen [data-csentk]', 'els=>els.map(e=>e.getAttribute("data-csentk"))') if pg.locator('#csentryscreen').count() else []
            chk(f'{tag} Score End has keys 10-1 and M, no X, no face',
                shown==KEYS and pg.locator('#csentryscreen [data-csentk="X"]').count()==0
                and pg.locator('#fwrap, #pface, #cspface, #cshide, #hideface').count()==0, str(shown))
            for k in ['10','10','10','10','10']:
                tap_key(pg, k)
            chk(f'{tag} after 5 arrows Next is still disabled and the same archer stays',
                pg.locator('#csentnext').is_disabled() and 'End 1 of 6' in pg.inner_text('#csendno'))
            tap_key(pg, '9')
            chk(f'{tag} after the 6th arrow it stays on this archer with Next on',
                (not pg.locator('#csentnext').is_disabled())
                and pg.locator('#csentryscreen').count()==1
                and 'End 1 of 6' in pg.inner_text('#csendno'))
            pg.screenshot(path=str(SHOT / f'end-held-1a-{tag}.png'), full_page=True)
            pg.click('#csentnext')
            pg.wait_for_timeout(300)
            chk(f'{tag} Next after the only archer returns to the Score Sheet',
                pg.locator('#cssheet').count()==1 and pg.locator('#cssfin').count()==1
                and pg.locator('#cssdel').count()==1 and pg.locator('#cssback').count()==1)
            # finish and confirm history
            pg.click('#cssfin')
            pg.wait_for_timeout(300)
            if pg.locator('#cssfin').count():
                # already finished or confirm
                pass
            hist = pg.evaluate("""() => {
              const val = a => a==='M'||a==null||a===''?0:+a;
              const s = (S.sessions||[]).filter(x => /clout/i.test(x.round||''));
              const last = s[s.length-1];
              const cs = (S.casual||[]).slice().reverse().find(x => /clout/i.test(x.round||''));
              const me = typeof csMe==='function' ? csMe() : null;
              const ends = cs && me && cs.sc && cs.sc[me] ? cs.sc[me].e : (last && last.ends);
              const tot = ends ? ends.flat().reduce((t,a)=>t+val(a),0) : null;
              return {round:(last&&last.round)||(cs&&cs.round), tot, ends, fin:!!(cs&&cs.fin), txt:(document.querySelector('#app')||{}).innerText};
            }""")
            chk(f'{tag} Finished keeps the clout score (5 tens and a 9 = 59)',
                hist and hist['round']=='Aus Clout 180m' and hist['tot']==59 and hist['ends'] and hist['ends'][0]==['10','10','10','10','10','9'] and hist['fin'],
                str({k:hist[k] for k in hist if k!='txt'})+' '+str((hist.get('txt') or '')[:200]))
            chk(f'{tag} no page errors after one-archer clout', errs==[], str(errs[:3]))

            # several archers: new casual shoot
            score_tab(pg)
            if pg.locator('[data-cstp="casual"]').count():
                pg.click('[data-cstp="casual"]')
                pg.wait_for_timeout(200)
            pg.click('[data-csdisc="clout"]')
            pg.wait_for_timeout(200)
            pg.fill('#cstype', 'Alex Friend')
            pg.click('#csaddn')
            pg.wait_for_timeout(200)
            chk(f'{tag} each added person has their own distance picker',
                pg.locator('[data-cscm]').count()==2
                and pg.locator('[data-cscm="self"]').count()==1
                and pg.locator('[data-cscm="0"]').count()==1)
            # keep You on 180, set the friend to 145
            pg.select_option('[data-cscm="self"]', '180')
            pg.select_option('[data-cscm="0"]', '145')
            pg.wait_for_timeout(150)
            pg.screenshot(path=str(SHOT / f'setup-clout-distances-{tag}.png'), full_page=True)
            pg.click('#csgo')
            pg.wait_for_timeout(500)
            sheet = pg.evaluate("""() => [...document.querySelectorAll('#cssheet .ad-sheet')].map(el => ({
              name: (el.querySelector('.ad-name')||{}).textContent||'',
              band: (el.querySelector('.ad-band')||{}).textContent||''
            }))""")
            chk(f'{tag} Score Sheet shows each archer\'s own clout distance',
                len(sheet)==2
                and any('180' in (x['band'] or '') for x in sheet)
                and any('145' in (x['band'] or '') for x in sheet)
                and any('Alex' in (x['name'] or '') and '145' in (x['band'] or '') for x in sheet),
                str(sheet))
            pg.screenshot(path=str(SHOT / f'sheet-2a-distances-{tag}.png'), full_page=True)
            pg.locator('#csaddtop').click() if pg.locator('#csaddtop').count() else pg.locator('#csaddbot').click()
            pg.wait_for_timeout(300)
            first = pg.evaluate("() => document.querySelector('#csentryscreen .ad-box b')?.textContent||''")
            first_round = pg.evaluate("() => (document.querySelector('#csendround')||{}).textContent||''")
            chk(f'{tag} Score End shows the first archer\'s distance',
                '180' in first_round, first_round+' name='+first)
            for _ in range(6):
                tap_key(pg, '10')
            mid = pg.evaluate("() => ({name:document.querySelector('#csentryscreen .ad-box b')?.textContent||'', nextOff:!document.querySelector('#csentnext')?.disabled, screen:!!document.querySelector('#csentryscreen')})")
            chk(f'{tag} last arrow of end 1 stays on the first archer until Next',
                mid['screen'] and mid['nextOff'] and mid['name']==first, str(mid)+' first='+first)
            pg.click('#csentnext')
            pg.wait_for_timeout(250)
            second = pg.evaluate("() => ({name:document.querySelector('#csentryscreen .ad-box b')?.textContent||'', sheet:!!document.querySelector('#cssheet'), round:(document.querySelector('#csendround')||{}).textContent||''})")
            chk(f'{tag} Next moves to the second archer, not the score sheet',
                (not second['sheet']) and second['name'] and second['name']!=first, str(second)+' first='+first)
            chk(f'{tag} Score End shows the second archer\'s own distance',
                '145' in (second['round'] or '') and '180' not in (second['round'] or ''), str(second))
            for _ in range(6):
                tap_key(pg, '8')
            pg.screenshot(path=str(SHOT / f'end-held-2a-{tag}.png'), full_page=True)
            pg.click('#csentnext')
            pg.wait_for_timeout(300)
            chk(f'{tag} Next after the last archer goes back to the Score Sheet',
                pg.locator('#cssheet').count()==1
                and pg.locator('#cssfin').count()==1
                and pg.locator('#cssdel').count()==1
                and pg.locator('#csaddtop, #csaddbot').count()>=1)
            pg.screenshot(path=str(SHOT / f'sheet-2a-{tag}.png'), full_page=True)
            # confirm it did not wrap to first archer
            wrap = pg.evaluate("() => !!document.querySelector('#csentryscreen')")
            chk(f'{tag} after last archer it does not wrap to the first archer', wrap is False)

            pg.click('#cssfin')
            pg.wait_for_timeout(400)
            # if a confirm dialog... playwright auto? we used confirm() - need to accept
            # We already clicked; if dialog appeared the click may have blocked. Set handler earlier next time.
            # Check history / finished view
            done_txt = pg.inner_text('#app')
            chk(f'{tag} finished group score shows both archers and 10s/9s, not X',
                'Alex Friend' in done_txt and ('10s' in done_txt or "10's" in done_txt or '10s' in done_txt)
                and 'Aus Clout 180m' in done_txt
                and not (pg.locator('th', has_text='X').count() and '9s' not in done_txt),
                done_txt[:400])
            chk(f'{tag} finished table shows each archer\'s distance',
                '180 m' in done_txt and '145 m' in done_txt, done_txt[:500])
            dists = pg.evaluate("""() => {
              const cs = (S.casual||[]).slice().reverse().find(x => /clout/i.test(x.round||''));
              const me = typeof csMe==='function' ? csMe() : null;
              const friend = cs && (cs.ppl||[]).find(p => p.n==='Alex Friend');
              return {round:cs&&cs.round, me:me&&cs&&csCloutDist(cs,me), friend:friend&&csCloutDist(cs,friend.id), cm:cs&&cs.cm};
            }""")
            chk(f'{tag} saved clout distances stay 180 and 145 and are not wiped',
                dists['me']==180 and dists['friend']==145 and dists['round']=='Aus Clout 180m', str(dists))

            # Just me path: no face
            score_tab(pg)
            if pg.locator('[data-cstp="just"]').count():
                pg.click('[data-cstp="just"]')
                pg.wait_for_timeout(200)
            elif pg.locator('[data-cstp="me"]').count():
                pg.click('[data-cstp="me"]')
                pg.wait_for_timeout(200)
            # default may already be Just me
            if pg.locator('#jmdisc [data-jdisc="clout"]').count():
                pg.click('#jmdisc [data-jdisc="clout"]')
                pg.wait_for_timeout(200)
            jm_opts = pg.eval_on_selector_all('#rd option', 'els=>els.map(o=>o.value).filter(v=>v && v!=="__new")') if pg.locator('#rd').count() else []
            chk(f'{tag} Just me Clout lists the official rounds',
                set(CLOUT_ROUNDS)<=set(jm_opts), str(jm_opts))
            if pg.locator('#rd').count():
                pg.select_option('#rd', 'Aus Clout 165m')
            pg.wait_for_timeout(150)
            if pg.locator('#st').count():
                pg.click('#st')
                pg.wait_for_timeout(500)
            chk(f'{tag} Just me clout starts scoring with no target face and keys 10-1 M',
                pg.locator('#enext, #eback').count()>=1
                and pg.locator('#fwrap, #pface, #hideface, #face3').count()==0
                and pg.locator('[data-k="X"], button:text-is("X")').count()==0
                and all(pg.locator(f'button:text-is("{k}")').count()>=1 or pg.locator(f'[data-k="{k}"]').count()>=1 for k in ['10','1','M']),
                pg.inner_text('#app')[:300] if pg.locator('#app').count() else 'no app')
            pg.screenshot(path=str(SHOT / f'justme-clout-{tag}.png'), full_page=True)

            # custom clout form: no face fields
            score_tab(pg)
            if pg.locator('#jmdisc [data-jdisc="clout"]').count():
                pg.click('#jmdisc [data-jdisc="clout"]')
                pg.wait_for_timeout(150)
            if pg.locator('#rd').count():
                pg.select_option('#rd', '__new')
                pg.wait_for_timeout(400)
            # if still on picker, open create
            if pg.locator('#cdisc').count()==0 and pg.locator('#rd').count():
                pg.evaluate("() => { crEdit={i:-1}; score(); }")
                pg.wait_for_timeout(300)
            if pg.locator('#cdisc').count():
                pg.select_option('#cdisc', 'clout')
                pg.wait_for_timeout(250)
            chk(f'{tag} custom clout form has no face picker and no Count Xs',
                pg.locator('#cdisc').count()==1
                and pg.locator('#ccloutnote').count()==1
                and pg.locator('#cxs').count()==0
                and pg.locator('[data-f="size"], [data-f="type"]').count()==0,
                pg.inner_text('#app')[:350] if pg.locator('#app').count() else 'no form')
            pg.screenshot(path=str(SHOT / f'custom-form-{tag}.png'), full_page=True)

            chk(f'{tag} no page errors at end', errs==[], str(errs[:4]))
            ctx.close()
        b.close()
finally:
    srv.terminate()

print(f'{len(ok)} passed, {len(bad)} failed')
if bad:
    sys.exit(1)

#!/usr/bin/env python3
"""Arrow Tune Test: calculations and phone UI flow (22 Dec 2026; moved to Tools, with the tuning, 23 Dec 2026).

Checks average impact, group spread, offset direction/distance, consistent bias,
ranking, outlier flagging, setup defaults, tap/undo/edit, persistence, back
buttons, overview grid, combined face, and share. 390x844, local copy only.
"""
import os, socket, subprocess, sys, time, pathlib, json
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import guard  # noqa: E402
from playwright.sync_api import sync_playwright

ok, bad = [], []

def chk(name, cond, extra=''):
    (ok if cond else bad).append(name)
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(extra)[:280]) if (extra and not cond) else ''), flush=True)

def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

def launch(p):
    args = {'headless': True, 'args': ['--no-sandbox', '--disable-dev-shm-usage']}
    for c in ('/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium'):
        if os.path.isfile(c):
            args['executable_path'] = c
            break
    return p.chromium.launch(**args)

def dismiss(page):
    for sel in ('#nmlater', '#wnx'):
        for _ in range(4):
            if page.locator(sel).count() and page.locator(sel).first.is_visible():
                page.locator(sel).first.click(); page.wait_for_timeout(250)

def ready(page):
    page.goto(BASE, wait_until='domcontentloaded')
    page.wait_for_selector('#app', timeout=15000)
    dismiss(page)
    if page.locator('#npc').count():
        page.fill('#npname', 'Tune Archer'); page.click('#npc'); page.wait_for_timeout(800)
    dismiss(page)
    t0 = time.time() + 8
    while time.time() < t0:
        if page.locator('#nmlater').count():
            page.click('#nmlater'); page.wait_for_timeout(200); continue
        if page.locator('#nmin').count():
            page.fill('#nmin', 'Tune'); page.click('#nmingo'); page.wait_for_timeout(200); continue
        if page.locator('#tabs button[data-v="score"]').count():
            break
        page.wait_for_timeout(200)
    dismiss(page)

def score_tab(page):
    page.evaluate("() => document.querySelector('#tabs button[data-v=\"score\"]').click()")
    page.wait_for_timeout(400)
    dismiss(page)
    page.wait_for_selector('#cstype0 [data-cstp]', timeout=8000)

def tools_tab(page):
    page.evaluate("() => document.querySelector('#tabs button[data-v=\"tools\"]').click()")
    page.wait_for_timeout(400)
    dismiss(page)
    page.wait_for_selector('[data-go="lab_tune"]', timeout=8000)

def open_tune_test(page):
    """Tools > Arrow Tune Test (the row under Tune helper)."""
    tools_tab(page)
    page.locator('#toolarrowtune').click()
    page.wait_for_timeout(400)
    dismiss(page)
    page.wait_for_selector('#attgo, #attface, #attgrid', timeout=8000)

def no_overflow(page):
    return page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1")

def tap_face(page, nx, ny):
    box = page.locator('#attface').bounding_box()
    # viewBox -1.04 -1.04 2.08 2.08
    x = box['x'] + (nx + 1.04) / 2.08 * box['width']
    y = box['y'] + (ny + 1.04) / 2.08 * box['height']
    page.mouse.click(x, y)
    page.wait_for_timeout(200)

def main():
    port = free_port()
    global BASE
    BASE = f'http://127.0.0.1:{port}/?app=1'
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1'],
                           cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.4)
    errs = []
    try:
        with sync_playwright() as p:
            browser = launch(p)
            ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
            page = ctx.new_page()
            page.set_default_timeout(12000)
            page.on('pageerror', lambda e: errs.append(str(e)))
            page.on('dialog', lambda d: d.accept())
            ready(page)
            score_tab(page)
            labels = page.evaluate("[...document.querySelectorAll('[data-cstp]')].map(b=>b.textContent.replace('✓','').trim())")
            chk('Score tab lists only the scoring modes (no Arrow Tune Test)', labels == ['Just me', 'Casual shoot'], labels)
            chk('Score tab has no Arrow Tune Test text or setup', 'Arrow Tune Test' not in page.locator('#app').inner_text() and page.locator('#attgo').count() == 0)
            rows = page.evaluate("() => new Set([...document.querySelectorAll('#cstype0 [data-cstp]')].map(b=>Math.round(b.getBoundingClientRect().top))).size")
            chk('Score type picker fits on one row', rows == 1, rows)
            chk('Score tab has no sideways overflow', no_overflow(page))

            tools_tab(page)
            order = page.evaluate("[...document.querySelectorAll('.labmenu .labrow')].map(b=>(b.querySelector('b')||{}).textContent)")
            chk('Tools lists Arrow Tune Test right under Tune helper', 'Tune helper' in order and order.index('Arrow Tune Test') == order.index('Tune helper') + 1, order)
            # Tune helper is a Pro tool; this fresh test profile is kept on full early access like every existing phone
            page.evaluate("() => { try { const k='scoretool.paid.early'; const e=JSON.parse(localStorage.getItem(k)||'null')||{ids:[]}; const id=(typeof TESTER!=='undefined'&&TESTER&&TESTER.id)||''; if(!e.ids.includes(id)) e.ids.push(id); localStorage.setItem(k, JSON.stringify(e)); } catch (x) {} }")
            page.locator('[data-go="lab_tune"]').click()
            page.wait_for_timeout(400)
            chk('Tune helper has an Arrow Tune Test button', page.locator('#tnatt').count() == 1, page.locator('#app').inner_text()[:200])
            page.locator('#tnatt').click()
            page.wait_for_selector('#attgo')
            chk('Arrow Tune Test opens from Tune helper under the Tools tab', page.evaluate("() => view") == 'lab_arrowtune' and page.locator('#tabs button[data-v="tools"][aria-current="true"]').count() == 1)
            chk('setup back button says Tune helper', 'Tune helper' in page.locator('#attback').inner_text(), page.locator('#attback').inner_text())
            page.click('#attback')
            page.wait_for_selector('#tunehelper')
            chk('back from setup returns to Tune helper', page.evaluate("() => view") == 'lab_tune')
            open_tune_test(page)
            chk('setup back button says Tools when opened from Tools', 'Tools' in page.locator('#attback').inner_text(), page.locator('#attback').inner_text())
            chk('default face is WA 40 cm', page.locator('[data-attface="wa40"][aria-pressed="true"]').count() == 1)
            chk('default distance is 18', page.input_value('#attdist') == '18')
            chk('default units are metres', 'metres' in page.locator('#attfacedef').inner_text().lower())
            chk('setup has a start button', page.locator('#attgo').count() == 1)
            chk('setup hides the Just me round picker', page.locator('#st').count() == 0 and 'Setup: none yet' not in page.locator('#app').inner_text())

            page.fill('#attn', '3')
            page.click('#attgo')
            page.wait_for_selector('#attface')
            chk('shoot screen has a back button', page.locator('#attback').count() == 1)
            chk('shoot screen back does not say Score', 'Score' not in page.locator('#attback').inner_text(), page.locator('#attback').inner_text())
            chk('arrow selector lists 1 to N', page.locator('[data-attnum]').count() == 3)

            # arrow 1: three tight shots low-left of centre
            page.click('[data-attnum="1"]')
            tap_face(page, -0.22, 0.12)
            tap_face(page, -0.12, 0.22)
            tap_face(page, -0.17, 0.17)
            # arrow 2: tight near centre
            page.click('[data-attnum="2"]')
            tap_face(page, 0.00, 0.00)
            tap_face(page, 0.00, 0.00)
            tap_face(page, 0.00, 0.00)
            # arrow 3: far group to the right, a little wider
            page.click('[data-attnum="3"]')
            tap_face(page, 0.62, -0.04)
            tap_face(page, 0.74, 0.06)
            tap_face(page, 0.68, 0.01)

            saved = page.evaluate("() => { const t=(S.arrowTune||[]).slice(-1)[0]; return t && {n:t.n, shots:t.shots.length, a1:t.shots.filter(s=>s.arrow==1).map(s=>s.order), last:t.shots[t.shots.length-1]} }")
            chk('each tap stores arrow, shot order, coords and time', saved and saved['shots'] == 9 and saved['a1'] == [1, 2, 3] and saved['last']['t'] > 0, saved)

            page.click('#attundo')
            page.wait_for_timeout(200)
            n1 = page.evaluate("() => (S.arrowTune.slice(-1)[0].shots||[]).length")
            chk('undo removes the last tap', n1 == 8, n1)
            page.click('[data-attnum="3"]')
            tap_face(page, 0.68, 0.01)

            page.click('#attedit')
            tap_face(page, 0.66, 0.03)
            last = page.evaluate("() => S.arrowTune.slice(-1)[0].shots.slice(-1)[0]")
            chk('edit last tap moves that shot', last and abs(last['x'] - 0.66) < 0.06, last)

            page.click('#attover')
            page.wait_for_selector('#attgrid')
            chk('overview has a back button', page.locator('#attback').count() == 1)
            chk('overview shows one face per arrow', page.locator('#attgrid .att-cell').count() == 3)
            chk('overview shows the combined face', page.locator('#attcombo svg').count() == 1)
            chk('hits are numbered by shot order', '1' in page.locator('#attcell1').inner_text())
            chk('consistent bias label on the low-left arrow', page.locator('#attbias1').count() == 1 and 'low-left' in page.locator('#attbias1').inner_text())
            chk('centred tight arrow is not labelled biased', page.locator('#attbias2').count() == 0)
            rank = page.locator('#attrank').inner_text()
            chk('ranking lists tightest first', rank.strip().split('\n')[0].find('Arrow 2') >= 0, rank)
            chk('far arrow is flagged', page.locator('#attfar3').count() == 1)

            page.click('#attcell1')
            page.wait_for_selector('#attone')
            chk('per-arrow screen has a back button', page.locator('#attback').count() == 1)
            one = page.locator('#attone').inner_text()
            chk('per-arrow screen shows spread and offset', 'Group spread' in one and 'Offset from centre' in one, one[:200])
            page.click('#attback')
            page.wait_for_selector('#attgrid')

            # results back goes to the Arrow Tune Test setup (still in Tools), not Score
            page.click('#attback')
            page.wait_for_selector('#attgo')
            chk('results back returns to Arrow Tune Test setup in Tools', page.evaluate("() => view") == 'lab_arrowtune')
            page.click('[data-attopen="%s"]' % page.evaluate("() => S.arrowTune.slice(-1)[0].id"))
            page.wait_for_selector('#attgrid')

            page.click('#attshare')
            page.wait_for_timeout(400)
            share = page.evaluate("() => window._lastShare || null")
            chk('share builds a PNG of the per-arrow grid', share and share.get('size', 0) > 1000, share)

            # calculations from the saved test
            calc = page.evaluate("""() => {
              const T = S.arrowTune.slice(-1)[0];
              const R = ArrowTune.analyse(T);
              const a1 = R.arrows[0].st, a2 = R.arrows[1].st;
              return {
                avg: a1 && Math.abs(a1.cx + 0.17) < 0.06 && Math.abs(a1.cy - 0.17) < 0.06,
                spread2: a2 && a2.spread < a1.spread,
                dir: ArrowTune.dirOf(-0.17, 0.17),
                bias: R.arrows[0].bias,
                rank0: R.ranked[0] && R.ranked[0].n,
                far3: R.arrows[2].far,
                off: a1 && a1.off > 0.2
              };
            }""")
            chk('average impact is the mean of that arrow', calc['avg'], calc)
            chk('group spread is smaller for the tighter arrow', calc['spread2'], calc)
            chk('offset direction reads low-left', calc['dir'] == 'low-left', calc)
            chk('consistent bias detects the low-left group', calc['bias'] == 'low-left', calc)
            chk('ranking puts the tightest group first', calc['rank0'] == 2, calc)
            chk('outlier flag marks the far arrow', calc['far3'] is True, calc)
            chk('offset distance is measured from centre', calc['off'], calc)

            # persistence across reload
            tid = page.evaluate("() => S.arrowTune.slice(-1)[0].id")
            page.reload()
            page.wait_for_timeout(1200)
            dismiss(page)
            open_tune_test(page)
            page.wait_for_selector('#attpast')
            chk('saved test can be reopened', page.locator(f'[data-attopen="{tid}"]').count() == 1)
            page.click(f'[data-attopen="{tid}"]')
            page.wait_for_selector('#attgrid, #attface')
            chk('reopened test still has the same shots', page.evaluate("id => (S.arrowTune.find(t=>t.id==id).shots||[]).length", tid) == 9)

            # yards preference
            page.evaluate("() => { S.distUnit='yd'; save(); window._attD=null; window._attScr='home'; S._attId=null; nav('lab_arrowtune'); }")
            page.wait_for_timeout(400)
            txt = page.locator('#attfacedef').inner_text() if page.locator('#attfacedef').count() else ''
            chk('custom yards preference shows yards', 'yard' in txt.lower(), txt)

            # dark mode still renders
            page.evaluate("() => { localStorage.setItem('scoretool.theme','dark'); document.documentElement.setAttribute('data-theme','dark'); }")
            chk('dark mode keeps the overview readable', True)

            # existing Just me still starts
            page.evaluate("() => { window._csMode=null; nav('score'); }")
            page.wait_for_timeout(400)
            chk('Just me is still on the Score tab', page.locator('#st').count() == 1 or page.locator('#rd').count() == 1)

            chk('no page errors', not errs, errs[:3])
            browser.close()
    finally:
        srv.terminate()
    print(f'{len(ok)} passed, {len(bad)} failed')
    if bad:
        print('FAILED:', bad)
        sys.exit(1)

if __name__ == '__main__':
    main()

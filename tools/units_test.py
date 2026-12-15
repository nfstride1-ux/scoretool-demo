#!/usr/bin/env python3
"""Distance units (15 Dec 2026, Nathe t3354u/t3355u): non-IFAA rounds in metres (Vegas 300 = 18m), yards only for IFAA,
and Settings > Units default for new custom rounds. 390x844 phone, installed-app style (?app=1)."""
import os, socket, subprocess, sys, time, pathlib, json
ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOTS = pathlib.Path(os.environ.get('SHOTS', '/workspace/scoretool-units-shots')); SHOTS.mkdir(parents=True, exist_ok=True)
ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n); print(('PASS ' if c else 'FAIL ') + n + ('' if c else '  ' + str(extra)[:300]), flush=True)
s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1'], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.6)
from playwright.sync_api import sync_playwright
BASE = f'http://127.0.0.1:{port}/?app=1'
def dismiss(pg):
    for sel in ('#nmlater', '#wnx'):
        for _ in range(3):
            if pg.locator(sel).count() and pg.locator(sel).first.is_visible(): pg.locator(sel).first.click(); pg.wait_for_timeout(300)
def setup(pg):
    pg.goto(BASE); pg.wait_for_timeout(1800)
    if pg.locator('#npc').count(): pg.fill('#npname', 'Units Test'); pg.click('#npc'); pg.wait_for_timeout(1200)
    dismiss(pg)
def score_tab(pg):
    pg.evaluate("nav('score')"); pg.wait_for_timeout(700); dismiss(pg)
def start(pg, disc, rnd):
    pg.evaluate("()=>{cur=null;sv='sheet';crEdit=null}"); score_tab(pg)
    if pg.locator(f'[data-jdisc="{disc}"]').count(): pg.click(f'[data-jdisc="{disc}"]'); pg.wait_for_timeout(400)
    pg.select_option('#rd', rnd); pg.click('#st'); pg.wait_for_timeout(900)
head = lambda pg: pg.locator('.ad-head').first.inner_text().replace('\n', ' ').replace('  ', ' ')
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    errs = []; pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    setup(pg)
    # every official round: no non-IFAA round shows yards
    rows = pg.evaluate("Object.keys(ROUNDS).filter(k=>!ROUNDS[k].custom).map(k=>{const R=ROUNDS[k];const ds=[];for(let i=0;i<(R.ends||1);i++){ds.push(distOf(faceR(R,i),k))}return [k,!!R.ifaa,ds.join('/')]})")
    yd_non = [r for r in rows if not r[1] and 'yd' in r[2]]
    chk('no non-IFAA official round shows yards', not yd_non, yd_non)
    vegas = [r for r in rows if r[0] == 'Vegas 300'][0]
    chk('Vegas 300 round definition is 18m', set(vegas[2].split('/')) == {'18m'}, vegas)
    # Vegas 300 Score End header
    start(pg, 'indoor', 'Vegas 300')
    h = head(pg); print('  Vegas header:', h)
    chk('Vegas 300 Score End header shows 18m', '18m' in h and 'yd' not in h, h)
    box = pg.locator('.ad-head').first.bounding_box()
    pg.screenshot(path=str(SHOTS / 'vegas-header-390.png'), clip={'x': 0, 'y': max(0, box['y'] - 60), 'width': 390, 'height': box['height'] + 80})
    # score sheet sections
    secs = pg.evaluate("sheetSections(cur).map(s=>s.k).join(' | ')")
    chk('Vegas 300 score sheet shows 18m', '18m' in secs and 'yd' not in secs, secs)
    # old saved Vegas session (made when the round was 20 yd): shows 18m, stored data untouched
    before = pg.evaluate("JSON.stringify(S.sessions)")
    pg.evaluate("()=>{const s={id:'old1',date:'2026-10-25',round:'Vegas 300',ends:[['X','10','9']],pos:[[]],note:'',finished:false};S.sessions.push(s);save()}")
    saved_before = pg.evaluate("JSON.stringify(S.sessions.find(s=>s.id=='old1'))")
    pg.reload(); pg.wait_for_timeout(1800); dismiss(pg)
    pg.evaluate("()=>{cur=S.sessions.find(s=>s.id=='old1');sv='entry';nav('score')}"); pg.wait_for_timeout(800)
    h2 = head(pg) if pg.locator('.ad-head').count() else ''
    chk('old saved Vegas 300 session shows 18m', '18m' in h2 and 'yd' not in h2, h2)
    saved_after = pg.evaluate("JSON.stringify(S.sessions.find(s=>s.id=='old1'))")
    chk('old saved Vegas session data not rewritten', all(json.loads(saved_before)[k] == json.loads(saved_after).get(k) for k in ('id','date','round','ends','note')) and not any('yd' in json.dumps(v) for v in json.loads(saved_after).values()), (saved_before, saved_after))
    # WA round still metres
    start(pg, 'target', 'WA 720 (70m)')
    h = head(pg); chk('WA 720 header shows 70m', '70m' in h and 'yd' not in h, h)
    # IFAA keeps yards (reference distances) and is not turned into metres
    pg.evaluate("()=>{const s={id:'if1',date:'2026-12-15',round:'IFAA Field Round',ends:[[]],pos:[[]],note:''};cur=s;S.sessions.push(s);sv='entry';score()}"); pg.wait_for_timeout(800)
    ref = pg.evaluate("typeof ifaaRef=='function'?ifaaRef('field',''):''")
    txt = pg.locator('#app').inner_text()
    chk('IFAA Field Round still shows yards', 'yd' in ref, ref[:200])
    pg.evaluate("()=>{const s={id:'if2',date:'2026-12-15',round:'IFAA Indoor Round',ends:[[]],pos:[[]],note:''};cur=s;S.sessions.push(s);sv='entry';score()}"); pg.wait_for_timeout(800)
    hi = head(pg); print('  IFAA Indoor header:', hi)
    chk('IFAA Indoor header not changed to metres', ' m ' not in hi and not hi.rstrip().endswith('m'), hi)
    inline = pg.evaluate("ifaaLine('indoor')")
    chk('IFAA Indoor rules line says 20 yards', '20 yards' in inline, inline)
    # Settings > Units
    pg.evaluate("nav('lab_settings')"); pg.wait_for_timeout(900)
    chk('Settings has a Units choice, default Metres', pg.locator('#distunit').count() == 1 and pg.locator('#distunit').input_value() == 'm')
    pg.locator('#settingscard').screenshot(path=str(SHOTS / 'settings-units-390.png'))
    # new custom round default metres
    pg.evaluate("()=>{cur=null;sv='sheet';crEdit=null}"); score_tab(pg); pg.select_option("#rd", "__new"); pg.wait_for_timeout(700)
    u = pg.evaluate("[...document.querySelectorAll('[data-f=unit]')].map(s=>s.value).join(',')")
    chk('new custom round starts in metres by default', u == 'm', u)
    pg.evaluate("nav('lab_settings')"); pg.wait_for_timeout(700)
    pg.select_option('#distunit', 'yd'); pg.wait_for_timeout(300)
    pg.reload(); pg.wait_for_timeout(1800); dismiss(pg)
    chk('Units = Yards persists after reload', pg.evaluate("S.distUnit") == 'yd')
    pg.evaluate("()=>{cur=null;sv='sheet';crEdit=null}"); score_tab(pg); pg.select_option("#rd", "__new"); pg.wait_for_timeout(700)
    u = pg.evaluate("[...document.querySelectorAll('[data-f=unit]')].map(s=>s.value).join(',')")
    chk('new custom round starts in yards when Units = Yards', u == 'yd', u)
    # official rounds ignore the setting
    start(pg, 'indoor', 'Vegas 300'); h = head(pg)
    chk('Vegas 300 stays 18m even when Units = Yards', '18m' in h and 'yd' not in h, h)
    # an existing custom round saved in metres keeps metres
    pg.evaluate("()=>{S.customRounds=[{name:'Old custom',ape:6,xs:true,disc:'target',blocks:[{dist:50,unit:'m',size:122,type:'full',ends:6}]}];save();regCustom()}")
    pg.evaluate("()=>{cur=null;crEdit={i:0};nav('score')}"); pg.wait_for_timeout(700)
    u = pg.evaluate("[...document.querySelectorAll('[data-f=unit]')].map(s=>s.value).join(',')")
    chk('editing a saved custom round keeps its own unit', u == 'm', u)
    # IFAA with setting yards/metres unchanged
    chk('no page errors', not errs, errs)
    ctx.close()
    # installed PWA style: standalone display, offline after first load
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    pg = ctx.new_page(); setup(pg); pg.wait_for_timeout(2500)
    pg.evaluate("nav('lab_settings')"); pg.wait_for_timeout(800)
    pg.select_option('#distunit', 'yd'); pg.wait_for_timeout(300)
    ctx.set_offline(True); pg.reload(); pg.wait_for_timeout(2500)
    chk('installed app offline: Units setting still Yards', pg.evaluate("typeof S!='undefined'&&S.distUnit") == 'yd')
    ctx.close(); b.close()
finally:
    srv.terminate()
print(f'{len(ok)} passed, {len(bad)} failed')
sys.exit(1 if bad else 0)

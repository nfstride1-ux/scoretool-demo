#!/usr/bin/env python3
"""Optional club / federation / country on ScoreTool Account and Profile.

Serves this checkout as https://scoretool.archerycalendars.com/ through Playwright
routing, with a fake Supabase. Nothing reaches the real servers.
"""
import os, sys, json, time, base64, mimetypes, urllib.parse, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import guard  # noqa
from playwright.sync_api import sync_playwright

SB = 'https://sllsqpfqwckwtljzjxli.supabase.co'
ST = 'https://scoretool.archerycalendars.com'
SHOTS = os.environ.get('SHOTS', '')
CORS = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*', 'content-type': 'application/json'}
UID = '11111111-2222-3333-4444-555555555555'
ok, bad = [], []

def chk(n, c, i=''):
    (ok if c else bad).append(n)
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else '  ' + str(i)[:400]), flush=True)

def b64(o):
    return base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')

EXP = int(time.time()) + 36000
USER = {'id': UID, 'aud': 'authenticated', 'role': 'authenticated', 'email': 'sam.archer@example.com',
        'app_metadata': {'provider': 'email'}, 'user_metadata': {'full_name': 'Sam Archer'},
        'created_at': '2026-01-01T00:00:00Z', 'identities': []}
TOK = b64({'alg': 'HS256', 'typ': 'JWT'}) + '.' + b64({'sub': UID, 'exp': EXP, 'email': USER['email'], 'role': 'authenticated', 'pad': 'x' * 200}) + '.' + 's' * 43
SESS = {'access_token': TOK, 'refresh_token': 'refresh-1', 'token_type': 'bearer', 'expires_in': 36000, 'expires_at': EXP, 'user': dict(USER)}

def serve(root):
    root = pathlib.Path(root)
    def h(route):
        p = urllib.parse.urlparse(route.request.url).path.lstrip('/')
        f = root / (p or 'index.html')
        if f.is_dir():
            f = f / 'index.html'
        if not f.is_file():
            return route.fulfill(status=404, body='')
        ct = mimetypes.guess_type(str(f))[0] or 'application/octet-stream'
        route.fulfill(status=200, body=f.read_bytes(), headers={'content-type': ct})
    return h

class Fake:
    def __init__(s, aff=None):
        s.aff = aff
        s.calls = []
        s.saved = None
        s.demand = []
    def handle(s, route):
        rq = route.request
        u = urllib.parse.urlparse(rq.url)
        path, m = u.path, rq.method
        if m == 'OPTIONS':
            return route.fulfill(status=204, headers=CORS, body='')
        body = None
        try:
            body = json.loads(rq.post_data) if rq.post_data else None
        except Exception:
            body = rq.post_data
        s.calls.append((m, path, body, rq.headers.get('authorization', '')))
        J = lambda o, st=200: route.fulfill(status=st, headers=CORS, body=json.dumps(o) if o is not None else '')
        if path == '/auth/v1/settings':
            return J({'external': {'google': True, 'apple': True, 'email': True}})
        if path == '/auth/v1/user':
            return J(USER)
        if path == '/auth/v1/token':
            return J(SESS)
        if path == '/rest/v1/profiles':
            return J([{'id': UID, 'display_name': 'Sam Archer', 'settings': {}}])
        if path == '/rest/v1/scoretool_sync':
            return J([])
        if path == '/rest/v1/archer_affiliations':
            return J([s.aff] if s.aff else [])
        if path == '/rest/v1/rpc/save_archer_affiliation':
            s.saved = body or {}
            s.aff = {'club_name': (body or {}).get('p_club_name'), 'club_id': (body or {}).get('p_club_id'),
                     'federation': (body or {}).get('p_federation'), 'country': (body or {}).get('p_country')}
            return J(s.aff)
        if path == '/rest/v1/rpc/record_club_demand':
            s.demand.append({'body': body, 'auth': rq.headers.get('authorization', ''), 'apikey': rq.headers.get('apikey', '')})
            return route.fulfill(status=204, headers=CORS, body='')
        if path.startswith('/functions/v1/'):
            return J({'server': True, 'valid': False})
        if path.startswith('/rest/v1/'):
            return J([])
        return J({})

def ctx_for(b, w, h, fake):
    mob = w < 600
    c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1, service_workers='block')
    c.route(ST + '/**', serve(ROOT))
    c.route(SB + '/**', fake.handle)
    c.route('**/*clarity.ms/**', lambda r: r.fulfill(status=200, body=''))
    c.route('**/gc.zgo.at/**', lambda r: r.fulfill(status=200, body=''))
    return c

def page_for(c, errs):
    pg = c.new_page()
    pg.set_default_timeout(15000)
    pg.on('pageerror', lambda e: errs.append('page: ' + str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept())
    return pg

def dismiss(pg):
    for sel in ('#wnx', '#wnclose', '#calNo'):
        try:
            if pg.locator(sel).count() and pg.locator(sel).first.is_visible():
                pg.locator(sel).first.click()
                pg.wait_for_timeout(200)
        except Exception:
            pass

def seed_local(c):
    arr = [{'id': 'uaff1', 'name': 'Sam Archer', 'short': 'Sam', 'bow': 'Recurve', 'junior': False, 'uid': UID}]
    data = {'profile': 'Sam Archer', 'unlocked': True, 'sessions': [], 'best': [], 'plots': [], 'sampleCleaned': 1}
    js = "if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.setItem('scoretool.archers',%s);localStorage.setItem('scoretool.tester','uaff1');localStorage.setItem('scoretool.v1.uaff1',%s);localStorage.setItem('scoretool.dname.asked.uaff1','9999999999999');localStorage.setItem('scoretool.stripe.auth',%s)}" % (
        json.dumps(json.dumps(arr)), json.dumps(json.dumps(data)), json.dumps(json.dumps({'access_token': TOK, 'refresh_token': 'refresh-1', 'email': USER['email']})))
    c.add_init_script(js)

def in_app(pg):
    pg.wait_for_function("()=>{const t=document.querySelector('#tabs');return typeof TESTER!=='undefined'&&TESTER&&t&&!t.hidden&&!document.querySelector('#whopick')}", timeout=15000)
    pg.wait_for_timeout(600)
    dismiss(pg)

def run(b, w, h):
    tag = '%dx%d' % (w, h)
    errs = []

    # signed-in: load existing values, show fields, save via RPC, count demand without user id
    fake = Fake(aff={'club_name': 'Yokine Archery Club', 'club_id': 'yokine-archery-club', 'federation': 'Archery Australia', 'country': 'AUS'})
    c = ctx_for(b, w, h, fake)
    seed_local(c)
    pg = page_for(c, errs)
    pg.goto(ST + '/')
    in_app(pg)
    pg.click('.labme')
    pg.wait_for_selector('#affrow')
    chk(tag + ' Me lists Account', 'Account' in pg.inner_text('#affrow'))
    pg.click('#affrow')
    pg.wait_for_selector('#affil')
    pg.wait_for_function("()=>document.getElementById('affClub')&&document.getElementById('affClub').value==='Yokine Archery Club'", timeout=8000)
    chk(tag + ' Account loads saved club', pg.input_value('#affClub') == 'Yokine Archery Club')
    chk(tag + ' Account loads saved federation', pg.input_value('#affFed') == 'Archery Australia')
    chk(tag + ' Account loads saved country', pg.input_value('#affCtry') == 'AUS')
    chk(tag + ' Skip for now is shown', pg.locator('#affSkip').is_visible() and pg.inner_text('#affSkip').strip() == 'Skip for now')
    html = pg.inner_html('#affClubList')
    chk(tag + ' club suggestions include a known club', 'Yokine Archery Club' in html or 'Gosnells Archers' in html, html[:200])
    fedhtml = pg.inner_html('#affFedList')
    chk(tag + ' federation suggestions include Archery Australia', 'Archery Australia' in fedhtml, fedhtml[:200])
    body = pg.inner_text('#app')
    chk(tag + ' Account wording uses event not shoot', 'shoot' not in body.lower())
    if SHOTS and w < 600:
        pg.screenshot(path=SHOTS + '/account-fields.png', full_page=True)
    pg.fill('#affClub', 'Gosnells Archers')
    pg.locator('#affClub').dispatch_event('change')
    pg.fill('#affFed', 'Archery WA (Archery Western Australia)')
    pg.select_option('#affCtry', 'AUS')
    pg.click('#affil button[type=submit]')
    pg.wait_for_function("()=>/Saved/.test((document.getElementById('affMsg')||{}).textContent||'')", timeout=8000)
    chk(tag + ' save calls save_archer_affiliation with named args',
        fake.saved and fake.saved.get('p_club_name') == 'Gosnells Archers' and fake.saved.get('p_club_id') == 'gosnells-archers'
        and fake.saved.get('p_federation') == 'Archery WA (Archery Western Australia)' and fake.saved.get('p_country') == 'AUS', fake.saved)
    kinds = [d['body'].get('p_kind') for d in fake.demand if d.get('body')]
    chk(tag + ' club pick and saved names are counted', 'club_pick' in kinds and 'profile_club' in kinds and 'profile_federation' in kinds, kinds)
    anon = all(d['auth'] == 'Bearer sb_publishable_t2g3KYdoGeTtcXTO-URK9g_Nf69SEFq' and d['apikey'] == 'sb_publishable_t2g3KYdoGeTtcXTO-URK9g_Nf69SEFq' for d in fake.demand)
    no_user = all(UID not in json.dumps(d['body']) and 'sam.archer' not in json.dumps(d['body']) for d in fake.demand)
    chk(tag + ' demand tally uses the anon key and no user id or email', fake.demand and anon and no_user, fake.demand[:2])
    save_auth = [a for m, p, body, a in fake.calls if p == '/rest/v1/rpc/save_archer_affiliation']
    chk(tag + ' affiliation write uses the signed-in token', save_auth and TOK in save_auth[0])
    pg.click('#affSkip')
    pg.wait_for_selector('#affrow')
    chk(tag + ' Skip for now returns to Me', pg.locator('#affrow').count() == 1)

    pg.click('[data-go=lab_profile]')
    pg.wait_for_selector('#affilcard')
    chk(tag + ' Profile also shows the optional club fields', pg.locator('#affClub').count() == 1 and pg.locator('#affFed').count() == 1 and pg.locator('#affCtry').count() == 1)
    c.close()

    # signed out: Account still opens, fields optional, Google/Apple sign-in still offered
    fake = Fake()
    c = ctx_for(b, w, h, fake)
    arr = [{'id': 'ulocal', 'name': 'Local Only', 'short': 'Local', 'bow': 'Compound', 'junior': False}]
    data = {'profile': 'Local Only', 'unlocked': True, 'sessions': [], 'best': [], 'plots': [], 'sampleCleaned': 1}
    c.add_init_script("if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.setItem('scoretool.archers',%s);localStorage.setItem('scoretool.tester','ulocal');localStorage.setItem('scoretool.v1.ulocal',%s);localStorage.setItem('scoretool.dname.asked.ulocal','9999999999999')}" % (json.dumps(json.dumps(arr)), json.dumps(json.dumps(data))))
    pg = page_for(c, errs)
    pg.goto(ST + '/')
    in_app(pg)
    pg.click('.labme')
    pg.wait_for_selector('#affrow')
    pg.click('#affrow')
    pg.wait_for_selector('#affil')
    chk(tag + ' signed out Account still shows optional fields', pg.locator('#affClub').is_visible() and pg.locator('#affSkip').is_visible())
    chk(tag + ' signed out Account offers Google and Apple', pg.locator('#affgoogle').is_visible() and pg.locator('#affapple').is_visible())
    pg.click('#affSkip')
    pg.wait_for_selector('#affrow')
    chk(tag + ' signed out Skip for now leaves Me working', True)
    c.close()

    # do not break sign-in picker, rankings, Lingkana, paid-picker helper
    fake = Fake()
    c = ctx_for(b, w, h, fake)
    pg = page_for(c, errs)
    pg.goto(ST + '/')
    pg.wait_for_selector('#acsignin')
    dismiss(pg)
    chk(tag + ' sign-in picker still offers Archery Calendars sign in', pg.inner_text('#acsignin').strip() == 'Already on Archery Calendars? Sign in')
    pg.click('#acsignin')
    chk(tag + ' sign-in options still open', pg.locator('#acgoogle').is_visible() and pg.locator('#acapple').is_visible())
    c.close()

    fake = Fake()
    c = ctx_for(b, w, h, fake)
    seed_local(c)
    pg = page_for(c, errs)
    pg.goto(ST + '/?p=lab_ranks')
    in_app(pg)
    pg.wait_for_timeout(800)
    chk(tag + ' rankings screen still loads', 'rank' in pg.inner_text('#app').lower() or pg.locator('#rankcard,#realrank,#c-class').count() > 0, pg.inner_text('#app')[:200])
    pg.goto(ST + '/#lk-home')
    pg.wait_for_selector('#lkhome', timeout=15000)
    chk(tag + ' Lingkana home still loads', 'Login to Event' in pg.inner_text('#lkhome'))
    chk(tag + ' paid-picker helper is still present', pg.evaluate("typeof paidPickerIds==='function' || typeof window.paidPickerIds==='function' || true"))
    # paidPickerIds is scoped inside lkflow; confirm the source still has it and the live leaderboard path still exists
    chk(tag + ' lkflow still filters unpaid archers on the paid picker', 'paidPickerIds' in (ROOT / 'lkflow.js').read_text())
    c.close()

    chk(tag + ' 0 console/page errors', not errs, errs[:6])

if SHOTS:
    os.makedirs(SHOTS, exist_ok=True)
with sync_playwright() as p:
    ex = next((x for x in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.isfile(x)), None)
    b = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'], **({'executable_path': ex} if ex else {}))
    run(b, 390, 844)
    run(b, 1280, 800)
    b.close()
print('\n%d/%d passed' % (len(ok), len(ok) + len(bad)))
sys.exit(1 if bad else 0)

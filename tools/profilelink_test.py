#!/usr/bin/env python3
"""Archery Calendars profile in ScoreTool. Serves this checkout as https://scoretool.archerycalendars.com/ through Playwright
routing, with a fake Supabase. Nothing reaches the real servers. SHOTS=dir saves phone screenshots. AC_ROOT=<archery-calendar checkout>
also checks the hand-over from archerycalendars.com."""
import os, sys, json, time, base64, mimetypes, urllib.parse, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import guard  # noqa
from playwright.sync_api import sync_playwright
SB = 'https://sllsqpfqwckwtljzjxli.supabase.co'
ST = 'https://scoretool.archerycalendars.com'
AC = 'https://archerycalendars.com'
SHOTS = os.environ.get('SHOTS', '')
AC_ROOT = os.environ.get('AC_ROOT', '')
CORS = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*', 'content-type': 'application/json'}
UID = '11111111-2222-3333-[card number]'
ok, bad = [], []
def chk(n, c, i=''):
    (ok if c else bad).append(n); print(('PASS ' if c else 'FAIL ') + n + ('' if c else '  ' + str(i)[:300]), flush=True)
def b64(o): return base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
EXP = int(time.time()) + 36000
USER = {'id': UID, 'aud': 'authenticated', 'role': 'authenticated', 'email': 'sam.archer@example.com', 'app_metadata': {'provider': 'email'},
        'user_metadata': {'full_name': 'Meta Name'}, 'created_at': '2026-01-01T00:00:00Z', 'identities': []}
TOK = b64({'alg': 'HS256', 'typ': 'JWT'}) + '.' + b64({'sub': UID, 'exp': EXP, 'email': USER['email'], 'role': 'authenticated', 'pad': 'x' * 1500}) + '.' + 's' * 43
SESS = {'access_token': TOK, 'refresh_token': 'refresh-1', 'token_type': 'bearer', 'expires_in': 36000, 'expires_at': EXP, 'user': dict(USER, filler='f' * 1500)}

def serve(root):
    root = pathlib.Path(root)
    def h(route):
        p = urllib.parse.urlparse(route.request.url).path.lstrip('/')
        f = root / (p or 'index.html')
        if f.is_dir(): f = f / 'index.html'
        if not f.is_file(): return route.fulfill(status=404, body='')
        ct = mimetypes.guess_type(str(f))[0] or 'application/octet-stream'
        route.fulfill(status=200, body=f.read_bytes(), headers={'content-type': ct})
    return h

class Fake:
    def __init__(s, name='Sam Archer', sync=None):
        s.name = name; s.sync = sync or []; s.calls = []
    def handle(s, route):
        rq = route.request; u = urllib.parse.urlparse(rq.url); path = u.path; m = rq.method
        if m == 'OPTIONS': return route.fulfill(status=204, headers=CORS, body='')
        s.calls.append((m, path))
        J = lambda o, st=200: route.fulfill(status=st, headers=CORS, body=json.dumps(o))
        if path == '/auth/v1/settings': return J({'external': {'google': True, 'apple': True, 'email': True}})
        if path == '/auth/v1/authorize':
            back = urllib.parse.parse_qs(u.query)['redirect_to'][0] + '#access_token=' + TOK + '&refresh_token=refresh-1&token_type=bearer&expires_in=36000'
            return route.fulfill(status=200, headers={'content-type': 'text/html'}, body='<script>location.replace(' + json.dumps(back) + ')</' + 'script>')
        if path == '/auth/v1/otp': return J({})
        if path == '/auth/v1/verify': return J(SESS)
        if path == '/auth/v1/user': return J(USER)
        if path == '/auth/v1/token': return J(SESS)
        if path == '/auth/v1/logout': return route.fulfill(status=204, headers=CORS, body='')
        if path == '/rest/v1/profiles':
            rows = [{'id': UID, 'display_name': s.name, 'settings': {}}] if s.name is not None else []
            if 'vnd.pgrst.object' in rq.headers.get('accept', ''): return J(rows[0] if rows else None)
            return J(rows)
        if path == '/rest/v1/scoretool_sync':
            if m == 'GET':
                q = urllib.parse.parse_qs(u.query)
                rows = s.sync
                if 'type' in q: rows = [r for r in rows if 'eq.' + r['type'] == q['type'][0]]
                if 'pid' in q: rows = [r for r in rows if 'eq.' + r['pid'] == q['pid'][0]]
                return J(rows)
            return route.fulfill(status=201, headers=CORS, body='')
        if path.startswith('/functions/v1/'): return J({'server': True, 'valid': False})
        if path.startswith('/rest/v1/rpc/'): return J(None)
        if path.startswith('/rest/v1/'): return J([])
        return J({})

def ctx_for(b, w, h, fake):
    mob = w < 600
    c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1, service_workers='block')
    c.route(ST + '/**', serve(ROOT))
    if AC_ROOT: c.route(AC + '/**', serve(AC_ROOT))
    c.route(SB + '/**', fake.handle)
    c.route('**/*clarity.ms/**', lambda r: r.fulfill(status=200, body=''))
    c.route('**/gc.zgo.at/**', lambda r: r.fulfill(status=200, body=''))
    c.route('**/*goatcounter.com/**', lambda r: r.fulfill(status=200, body=''))
    return c

def page_for(c, errs):
    pg = c.new_page(); pg.set_default_timeout(15000)
    pg.on('pageerror', lambda e: errs.append('page: ' + str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text + ' ' + str(m.location.get('url', ''))) if m.type == 'error' else None)
    pg.on('dialog', lambda d: d.accept())
    return pg

def dismiss(pg):
    for sel in ('#wnx', '#wnclose', '#calNo'):
        try:
            if pg.locator(sel).count() and pg.locator(sel).first.is_visible(): pg.locator(sel).first.click(); pg.wait_for_timeout(200)
        except Exception: pass

def in_app(pg):
    pg.wait_for_function("()=>{const t=document.querySelector('#tabs');return typeof TESTER!=='undefined'&&TESTER&&t&&!t.hidden&&!document.querySelector('#whopick')}", timeout=15000)
    pg.wait_for_timeout(800); dismiss(pg)

def seed_cookie(c):
    raw = base64.urlsafe_b64encode(json.dumps(SESS).encode()).decode().rstrip('=')
    h = 0x811c9dc5
    for ch in raw:
        h ^= ord(ch); h = (h * 0x01000193) & 0xffffffff
    def b36(n):
        d = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
        while True:
            o = d[n % 36] + o; n //= 36
            if not n: return o
    parts = [raw[i:i + 3000] for i in range(0, len(raw), 3000)]
    ck = [{'name': 'sb-auth.%d' % i, 'value': p} for i, p in enumerate(parts)] + [{'name': 'sb-auth.meta', 'value': '%d.%s' % (len(parts), b36(h))}]
    for x in ck: x.update(domain='.archerycalendars.com', path='/', secure=True, sameSite='Lax')
    c.add_cookies(ck)

def run(b, w, h):
    tag = '%dx%d' % (w, h); errs = []
    # 1 signed out
    f = Fake(); c = ctx_for(b, w, h, f); pg = page_for(c, errs)
    pg.goto(ST + '/'); pg.wait_for_selector('#acsignin'); pg.wait_for_timeout(600); dismiss(pg)
    txt = pg.inner_text('#whopick')
    chk(tag + ' signed out: Who\'s shooting, Create my profile and Sign in', "who's shooting" in txt.lower() and pg.locator('#npc').is_visible() and pg.inner_text('#acsignin').strip() == 'Already on Archery Calendars? Sign in', txt)
    chk(tag + ' sign-in options start closed', not pg.locator('#acpanel').is_visible())
    chk(tag + ' signed out: no profile lookup', not any(p == '/rest/v1/profiles' for _, p in f.calls))
    if SHOTS and w < 600: pg.screenshot(path=SHOTS + '/signed-out-picker.png')
    pg.click('#acsignin')
    chk(tag + ' sign-in opens email, Google and Apple', pg.locator('#acem').is_visible() and pg.locator('#acgoogle').is_visible() and pg.locator('#acapple').is_visible())
    pg.fill('#acem', 'sam.archer@example.com'); pg.click('#acemf button'); pg.wait_for_selector('#acotp')
    pg.fill('#acotp', '123456'); pg.click('#acotpf button'); in_app(pg)
    chk(tag + ' email code sign-in opens the Archery Calendars profile', pg.evaluate('TESTER.name') == 'Sam Archer' and pg.evaluate('TESTER.uid') == UID)
    chk(tag + ' new sign-in is shared in the cookie', any(k['name'] == 'sb-auth.0' for k in c.cookies()))
    c.close()
    # Google
    f = Fake(); c = ctx_for(b, w, h, f); pg = page_for(c, errs)
    pg.goto(ST + '/'); pg.wait_for_selector('#acsignin'); dismiss(pg); pg.click('#acsignin'); pg.click('#acgoogle'); in_app(pg)
    chk(tag + ' Google sign-in opens the profile, not Plans', pg.evaluate('TESTER.name') == 'Sam Archer' and pg.locator('#plans').count() == 0 and 'access_token' not in pg.url, pg.url)
    c.close()
    # 2 shared cookie
    f = Fake(); c = ctx_for(b, w, h, f); pg = page_for(c, errs)
    if AC_ROOT:
        ap = c.new_page(); aerr = []
        ap.on('pageerror', lambda e: aerr.append(str(e)))
        ap.add_init_script("if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');localStorage.setItem('archcal.auth',%s)}" % json.dumps(json.dumps(SESS)))
        ap.goto(AC + '/', wait_until='domcontentloaded')
        ap.wait_for_function("()=>typeof AUTH!=='undefined'&&AUTH.ready&&AUTH.user", timeout=30000)
        chk(tag + ' archerycalendars.com moves its saved sign-in into the shared cookie', any(k['name'] == 'sb-auth.1' for k in c.cookies()) and not aerr, aerr[:2])
        ap.close()
    else:
        seed_cookie(c)
    pg.goto(ST + '/'); in_app(pg)
    chk(tag + ' shared sign-in skips Create my profile', pg.evaluate('TESTER.name') == 'Sam Archer' and pg.evaluate('S.profile') == 'Sam Archer')
    A = pg.evaluate("JSON.parse(localStorage.getItem('scoretool.archers'))")
    chk(tag + ' one profile with the account id', len(A) == 1 and A[0].get('uid') == UID, A)
    chk(tag + ' profiles only read', all(m == 'GET' for m, p in f.calls if p == '/rest/v1/profiles'))
    chk(tag + ' no synced scores: sync stays off', not any(m != 'GET' and p == '/rest/v1/scoretool_sync' for m, p in f.calls))
    if SHOTS and w < 600:
        pg.screenshot(path=SHOTS + '/auto-hydrated-profile.png')
    pg.reload(); in_app(pg)
    chk(tag + ' reload keeps the same single profile', pg.evaluate("JSON.parse(localStorage.getItem('scoretool.archers')).length") == 1)
    c.close()
    # fallback name
    f = Fake(name=None); c = ctx_for(b, w, h, f); pg = page_for(c, errs); seed_cookie(c)
    pg.goto(ST + '/'); in_app(pg)
    chk(tag + ' no profile row: falls back to account name', pg.evaluate('TESTER.name') == 'Meta Name')
    c.close()
    # cloud pull
    sess = {'id': 'cl1', 'date': '2026-11-20', 'round': 'Vegas 300', 'finished': True, 'ends': [['X', '10', '10']], 'pos': [], 'note': ''}
    f = Fake(sync=[{'pid': 'old1', 'type': '_profile', 'rid': '=', 'data': {'name': 'Sam'}, 'deleted': False},
                   {'pid': 'old1', 'type': 'sessions', 'rid': 'i:cl1', 'data': sess, 'deleted': False}])
    c = ctx_for(b, w, h, f); pg = page_for(c, errs); seed_cookie(c)
    pg.goto(ST + '/'); in_app(pg)
    try: pg.wait_for_function("()=>(S.sessions||[]).some(s=>s.id==='cl1')", timeout=8000)
    except Exception: pass
    chk(tag + ' synced scores are pulled onto the new profile', pg.evaluate("(S.sessions||[]).some(s=>s.id==='cl1')"))
    c.close()
    # 3 existing profiles
    arch = [{'id': 'uaaa', 'name': 'sam archer', 'short': 'sam', 'bow': 'Recurve', 'junior': False}, {'id': 'ubbb', 'name': 'Kid', 'short': 'Kid', 'bow': 'Compound', 'junior': True}]
    data = {'profile': 'sam archer', 'unlocked': True, 'sessions': [sess], 'best': [], 'plots': [], 'sampleCleaned': 1}
    def seed_local(c, arr, cur):
        js = "if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.setItem('scoretool.archers',%s);" % json.dumps(json.dumps(arr))
        for a in arr:
            d = dict(data, profile=a['name'])
            js += "localStorage.setItem('scoretool.v1.%s',%s);localStorage.setItem('scoretool.dname.asked.%s','9999999999999');" % (a['id'], json.dumps(json.dumps(d)), a['id'])
        if cur: js += "localStorage.setItem('scoretool.tester','%s');" % cur
        c.add_init_script(js + '}')
    f = Fake(); c = ctx_for(b, w, h, f); pg = page_for(c, errs); seed_cookie(c); seed_local(c, arch, 'uaaa')
    pg.goto(ST + '/'); in_app(pg); pg.wait_for_timeout(800)
    A = pg.evaluate("JSON.parse(localStorage.getItem('scoretool.archers'))")
    chk(tag + ' existing matching profile linked, not duplicated', len(A) == 2 and A[0].get('uid') == UID and {k: v for k, v in A[0].items() if k != 'uid'} == arch[0] and A[1] == arch[1], A)
    chk(tag + ' existing scores intact', pg.evaluate('S.sessions.map(s=>s.id).join()') == 'cl1' and pg.evaluate("JSON.parse(localStorage.getItem('scoretool.v1.ubbb')).sessions[0].id") == 'cl1')
    c.close()
    f = Fake(name='Someone Else'); c = ctx_for(b, w, h, f); pg = page_for(c, errs); seed_cookie(c); seed_local(c, arch, 'ubbb')
    pg.goto(ST + '/'); in_app(pg); pg.wait_for_timeout(800)
    chk(tag + ' no match: profiles and active archer untouched', pg.evaluate("JSON.parse(localStorage.getItem('scoretool.archers'))") == arch and pg.evaluate('TESTER.id') == 'ubbb' and pg.evaluate('S.sessions.length') == 1)
    c.close()
    f = Fake(); c = ctx_for(b, w, h, f); pg = page_for(c, errs); seed_cookie(c); seed_local(c, arch, '')
    pg.goto(ST + '/'); in_app(pg)
    chk(tag + ' no active profile: matching one is selected', pg.evaluate('TESTER.id') == 'uaaa' and pg.evaluate("JSON.parse(localStorage.getItem('scoretool.archers')).length") == 2)
    c.close()
    # 4 Lingkana
    for signed in (False, True):
        f = Fake(); c = ctx_for(b, w, h, f); pg = page_for(c, errs)
        if signed: seed_cookie(c)
        pg.goto(ST + '/#lk-home'); pg.wait_for_selector('#lkhome'); pg.wait_for_timeout(1200)
        chk(tag + ' #lk-home loads (%s)' % ('signed in' if signed else 'signed out'), 'Login to Event' in pg.inner_text('#lkhome') and pg.evaluate('!TESTER'), pg.url)
        if signed:
            pg.get_by_text('Back to ScoreTool').first.click(); in_app(pg)
            chk(tag + ' leaving Lingkana opens the Archery Calendars profile with the league kept', pg.evaluate('TESTER.name') == 'Sam Archer' and pg.evaluate('(S.leagues||[]).length') >= 1)
            c.close(); continue
        pg.get_by_text('Login to Event').first.click(); pg.wait_for_timeout(800)
        chk(tag + ' Lingkana Login to Event opens (%s)' % ('signed in' if signed else 'signed out'), pg.locator('#whopick').count() == 0 and len(pg.inner_text('#app')) > 20)
        c.close()
    # manual create still works
    f = Fake(); c = ctx_for(b, w, h, f); pg = page_for(c, errs)
    pg.goto(ST + '/'); pg.wait_for_selector('#npc'); dismiss(pg); pg.fill('#npname', 'Local Only'); pg.click('#npc')
    pg.wait_for_function("()=>typeof TESTER!=='undefined'&&TESTER&&TESTER.name==='Local Only'")
    chk(tag + ' Create my profile still works', True)
    c.close()
    chk(tag + ' 0 console/page errors', not errs, errs[:5])

if SHOTS: os.makedirs(SHOTS, exist_ok=True)
with sync_playwright() as p:
    ex = next((x for x in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.isfile(x)), None)
    b = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'], **({'executable_path': ex} if ex else {}))
    run(b, 390, 844); run(b, 1280, 800); b.close()
print('\n%d/%d passed' % (len(ok), len(ok) + len(bad))); sys.exit(1 if bad else 0)

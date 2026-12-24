#!/usr/bin/env python3
"""Tracking check: GoatCounter visit/install/profile pings, no PII, previews skipped, offline safe.
Production hosts are simulated by serving this checkout at the production URL inside Playwright (route interception),
and every GoatCounter request is intercepted, so nothing reaches Nathe's real stats."""
import sys, threading, http.server, functools, os, urllib.parse, urllib.request
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8791'))
PREVIEW = sys.argv[1] if len(sys.argv) > 1 else None
GCJS = urllib.request.urlopen('https://gc.zgo.at/count.js', timeout=20).read()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
LOCAL = f'http://127.0.0.1:{PORT}/'
res = []
def check(name, ok, detail=''):
    res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail else ''))

def run(url, host_map=None, viewport=(390, 844), standalone=False, offline_gc=False, query='?app=1&ref=probe'):
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': viewport[0], 'height': viewport[1]}, service_workers='block')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>false})")
    if standalone:
        ctx.add_init_script("(()=>{const mm=window.matchMedia.bind(window);window.matchMedia=(q)=>q.includes('display-mode: standalone')?{matches:true,media:q,addListener(){},removeListener(){},addEventListener(){},removeEventListener(){}}:mm(q)})()")
    hits, gc_loaded = [], []
    def gc_route(route):
        u = route.request.url
        if 'gc.zgo.at' in u:
            gc_loaded.append(u)
            if offline_gc: return route.abort()
            return route.fulfill(status=200, content_type='application/javascript', body=GCJS)
        hits.append(u)
        return route.fulfill(status=200, content_type='image/gif', body=b'GIF89a')
    ctx.route('**://gc.zgo.at/**', gc_route)
    ctx.route('**://*.goatcounter.com/**', gc_route)
    if host_map:
        base = url.split('?')[0]
        def app_route(route):
            u = route.request.url
            pu = urllib.parse.urlparse(u)
            rest = pu.path[len(host_map):] if pu.path.startswith(host_map) else pu.path.lstrip('/')
            if rest == '' : rest = 'index.html'
            try:
                with urllib.request.urlopen(LOCAL + rest + (('?' + pu.query) if pu.query else '')) as r:
                    body = r.read(); ct = r.headers.get('Content-Type', 'application/octet-stream')
                route.fulfill(status=200, content_type=ct, body=body)
            except Exception:
                route.fulfill(status=404, body=b'')
        ctx.route(base + '**', app_route)
    errs = []
    page = ctx.new_page()
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.goto(url + query, wait_until='load')
    page.wait_for_timeout(3500)
    return b, ctx, page, hits, gc_loaded, errs

def paths(hits):
    out = []
    for u in hits:
        q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query, keep_blank_values=True)
        out.append((q.get('p', [''])[0], q.get('e', [''])[0], u))
    return out

def leak(hits):
    bad = []
    for u in hits:
        q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query, keep_blank_values=True)
        if q.get('q') or q.get('r'): bad.append(u)
        if 'nathe' in u.lower() or 'zeb' in u.lower(): bad.append(u)
    return bad

with sync_playwright() as pw:
    for label, url, mp, vp in [
        ('scoretool-demo phone', 'https://nfstride1-ux.github.io/scoretool-demo/', '/scoretool-demo/', (390, 844)),
        ('scoretool.archerycalendars.com desktop', 'https://scoretool.archerycalendars.com/', '/', (1280, 800)),
    ]:
        b, ctx, page, hits, loaded, errs = run(url, mp, vp)
        P = [p for p, e, u in paths(hits)]
        check(f'{label}: GoatCounter script loaded', len(loaded) == 1, str(loaded))
        check(f'{label}: one visit /scoretool', P.count('/scoretool') == 1, str(P))
        page.evaluate("window.dispatchEvent(new Event('appinstalled'))"); page.wait_for_timeout(500)
        created = page.evaluate("()=>{const i=document.getElementById('npname'),c=document.getElementById('npc');if(!i||!c)return false;i.value='Zeb Tracking Person';c.click();return true}")
        page.wait_for_timeout(1000)
        P = [p for p, e, u in paths(hits)]
        check(f'{label}: install event', '/scoretool/event/install' in P, str(P))
        check(f'{label}: new profile via Create my profile (button found={created})', '/scoretool/event/new-profile' in P, str(P))
        check(f'{label}: no query string / referrer / name in any hit', not leak(hits), str(leak(hits)))
        ev = [e for p, e, u in paths(hits) if p.startswith('/scoretool/event/')]
        check(f'{label}: events flagged as events', all(e == 'true' for e in ev) and len(ev) >= 2, str(ev))
        print('   hits:', [urllib.parse.unquote(u.split('/count')[1]) for u in hits])
        ov = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        check(f'{label}: no horizontal overflow', ov <= 0, str(ov))
        check(f'{label}: 0 console/page errors', not errs, str(errs[:3]))
        b.close()
    b, ctx, page, hits, loaded, errs = run('https://nfstride1-ux.github.io/scoretool-demo/', '/scoretool-demo/', (390, 844), standalone=True)
    P = [p for p, e, u in paths(hits)]
    check('home screen first launch: home-screen-open + home-screen-install', '/scoretool/event/home-screen-open' in P and '/scoretool/event/home-screen-install' in P, str(P))
    hits.clear()
    page.goto('https://nfstride1-ux.github.io/scoretool-demo/', wait_until='load'); page.wait_for_timeout(3000)
    P = [p for p, e, u in paths(hits)]
    check('home screen second launch: open again, install not repeated', '/scoretool/event/home-screen-open' in P and '/scoretool/event/home-screen-install' not in P, str(P))
    check('home screen: no PII', not leak(hits))
    check('home screen: 0 console/page errors', not errs, str(errs[:3]))
    b.close()
    b, ctx, page, hits, loaded, errs = run('https://nfstride1-ux.github.io/scoretool-demo/', '/scoretool-demo/', (390, 844), offline_gc=True)
    app_ok = page.evaluate("!!document.getElementById('tabs') && document.body.innerText.length > 50")
    check('GoatCounter blocked: app still starts', app_ok)
    # Chrome itself logs "Failed to load resource" for any blocked third-party script (Clarity included, checked on main); our code logs nothing
    rest=[e for e in errs if 'Failed to load resource' not in e]
    check('GoatCounter blocked: no errors from the app (only the browser's own blocked-resource notice)', not rest, str(errs[:3]))
    check('GoatCounter blocked: no hits', not hits)
    b.close()
    b, ctx, page, hits, loaded, errs = run(LOCAL, None, (390, 844))
    check('localhost: nothing sent, script not loaded', not hits and not loaded, str(hits + loaded))
    check('localhost: 0 console/page errors', not errs, str(errs[:3]))
    b.close()
    b, ctx, page, hits, loaded, errs = run('https://nfstride1-ux.github.io/scoretool-lab/pr/999/', '/scoretool-lab/pr/999/', (390, 844))
    check('scoretool-lab preview (simulated): nothing sent', not hits and not loaded, str(hits + loaded))
    b.close()
    if PREVIEW:
        for vp in [(390, 844), (1280, 800)]:
            b, ctx, page, hits, loaded, errs = run(PREVIEW if PREVIEW.endswith('/') else PREVIEW + '/', None, vp, query='')
            off = page.evaluate("window.stCountOff === true && !!document.querySelector('script[src^=\"track.js\"]')")
            check(f'live preview {vp[0]}x{vp[1]}: tracking present but switched off, nothing sent', off and not hits and not loaded, str(hits + loaded))
            b.close()
srv.shutdown()
print(f'{sum(res)} passed, {len(res) - sum(res)} failed')
sys.exit(0 if all(res) else 1)

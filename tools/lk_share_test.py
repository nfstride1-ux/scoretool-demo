# Lingkana Results page: the Share button must send a poster image of that night's ranked scores AND the combined league ladder.
# No link to the page. Text is only the fallback if a picture cannot be made. Real clicks at 390 and 1280.
# Usage: python3 tools/lk_share_test.py OUTDIR   (env LKBASE to test a preview/live URL)
import os, sys, json, subprocess, time, base64, io
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'tools'))
import freeport
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else '/workspace/st-lk-share'); OUT.mkdir(parents=True, exist_ok=True)
ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n); print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(extra)[:800]) if extra and not c else ''), flush=True)
PORT = freeport.get(); BASE = os.environ.get('LKBASE') or f'http://127.0.0.1:{PORT}'
def route_all(r):
    u = r.request.url
    if 'ntfy.sh' in u: return r.fulfill(status=200, content_type='application/x-ndjson', body='') if r.request.method == 'GET' else r.fulfill(status=429, body='{}')
    if 'supabase.co' in u: return r.fulfill(status=200, content_type='application/json', body='[]')
    return r.continue_()
INIT = """if(!localStorage.getItem('scoretool.tester')){const me='steven';localStorage.setItem('scoretool.archers', JSON.stringify([{id:me,name:me,short:me,bow:'Compound'}]));localStorage.setItem('scoretool.tester',me);localStorage.setItem('scoretool.dname.'+me,JSON.stringify({n:'Stevey',nt:Date.now()}));}"""
SHARE_FILES = """
window.__shared=[];
navigator.canShare=d=>!!(d&&d.files&&d.files.length);
navigator.share=async d=>{
  const rec={title:d.title,text:d.text,keys:Object.keys(d||{}),name:d.files&&d.files[0]&&d.files[0].name,type:d.files&&d.files[0]&&d.files[0].type};
  if(d.files&&d.files[0]) rec.dataUrl=await new Promise(r=>{const fr=new FileReader();fr.onload=()=>r(fr.result);fr.readAsDataURL(d.files[0])});
  window.__shared.push(rec);
};
"""
SHARE_NOFILES = """
window.__shared=[];
navigator.canShare=()=>false;
navigator.share=async d=>{window.__shared.push({title:d.title,text:d.text,hasFiles:!!(d.files&&d.files.length)})};
"""
CLIP_NOPOSTER = """
window.__clip=[];
Object.defineProperty(navigator,'share',{value:undefined,configurable:true});
Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.__clip.push(t)}},configurable:true});
"""
SEED = """async () => { const lg = lkEnsure(); const ids={};
  for (const [n,bow] of [['Sam Archer','Compound'],['Alex River','Recurve'],['Bo Bowman','Barebow'],['Cy Field','Compound'],['Dee Long','Recurve']]) ids[n]=lkApplyReg({name:n, at:Date.now(), bow, nights:LK_DATES.slice()}, lg).id;
  lg.sc = lg.sc || {}; const put=(n,w,ends)=>{ (lg.sc[ids[n]]=lg.sc[ids[n]]||{})[String(w)]={e:ends,u:Date.now(),by:'steven',f:'vert'} };
  put('Sam Archer',2,[['10','9','8']]); put('Alex River',2,[['X','9','9']]); put('Bo Bowman',2,[['7','7','7']]); put('Cy Field',2,[['X','X','X']]);
  put('Dee Long',2, Array.from({length:20},()=>['10','10','10']));
  put('Sam Archer',1, Array.from({length:20},()=>['9','9','9']));
  lg.dirty=0; save(); return ids; }"""
NIGHT_EXPECT = [
    "Lingkana League · Night 2 results",
    "Wed, 2 Dec 2026 · Lingkana Archery range, 107 Robinson Ave, Belmont WA 6104",
    "",
    "Night 2 scores (rank · archer · score · 11s · 10s)",
    "1. Dee Long · 600 · 0 · 60",
    "2. Cy Field · 33 · 3 · 0 (still scoring)",
    "3. Alex River · 29 · 1 · 0 (still scoring)",
    "4. Sam Archer · 27 · 0 · 1 (still scoring)",
    "5. Bo Bowman · 21 · 0 · 0 (still scoring)",
]
LADDER_HEAD = "League ladder · best 4 of 6 (rank · archer · best 4 · 11s · 10s · N1 N2 N3 N4 N5 N6)"
def go_results(pg, break_poster=False):
    pg.goto(f'{BASE}/', wait_until='domcontentloaded'); pg.wait_for_timeout(1200)
    pg.evaluate("()=>{ if(typeof S!=='undefined'&&S&&!S.unlocked){S.unlocked=true;save();render()} }")
    pg.wait_for_selector('nav [data-v=clubs]', state='visible', timeout=15000)
    if break_poster:
        # lkResultsPosterPng is closed over inside the IIFE, so break canvas.toBlob instead.
        pg.evaluate("()=>{ HTMLCanvasElement.prototype.toBlob=function(cb){cb(null)} }")
    pg.evaluate(SEED)
    pg.evaluate("()=>{window._lkLeftHome=0;lkFlowHome('LINGKN26')}"); pg.wait_for_selector('#lkreview'); pg.locator('#lkreview').click(); pg.wait_for_selector('#lkshare'); pg.wait_for_timeout(500)
def save_png(data_url, name):
    raw=base64.b64decode(data_url.split(',',1)[1]); path=OUT/name; path.write_bytes(raw); return path, raw
def ocr(path):
    try:
        r=subprocess.run(['tesseract', str(path), 'stdout', '--psm', '6'], capture_output=True, text=True, timeout=30)
        return (r.stdout or '')
    except Exception as e:
        return f'[ocr-failed {e}]'
def check_poster(path, raw, tag):
    chk(f'{tag} is a PNG file', raw[:8]==b'\x89PNG\r\n\x1a\n', raw[:16])
    im=Image.open(path); w,h=im.size
    chk(f'{tag} is 1640px wide (820 at 2x)', w==1640, (w,h))
    chk(f'{tag} is tall enough for both tables', h>=900, (w,h))
    pix=im.convert('RGB').getpixel((20,20))
    chk(f'{tag} has the blue header', pix[2]>pix[0] and pix[2]>100, pix)
    text=ocr(path)
    low=text.lower()
    (OUT/f'{tag}-ocr.txt').write_text(text)
    chk(f'{tag} OCR has the night-2 heading', 'night 2' in low and 'score' in low, text[:400])
    chk(f'{tag} OCR has the league ladder heading', 'ladder' in low or 'best 4' in low, text[:400])
    for name in ('Dee Long','Cy Field','Sam Archer','Alex River','Bo Bowman'):
        chk(f'{tag} OCR names {name}', name.lower() in low, text[:400])
    chk(f'{tag} OCR has Dee Long 600', '600' in text)
    chk(f'{tag} has no results page link', 'http' not in low and 'nfstride' not in low, text)
    return text
def run(b, w, mode):
    script = SHARE_FILES if mode=='share' else (SHARE_NOFILES if mode=='show' else CLIP_NOPOSTER)
    c = b.new_context(viewport={'width': w, 'height': 844 if w < 600 else 900}, is_mobile=(w < 600), has_touch=(w < 600), service_workers='block', locale='en-AU', timezone_id='Australia/Perth')
    c.route('**/*', route_all); c.add_init_script(INIT + script)
    pg = c.new_page(); pg.set_default_timeout(20000); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    go_results(pg, break_poster=(mode=='text')); pg.locator('#lkshare').click(); pg.wait_for_timeout(1200)
    pg.screenshot(path=str(OUT / f'share-{mode}-{w}.png'), full_page=True)
    if mode == 'share':
        sh = pg.evaluate("()=>window.__shared"); chk(f'{w} navigator.share called once', len(sh)==1, sh)
        d = sh[0] if sh else {}
        chk(f'{w} share title is the night title', d.get('title')=='Lingkana League · Night 2 results', d)
        chk(f'{w} share sends a file, not text or a page URL', d.get('name')=='lingkana-night-2-results.png' and str(d.get('type','')).startswith('image/png') and not d.get('text') and 'url' not in (d.get('keys') or []), d)
        chk(f'{w} no generic ScoreTool note as the share body', 'ScoreTool' not in str(d.get('text') or ''))
        if d.get('dataUrl'):
            path, raw = save_png(d['dataUrl'], f'poster-{w}.png')
            check_poster(path, raw, f'{w} poster')
        else:
            chk(f'{w} shared file data was captured', False, d)
        chk(f'{w} page says Shared.', 'Shared.' in pg.inner_text('#lksharemsg'))
    elif mode == 'show':
        sh = pg.evaluate("()=>window.__shared"); chk(f'{w} did not fall back to text share when a poster exists', sh==[], sh)
        msg = pg.inner_text('#lksharemsg')
        chk(f'{w} on-page fallback shows the poster', 'poster ready' in msg.lower() and pg.locator('#lkposter').count()==1, msg)
        src = pg.get_attribute('#lkposter', 'src') or ''
        chk(f'{w} on-page poster is a PNG', src.startswith('blob:') or src.startswith('data:image/png'), src[:80])
        # download the image via the shown element
        data = pg.evaluate("""async()=>{const im=document.getElementById('lkposter');const r=await fetch(im.src);const b=await r.blob();return await new Promise(res=>{const fr=new FileReader();fr.onload=()=>res(fr.result);fr.readAsDataURL(b)})}""")
        path, raw = save_png(data, f'poster-shown-{w}.png')
        check_poster(path, raw, f'{w} shown poster')
        chk(f'{w} Save the picture link is present', pg.locator('#lksharemsg a').count()>=1)
    else:
        cl = pg.evaluate("()=>window.__clip")
        text = cl[0] if cl else ''
        chk(f'{w} text fallback copies when no picture can be made', len(cl)==1, cl)
        lines = text.split('\n')
        chk(f'{w} text fallback starts with the night results', lines[:len(NIGHT_EXPECT)]==NIGHT_EXPECT, text)
        chk(f'{w} text fallback includes the combined league ladder', LADDER_HEAD in text and '1. Dee Long · 600 · 0 · 60 ·' in text and 'Sam Archer' in text and '540' in text, text)
        chk(f'{w} text fallback has no page link and no generic note', 'http' not in text.lower() and 'scoretool' not in text.lower() and 'nfstride' not in text.lower(), text)
        chk(f'{w} clipboard fallback tells the scorer it copied', 'copied' in pg.inner_text('#lksharemsg').lower())
        print('\n----- FALLBACK TEXT (' + str(w) + 'px) -----\n' + text + '\n-----', flush=True)
    chk(f'{w} {mode}: scores on the page untouched (5 archers listed)', pg.locator('#lknightscores tbody tr').count()==5)
    chk(f'{w} {mode}: no page errors', not errs, errs); c.close()
srv = None
if not os.environ.get('LKBASE'): srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.7)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', args=['--no-sandbox', '--disable-dev-shm-usage', '--headless=new'])
        for w in (390, 1280):
            for mode in ('share', 'show', 'text'):
                try: run(b, w, mode)
                except Exception as e:
                    import traceback; traceback.print_exc(); bad.append(f'{w} {mode} crashed: {e}')
        b.close()
finally:
    if srv: srv.terminate()
print(f'\n{len(ok)} passed, {len(bad)} failed')
for x in bad: print('FAILED:', x)
sys.exit(1 if bad else 0)

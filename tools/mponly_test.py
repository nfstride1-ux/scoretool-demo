# Match play is Target and Indoor only. Hidden for Field, Clout, 3D and ABA.
# Switching discipline off Target/Indoor clears the setup draft flag; saved shoots are not wiped.
import os, sys, time, subprocess, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from playwright.sync_api import sync_playwright

ok, bad = [], []
def chk(n, c, extra=''):
    (ok if c else bad).append(n)
    print(('PASS ' if c else 'FAIL ') + n + (('  ' + extra) if extra and not c else ''))

PORT = os.environ.get('PORT', '8898')
BASE = f'http://localhost:{PORT}'
SHOT = Path(os.environ.get('SHOTDIR', '/workspace/st-mponly-shots'))
SHOT.mkdir(parents=True, exist_ok=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', PORT], cwd=str(ROOT),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.6)

DISCS = ['target', 'indoor', 'field', 'clout', '3d']
SHOW = {'target', 'indoor'}

def dismiss(pg):
    pg.wait_for_timeout(250)
    if pg.locator('#wnx').count():
        try:
            pg.locator('#wnx').click(timeout=1000)
            pg.wait_for_timeout(120)
        except Exception:
            pass

def casual_setup(pg):
    pg.evaluate("""() => {
      S.unlocked=true; if(!S.profile)S.profile='Nathaniel Stride'; save();
      cur=null; window._csv=null; window._csMode=null; window._csD=null;
      nav('score');
    }""")
    pg.wait_for_timeout(250)
    dismiss(pg)
    if pg.locator('[data-cstp="casual"]').count():
        pg.click('[data-cstp="casual"]')
        pg.wait_for_timeout(200)

def add_friend(pg, name='Sam'):
    if pg.locator('#cstype').count():
        pg.fill('#cstype', name)
        pg.click('#csaddn')
        pg.wait_for_timeout(150)

def shot_full(pg, name, w, h0):
    # grow the window so Start casual shoot (and match play, if present) is in the frame
    h=pg.evaluate("""(()=>{const s=document.getElementById('scroller')||document.body;
      const top=(document.querySelector('header.top')||{offsetHeight:0}).offsetHeight;
      const tabs=(document.getElementById('tabs')||{offsetHeight:0}).offsetHeight;
      return Math.ceil((s.scrollHeight||s.offsetHeight)+top+tabs+24)})()""")
    pg.set_viewport_size({'width':w,'height':max(h0,min(int(h),7000))})
    pg.wait_for_timeout(120)
    pg.screenshot(path=str(SHOT / (name + '.png')))
    pg.set_viewport_size({'width':w,'height':h0})
    pg.wait_for_timeout(80)

def vis(pg):
    return pg.evaluate("""() => {
      const box = document.getElementById('csmpbox');
      const label = [...document.querySelectorAll('label')].some(el => (el.textContent||'').includes('Match play after the shoot'));
      const btn = !!document.getElementById('csh2h');
      const txt = (document.getElementById('cssetup')||{innerText:''}).innerText || '';
      const on = document.querySelector('[data-csmp="on"].on');
      const off = document.querySelector('[data-csmp="off"].on');
      return {
        box: !!box,
        label, btn,
        head: txt.includes('Head-to-head or match night'),
        mp: !!(window._csD && window._csD.mp),
        disc: window._csD && window._csD.disc,
        toggleOn: !!on,
        toggleOff: !!off
      };
    }""")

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
            casual_setup(pg)
            add_friend(pg)

            # default is Target
            pg.click('[data-csdisc="target"]')
            pg.wait_for_timeout(200)
            v = vis(pg)
            chk(f'{tag} Target shows match play and head-to-head',
                v['box'] and v['label'] and v['btn'] and v['head'] and v['disc']=='target', str(v))
            pg.locator('[data-csmp="on"]').click()
            pg.wait_for_timeout(200)
            v = vis(pg)
            chk(f'{tag} Target can switch match play on', v['mp'] and v['toggleOn'], str(v))
            shot_full(pg, f'{tag}-target-on', w, h)

            pg.click('[data-csdisc="indoor"]')
            pg.wait_for_timeout(200)
            v = vis(pg)
            chk(f'{tag} Indoor still shows match play, and On is kept from Target',
                v['box'] and v['label'] and v['btn'] and v['mp'] and v['toggleOn'], str(v))
            shot_full(pg, f'{tag}-indoor-kept-on', w, h)

            for d in ['field', 'clout', '3d']:
                pg.click(f'[data-csdisc="{d}"]')
                pg.wait_for_timeout(220)
                v = vis(pg)
                chk(f'{tag} {d} hides match play and head-to-head, draft flag off',
                    (not v['box']) and (not v['label']) and (not v['btn']) and (not v['head']) and (not v['mp']) and v['disc']==d,
                    str(v))
                shot_full(pg, f'{tag}-{d}-hidden', w, h)

            # back to Target after Field/Clout/3D: must be Off, not still On
            pg.click('[data-csdisc="target"]')
            pg.wait_for_timeout(200)
            v = vis(pg)
            chk(f'{tag} back to Target after other discs: match play visible and Off',
                v['box'] and v['btn'] and (not v['mp']) and v['toggleOff'], str(v))
            shot_full(pg, f'{tag}-target-cleared', w, h)

            # switch back and forth a bit more
            pg.locator('[data-csmp="on"]').click()
            pg.wait_for_timeout(150)
            pg.click('[data-csdisc="field"]')
            pg.wait_for_timeout(150)
            pg.click('[data-csdisc="indoor"]')
            pg.wait_for_timeout(200)
            v = vis(pg)
            chk(f'{tag} Indoor after Field: visible and Off (did not stay on)',
                v['box'] and (not v['mp']) and v['toggleOff'], str(v))
            shot_full(pg, f'{tag}-indoor-after-field', w, h)

            # csCreate gates + existing data left alone
            data = pg.evaluate("""() => {
              const n = (S.casual||[]).length;
              const field = csCreate({name:'MP field check',round:'WA Field 24 Marked',date:'2026-12-02',self:true,ppl:[{n:'Sam'}],mp:true});
              const indoor = csCreate({name:'MP indoor check',round:'Indoor WA 18m',face3:'vert',date:'2026-12-02',self:true,ppl:[{n:'Sam'}],mp:true});
              const leftover = csCreate({name:'MP leftover field',round:'WA Field 24 Marked',date:'2026-12-02',self:true,ppl:[{n:'Sam'}],mp:false});
              if (leftover) {
                leftover.mp = {on:true, ask:1, seeds:['nathe', leftover.ppl.find(p=>p.n==='Sam').id], t:Date.now()};
                leftover.sc = leftover.sc || {};
                leftover.fin = 1;
                leftover.fint = Date.now();
                save();
              }
              return {
                n0:n, n1:(S.casual||[]).length,
                fieldOn: !!(field && field.mp && field.mp.on),
                fieldCode: field && field.code,
                indoorOn: !!(indoor && indoor.mp && indoor.mp.on),
                indoorCode: indoor && indoor.code,
                leftoverOn: !!(leftover && leftover.mp && leftover.mp.on),
                leftoverCode: leftover && leftover.code,
                leftoverSeeds: leftover && leftover.mp && leftover.mp.seeds,
                fieldScores: field && field.sc,
                helper: typeof csMpDisc==='function' && !csMpDisc('field') && !csMpDisc('clout') && !csMpDisc('3d') && csMpDisc('target') && csMpDisc('indoor')
              };
            }""")
            chk(f'{tag} csCreate Field with mp true does not turn match play on',
                data['fieldCode'] and data['fieldOn'] is False, str(data))
            chk(f'{tag} csCreate Indoor with mp true does turn match play on',
                data['indoorCode'] and data['indoorOn'] is True, str(data))
            chk(f'{tag} leftover Field match-play data is not wiped at create',
                data['leftoverOn'] is True and data['leftoverSeeds'], str(data))
            chk(f'{tag} csMpDisc helper is Target and Indoor only', data['helper'] is True, str(data))

            # Field shoot view: no start card
            pg.evaluate(f"csView('{data['fieldCode']}')")
            pg.wait_for_timeout(250)
            chk(f'{tag} Field shoot has no match play start card',
                pg.locator('#csmp').count()==0 and pg.locator('#csask').count()==0 and pg.locator('[data-csmpt]').count()==0
                and pg.locator('#csh2h').count()==0)
            shot_full(pg, f'{tag}-field-shoot-no-mp', w, h)

            # leftover field with mp already on: still on, open or note shown, no start toggle
            before = pg.evaluate(f"JSON.stringify(csGet('{data['leftoverCode']}').mp)")
            pg.evaluate(f"csView('{data['leftoverCode']}')")
            pg.wait_for_timeout(250)
            after = pg.evaluate(f"JSON.stringify(csGet('{data['leftoverCode']}').mp)")
            txt = pg.inner_text('#csmp') if pg.locator('#csmp').count() else ''
            chk(f'{tag} leftover Field match play still on after opening the shoot',
                before==after and '"on":true' in after, after)
            chk(f'{tag} leftover Field shows existing match play, no On/Off to start it',
                pg.locator('#csmp').count()==1 and pg.locator('[data-csmpt]').count()==0 and pg.locator('#csask').count()==0
                and 'already' in txt.lower(), txt)
            shot_full(pg, f'{tag}-field-leftover-kept', w, h)

            # Indoor finished shoot still has the match play toggle
            pg.evaluate(f"(c=>{{const cs=csGet(c);cs.fin=1;cs.fint=Date.now();save();csView(c)}})('{data['indoorCode']}')")
            pg.wait_for_timeout(250)
            chk(f'{tag} Indoor shoot still has match play controls',
                pg.locator('#csmp').count()==1 and pg.locator('[data-csmpt]').count()>=1)
            shot_full(pg, f'{tag}-indoor-shoot-mp', w, h)

            # start() cannot turn 3D/field on
            refusals = pg.evaluate("""() => {
              const c3 = csCreate({name:'MP 3d check',round:'3D ABA 3-arrow (20 targets)',date:'2026-12-02',self:true,ppl:[{n:'Sam'}],mp:true});
              // 3D name may need registration
              let named = c3;
              if (!named) {
                if (typeof cs3dReg==='function') cs3dReg('3D ABA 3-arrow (20 targets)');
                named = csCreate({name:'MP 3d check',round:'3D ABA 3-arrow (20 targets)',date:'2026-12-02',self:true,ppl:[{n:'Sam'}],mp:true});
              }
              const start3 = named && csMpStart(named.code, true);
              const setup3 = named && csMpSetup(named.code, true);
              return {
                named: !!(named && named.code),
                disc: named && named.disc,
                on: !!(named && named.mp && named.mp.on),
                start3, setup3
              };
            }""")
            chk(f'{tag} 3D/ABA create and start refuse match play',
                refusals['named'] and refusals['disc']=='3d' and refusals['on'] is False
                and refusals['start3'] is False and refusals['setup3'] is False, str(refusals))

            if named_code := (refusals if False else None):
                pass
            if refusals.get('named'):
                code3 = pg.evaluate("S.casual.filter(x=>x.name==='MP 3d check').slice(-1)[0].code")
                pg.evaluate(f"csView('{code3}')")
                pg.wait_for_timeout(250)
                chk(f'{tag} 3D shoot has no match play card',
                    pg.locator('#csmp').count()==0 and pg.locator('#csask').count()==0)
                shot_full(pg, f'{tag}-3d-shoot-no-mp', w, h)

            chk(f'{tag} no page errors', not errs, str(errs))
            ctx.close()
        b.close()
finally:
    srv.terminate()

print('ERRORS', bad)
print(f'{len(ok)} passed, {len(bad)} failed')
sys.exit(1 if bad else 0)

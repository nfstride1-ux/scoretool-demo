# Coach link + Calculators (1 Dec 2026, Nathe t1280u "create those missing items"). Real clicks at 390 and 1280.
# Coach link: Me > Coaches & parents makes a view-only link (#cv=) carrying the archer's analytics and diary; a coach phone with no
# ScoreTool data opens it. Calculators: back on the Tools menu, plus unit converter and score average (checked by hand).
# BASE=<url> runs it on a preview; SHOTS=<dir> saves screenshots.
import os,sys,json,subprocess,time,datetime
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE=os.environ.get('BASE','');SHOTS=os.environ.get('SHOTS','')
srv=None
if not BASE:
 srv=subprocess.Popen([sys.executable,'-m','http.server','8797'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);BASE='http://localhost:8797/'
if SHOTS:os.makedirs(SHOTS,exist_ok=True)
ok=[];bad=[]
def chk(n,c):(ok if c else bad).append(n);print(('PASS ' if c else 'FAIL ')+n,flush=True)
D=lambda n:(datetime.date.today()-datetime.timedelta(days=n)).isoformat()
def ses(i,n,ends):return{'id':'s'+str(i),'date':D(n),'round':'Vegas 300 (18 m)','ends':ends,'finished':True,'src':'practice'}
E1=[['10','9','9']]*10   # 280
E2=[['10','10','9']]*10  # 290
E3=[['10','10','10']]*5+[['9','9','9']]*5  # 150+135=285
E0=[['8','8','8']]*10    # 240, 120 days ago
STATE={'profile':'Clubs Test','unlocked':True,'best':[],'plots':[],'sessions':[ses(0,120,E0),ses(1,20,E1),ses(2,10,E2),ses(3,3,E3)],
 'notes':{'s2':'Felt strong, good follow through'},'diary':[{'id':'d1','archer':'Clubs Test','date':D(5),'text':'Worked on my anchor today.'}],
 'setup':[{'archer':'Clubs Test','date':D(8),'cat':'Points','change':'100gn → 120gn','reason':'more FOC','noticed':'groups tighter'}]}
def SEED(state):
 st=json.dumps(state)
 return ("if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.setItem('scoretool.whatsnew.seen','v9999');localStorage.setItem('scoretool.names.asked','1');"
  "localStorage.setItem('scoretool.dname.asked.u_ct',String(Date.now()+864e5*365));localStorage.setItem('scoretool.paid.early',JSON.stringify({ids:['u_ct']}));"
  "localStorage.setItem('scoretool.archers',JSON.stringify([{id:'u_ct',name:'Clubs Test',short:'Clubs',bow:'Compound'}]));localStorage.setItem('scoretool.tester','u_ct');localStorage.setItem('scoretool.cal.u_ct.prompted','1');"
  "localStorage.setItem('scoretool.v1.u_ct',JSON.stringify("+st+"))}")
errs=[]
def page(b,w,seed=True):
 c=b.new_context(viewport={'width':w,'height':900 if w>500 else 844})
 if seed:c.add_init_script(SEED(STATE))
 c.route('https://ntfy.sh/**',lambda r,q:r.fulfill(status=200,body=''))
 P=c.new_page();P.on('pageerror',lambda e:errs.append(f'{w}: {e}'));P.on('dialog',lambda d:d.accept());return c,P
def shot(P,name,full=True):
 if SHOTS:P.screenshot(path=os.path.join(SHOTS,name+'.png'),full_page=full)
def make(P):
 P.click('#clmake');P.wait_for_selector('#cllink',timeout=8000);return P.input_value('#cllink')
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for W in (390,1280):
   c,P=page(b,W);P.goto(BASE);P.wait_for_timeout(2600);P.evaluate("window.tierOf=()=>'pro'")
   P.evaluate("nav('lab_me')");P.wait_for_timeout(400)
   chk(f'{W} Me menu: Coaches & parents row says send your coach a link',P.locator('[data-go="lab_people"]').count()==1 and 'coach a link' in P.text_content('[data-go="lab_people"]'))
   P.click('[data-go="lab_people"]');P.wait_for_timeout(500)
   chk(f'{W} Coaches & parents shows the coach link card and the parent card',P.locator('#coachsharecard').count()==1 and P.locator('#parentcard').count()==1 and 'Send my coach a link' in P.text_content('#coachsharecard'))
   chk(f'{W} defaults: last 3 months, notes + diary + setup ticked',P.input_value('#clrange')=='90' and P.is_checked('#clnotes') and P.is_checked('#cldiary') and P.is_checked('#clsetup'))
   shot(P,f'{W}-coach-01-card')
   url=make(P)
   chk(f'{W} link made: same app address + #cv= (len {len(url)})',url.startswith(BASE.split('?')[0]+'#cv=1.') and len(url)<6000)
   chk(f'{W} summary counts 3 shoots in the last 3 months',"3 shoots" in P.text_content('#clsum'))
   shot(P,f'{W}-coach-02-made')
   P.click('#clprev');P.wait_for_selector('#cvhead',timeout=8000);P.wait_for_timeout(300)
   chk(f'{W} preview: coach view, 3 shoots, tab bar hidden',P.text_content('#cvn')=='3' and P.locator('#tabs').is_hidden())
   rt=P.text_content('#cvrounds')
   chk(f'{W} by round: Vegas 300, best 290, average 285.0, latest 285, 9.50 an arrow',all(x in rt for x in ['300 (18 m)','290','285.0','9.50']) or all(x in rt for x in ['Vegas','290','285.0','9.50']))
   st=P.text_content('#cvshoots')
   chk(f'{W} shoots list: note + halves (first half 30.0, second half 27.0 an end on the 285)','Felt strong, good follow through' in st and 'First half 30.0 an end, second half 27.0 an end' in st)
   chk(f'{W} setup + diary shown','100gn → 120gn' in P.text_content('#cvsetup') and 'groups tighter' in P.text_content('#cvsetup') and 'Worked on my anchor today.' in P.text_content('#cvdiary'))
   chk(f'{W} trend chart drawn',P.locator('.cv-chart svg').count()>=1)
   shot(P,f'{W}-coach-03-view')
   P.click('#cvback');P.wait_for_timeout(600)
   chk(f'{W} Back returns to Coaches & parents, tabs back',P.locator('#coachsharecard').count()==1 and not P.locator('#tabs').is_hidden())
   # coach's own phone: no ScoreTool data at all
   c2,Q=page(b,W,False);Q.goto(url);Q.wait_for_selector('#cvhead',timeout=10000);Q.wait_for_timeout(400)
   chk(f'{W} coach phone (no data, no profile) opens the link: name, 3 shoots, diary',Q.text_content('#cvhead').find('Clubs Test')>=0 and Q.text_content('#cvn')=='3' and Q.locator('#cvdiary').count()==1 and Q.locator('#cvback').count()==0)
   shot(Q,f'{W}-coach-04-coach-phone');c2.close()
   # options: no diary, last 12 months (adds the 120-day-old 240)
   P.uncheck('#cldiary');P.select_option('#clrange','365');url2=make(P)
   P.click('#clprev');P.wait_for_selector('#cvhead',timeout=8000)
   chk(f'{W} 12 months, diary off: 4 shoots, no diary card, setup still there',P.text_content('#cvn')=='4' and P.locator('#cvdiary').count()==0 and P.locator('#cvsetup').count()==1)
   P.click('#cvback');P.wait_for_timeout(500);P.select_option('#clrange','30');P.check('#cldiary');P.uncheck('#clnotes');make(P);P.click('#clprev');P.wait_for_selector('#cvhead',timeout=8000)
   chk(f'{W} 30 days, notes off: 3 shoots, note text left out','Felt strong' not in P.text_content('#cvshoots') and P.text_content('#cvn')=='3')
   P.click('#cvback');P.wait_for_timeout(400);P.check('#clnotes')
   # broken link
   c3,Q=page(b,W,False);Q.goto(BASE+'#cv=1.abc');Q.wait_for_selector('#cvbad',timeout=8000);chk(f'{W} a cut-short link says it can\'t be opened',Q.locator('#cvbad').count()==1);c3.close()
   # diary page button
   P.evaluate("nav('lab_diary')");P.wait_for_timeout(500)
   chk(f'{W} Diary has a Send my coach a link card',P.locator('#dcoach').count()==1)
   P.click('#dcoachgo');P.wait_for_timeout(500);chk(f'{W} its button opens Coaches & parents',P.locator('#coachsharecard').count()==1)
   # ---------- Calculators ----------
   P.evaluate("nav('tools')");P.wait_for_timeout(400)
   chk(f'{W} Tools menu has Calculators',P.locator('[data-go="lab_calc"]').count()==1)
   P.click('[data-go="lab_calc"]');P.wait_for_timeout(500)
   chk(f'{W} Calculators page: speed, KE, FOC, unit converter, score average',P.locator('#cucard').count()==1 and P.locator('#cavcard').count()==1 and 'FOC' in P.text_content('#app') and 'Kinetic energy' in P.text_content('#app'))
   P.select_option('#cuk','len');P.wait_for_timeout(200);P.fill('#cuv','70');P.wait_for_timeout(100)
   o=P.text_content('#cuout');chk(f'{W} 70 m = 76.55 yards, 229.7 feet ({o})','76.55 yards' in o and '229.7 feet' in o)
   P.select_option('#cuk','wt');P.wait_for_timeout(250);P.fill('#cuv','400');P.wait_for_timeout(100)
   o=P.text_content('#cuout');chk(f'{W} 400 grains = 25.92 grams ({o})','25.92 grams' in o)
   P.select_option('#cuk','sp');P.wait_for_timeout(250);P.fill('#cuv','300');P.wait_for_timeout(100)
   o=P.text_content('#cuout');chk(f'{W} 300 fps = 91.44 m/s, 329.2 km/h ({o})','91.44 metres per second' in o and '329.2 km per hour' in o)
   P.fill('#cagoal','600');P.fill('#cais','290');P.fill('#caa','30');P.fill('#cat','60');P.wait_for_timeout(100)
   o=P.text_content('#caout');chk(f'{W} score average: need 10.33 an arrow over 30, so far 9.67 ({o})','10.33' in o and 'last 30 arrows' in o and '9.67' in o)
   P.fill('#cais','600');o=P.text_content('#caout');chk(f'{W} goal reached message','already reached' in o)
   P.fill('#cais','290');P.wait_for_timeout(100);P.locator('#cucard').scroll_into_view_if_needed();shot(P,f'{W}-calc-01');shot(P,f'{W}-calc-01-view',False)
   P.reload();P.wait_for_timeout(2500);P.evaluate("window.tierOf=()=>'pro';nav('lab_calc')");P.wait_for_timeout(500)
   chk(f'{W} calculator figures are kept after reopening',P.input_value('#cuv')=='300' and P.input_value('#cagoal')=='600')
   c.close()
  chk('no page errors '+str(errs[:3]),not errs)
finally:
 if srv:srv.terminate()
print(f'{len(ok)} passed, {len(bad)} failed')
sys.exit(1 if bad else 0)

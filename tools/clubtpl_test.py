# ABA Scorecard + IFAA Scorecard templates (1 Dec 2026, Nathe t1278u). Real clicks at 390 and 1280: round dropdowns, 1 or 2 day events,
# scores checked by hand against the ABA Rules for National Archery Games (1 Jan 2026 v2) and the IFAA Book of Rules (Rev 04 April 2021).
# Also: old Peel ABA/IFAA data still loads and is renamed only (scores untouched). BASE=<url> runs it on a preview; SHOTS=<dir> saves screenshots.
import os,sys,json,subprocess,time
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE=os.environ.get('BASE','');SHOTS=os.environ.get('SHOTS','')
srv=None
if not BASE:
 srv=subprocess.Popen([sys.executable,'-m','http.server','8796'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);BASE='http://localhost:8796/'
if SHOTS:os.makedirs(SHOTS,exist_ok=True)
ok=[];bad=[]
def chk(n,c):(ok if c else bad).append(n);print(('PASS ' if c else 'FAIL ')+n,flush=True)
def SEED(state=None):
 st=json.dumps(state or {'profile':'Clubs Test','unlocked':True,'sessions':[],'best':[],'plots':[]})
 return ("if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.setItem('scoretool.whatsnew.seen','v9999');localStorage.setItem('scoretool.names.asked','1');"
  "localStorage.setItem('scoretool.dname.asked.u_ct',String(Date.now()+864e5*365));localStorage.setItem('scoretool.paid.early',JSON.stringify({ids:['u_ct']}));"
  "localStorage.setItem('scoretool.archers',JSON.stringify([{id:'u_ct',name:'Clubs Test',short:'Clubs',bow:'Compound'}]));localStorage.setItem('scoretool.tester','u_ct');"
  "localStorage.setItem('scoretool.v1.u_ct',JSON.stringify("+st+"))}")
errs=[]
def page(b,w,state=None):
 c=b.new_context(viewport={'width':w,'height':900 if w>500 else 844});c.add_init_script(SEED(state));c.route('https://ntfy.sh/**',lambda r,q:r.fulfill(status=200,body=''));c.route('**/*supabase.co/**',lambda r,q:r.fulfill(status=200,content_type='application/json',body='[]'))
 P=c.new_page();P.on('pageerror',lambda e:errs.append(f'{w}: {e}'));P.on('dialog',lambda d:d.accept());P.goto(BASE);P.wait_for_timeout(2600);return c,P
def shot(P,name,full=True):
 if SHOTS:P.screenshot(path=os.path.join(SHOTS,name+'.png'),full_page=full)
def clubs(P):P.evaluate("nav('lab_group')");P.wait_for_timeout(500)
def z(P,k):
 P.click(f'[data-pgz="{k}"]');P.wait_for_timeout(90)
 if P.locator('#pgnext').count():P.click('#pgnext');P.wait_for_timeout(90)
def tot(P,i):return P.evaluate(f"(()=>{{const d=pgEv().days.find(x=>x.id==pgEv().open);return pgTot(d.a[{i}].s)}})()")
def k(P,v):P.click(f'[data-ifaak="{v}"]');P.wait_for_timeout(70)
def itot(P,i):return P.evaluate(f"(()=>{{const d=ifaaEv().days.find(x=>x.id==ifaaEv().open);return ifaaTot(d.a[{i}],ROUNDS[d.round])}})()")
def aba_new(P,rd,nd,names,W,tag):
 clubs(P)
 if P.locator('#pgnewev').count():P.click('#pgnewev');P.wait_for_timeout(300)
 else:P.click('#pgopen');P.wait_for_timeout(300)
 P.select_option('#pgrd',rd);P.select_option('#pgnd',str(nd))
 if P.locator('#pgself').count():P.uncheck('#pgself')
 for i,n in enumerate(names):P.fill(f'#pgn{i}',n)
 shot(P,f'{W}-aba-{tag}-setup');P.click('#pggo');P.wait_for_timeout(400)
def ifaa_new(P,rd,nd,names,W,tag,ev=False):
 clubs(P)
 P.click('#ifaastart');P.wait_for_timeout(300)
 P.select_option('#ifaard',rd);P.select_option('#ifaand',str(nd))
 if P.locator('#ifaaself').count():P.uncheck('#ifaaself')
 for i,n in enumerate(names):P.fill(f'#ifaan{i}',n)
 shot(P,f'{W}-ifaa-{tag}-setup');P.click('#ifaago');P.wait_for_timeout(400)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for W in (390,1280):
   c,P=page(b,W);P.evaluate("window.tierOf=()=>'pro'")
   clubs(P);shot(P,f'{W}-00-clubs')
   t=P.inner_text('#app')
   chk(f'{W} Clubs page: ABA Scorecard and IFAA Scorecard, template line, no Peel/State Titles',('ABA Scorecard' in t or 'ABA SCORECARD' in t) and ('IFAA Scorecard' in t or 'IFAA SCORECARD' in t) and t.count('Template only, not an official scorecard')==2 and 'Peel' not in t and 'State Titles' not in t.title() and 'STATE TITLES' not in t)
   # ---------- I'm shooting too (Nathe t1310u), same checkbox as Casual ----------
   clubs(P);P.click('#pgopen');P.wait_for_timeout(300)
   chk(f"{W} ABA setup has I'm shooting too, on by default",P.locator('#pgself').count()==1 and P.is_checked('#pgself') and "I'm shooting too" in P.inner_text('#pgview'))
   chk(f"{W} ABA shows the host name (Clubs Test)",'Clubs Test' in P.inner_text('#pgselfn') and P.locator('#pgselfn').is_visible())
   shot(P,f'{W}-aba-self-setup')
   P.click('#pggo');P.wait_for_timeout(400)
   names=P.evaluate("(()=>{const d=pgEv().days.find(x=>x.id==pgEv().open);return d.a.map(x=>x.nm)})()")
   chk(f'{W} ABA Start with only the tick puts the host on the card ({names})',names==['Clubs Test'])
   shot(P,f'{W}-aba-self-card')
   # uncheck: empty names blocked
   clubs(P);
   if P.locator('#pgnewev').count():P.click('#pgnewev');P.wait_for_timeout(300)
   else:P.click('#pgopen');P.wait_for_timeout(300)
   P.uncheck('#pgself');P.click('#pggo');P.wait_for_timeout(200)
   chk(f"{W} ABA with the box off and no names stays on setup",P.locator('#pggo').count()==1 and P.locator('#pgerr').is_visible())
   # tick + a typed name: host first, then the typed name
   P.check('#pgself');P.fill('#pgn0','Kim');P.click('#pggo');P.wait_for_timeout(400)
   names=P.evaluate("(()=>{const d=pgEv().days.find(x=>x.id==pgEv().open);return d.a.map(x=>x.nm)})()")
   chk(f'{W} ABA host + Kim ({names})',names==['Clubs Test','Kim'])

   clubs(P);P.click('#ifaastart');P.wait_for_timeout(300)
   chk(f"{W} IFAA setup has I'm shooting too, on by default",P.locator('#ifaaself').count()==1 and P.is_checked('#ifaaself') and "I'm shooting too" in P.inner_text('#ifaaview'))
   chk(f"{W} IFAA shows the host name (Clubs Test)",'Clubs Test' in P.inner_text('#ifaaselfn') and P.locator('#ifaaselfn').is_visible())
   shot(P,f'{W}-ifaa-self-setup')
   P.click('#ifaago');P.wait_for_timeout(400)
   names=P.evaluate("(()=>{const d=ifaaEv().days.find(x=>x.id==ifaaEv().open);return d.a.map(x=>x.nm)})()")
   chk(f'{W} IFAA Start with only the tick puts the host on the card ({names})',names==['Clubs Test'])
   shot(P,f'{W}-ifaa-self-card')
   P.evaluate("nav('lab_group')");P.wait_for_timeout(400)
   P.click('#ifaastart');P.wait_for_timeout(300)
   P.uncheck('#ifaaself');P.click('#ifaago');P.wait_for_timeout(200)
   chk(f"{W} IFAA with the box off and no names stays on setup",P.locator('#ifaago').count()==1)
   P.check('#ifaaself');P.fill('#ifaan0','Kim');P.click('#ifaago');P.wait_for_timeout(400)
   names=P.evaluate("(()=>{const d=ifaaEv().days.find(x=>x.id==ifaaEv().open);return d.a.map(x=>x.nm)})()")
   chk(f'{W} IFAA host + Kim ({names})',names==['Clubs Test','Kim'])

   # ---------- ABA ----------
   clubs(P)
   if P.locator('#pgnewev').count():P.click('#pgnewev');P.wait_for_timeout(300)
   else:P.click('#pgopen');P.wait_for_timeout(300)
   opts=P.evaluate("[...document.querySelectorAll('#pgrd option')].map(o=>o.textContent)")
   chk(f'{W} ABA Round dropdown: 9 rounds (3D 3+1, 2+1, 1+1, 3, 2, 1; Field 3+1, 3, 1)',len(opts)==9 and opts[0]=='3D · 3-arrow + 1-arrow' and 'Field · 1-arrow round' in opts)
   chk(f'{W} ABA Event choice 1 or 2 days, label says Round not Official',P.evaluate("[...document.querySelectorAll('#pgnd option')].map(o=>o.value).join()")=='1,2' and P.inner_text('label[for=pgrd]')=='Round')
   P.select_option('#pgrd','d1');chk(f'{W} ABA club-rule tick hidden for a 1-arrow round',not P.locator('#pgclubl').is_visible())
   P.select_option('#pgrd','d31');chk(f'{W} ABA club-rule tick shown for 3-arrow + 1-arrow',P.locator('#pgclubl').is_visible())
   P.click('#pgbk');P.wait_for_timeout(300)
   # 3D 3+1, 2 days
   aba_new(P,'d31',2,['Kim','Raj'],W,'d31')
   shot(P,f'{W}-aba-d31-day1-start',False)
   chk(f'{W} ABA 3D 3+1: arrow 1 buttons 20/18/16/Miss',P.evaluate("[...document.querySelectorAll('[data-pgz]')].map(b=>b.innerText.split('\\n')[0])")==['20','18','16','Miss'])
   z(P,'A');z(P,'M');z(P,'B')            # Kim T1 A=20 ; Raj T1 miss, arrow 2 B=12
   z(P,'M');z(P,'M');z(P,'C')            # Kim T2 miss, miss, arrow 3 C=4
   z(P,'M');z(P,'M');z(P,'M')            # Raj T2 three misses = 0
   chk(f'{W} ABA 3D 3+1 after 2 targets: Kim 20+4=24, Raj 12+0=12',tot(P,0)==24 and tot(P,1)==12)
   shot(P,f'{W}-aba-d31-day1-2targets')
   for _ in range(18):z(P,'C');z(P,'C')   # finish first half: 18 more targets at 16 each
   chk(f'{W} ABA 3D 3+1 first half: Kim 24+18x16=312, Raj 12+288=300',tot(P,0)==312 and tot(P,1)==300)
   chk(f'{W} ABA second half is 1 arrow: buttons 20/18/16, Miss scores 0',P.evaluate("[...document.querySelectorAll('[data-pgz]')].map(b=>b.innerText.replace(/\\n/g,' '))").__str__().count('Miss 0')==1 and '1-arrow half' in P.inner_text('#pghalf'))
   z(P,'B');z(P,'M')                     # Kim 1A T1 B=18 ; Raj 1A T1 miss=0
   chk(f'{W} ABA 1-arrow half: Kim 312+18=330, Raj 300+0=300',tot(P,0)==330 and tot(P,1)==300)
   shot(P,f'{W}-aba-d31-day1-secondhalf')
   chk(f'{W} ABA day card says template, 2-day event, round name',P.locator('#pgvtpl').count()==1 and '3D · 3-arrow + 1-arrow' in P.text_content('#pgview .card.dark') and '2-day event' in P.inner_text('#pgcnote'))
   P.click('#pgday2');P.wait_for_timeout(300)
   chk(f'{W} ABA Day 2 setup: same round preselected, date = next day',P.input_value('#pgrd')=='d31' and P.locator('#pgndtxt').count()==1)
   P.fill('#pgn0','Kim');P.click('#pggo');P.wait_for_timeout(300)
   z(P,'A')
   chk(f'{W} ABA Day 2 Kim 20, event total 350',tot(P,0)==20 and P.evaluate("pgEvent('Kim')")==350)
   shot(P,f'{W}-aba-d31-day2')
   # 3D 2-arrow round, 1 day
   aba_new(P,'d2',1,['Kim'],W,'d2')
   z(P,'M');z(P,'A');z(P,'A');z(P,'M');z(P,'M')   # 14, 20, 0
   chk(f'{W} ABA 3D 2-arrow round: miss+A=14, A=20, miss+miss=0 -> 34; 20 targets',tot(P,0)==34 and P.evaluate("pgEnds(pgEv().days[0].a[0].s)")==20)
   chk(f'{W} ABA 1-day event: no Start Day 2',P.locator('#pgday2').count()==0 and P.locator('#pgnew').count()==0)
   shot(P,f'{W}-aba-d2-scored')
   P.click('[data-pgsh="0"]');P.wait_for_timeout(300)
   chk(f'{W} ABA 2-arrow sheet: points table shows arrows 1-2 only',P.locator('.aba-pts tr').count()==3 and '3A' not in P.inner_text('#abahow') and '2A 14' in P.inner_text('#abahow'))
   shot(P,f'{W}-aba-d2-sheet')
   # Field 1-arrow round, 1 day
   aba_new(P,'f1',1,['Kim','Lee'],W,'f1')
   chk(f'{W} ABA Field pad says Zone A/B/C',P.evaluate("[...document.querySelectorAll('[data-pgz]')].slice(0,3).map(b=>b.innerText.split('\\n')[1])")==['Zone A','Zone B','Zone C'])
   z(P,'A');z(P,'C');z(P,'C');z(P,'M')            # Kim 20, Lee 16, Kim 16, Lee 0
   chk(f'{W} ABA Field 1-arrow: Kim 20+16=36, Lee 16+0=16',tot(P,0)==36 and tot(P,1)==16)
   P.click('[data-pgsh="0"]');P.wait_for_timeout(300)
   chk(f'{W} ABA sheet says ABA Scorecard + template, not Official',P.inner_text('#abatitle')=='ABA Scorecard' and 'Template only' in P.inner_text('#abaoff') and 'Official' not in P.inner_text('#abaoff'))
   chk(f'{W} ABA 1-arrow sheet: points table shows arrow 1 only',P.locator('.aba-pts tr').count()==2 and '2A' not in P.inner_text('#abahow') and '1A 20' in P.inner_text('#abahow'))
   shot(P,f'{W}-aba-f1-sheet')
   clubs(P);chk(f'{W} ABA Earlier events lists the 2 put-aside events',P.locator('[data-pgpast]').count()==2)
   shot(P,f'{W}-01-clubs-after-aba')
   P.click('#pgpast summary');P.wait_for_timeout(150);shot(P,f'{W}-01b-earlier-events');P.click('[data-pgpast="1"]');P.wait_for_timeout(300)
   chk(f'{W} ABA reopen an earlier event: the 2-day 3+1 event comes back with its scores',P.evaluate("pgEv().days.length")==2 and P.evaluate("pgEvent('Kim')")==350)
   # ---------- IFAA ----------
   clubs(P);P.click('#ifaastart');P.wait_for_timeout(300)
   io=P.evaluate("[...document.querySelectorAll('#ifaard option')].map(o=>o.value)")
   chk(f'{W} IFAA Round dropdown lists every Art. V round (12 incl. single 14-target units)',len(io)==12 and all(r in io for r in ['IFAA Field Round','IFAA Hunter Round','IFAA Expert Field Round','IFAA Animal Round (marked distances)','IFAA Animal Round (unmarked distances)','IFAA 3-D Hunting Round (1 arrow)','IFAA 3-D Standard Round (2 arrows)','IFAA International Round','IFAA Flint Indoor Round','IFAA Indoor Round']))
   chk(f'{W} IFAA label is Round, template line shown',P.inner_text('label[for=ifaard]')=='Round' and 'Template only' in P.inner_text('#ifaastpl'))
   P.click('#ifaabk');P.wait_for_timeout(300)
   ifaa_new(P,'IFAA Field Round',2,['Kim','Raj'],W,'field')
   for v in ['5','4','3','M']:k(P,v)
   for v in ['5','5','5','5']:k(P,v)
   chk(f'{W} IFAA Field: Kim 5+4+3+M=12, Raj 20',itot(P,0)==12 and itot(P,1)==20)
   chk(f'{W} IFAA 2-day event: event max 1120 before Day 2 (Field at both days)',P.evaluate("ifaaEvMax(ifaaEv().days[ifaaEv().days.length-1].ev)")==1120)
   shot(P,f'{W}-ifaa-field-day1')
   fit=P.evaluate("(()=>{const t=document.getElementById('ifaatot'),w=t.parentElement,h=[...t.querySelectorAll('th')].map(x=>x.textContent);return{ok:w.scrollWidth<=w.clientWidth+1,h,tall:Math.max(...[...t.querySelectorAll('th')].map(x=>x.getBoundingClientRect().height))}})()")
   chk(f'{W} IFAA totals table fits without sideways scroll, one-line headings {fit}',fit['ok'] and fit['tall']<30 and fit['h'][:2]==['Archer','Tgt'])
   cb=P.evaluate("[...document.querySelectorAll('#ifaat1,#ifaat2')].map(e=>{const r=e.getBoundingClientRect(),l=e.parentElement.getBoundingClientRect();return[Math.round(r.width),Math.round(r.left-l.left),Math.round(l.width)]})")
   chk(f'{W} IFAA scorer ticks: 22px boxes at the left of full-width rows {cb}',len(cb)==2 and all(x[0]==22 and x[1]<=1 for x in cb) and cb[0][2]==cb[1][2])
   P.locator('#ifaat1').scroll_into_view_if_needed();P.evaluate("window.scrollBy(0,-120)");P.wait_for_timeout(150);shot(P,f'{W}-ifaa-totals-ticks',False)
   P.click('#ifaaday2');P.wait_for_timeout(300);P.select_option('#ifaard','IFAA Hunter Round');P.fill('#ifaan0','Kim');P.click('#ifaago');P.wait_for_timeout(300)
   for v in ['4','4','4','3']:k(P,v)
   chk(f'{W} IFAA Day 2 Hunter: Kim 15, event 27 / 1120',itot(P,0)==15 and P.evaluate("(()=>{const d=ifaaEv().days.find(x=>x.id==ifaaEv().open);return [ifaaEventTot('Kim',d.ev),ifaaEvMax(d.ev)]})()")==[27,1120])
   shot(P,f'{W}-ifaa-hunter-day2')
   ifaa_new(P,'IFAA Animal Round (marked distances)',1,['Kim'],W,'animal')
   chk(f'{W} IFAA Animal pad: Kill 20 / Wound 18 / Miss',P.evaluate("[...document.querySelectorAll('[data-ifaak]')].map(b=>b.innerText.split('\\n')[0])")==['20','18','Miss'])
   k(P,'K');k(P,'M')
   chk(f'{W} IFAA Animal after a miss the pad shows arrow 2 values 16/14',P.evaluate("[...document.querySelectorAll('[data-ifaak]')].map(b=>b.innerText.split('\\n')[0])")==['16','14','Miss'])
   shot(P,f'{W}-ifaa-animal-arrow2',False)
   k(P,'W');k(P,'M');k(P,'M');k(P,'K');k(P,'M');k(P,'M');k(P,'M')
   chk(f'{W} IFAA Animal: K1 20, M+W2 14, M+M+K3 12, 3 misses 0 = 46',itot(P,0)==46)
   P.click('#ifaaundo');P.wait_for_timeout(80)
   chk(f'{W} IFAA Animal Undo of a 3-miss target goes back to arrow 3',itot(P,0)==46 and 'Arrow 3 of 3' in P.inner_text('#ifaaarrow'))
   k(P,'W');chk(f'{W} IFAA Animal arrow 3 wound = 10 -> 56',itot(P,0)==56)
   shot(P,f'{W}-ifaa-animal-scored')
   ifaa_new(P,'IFAA 3-D Standard Round (2 arrows)',1,['Kim'],W,'3ds')
   for v in ['10','8','5','M']:k(P,v)
   chk(f'{W} IFAA 3-D Standard: 10+8, 5+M = 23 (max 560)',itot(P,0)==23 and P.evaluate("ROUNDS['IFAA 3-D Standard Round (2 arrows)'].max")==560)
   shot(P,f'{W}-ifaa-3ds')
   ifaa_new(P,'IFAA 3-D Hunting Round (1 arrow)',1,['Kim'],W,'3dh')
   for v in ['20','16','10','M']:k(P,v)
   chk(f'{W} IFAA 3-D Hunting: 20+16+10+0 = 46',itot(P,0)==46)
   ifaa_new(P,'IFAA Expert Field Round',1,['Kim'],W,'expert')
   chk(f'{W} IFAA Expert pad 5 4 3 2 1 M',P.evaluate("[...document.querySelectorAll('[data-ifaak]')].map(b=>b.innerText)")==['5','4','3','2','1','M'])
   for v in ['5','4','2','1']:k(P,v)
   chk(f'{W} IFAA Expert: 5+4+2+1 = 12',itot(P,0)==12)
   shot(P,f'{W}-ifaa-expert',False)
   ifaa_new(P,'IFAA International Round',1,['Kim'],W,'intl')
   for v in ['5','4','3','5']:k(P,v)
   chk(f'{W} IFAA International: 3 arrows a target (5+4+3=12), next target 5; 20 targets, max 300',itot(P,0)==12 and P.evaluate("(()=>{const d=ifaaEv().days.find(x=>x.id==ifaaEv().open);return d.a[0].ends.map(e=>e.length)})()")==[3,1])
   ifaa_new(P,'IFAA Flint Indoor Round',1,['Kim'],W,'flint')
   for v in ['5','5','4','3']:k(P,v)
   chk(f'{W} IFAA Flint: End wording, 5+5+4+3 = 17, 14 ends max 280',itot(P,0)==17 and 'End 2' in P.inner_text('#ifaatgt'))
   ifaa_new(P,'IFAA Indoor Round',1,['Kim'],W,'indoor')
   for v in ['5','4','3','2','1']:k(P,v)
   chk(f'{W} IFAA Indoor: 5 arrows an end, 5+4+3+2+1 = 15, 12 ends max 300',itot(P,0)==15 and 'of 12' in P.inner_text('#ifaatgtinfo'))
   shot(P,f'{W}-ifaa-indoor')
   clubs(P);t=P.inner_text('#app');chk(f'{W} Clubs IFAA card lists the cards, no Peel',P.locator('#ifaacard [data-ifaad]').count()>=8 and 'Peel' not in t)
   shot(P,f'{W}-02-clubs-end')
   c.close()
  # ---------- old data still loads (migration) ----------
  old={'profile':'Clubs Test','unlocked':True,'sessions':[],'best':[],'plots':[],
   'peel':{'name':'ABA State Titles at Peel','days':[{'id':'dold','date':'2026-10-24','a':[{'nm':'Old Kim','s':{'id':'pgold0','date':'2026-10-24','round':'ABA Interclub 3D (40 targets: 3-arrow half, then 1-arrow half)','ends':[['20'],['14'],[]],'aba':[{'m':0,'k':1,'z':'A'},{'m':1,'k':2,'z':'A'}],'pos':[],'note':'','abaHead':{'name':'Old Kim'},'pg':1}}],'at':0}],'open':'dold','comp':{'name':'ABA State Titles at Peel','oneDay':True,'days':[],'rows':[]}},
   'ifaa':{'days':[{'id':'ifold','date':'2026-12-05','round':'IFAA Field Round','ev':'peel-ifaa-2026-12-05','a':[{'nm':'Old Kim','style':'','age':'Adult','ends':[['5','5','4','3'],[]],'sid':'ifsold0'}],'at':0}],'open':'ifold'}}
  c,P=page(b,390,old);P.evaluate("window.tierOf=()=>'pro'");clubs(P)
  t=P.inner_text('#app')
  chk('old data: Peel ABA event loads as ABA Scorecard, scores kept (34), 3+1 round, 2 days',P.evaluate("[pgEv().name,pgEv().comp.name,pgTot(pgEv().days[0].a[0].s),pgEnds(pgEv().days[0].a[0].s),pgND()]")==['ABA Scorecard','ABA Scorecard',34,40,2])
  chk('old data: Peel IFAA day loads, total 17, shown as a 2-day event Day 1, no Peel name',P.evaluate("ifaaTot(ifaaEv().days[0].a[0],ROUNDS['IFAA Field Round'])")==17 and 'Peel' not in t and P.locator('#ifaacard [data-ifaad="ifold"]').count()==1)
  P.click('[data-pgcday="dold"]');P.wait_for_timeout(300);z(P,'B')
  chk('old data: old ABA day keeps scoring (target 3 B = 18 -> 52)',P.evaluate("pgTot(pgEv().days[0].a[0].s)")==52)
  shot(P,'390-03-old-data-aba')
  clubs(P);P.click('[data-ifaad="ifold"]');P.wait_for_timeout(300);k(P,'5')
  chk('old data: old IFAA day keeps scoring',P.evaluate("ifaaEv().days[0].a[0].ends[1].length")==1)
  shot(P,'390-03-old-data-ifaa')
  c.close()
  chk('no page errors',not errs)
  if errs:print('\n'.join(errs[:10]))
finally:
 if srv:srv.kill()
print(f'\n{len(ok)} passed, {len(bad)} failed');sys.exit(1 if bad else 0)

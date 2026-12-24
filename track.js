/* Anonymous visit and install counts (24 Dec 2026, Nathe t1520u). GoatCounter, the same account archerycalendars.com uses
   (archerycalendars.goatcounter.com): no cookies, no personal data. Only these fixed paths are ever sent:
     /scoretool                              a visit (one per page load)
     /scoretool/event/install                Android / desktop "Install app" finished (appinstalled)
     /scoretool/event/home-screen-open       opened from the home screen (iPhone Add to Home Screen, Android installed app)
     /scoretool/event/home-screen-install    first time this device opens it from the home screen (flag scoretool.gc.installed_v1)
     /scoretool/event/new-profile            a new local archer profile was created (no name, no id)
   No page address, hash, query (?tester=...; count.js would add it, so it is stripped), referrer, name, email, score or PIN is sent.
   Skipped on preview and test copies (scoretool-lab, localhost, 127.0.0.1, file:) and in automated test browsers (navigator.webdriver),
   so tests never add to the real counts. Offline or ad-blocked: the script just fails to load and nothing in the app is affected. */
(function(){
 var ENDPOINT='https://archerycalendars.goatcounter.com/count',Q=[],KEY='scoretool.gc.installed_v1';
 function skip(){try{
  var h=location.hostname||'',p=location.pathname||'';
  if(navigator.webdriver)return true;
  if(location.protocol==='file:')return true;
  if(h==='localhost'||h==='127.0.0.1'||h==='[::1]'||h==='0.0.0.0'||/\.local$/.test(h))return true;
  if(/scoretool-lab/.test(h)||/\/scoretool-lab(\/|$)/.test(p))return true;
  return false;}catch(e){return true}}
 var OFF=skip();
 function ready(){var g=window.goatcounter;return !!(g&&typeof g.count==='function')}
 function send(o){try{if(OFF)return;if(ready())window.goatcounter.count(o);else if(Q.length<20)Q.push(o)}catch(e){}}
 function flush(){try{if(!ready())return;Q.splice(0).forEach(function(o){try{window.goatcounter.count(o)}catch(e){}})}catch(e){}}
 /* event helper: fixed event names only */
 var EV={install:['/scoretool/event/install','ScoreTool Installed (PWA)'],
  'home-screen-open':['/scoretool/event/home-screen-open','ScoreTool Home Screen Open'],
  'home-screen-install':['/scoretool/event/home-screen-install','ScoreTool Home Screen Install (First Launch)'],
  'new-profile':['/scoretool/event/new-profile','ScoreTool New Profile']};
 window.stCount=function(name){try{var e=EV[name];if(!e)return;send({path:e[0],title:e[1],event:true,referrer:''})}catch(e){}};
 window.stCountOff=OFF;
 if(OFF)return;
 try{
  window.goatcounter=window.goatcounter||{};
  window.goatcounter.no_onload=true;           /* we count the visit ourselves with the fixed /scoretool path */
  window.goatcounter.no_events=true;          /* no automatic outbound-link events (their URLs could carry details) */
  window.goatcounter.referrer=function(){return ''};
  var s=document.createElement('script');s.async=true;s.src='https://gc.zgo.at/count.js';
  s.setAttribute('data-goatcounter',ENDPOINT);
  s.onload=function(){
   /* count.js adds the page query string (q=, e.g. ?tester=...) to every hit: drop it, and any referrer, so only the fixed path and title go out */
   try{var g=window.goatcounter,gd=g.get_data;if(typeof gd==='function')g.get_data=function(v){var d=gd.call(g,v);try{d.q='';d.r=''}catch(e){}return d}}catch(e){}
   flush();visit()};
  s.onerror=function(){Q.length=0};
  (document.head||document.documentElement).appendChild(s);
 }catch(e){}
 var visited=false;
 function visit(){if(visited)return;visited=true;send({path:'/scoretool',title:'ScoreTool',referrer:''})}
 try{window.addEventListener('appinstalled',function(){window.stCount('install')})}catch(e){}
 try{
  var st=false;
  try{st=(window.matchMedia&&window.matchMedia('(display-mode: standalone)').matches)||window.navigator.standalone===true}catch(e){}
  if(st){
   window.stCount('home-screen-open');
   var first=false;try{first=!localStorage.getItem(KEY)}catch(e){}
   if(first){try{localStorage.setItem(KEY,'1')}catch(e){}window.stCount('home-screen-install')}
  }
 }catch(e){}
})();

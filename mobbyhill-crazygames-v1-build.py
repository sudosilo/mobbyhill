#!/usr/bin/env python3
# MobbyHill CrazyGames build.
# Reads index.html, data.js and game.js in this folder and writes
# mobbyhill-crazygames-v1.html, one self contained file for CrazyGames.
# Run: python3 mobbyhill-crazygames-v1-build.py
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'mobbyhill-crazygames-v1.html')
html = open(os.path.join(HERE, 'index.html'), encoding='utf-8').read()
data = open(os.path.join(HERE, 'data.js'), encoding='utf-8').read()
game = open(os.path.join(HERE, 'game.js'), encoding='utf-8').read()


def swap(text, old, new, count=1):
    if text.count(old) < count:
        sys.exit('build stopped, could not find: ' + old[:80])
    return text.replace(old, new)


def cut(text, start, end):
    a = text.find(start)
    b = text.find(end, a)
    if a < 0 or b < 0:
        sys.exit('build stopped, could not find: ' + start[:60])
    return text[:a] + text[b + len(end):]


# the update shell, the score hub script and the update notice come out, the modules are inlined below
html = cut(html, '<script src="https://2026-10-30-orange-scores.vercel.app/sdk.js"></script>', '})();\n</script>')
html = re.sub(r'<div id="upd"[^>]*></div>\n?', '', html, count=1)

# the creator seal carries donate and outside links, CrazyGames does not allow those
html = cut(html, '<!-- =====================================================================\n       MOHAVE TECHNOLOGY GROUP // CREATOR SEAL',
           'END CREATOR SEAL ===================== -->')
html = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', html, flags=re.S)

# no sign in, no token checkout, no outside score board in a portal build
html = re.sub(r'<div class="acct" id="acct">.*?<div id="acMsg"></div>\n\s*</div>', '<div id="acct" style="display:none"><div id="acOut"></div><div id="acOn"></div><div id="acWho"></div><div id="acMsg"></div><div id="acProv"></div><input id="acEmail"><input id="acCode"><div id="acCodeRow"></div><button id="acSend"></button><button id="acVerify"></button><button id="acBuy"></button><button id="acOff"></button></div>', html, count=1, flags=re.S)
html = swap(html, '<button class="sbtn" id="bBoard">Scores</button>', '<button class="sbtn" id="bBoard" style="display:none">Scores</button>')
html = swap(html, '<div id="sub">', '<div id="sub" style="display:none">')
html = swap(html, '<div id="subMsg"></div>', '<div id="subMsg" style="display:none"></div>')
html = swap(html, '<button id="cBoard">Scores</button>', '<button id="cBoard" style="display:none">Scores</button>')
html = swap(html, 'Signed in players get tokens every week, and token buys stay on the account.',
            'You get 1000 tokens every week, and parts and rigs bought with tokens stay yours.')

# the version notes comment in the head names outside services, it comes out
html = re.sub(r'<!--\nMobbyHill v\d+\..*?-->\n?', '', html, count=1, flags=re.S)

# no text selection, magnifier or long press menu on phones
html = swap(html, '</head>', '<style>body{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;}</style>\n</head>')

# new players start with a full wallet so a rig can be unlocked on the first visit
# tokens live in the CrazyGames save instead of the score hub server, same prices, same weekly grant
wallet = r'''const HUB='';
const MHW={grant:1000,cap:3000,items:{fuelcan:120,repair:150,turbo:300,sticky:250,'part-lift-1':300,'part-lift-2':800,'part-tires-1':400,'part-engine-1':600,'part-snorkel-1':300,'part-tank-1':350,'part-tires-2':450,'part-lockers-1':500,'part-sliders-1':350,'part-guard-1':300,'part-shocks-1':550,'part-chains-1':250,'part-rope-1':300,'part-winch-1':350,'veh-sxs':1500,'veh-suv':1500,'veh-pickup':2500}};
function mhWeek(){return Math.floor((Date.now()/86400000+3)/7);}
function mhState(){let s=null;try{s=JSON.parse(localStorage.getItem('mobbyhill-wallet')||'null');}catch(e){}
  if(!s||typeof s.tokens!=='number')s={tokens:MHW.cap-MHW.grant,cycle:-1,unlocks:[]};let granted=0;const c=mhWeek();
  if(s.cycle!==c){const room=Math.max(0,MHW.cap-s.tokens);granted=Math.min(MHW.grant,room);s.tokens+=granted;s.cycle=c;}
  try{localStorage.setItem('mobbyhill-wallet',JSON.stringify(s));}catch(e){}return {s,granted,next:(c+1)*7*86400000-3*86400000};}
function api(path,method,body){
  if(path!=='mh-wallet')return Promise.resolve({ok:false,error:'offline'});
  const w=mhState(),s=w.s;
  if(method!=='POST')return Promise.resolve({ok:true,balance:s.tokens,granted:w.granted,grant:MHW.grant,cap:MHW.cap,next:w.next,items:MHW.items,unlocks:s.unlocks.slice()});
  const item=body&&body.item;if(!Object.prototype.hasOwnProperty.call(MHW.items,item))return Promise.resolve({ok:false,error:'unknown_item'});
  const keep=/^(veh|part)-/.test(item),price=MHW.items[item];
  if(keep&&s.unlocks.includes(item))return Promise.resolve({ok:true,item,price,balance:s.tokens,owned:true,kept:keep});
  if(s.tokens<price)return Promise.resolve({ok:false,error:'not_enough_tokens',balance:s.tokens,price});
  s.tokens-=price;if(keep)s.unlocks.push(item);try{localStorage.setItem('mobbyhill-wallet',JSON.stringify(s));}catch(e){}
  return Promise.resolve({ok:true,item,price,balance:s.tokens,owned:false,kept:keep});}'''
game = swap(game, "const HUB='https://2026-10-30-orange-scores.vercel.app/api/';", wallet)
game = re.sub(r"function api\(path,method,body\)\{\n  const h=.*?\.catch\(\(\)=>\(\{ok:false,error:'offline'\}\)\);\}", '', game, count=1, flags=re.S)
if 'fetch(HUB' in game:
    sys.exit('build stopped, the server wallet is still in game.js')
game = swap(game, "let ACC={tok:'',name:'',unl:[]};", "let ACC={tok:'local',name:'',unl:[]};")
game = swap(game, "try{const a=JSON.parse(localStorage.getItem('mobbyhill-acct')||'null');if(a&&typeof a.tok==='string')ACC={tok:a.tok,name:String(a.name||''),unl:Array.isArray(a.unl)?a.unl:[]};}catch(e){}",
            "try{ACC.unl=mhState().s.unlocks.slice();}catch(e){}")
game = swap(game, "function saveAcc(){try{localStorage.setItem('mobbyhill-acct',JSON.stringify(ACC));}catch(e){}}", "function saveAcc(){}")
game = swap(game, "'Unlock '+VEHS[VPEND].n+' for '+pr+' tokens. Sign in below to use tokens. Unlocks stay on your account.'", "''")
game = swap(game, "Tokens refill 1000 every week.", "You get 1000 tokens every week.")
# sign in, provider tabs and checkout never run in this build
game = re.sub(r"\(function\(\)\{[^\n]*access_token[^\n]*\n[^\n]*\}\)\(\);", '', game, count=1)
game = game.replace("window.open(", "(function(){return null;})(")
game = game.replace("loadProviders();", "")

# saves go through the CrazyGames Data Module
game = game.replace('localStorage.', 'cgStore().')
data = data.replace('localStorage.', 'cgStore().')

# the SDK hears when a run is on and when the player is in a menu
game = swap(game, "function begin(tilt){$('start').classList.add('hide');G.started=true;", "function begin(tilt){$('start').classList.add('hide');G.started=true;if(window.cgPlay)window.cgPlay(true);")
game = swap(game, "function openMenu(){G.started=false;", "function openMenu(){G.started=false;if(window.cgPlay)window.cgPlay(false);")
game = swap(game, "function endRun(why){if(G.ended)return;G.ended=true;", "function endRun(why){if(G.ended)return;G.ended=true;if(window.cgPlay)window.cgPlay(false);")
game = swap(game, "function newRun(){resetRig(true);", "function newRun(){resetRig(true);if(window.cgPlay&&G.started)window.cgPlay(true);")

boot = r'''<script>
function cgStore(){ try{ if(window.__cgReady&&window.CrazyGames&&window.CrazyGames.SDK&&window.CrazyGames.SDK.data) return window.CrazyGames.SDK.data; }catch(e){} return window.localStorage; }
</script>
<script src="https://sdk.crazygames.com/crazygames-sdk-v3.js"></script>
<script type="text/plain" id="mhData">__DATA__</script>
<script type="text/plain" id="mhGame">__GAME__</script>
<script>
(function(){
  var sdk=null, playing=false, booted=false;
  window.cgPlay=function(on){
    if(!sdk||on===playing) return;
    playing=on;
    try{ if(on) sdk.game.gameplayStart(); else sdk.game.gameplayStop(); }catch(e){}
  };
  function applyMute(s){
    var m=!!(s&&s.muteAudio);
    if(typeof G==='undefined') return;
    G.snd=!m; var b=document.getElementById('bSnd'); if(b) b.classList.toggle('on',G.snd);
    try{ if(m&&typeof AC!=='undefined'&&AC) AC.suspend(); }catch(e){}
  }
  function run(id){ var s=document.createElement('script'); s.textContent=document.getElementById(id).textContent; document.body.appendChild(s); }
  function startGame(){ if(booted) return; booted=true; run('mhData'); run('mhGame'); }
  async function boot(){
    if(!window.CrazyGames||!window.CrazyGames.SDK){ startGame(); return; }
    try{
      await window.CrazyGames.SDK.init();
      sdk=window.CrazyGames.SDK;
      if(!booted) window.__cgReady=true;
      startGame();
      try{ sdk.game.loadingStop(); }catch(e){}
      try{ applyMute(sdk.game.settings); sdk.game.addSettingsChangeListener(applyMute); }catch(e){}
    }catch(e){ sdk=null; window.__cgReady=false; startGame(); }
  }
  setTimeout(function(){ if(!booted){ window.__cgReady=false; startGame(); } },8000);
  if(document.readyState==='complete') boot(); else window.addEventListener('load',boot);
})();
</script>
'''
for js in (data, game):
    if '</script' in js.lower():
        sys.exit('build stopped, a module holds a closing script tag')
boot = boot.replace('__DATA__', data).replace('__GAME__', game)
html = swap(html, '</body>', boot + '</body>')
if re.search(r'https?://[^"\'\s]*(stripe|linkedin|pajamastan|orange-scores|github)', html, re.I):
    sys.exit('build stopped, an outside link is still in the page: ' + re.search(r'https?://[^"\'\s]*(stripe|linkedin|pajamastan|orange-scores|github)', html, re.I).group(0))
open(OUT, 'w', encoding='utf-8').write(html)
print('wrote', OUT, len(html))

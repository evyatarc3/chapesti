"""Navigation and stability fixes for every game built on this engine (demo, sold games, friends, kids, Avigal).
   Each index.html is patched once: python3 tools/stability.py path/to/index.html
   A patched file is left as it is, so make_engine.py can run on a source with or without the fixes."""
import re,sys,pathlib
def apply(s): return pictures(first(s))
def first(s):
    if "const NAVK=" in s or ",NAVK=" in s:return s
    chars='id="chars"' in s;AR="const AR=" in s
    def R(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    # 1. phone back button / edge swipe moves one screen back inside the game, and a page reload returns to the same screen
    R('function show(id){document.querySelectorAll','''/* nav: every screen is a history entry, so "back" on the phone stays inside the game. The history is only ever
   changed in navSync, one step at a time, until its depth matches the screen that is showing. */
const SCR=[...document.querySelectorAll(".screen")].map(x=>x.id),DEPTH=Object.fromEntries(SCR.map((x,i)=>[x,i])),NAVK=KEY+"_nav";
const histAt=()=>(history.state&&history.state.d)||0,curScreen=()=>document.querySelector(".screen.on").id;
let navAt=histAt(),navBusy=0,navT=-1e4;
function navSync(){if(navBusy)return;const d=DEPTH[curScreen()];
  if(d>navAt){while(navAt<d)history.pushState({d:++navAt},"")}
  else if(d<navAt){navBusy=setTimeout(navDone,800);history.go(d-navAt)}}
function navDone(){clearTimeout(navBusy);navBusy=0;navAt=histAt();navSync()}
window.addEventListener("popstate",()=>{if(navBusy){navDone();return}
  const was=navAt;navAt=histAt();const cur=curScreen();
  if(navAt<was){if($("#ov").classList.contains("on")){const b=cur==="play"&&$("#panel").querySelector('[data-act="stay"],[data-act="levels"]');if(b)b.click();else closeOv()}
    else if(cur==="play")$("#bQuit").click();
    else if(cur!=="home")show(SCR[DEPTH[cur]-1])}
  navSync()});
function show(id){navT=performance.now();document.querySelectorAll''')
    R('if(id==="play")musicOn();else musicOff()}','if(id==="play")musicOn();else musicOff();try{sessionStorage.setItem(NAVK,JSON.stringify({s:id,c:typeof CH==="undefined"?null:CH.id}))}catch(e){}navSync()}')
    # 2. a second quick tap that lands on a freshly opened screen is ignored
    R('/* nav + toggles */','''window.addEventListener("click",e=>{if(e.isTrusted&&performance.now()-navT<350){e.stopPropagation();e.preventDefault()}},true);
/* nav + toggles */''')
    R('){$("#panel").innerHTML=html;ovCb=cb;','){$("#panel").innerHTML=html;ovCb=cb;navT=performance.now();')
    R('if(!G||!G.running)return;ac();const[wx','if(!G||!G.running||performance.now()-navT<350)return;ac();const[wx')
    # 3. the timer after a find belongs to its own game, and waits while the "leave?" window is open
    nr='G.nR' if 'G.round>=G.nR)' in s else 'ROUNDS'
    R(f'setTimeout(()=>{{if(!G)return;if(G.round>={nr})finish();else newRound(false)}},1900)}}','''const g=G;g.next=()=>{if(G!==g)return;if(g.asking){g.due=true;return}g.due=false;if(g.round>='''+nr+''')finish();else newRound(false)};setTimeout(g.next,1900)}''')
    R('if(!G)return;const was=G.running;G.running=false;','if(!G)return;const was=G.running;G.running=false;G.asking=true;')
    R('else if(G){G.running=was;G.tick=performance.now()}})','else if(G){G.asking=false;G.running=was;G.tick=performance.now();if(G.due)G.next()}})')
    # 4. the clock starts only when the arena picture is on screen
    R('requestAnimationFrame(()=>{fit();newRound(true)})}','''const g=G,im=$("#scene");hud();fit();'''+('im.style.visibility=AR?"":"hidden";if(AR){newRound(true);return}' if AR else 'im.style.visibility="hidden";')+'''
  av.style.display="none";let begun=false;const go=()=>{if(begun||G!==g)return;begun=true;clearTimeout(slow);if(g.asking){setTimeout(()=>{begun=false;go()},200);return}im.style.visibility="";av.style.display="";fit();newRound(true)};
  const slow=setTimeout(()=>{if(G===g&&!begun){clearTimeout(toastT);$("#toast").textContent="הזירה נטענת…";$("#toast").className="on"}},350);
  (im.decode?im.decode():Promise.reject()).then(go,()=>{if(im.complete)go();else{im.onload=im.onerror=()=>{im.onload=im.onerror=null;go()}}})}''')
    # 5. dragging draws at most once per frame
    R('function apply(){clamp();world.style.transform=`translate(${tx}px,${ty}px) scale(${k})`}','let drawQ=0;function apply(){clamp();if(!drawQ)drawQ=requestAnimationFrame(()=>{drawQ=0;world.style.transform=`translate(${tx}px,${ty}px) scale(${k})`})}')
    # 6. after a reload (the phone dropped the page): same character, same screen. An unfinished arena returns to the arena list.
    tail='''  if(n&&n.s!=="home"){renderChars();if(n.s!=="chars"&&(n.c==="random"?CHARS.length>1:CHARS.some(c=>c.id===n.c))){setChar(n.c);renderLevels();show("levels")}else show("chars")}''' if chars else '''  if(n&&n.s!=="home"){renderLevels();show("levels")}'''
    R('/* install */','''if(histAt()){try{const n=JSON.parse(sessionStorage.getItem(NAVK)||"null");
'''+tail+'''}catch(e){}navSync()}
/* install */''')
    # 7. once sound works, a tap does not set it up again
    R('function unlockAudio(){try','function unlockAudio(){if(AC&&AC.state==="running"){if(save.mus&&!musT&&document.getElementById("play").classList.contains("on"))musicOn();return}try')
    # 8. the installed games: when the offline copy finished downloading the page reloaded itself and jumped to the home screen.
    #    The page always comes fresh from the network, so that reload is not needed.
    s=re.sub(r'let swR=false;navigator\.serviceWorker\.addEventListener\("controllerchange".*?location\.reload\(\)\}\);','',s)
    s=s.replace('history.replaceState(null,"",location.pathname','history.replaceState(history.state,"",location.pathname')
    return s
def pictures(s):
    """Arena pictures: the small preview shows at once, a light picture (img/m<N>.webp, ~250KB) starts the game,
       and the sharp one replaces it quietly. The next arena is fetched ahead. The double tap guard only
       stops a second tap on the same spot."""
    if "function loadScene(" in s:return s
    def R(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    # previews in the arena list load only when they scroll into view, so they do not compete with the arena itself
    s=re.sub(r'<img src="((?:\.\./img/scenes/|img/)t\$\{L\.id\}\.jpg)"',r'<img loading="lazy" src="\1"',s)
    demo="const GAME={demo:true" in s;AR="const AR=" in s
    R(('if(!AR)' if AR else '')+'$("#scene").src=`img/s${id}.jpg`;show("play")','show("play")')
    R('function startLevel(','/* arena pictures */\nconst sceneSrc=L=>`img/s${L.id}.jpg`,thumbSrc=L=>`'+('../img/scenes/' if demo else 'img/')+r"""t${L.id}.jpg`,midSrc=L=>`img/m${L.id}.webp`;
function fetchPic(src){const x=new Image();x.decoding="async";x.alt="";x.className="scene";if(curScreen()==="play")x.fetchPriority="high";
  const loaded=new Promise((r,j)=>{x.onload=()=>r(x);x.onerror=j});x.src=src;loaded.catch(()=>{});
  return loaded.then(()=>x.decode?x.decode().then(()=>x,()=>x):x)}
let picN=0;function loadScene(L,cb){const n=++picN,mid=midSrc(L),full=sceneSrc(L);let sharp=!mid;
  const put=x=>{const o=$("#scene");x.id="scene";o.replaceWith(x)};
  $("#scene").style.visibility="hidden";world.style.background=`url("${thumbSrc(L)}") 0 0/100% 100% no-repeat`;
  fetchPic(mid||full).catch(()=>{sharp=true;return fetchPic(full)}).then(x=>{if(n===picN)put(x)},()=>{sharp=true}).then(()=>{if(n!==picN)return;cb();
    (sharp?Promise.resolve():fetchPic(full).then(x=>{if(n===picN)put(x)})).catch(()=>{}).then(()=>{if(n===picN){const P=openArenas(),i=P.findIndex(l=>l.id===L.id);warm(P.slice(i+1,i+2))}})})}
const openArenas=()=>typeof isOpen==="function"?LEVELS.filter(isOpen):LEVELS,warmed=new Set();
async function warm(list,onlyIn){for(const L of list){const u=midSrc(L);if(!u||warmed.has(u))continue;if(onlyIn&&curScreen()!==onlyIn)return;warmed.add(u);try{await fetchPic(u)}catch(e){warmed.delete(u)}}}
function startLevel(""")
    i=s.index('const g=G,im=$("#scene");hud();fit();');j=s.index('else{im.onload=im.onerror=()=>{im.onload=im.onerror=null;go()}}})}',i)+len('else{im.onload=im.onerror=()=>{im.onload=im.onerror=null;go()}}})}')
    s=s[:i]+'const g=G;hud();fit();'+('if(AR){newRound(true);return}' if AR else '')+r"""
  av.style.display="none";const go=()=>{clearTimeout(slow);if(G!==g)return;if(g.asking){setTimeout(go,200);return}av.style.display="";fit();newRound(true)};
  const slow=setTimeout(()=>{if(G===g){clearTimeout(toastT);$("#toast").textContent="עוד רגע מתחילים…";$("#toast").className="on"}},400);
  loadScene(L,go)}"""+s[j:]
    if AR:
        R('img.onload=()=>{img.onload=null;go()};img.onerror=()=>{img.onerror=null;go()};img.src=`img/s${L.id}.jpg`}','loadScene(L,go)}')
        R('const L=pickArena(),img=$("#scene"),g=G;','const L=pickArena(),g=G;')
    R('if(id==="play")musicOn();else musicOff();','if(id==="play")musicOn();else musicOff();if(id==="levels")setTimeout(()=>warm(openArenas().slice(0,3),"levels"),500);')
    R('window.addEventListener("click",e=>{if(e.isTrusted&&performance.now()-navT<350){e.stopPropagation();e.preventDefault()}},true);',
      'window.addEventListener("click",e=>{if(!e.isTrusted)return;if(again(e.clientX,e.clientY)){e.stopPropagation();e.preventDefault()}tapX=e.clientX;tapY=e.clientY},true);')
    R('if(!G||!G.running||performance.now()-navT<350)return;','if(!G||!G.running||again(cx,cy))return;')
    R('navBusy=0,navT=-1e4;','navBusy=0,navT=-1e4,tapX=-999,tapY=-999;\nconst again=(x,y)=>performance.now()-navT<350&&Math.hypot(x-tapX,y-tapY)<40; // second tap of a double tap, after the screen changed\n')
    return s
if __name__=="__main__":
    p=pathlib.Path(sys.argv[1]);p.write_text(apply(p.read_text(encoding="utf8")),encoding="utf8");print("ok")

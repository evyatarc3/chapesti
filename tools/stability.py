"""Navigation and stability fixes, shared by the demo and by every sold game.
   make_engine.py applies them when it builds play/index.html. The demo was patched once with:
   python3 tools/stability.py demo/index.html"""
import sys,pathlib
def apply(s):
    def R(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    # 1. phone back button / edge swipe moves one screen back inside the game, and a page reload returns to the same screen
    R('function show(id){document.querySelectorAll','''/* nav: every screen is a history entry, so "back" on the phone stays inside the game. The history is only ever
   changed in navSync, one step at a time, until its depth matches the screen that is showing. */
const DEPTH={home:0,chars:1,levels:2,play:3},NAVK=KEY+"_nav";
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
    else if(cur!=="home")show(cur==="levels"?"chars":"home")}
  navSync()});
function show(id){navT=performance.now();document.querySelectorAll''')
    R('if(id==="play")musicOn();else musicOff()}','if(id==="play")musicOn();else musicOff();try{sessionStorage.setItem(NAVK,JSON.stringify({s:id,c:CH.id}))}catch(e){}navSync()}')
    # 2. a second quick tap that lands on a freshly opened screen is ignored
    R('/* nav + toggles */','''window.addEventListener("click",e=>{if(e.isTrusted&&performance.now()-navT<350){e.stopPropagation();e.preventDefault()}},true);
/* nav + toggles */''')
    R('ovCb=cb;ovX=false;','ovCb=cb;ovX=false;navT=performance.now();')
    R('if(!G||!G.running)return;ac();const[wx','if(!G||!G.running||performance.now()-navT<350)return;ac();const[wx')
    # 3. the timer after a find belongs to its own game, and waits while the "leave?" window is open
    R('setTimeout(()=>{if(!G)return;if(G.round>=G.nR)finish();else newRound(false)},1900)}','''const g=G;g.next=()=>{if(G!==g)return;if(g.asking){g.due=true;return}g.due=false;if(g.round>=g.nR)finish();else newRound(false)};setTimeout(g.next,1900)}''')
    R('if(!G)return;const was=G.running;G.running=false;','if(!G)return;const was=G.running;G.running=false;G.asking=true;')
    R('else if(G){G.running=was;G.tick=performance.now()}})','else if(G){G.asking=false;G.running=was;G.tick=performance.now();if(G.due)G.next()}})')
    # 4. the clock starts only when the arena picture is on screen
    R('requestAnimationFrame(()=>{fit();newRound(true)})}','''const g=G,im=$("#scene");hud();fit();im.style.visibility=AR?"":"hidden";if(AR){newRound(true);return}
  av.style.display="none";let begun=false;const go=()=>{if(begun||G!==g)return;begun=true;clearTimeout(slow);if(g.asking){setTimeout(()=>{begun=false;go()},200);return}im.style.visibility="";av.style.display="";fit();newRound(true)};
  const slow=setTimeout(()=>{if(G===g&&!begun){clearTimeout(toastT);$("#toast").textContent="הזירה נטענת…";$("#toast").className="on"}},350);
  (im.decode?im.decode():Promise.reject()).then(go,()=>{if(im.complete)go();else{im.onload=im.onerror=()=>{im.onload=im.onerror=null;go()}}})}''')
    # 5. dragging draws at most once per frame
    R('function apply(){clamp();world.style.transform=`translate(${tx}px,${ty}px) scale(${k})`}','let drawQ=0;function apply(){clamp();if(!drawQ)drawQ=requestAnimationFrame(()=>{drawQ=0;world.style.transform=`translate(${tx}px,${ty}px) scale(${k})`})}')
    # 6. after a reload (the phone dropped the page): same character, same screen. An unfinished arena returns to the arena list.
    R('/* debug: ?debug=N','''if(histAt()){try{const n=JSON.parse(sessionStorage.getItem(NAVK)||"null");
  if(n&&n.s!=="home"){renderChars();if(n.s!=="chars"&&(n.c==="random"?CHARS.length>1:CHARS.some(c=>c.id===n.c))){setChar(n.c);renderLevels();show("levels")}else show("chars")}}catch(e){}navSync()}
/* debug: ?debug=N''')
    # 7. once sound works, a tap does not set it up again
    R('function unlockAudio(){try','function unlockAudio(){if(AC&&AC.state==="running"){if(save.mus&&!musT&&document.getElementById("play").classList.contains("on"))musicOn();return}try')
    return s
if __name__=="__main__":
    p=pathlib.Path(sys.argv[1]);p.write_text(apply(p.read_text(encoding="utf8")),encoding="utf8");print("ok")

"""The "כולם יחד" mode: up to five characters hide in the same arena at once.
   It fits the friends' game (hapesti), the kids' game (hapesti-kids) and, through make_engine.py, every sold game:
     python3 tools/together.py ../hapesti/index.html ../hapesti-kids/index.html
   A file that already has it is returned unchanged.

   How it fits in:
   - It is one more way to play next to "random", with the reserved character id "together". Scores and tournaments
     need no database change: char_id="together" gives the mode its own records and its own tournaments.
   - A game of this mode has G.tog=true and G.targets=[{c,spot,el,got,hn}]. The single character modes never touch it.
   - Rounds: everybody hides at least once. Up to 15 characters that is 3 rounds, then one more for every 5.
   - Points: each find scores like a regular round, timed from the previous find, and is divided so that a full game is
     worth 3000 x 2 whatever the number of characters (x3 with a random arena). The database cap is 12000."""
def apply(s):
    if 'const TOG=' in s: return s
    def R(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),'expected',n,a[:90]); s=s.replace(a,b)
    kids='ARENA_R' not in s  # the kids' game: an older engine with no tournaments and no random arena, and bigger characters
    # --- look
    css='#bell{position:fixed;' if s.count('#bell{position:fixed;')==1 else '</style>'
    R(css,'''.card.rnd.tog .pic{background:linear-gradient(135deg,#8fd3ff,#4f7df0)}
#team{display:flex;justify-content:center;gap:4px;padding:6px 8px;background:var(--navy);flex:none}#team[hidden]{display:none}
#team button{font:inherit;position:relative;display:flex;flex-direction:column;align-items:center;gap:3px;flex:0 1 74px;min-width:0;padding:0;border:0;background:none;color:#fff;cursor:pointer}
#team .f{width:48px;height:48px;border-radius:50%;border:3px solid #fff;background:#fff center 8%/auto 210% no-repeat}
#team small{max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:12px;font-weight:700;line-height:1.1}
#team .sel .f{border-color:var(--yellow);box-shadow:0 0 0 3px var(--yellow)}
#team .got .f{border-color:#3ecf7a;filter:grayscale(.5) brightness(.75)}#team .got small{opacity:.65}
#team .got::after{content:"✓";position:absolute;top:0;inset-inline-end:calc(50% - 30px);width:22px;height:22px;border-radius:50%;background:#1f9d55;color:#fff;font-weight:900;font-size:14px;line-height:22px;text-align:center}
@media (max-height:480px){#team{padding:3px 8px}#team .f{width:34px;height:34px}#team small{display:none}}
.tav{position:absolute;pointer-events:none;-webkit-user-drag:none}
.tav.found{filter:drop-shadow(0 0 3px #fff) drop-shadow(0 0 5px #fff) drop-shadow(0 0 13px var(--yellow));animation:pop .5s ease-out}
'''+css)
    R('  <div id="vp">\n','  <div id="team" hidden></div>\n  <div id="vp">\n')
    # --- the mode itself
    R('''let MODE_R=false;
function setChar(id){if(id==="random"){CH=RND;MODE_R=true;''','''let MODE_R=false;
const TOG={id:"together",name:"כולם יחד",tag:"",h:[],poses:[]},TOG_ON=CHARS.length>1&&!CHARS.some(c=>c.id===TOG.id),TOG_MAX=5;let MODE_T=false;
function setChar(id){MODE_T=TOG_ON&&id===TOG.id;if(id==="random"||MODE_T){CH=MODE_T?TOG:RND;MODE_R=!MODE_T;''')
    R('/* hints */\n','''/* everyone together */
const togSize=()=>Math.min(TOG_MAX,CHARS.length),togRounds=()=>Math.max(ROUNDS,Math.ceil(CHARS.length/TOG_MAX));
function togClear(){world.querySelectorAll(".tav").forEach(e=>e.remove())}
function togTeam(){ // who hides this round: nobody comes back before everybody had a turn
  const mix=a=>a.sort(()=>Math.random()-.5),team=(G.bag||[]).splice(0,togSize());
  if(team.length<togSize()){G.bag=mix(CHARS.filter(c=>!team.includes(c)));team.push(...G.bag.splice(0,togSize()-team.length));if(!G.bag.length)G.bag=null}
  return mix(team)}
function togPlace(c,scale,busy){ // the farthest of a few free spots, so they never stand on one another
  POSES=c.poses;G.last=null;let best=null,bd=-1e9;
  for(let i=0;i<40&&bd<260;i++){const s=place(G.L,scale);let d=1e9;
    for(const o of busy){const hit=Math.abs(s.x-o.x)<(s.w+o.w)/2+12&&s.y-s.h<o.y+12&&o.y-o.h<s.y+12;d=Math.min(d,Math.hypot(s.x-o.x,s.y-o.y)-(hit?1e4:0))}
    const p=G.lastAt&&G.lastAt[c.id];if(p)d=Math.min(d,Math.hypot(s.x-p.x,s.y-p.y)+60);
    if(d>bd){bd=d;best=s}}
  return best}
function togRound(first,arenaNew){togClear();av.style.display="none";const busy=[],at={};
  G.targets=togTeam().map(c=>{const spot=togPlace(c,[1,.93,.86][Math.min(2,G.round)],busy);busy.push(spot);at[c.id]=spot;
    const el=new Image();el.className="tav";el.alt="";el.src=spot.src;
    el.style.cssText=`left:${spot.x-spot.w/2}px;top:${spot.y-spot.h}px;width:${spot.w}px;height:${spot.h}px;z-index:${Math.round(spot.y)};--flip:scaleX(${spot.flip?-1:1});transform:var(--flip)`;
    return{c,spot,el,got:false,hn:0}});
  G.lastAt=at;G.sel=null;G.targets.forEach(t=>world.appendChild(t.el));togStrip();
  G.rMiss=0;G.rHint=0;G.rTime=0;G.running=true;G.tick=performance.now();hud();if(!first){SFX.run();fit()}
  toast(`${G.targets.length} מתחבאים ${arenaNew?"ב"+G.L.name:"כאן"}. מצאו את כולם!`)}
function togStrip(){const b=$("#team");b.innerHTML="";G.targets.forEach(t=>{const e=document.createElement("button");e.className=(t.got?"got":"")+(G.sel===t?" sel":"");
  e.innerHTML=`<span class="f"></span><small>${esc(t.c.name)}</small>`;e.firstChild.style.backgroundImage=`url("${t.c.poses[0][0]}")`;
  e.setAttribute("aria-label",t.c.name+(t.got?", נמצא":", עוד מתחבא"));
  e.onclick=()=>{if(!G||!G.running||t.got)return;SFX.tap();G.sel=G.sel===t?null:t;togStrip();if(G.sel)toast(t.c.name+(t.c.tag?": "+t.c.tag:""))};b.appendChild(e)})}
function togTap(wx,wy,pad){ // true = a tap on somebody, also on one that was already found, which costs nothing
  const on=G.targets.filter(({spot:s})=>wx>=s.x-s.w/2-pad&&wx<=s.x+s.w/2+pad&&wy>=s.y-s.h-pad&&wy<=s.y+pad);
  if(!on.length)return false;
  const dist=({spot:s})=>Math.hypot(wx-s.x,wy-(s.y-s.h/2)),t=on.filter(x=>!x.got).sort((a,b)=>dist(a)-dist(b))[0];if(t)togFound(t);return true}
function togFound(t){t.got=true;if(G.sel===t)G.sel=null;clearHints();t.el.classList.add("found");
  const left=G.targets.filter(x=>!x.got).length,pts=Math.round(roundScore()*G.mult/G.targets.length);G.score+=pts;G.rows.push({t:G.rTime,pts});
  G.rTime=0;G.rMiss=0;G.rHint=0;SFX.found();if(navigator.vibrate)navigator.vibrate([40,40,90]);togStrip();
  if(left){hud();toast(`${t.c.name} ✓ ‎+${pts} · ${left===1?"נשאר עוד אחד":"נשארו "+left}`,"good");return}
  G.running=false;G.round++;hud();flyTo(W/2,H/2,kMin,500);toast("מצאתם את כולם! ‎+"+pts,"good");
  const g=G;g.next=()=>{if(G!==g)return;if(g.asking){g.due=true;return}g.due=false;if(g.round>=g.nR)finish();else newRound(false)};setTimeout(g.next,1900)}
/* hints */
''')
    # --- where the game asks which mode it is
    if kids: R('rand:MODE_R,nR:MODE_R?5:ROUNDS,','rand:MODE_R,tog:MODE_T,mult:2*ROUNDS/togRounds(),nR:MODE_T?togRounds():MODE_R?5:ROUNDS,')
    else:    R('rand:MODE_R,ar:AR,L0:L,mult:(MODE_R?1.5:1)*(AR?1.5:1),nR:MODE_R||AR?5:ROUNDS,','rand:MODE_R,tog:MODE_T,ar:AR,L0:L,mult:(MODE_T?2*ROUNDS/togRounds():MODE_R?1.5:1)*(AR?1.5:1),nR:MODE_T?togRounds():MODE_R||AR?5:ROUNDS,')
    R('$("#who").style.display="none";\n  $("#lvName")','$("#who").style.display="none";togClear();$("#team").innerHTML="";$("#team").hidden=!G.tog;if(G.tog){G.targets=togTeam().map(c=>({c}));G.bag=[...G.targets.map(t=>t.c),...(G.bag||[])];togStrip()}\n  $("#lvName")')
    if kids:
        R('function newRound(first){clearHints();','function newRound(first){clearHints();if(G.tog){togRound(first);return}')
        R('starsFor(G.rand?Math.round(sc*3/7.5):sc)','starsFor(G.rand?Math.round(sc*3/7.5):G.tog?Math.round(sc/2):sc)')
    else:
        R('G.L=L;G.running=false;clearHints();av.style.display="none";','G.L=L;G.running=false;clearHints();togClear();av.style.display="none";')
        R('function newRound2(first,arenaNew){clearHints();','function newRound2(first,arenaNew){clearHints();if(G.tog){togRound(first,arenaNew);return}')
    R('if(wx>=s.x-s.w/2-pad&&wx<=s.x+s.w/2+pad&&wy>=s.y-s.h-pad&&wy<=s.y+pad){found()}','if(G.tog?togTap(wx,wy,pad):wx>=s.x-s.w/2-pad&&wx<=s.x+s.w/2+pad&&wy>=s.y-s.h-pad&&wy<=s.y+pad){if(!G.tog)found()}')
    # a hint is about one of them: the face that was tapped, or the first one still hiding
    R('''G.rHint++;G.hints++;SFX.hint();clearHints();
  const tx=G.spot.d&&G.rHint===1;if(tx){const HC=G.who||CH,''','''G.rHint++;G.hints++;SFX.hint();clearHints();
  const TG=G.tog?G.sel||G.targets.find(t=>!t.got):null,SP=TG?TG.spot:G.spot,HN=TG?++TG.hn:G.rHint;if(TG&&G.sel!==TG){G.sel=TG;togStrip()}
  const tx=SP.d&&HN===1;if(tx){const HC=TG?TG.c:G.who||CH,''')
    R('.replace("{d}",G.spot.d);hintMsg(t);return}','.replace("{d}",SP.d);hintMsg(t);return}')
    R('Math.min(2,G.rHint-(G.spot.d?2:1))],s=G.spot,','Math.min(2,HN-(SP.d?2:1))],s=SP,')
    # --- menus
    R('MODE_R?"מצב הפתעה 🎲":"איפה "+CH.name+"?"','MODE_T?"כולם יחד 👥":MODE_R?"מצב הפתעה 🎲":"איפה "+CH.name+"?"')
    if not kids: R('"כל סיבוב דמות אחרת בזירה אחרת · ×2.25":','"כל סיבוב דמות אחרת בזירה אחרת · ×2.25":MODE_T?"כולם יחד, וכל סיבוב בזירה אחרת · ×3":')
    R('''else go()};g.appendChild(b)}
CHARS.forEach''','''else go()};g.appendChild(b)
  if(TOG_ON){let tt=0;LEVELS.concat(ARENA_R).forEach(L=>tt+=save.best["together:"+L.id]||0);const n=togSize(),e=document.createElement("button");e.className="card ch rnd tog";
    e.innerHTML=`<div class="pic"><span class="dice">👥</span>${fs.map((c,i)=>`<img class="f${i}" src="${c.poses[0][0]}" alt="">`).join("")}</div><div class="info"><b>כולם יחד</b><small>${n===2?"שניים מתחבאים":n+" מתחבאים"} באותה זירה · ×2 נקודות${tt?" · ניקוד "+tt:""}</small></div>`;
    e.onclick=()=>{ac();SFX.tap();setChar(TOG.id);const go=()=>{renderLevels();show("levels")};if(lbOn()&&!save.player)askName(go);else go()};g.prepend(e)}}
CHARS.forEach''')
    if not kids:
        R('t.char_id==="random"?"מצב הפתעה":','t.char_id==="random"?"מצב הפתעה":t.char_id==="together"?"כולם יחד":')
        R('מצב הפתעה 🎲</option>','מצב הפתעה 🎲</option>${TOG_ON?`<option value="together" ${pre.ch==="together"?"selected":""}>כולם יחד 👥</option>`:""}')
    R('(n.c==="random"?CHARS.length>1:','(n.c==="random"||n.c===TOG.id?CHARS.length>1:')
    R('<li>רמז ראשון אומר בערך איפה,','${TOG_ON?`<li>👥 במצב כולם יחד ${togSize()===2?"שתי דמויות מתחבאות":"עד "+togSize()+" דמויות מתחבאות"} באותה זירה, ואפשר למצוא אותן בכל סדר. הפנים למעלה מראות מי עוד חסר. הקישו על פנים כדי לבחור על מי יהיה הרמז.</li>`:""}<li>רמז ראשון אומר בערך איפה,')
    if kids:
        R('LEVELS.concat(ARENA_R).forEach(L=>tt','LEVELS.forEach(L=>tt'); R('[1,.93,.86][Math.min(2,G.round)]','ROUND_SCALE[Math.min(2,G.round)]')
    return s
if __name__=='__main__':
    import sys,pathlib
    for f in sys.argv[1:]:
        p=pathlib.Path(f);p.write_text(apply(p.read_text(encoding='utf8')),encoding='utf8');print('ok',f)

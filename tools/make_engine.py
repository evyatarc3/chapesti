"""Builds play/index.html (the engine every sold game runs on) from the hapesti game.
   python3 make_engine.py ../../hapesti/index.html"""
import re,sys,pathlib
s=pathlib.Path(sys.argv[1]).read_text(encoding='utf8')
def R(a,b,n=1):
    global s
    assert a in s,'missing: '+a[:90]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# --- back button, reload, timer and picture loading fixes, shared by all the games
from stability import apply
s=apply(s)
# --- "everyone together" mode. The friends' game has it too, so usually nothing is left to do here
from together import apply as together
s=together(s)
# --- data comes from the decrypted pack, never from this file
cut('const CHARS=[','// shared leaderboard','''const PACK=window.PACK,DEMO="https://chapesti.co.il/demo/?utm_source=game&utm_medium=share",ORDER="https://chapesti.co.il/?utm_source=game&utm_medium=order#order";
const CHARS=PACK.characters;
const sceneImg=L=>L.img||`img/s${L.id}.jpg`,thumbImg=L=>L.thumb||L.img||`../img/scenes/t${L.id}.jpg`;
''')
R('table:"hapesti_scores"}','table:"chapesti_scores"}')
s=re.sub(r'\n \{id:(5|14),name:.*','',s)
R('name:"חוף הכנרת"','name:"הכנרת"')
R('const LEVELS=[','const ALL_LEVELS=[')
R('];\nconst ROUND_SCALE','];\nconst LEVELS=PACK.scenes.map(x=>typeof x==="number"?ALL_LEVELS.find(l=>l.id===x):x).filter(Boolean);\nconst ROUND_SCALE')
R('const KEY="hapesti_v1"','const KEY="chapesti_"+PACK.slug')
R('headers:{apikey:LB.key,Authorization:"Bearer "+LB.key,"Content-Type":"application/json",Prefer','headers:{apikey:LB.key,Authorization:"Bearer "+LB.key,"x-game":PACK.token,"Content-Type":"application/json",Prefer')
R('const sbH=()=>({','const sbH=()=>({"x-game":PACK.token,')
s=s.replace('hapesti_tournament','chapesti_tournament')
# --- images
R('const sceneSrc=L=>`img/s${L.id}.jpg`,thumbSrc=L=>`img/t${L.id}.jpg`,midSrc=L=>`img/m${L.id}.webp`;','const sceneSrc=sceneImg,thumbSrc=thumbImg,midSrc=L=>L.img?null:`img/m${L.id}.webp`;')
R('`<img loading="lazy" src="img/t${L.id}.jpg" alt="">`','`<img loading="lazy" src="${thumbImg(L)}" alt="">`')
R('<img loading="lazy" src="img/t${L.id}.jpg" alt=""><span class="n">${L.id}</span>','<img loading="lazy" src="${thumbImg(L)}" alt="">')
# --- head
R('<title>חפש׳תי</title>','''<title>חפש׳תי</title>
<meta name="robots" content="noindex,nofollow">
<meta name="referrer" content="no-referrer">
<meta name="apple-mobile-web-app-title" content="חפש׳תי">
<meta property="og:title" content="חפש׳תי: מישהו שאתם מכירים מתחבא כאן">
<meta property="og:description" content="פותחים בטלפון ומתחילים לחפש. בלי להוריד כלום.">
<meta property="og:image" content="https://chapesti.co.il/img/icon-192.png">''')
R('<link rel="manifest" href="manifest.webmanifest">\n','')
R('href="img/icon-192.png"','href="../img/icon-192.png"',0)
R('</style>','''.offer{margin:14px 0 0;padding:12px;background:var(--yellow);border:3px solid var(--navy);border-radius:16px}
.offer b{display:block;font-size:17px;font-weight:900;color:var(--navy);margin-bottom:8px}
#pop:not(.on){visibility:hidden}
.rep{font:inherit;font-size:14px;font-weight:700;color:var(--navy);background:rgba(255,255,255,.88);border:0;border-radius:999px;padding:6px 14px;cursor:pointer}
.repf{display:flex;flex-direction:column;gap:8px;text-align:start;font-weight:700;color:var(--navy)}.repf textarea,.repf input{font:inherit;font-size:16px;font-weight:400;width:100%;padding:10px;border:3px solid var(--navy);border-radius:12px}.repf textarea{min-height:96px}
#load a{color:var(--yellow);font-size:17px}
#load{position:fixed;inset:0;z-index:99;background:var(--navy);color:#fff;display:grid;place-content:center;text-align:center;padding:30px;font-size:20px;font-weight:700;line-height:1.5}
</style>''')
# --- home
R('<h1>חפש׳תי</h1><p>חברים הולכים לאיבוד ברחבי הארץ. מצאו אותם!</p>','<h1 id="gT">חפש׳תי</h1><p id="gS"></p>')
cut('    <div class="row">\n      <button class="small" id="bPing">','  </div>\n</section>','''    <div class="row"><button class="small" id="bTourn">🏁 טורנירים</button><button class="small" id="bShare">📤 שלחו דמו לחבר/ה</button></div>
    <div class="row"><button class="small" id="bOrder">🎁 רוצים משחק משלכם?</button></div>
    <button class="rep" id="bRep">🛠️ משהו לא עובד?</button>
    <span hidden><button id="bPing"></button><button id="bNotif"></button></span>
''')
# --- no friends' push / inbox service in sold games
R('async function inboxCheck(){','async function inboxCheck(){return;')
R('async function pushSync(){','async function pushSync(){return;')
R('b.hidden=!save.player||!lbOn()||','b.hidden=true||')
R('try{const r=await fetch(FN,{method:"POST",headers:sbH(),body:JSON.stringify({action:"ping",from:save.player,to,text:`🏁','if(false)try{const r=await fetch(FN,{method:"POST",headers:sbH(),body:JSON.stringify({action:"ping",from:save.player,to,text:`🏁')
R('${to.length?(sent?"<br><small>כל המשתתפים קיבלו הזמנה.</small>":"<br><small>לא הצלחתי לשלוח הזמנות. הם יראו את הטורניר בכפתור הטורנירים.</small>"):""}','<br><small>ספרו למשתתפים. הטורניר מחכה להם בכפתור הטורנירים.</small>')
R('! נזכיר כשייפתח.`','! הוא מחכה בכפתור הטורנירים.`')
# --- single character: no surprise mode
R('else go()};g.appendChild(b)\n  if(TOG_ON)','else go()};if(CHARS.length>1)g.appendChild(b)\n  if(TOG_ON)')
R('<option value="random" ${pre.ch==="random"?"selected":""}>מצב הפתעה 🎲</option>','${CHARS.length>1?`<option value="random" ${pre.ch==="random"?"selected":""}>מצב הפתעה 🎲</option>`:""}')
R('בוחרים חבר, ובכל שלב הוא מסתתר בתוך הקהל.','בוחרים את מי מחפשים, והדמות מסתתרת בכל זירה בתוך הקהל.')
R('והקישו עליה כשמצאתם','והקישו על הדמות כשמצאתם')
R('כל חבר מופיע בכמה תנוחות, אז חפשו','כל דמות מופיעה בכמה תנוחות, אז חפשו')
R('<li>🎲 במצב הפתעה מחפשים בכל סיבוב מישהו אחר, חמישה סיבובים, והנקודות שוות פי 1.5.</li>','${CHARS.length>1?"<li>🎲 במצב הפתעה מחפשים בכל סיבוב מישהו אחר, חמישה סיבובים, והנקודות שוות פי 1.5.</li>":""}')
R('"מצאתם בכל הארץ!"','"מצאתם!"')
# --- share the DEMO only + order link, on the finish panel too
R('<button class="small" data-act="levels">כל השלבים</button></div></div>`,','<button class="small" data-act="levels">כל הזירות</button></div></div><div class="offer"><b>מישהו שיאהב משחק כזה?</b><div class="row"><button class="small" data-act="share">📤 שלחו דמו לחבר/ה</button><button class="small" data-act="order">🎁 משחק משלכם</button></div></div>`,')
R('a=>{closeOv();if(a==="tour")','a=>{if(a==="share"){shareDemo();return}if(a==="order"){location.href=ORDER;return}closeOv();if(a==="tour")')
R('/* nav + toggles */','''/* sharing: ALWAYS the public demo with the fixed demo characters. Never this page's address, it opens the customer's private game. */
async function shareDemo(){const t="שיחקתי בחפש׳תי, משחק שבו מחפשים אנשים שמתחבאים בתוך קהל. נסו למצוא את נועה:";
  if(navigator.share){try{await navigator.share({title:"חפש׳תי",text:t,url:DEMO})}catch(e){}return}
  try{await navigator.clipboard.writeText(t+" "+DEMO);const p=$("#pop");p.textContent="הקישור לדמו הועתק";p.classList.add("on");setTimeout(()=>p.classList.remove("on"),2200)}catch(e){prompt("העתיקו את הקישור",DEMO)}}
$("#bShare").onclick=()=>{ac();SFX.tap();shareDemo()};$("#bOrder").onclick=()=>{location.href=ORDER};
function repPanel(p){p=p||{};tOv(`<h3>משהו לא עובד?</h3><div class="repf"><label for="rm">מה קרה?</label><textarea id="rm" maxlength="1000" placeholder="באיזו זירה או מסך, ומה קרה">${esc(p.m||"")}</textarea><label for="re">מייל, אם תרצו תשובה (לא חובה)</label><input id="re" type="email" maxlength="120" dir="ltr" value="${esc(p.e||"")}"></div><p id="ro" role="status">${p.t||""}</p><div class="col"><button class="big" data-act="send">שליחה</button></div>`,async()=>{
  const m=$("#rm").value.trim(),e=$("#re").value.trim(),o=$("#ro");if(m.length<3){o.textContent="כתבו לנו במשפט מה קרה.";return}if(e&&!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(e)){o.textContent="כתובת המייל לא נראית תקינה.";return}
  if(repPanel.b)return;repPanel.b=true;o.textContent="שולח…";
  try{const r=await fetch(LB.url+"/functions/v1/chapesti-report",{method:"POST",headers:{apikey:LB.key,"Content-Type":"application/json"},body:JSON.stringify({place:"game",game:PACK.token,message:m,email:e,device:navigator.userAgent,context:"מסך "+innerWidth+"x"+innerHeight+(save.char?" · דמות "+save.char:"")})});if(!r.ok)throw 0;note(e?"תודה, קיבלנו. נחזור אליכם במייל.":"תודה, קיבלנו ונבדוק.")}
  catch(x){if($("#ro"))$("#ro").textContent="השליחה לא הצליחה. בדקו את החיבור ונסו שוב."}repPanel.b=false})}
$("#bRep").onclick=()=>{ac();SFX.tap();repPanel()};
$("#gT").textContent=PACK.title||"חפש׳תי";$("#gS").textContent=PACK.subtitle||"הם מתחבאים ברחבי הארץ. מצאו אותם!";document.title=(PACK.title||"חפש׳תי");
/* nav + toggles */''')
i=s.index('if("serviceWorker" in navigator&&location.protocol');j=s.index('/* debug',i);s=s[:i]+s[j:]
R('if("serviceWorker" in navigator)navigator.serviceWorker.addEventListener("message"','if(false)navigator.serviceWorker.addEventListener("message"')
# --- loader: decrypt the pack with the key that is only in the link, then start the game
i=s.rindex('<script>');s=s[:i]+'<div id="load">טוענים את המשחק…</div>\n<script type="text/plain" id="game">'+s[i+8:]
s=s.replace('</body>','''<script>
(async()=>{const box=document.getElementById("load"),fail=t=>{box.textContent=t;const a=document.createElement("a");a.href="../#report";a.textContent="עדיין לא עובד? דווחו לנו";box.append(document.createElement("br"),document.createElement("br"),a)};
 let h=location.hash.slice(1);try{if(h.includes("."))localStorage.setItem("chapesti_last",h);else{h=localStorage.getItem("chapesti_last")||"";if(h)history.replaceState(null,"","#"+h)}}catch(e){}
 const m=/^([a-z0-9]{8,20})\\.([A-Za-z0-9_-]{43})$/.exec(h);if(!m){fail("הקישור לא שלם. פתחו שוב את הקישור המלא שקיבלתם.");return}
 window.addEventListener("hashchange",()=>location.reload());
 try{const r=await fetch("../g/"+m[1]+".bin");if(r.status===404){fail("המשחק הזה כבר לא זמין.");return}if(!r.ok)throw 0;const buf=await r.arrayBuffer();
  const raw=Uint8Array.from(atob(m[2].replace(/-/g,"+").replace(/_/g,"/")+"="),c=>c.charCodeAt(0));
  const key=await crypto.subtle.importKey("raw",raw,"AES-GCM",false,["decrypt"]);
  let txt;try{txt=new TextDecoder().decode(await crypto.subtle.decrypt({name:"AES-GCM",iv:buf.slice(0,12)},key,buf.slice(12)))}catch(e){fail("הקישור לא שלם. פתחו שוב את הקישור המלא שקיבלתם.");return}
  const P=JSON.parse(txt),url=d=>{const[a,b]=d.split(",");return URL.createObjectURL(new Blob([Uint8Array.from(atob(b),c=>c.charCodeAt(0))],{type:a.slice(5,a.indexOf(";"))}))};
  P.characters.forEach(c=>c.poses.forEach(p=>p[0]=url(p[0])));P.scenes.forEach(x=>{if(x.img)x.img=url(x.img)});
  const hx=new Uint8Array(await crypto.subtle.digest("SHA-256",new TextEncoder().encode("lb:"+m[2])));P.token=[...hx].slice(0,16).map(b=>b.toString(16).padStart(2,"0")).join("");P.slug=m[1];
  window.PACK=P;const g=document.createElement("script");g.textContent=document.getElementById("game").textContent;document.body.appendChild(g);box.remove()
 }catch(e){fail("לא הצלחנו לטעון. בדקו את החיבור לאינטרנט ונסו שוב.")}})();
</script>
</body>''')
out=pathlib.Path(__file__).parent.parent/'play/index.html';out.write_text(s,encoding='utf8')
for w in (r'(?<!c)hapesti_(scores|tourn|orders)','img/(?!s\\$)[a-z]+\\d',r'קפלן',r'הדסה'):
    assert not re.search(w,s),(w,re.search(w,s))
print('ok',len(s))

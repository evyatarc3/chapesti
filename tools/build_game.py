"""Packs one customer's game into an encrypted file and prints the private link.
   python3 tools/build_game.py WORKDIR            new game
   python3 tools/build_game.py WORKDIR --link URL rebuild (fixes) under the same link
WORKDIR is OUTSIDE this public repo and holds game.json plus the images. See tools/README.md.
pip install pillow cryptography"""
import sys,os,json,base64,secrets,hashlib,io,pathlib,re
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
repo=pathlib.Path(__file__).resolve().parent.parent;work=pathlib.Path(sys.argv[1]).resolve()
if repo==work or repo in work.parents: sys.exit('STOP: WORKDIR must be outside the public repo')
g=json.loads((work/'game.json').read_text(encoding='utf8'));err=[]
def text(v,n,what):
    v=(v or '').strip()
    if not v or len(v)>n: err.append(f'{what}: 1-{n} characters')
    if re.search(r'[<>&"`]',v): err.append(f'{what}: do not use < > & " ` (use ״)')
    return v
def uri(im,size,q,fmt='WEBP'):
    im.thumbnail(size,Image.LANCZOS);b=io.BytesIO();im.save(b,fmt,quality=q);return f'data:image/{fmt.lower()};base64,'+base64.b64encode(b.getvalue()).decode()
chars=[];ids=set()
for c in g['characters']:
    i=c['id'];name=text(c['name'],20,i+' name')
    if not re.fullmatch(r'[a-z0-9_]{1,20}',i) or i in ids or i in ('random','together'): err.append(f'bad or repeated id {i}')
    ids.add(i);hints=[text(h,90,i+' hint') for h in c['hints']]
    if len(hints)<2 or any('{d}' not in h for h in hints): err.append(f'{i}: at least 2 hints, each with {{d}}')
    ims=[Image.open(work/p).convert('RGBA') for p in c['poses']]
    if len(ims)<3: err.append(f'{i}: at least 3 poses')
    for p,im in zip(c['poses'],ims):
        if im.getpixel((0,0))[3]>10 or im.getpixel((im.width-1,0))[3]>10 and im.getextrema()[3][0]>10: err.append(f'{i}/{p}: background is not transparent')
    ims=[im.crop(im.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox() or (0,0,1,1)) for im in ims]
    top=max(im.height for im in ims)  # cut_sheet.py keeps all poses of a character on one scale
    chars.append(dict(id=i,name=name,tag=text(c['tag'],45,i+' tag'),h=hints,poses=[[uri(im.copy(),(640,640),86),round(im.width/im.height,3),round(im.height/top,3)] for im in ims]))
scenes=[]
for x in g['scenes']:
    if isinstance(x,int):
        if not (repo/f'play/img/s{x}.jpg').exists(): err.append(f'no scene {x}')
        scenes.append(x);continue
    im=Image.open(work/x['image']).convert('RGB')
    if abs(im.width/im.height-4/3)>.02: err.append(f"{x['image']}: custom scene must be 4:3")
    if x['id']<101 or x['id']>200 or not x['zones']: err.append('custom scene: id 101-200 and at least one zone')
    scenes.append(dict(id=x['id'],name=text(x['name'],30,'scene'),area=text(x['area'],30,'area'),zones=x['zones'],img=uri(im,(1600,1200),84,'JPEG')))
if not 1<=len(chars)<=40 or not scenes: err.append('need 1-40 characters and at least one scene')
pack=dict(title=text(g['title'],40,'title'),subtitle=text(g.get('subtitle') or 'הם מתחבאים ברחבי הארץ. מצאו אותם!',70,'subtitle'),characters=chars,scenes=scenes)
if err: sys.exit('STOP\n- '+'\n- '.join(err))
if '--link' in sys.argv: slug,key=sys.argv[sys.argv.index('--link')+1].split('#')[1].split('.')
else: slug=''.join(secrets.choice('abcdefghjkmnpqrstuvwxyz23456789') for _ in range(12));key=base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip('=')
iv=os.urandom(12);out=repo/f'g/{slug}.bin'
out.write_bytes(iv+AESGCM(base64.urlsafe_b64decode(key+'=')).encrypt(iv,json.dumps(pack,ensure_ascii=False).encode(),None))
token=hashlib.sha256(('lb:'+key).encode()).hexdigest()[:32];link=f'https://chapesti.co.il/play/#{slug}.{key}'
q=lambda v:"'"+v.replace("'","''")+"'" if v else 'null'
sql=f"insert into chapesti_games(token,slug,order_id,title,link) values({q(token)},{q(slug)},{q(g.get('order_id'))},{q(pack['title'])},{q(link)}) on conflict (token) do update set title=excluded.title;"
(work/'register.sql').write_text(sql);(work/'link.txt').write_text(link)
print(f'{len(chars)} characters, {len(scenes)} scenes, {out.stat().st_size//1024} KB\nfile to commit: g/{slug}.bin\nSQL (run in Supabase, activates the leaderboard): {work}/register.sql\nLINK (private, only for the customer): {link}')

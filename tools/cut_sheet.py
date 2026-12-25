"""Cuts a sheet of poses drawn on one plain background into transparent PNGs on one common scale.
   python3 tools/cut_sheet.py SHEET.png OUTDIR NAME [--tol 22] [--holes 150]
Look at NAME_check.png afterwards: magenta must show everywhere around and between the limbs, and nowhere inside the figure.
pip install opencv-python-headless numpy"""
import sys,cv2,numpy as np
a=sys.argv;opt=lambda n,d:float(a[a.index(n)+1]) if n in a else d
im=cv2.imread(a[1]);out,name=a[2],a[3];tol,holes=opt('--tol',22),opt('--holes',150)
lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.int16);e=max(8,im.shape[0]//60)
B0=np.concatenate([im[:e].reshape(-1,3),im[-e:].reshape(-1,3)]);bg=np.median(np.concatenate([lab[:e].reshape(-1,3),lab[-e:].reshape(-1,3)]),0)
d=np.sqrt(((lab-bg)**2).sum(2));n,l,s,_=cv2.connectedComponentsWithStats((d<tol).astype(np.uint8),connectivity=4)
edge=set(np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]))-{0}
bgm=np.isin(l,[i for i in range(1,n) if i in edge or (s[i,4]>holes and np.median(d[l==i])<tol/2)])
fg=cv2.erode((~bgm).astype(np.uint8)*255,np.ones((3,3),np.uint8));al=cv2.GaussianBlur(fg,(0,0),1.1)
n,l,s,_=cv2.connectedComponentsWithStats((fg>0).astype(np.uint8));big=sorted([i for i in range(1,n) if s[i,4]>im.shape[0]*im.shape[1]*.01],key=lambda i:s[i,0])
if not 3<=len(big)<=6: sys.exit(f'STOP: found {len(big)} separate figures, expected 3-6. Redraw with more space between poses or change --tol')
ref=max(s[i,3] for i in big);B=np.median(B0,0);chk=[]
for j,i in enumerate(big,1):
    x,y,w,h,_=s[i];x0,y0,x1,y1=max(0,x-3),max(0,y-3),x+w+3,y+h+3
    A=(al*cv2.dilate((l==i).astype(np.uint8),np.ones((5,5),np.uint8)))[y0:y1,x0:x1];f=A[...,None]/255.
    c=im[y0:y1,x0:x1].astype(np.float32);c=np.where(f>.05,(c-(1-f)*B)/np.maximum(f,.05),c).clip(0,255).astype(np.uint8)
    o=cv2.resize(np.dstack([c,A]),None,fx=640/ref,fy=640/ref,interpolation=cv2.INTER_AREA);cv2.imwrite(f'{out}/{name}{j}.png',o)
    t=np.full((660,o.shape[1]+20,3),(255,0,255),np.uint8);f=o[...,3:]/255.;t[650-o.shape[0]:650,10:10+o.shape[1]]=(o[...,:3]*f+t[650-o.shape[0]:650,10:10+o.shape[1]]*(1-f)).astype(np.uint8);chk.append(t)
cv2.imwrite(f'{out}/{name}_check.png',np.hstack(chk));print(f'{len(big)} poses -> {out}/{name}1..{len(big)}.png, check {out}/{name}_check.png')

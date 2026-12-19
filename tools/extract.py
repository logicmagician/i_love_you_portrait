"""Image -> typographic particle data. Offline step; the photo itself is never shipped."""
import numpy as np, cv2, base64, json, sys
SRC='photo.png'  # path to your source photo
im=cv2.imread(SRC,cv2.IMREAD_GRAYSCALE); H,W=im.shape
g=im.astype(np.float32)/255.
sm=cv2.GaussianBlur(g,(0,0),1.3)                 # kill graphite hatching
# --- tonal mapping: blend of global percentile stretch and CLAHE (local contrast)
lo,hi=np.percentile(sm,[1,99.5]); glob=np.clip((sm-lo)/(hi-lo),0,1)
cl=cv2.createCLAHE(clipLimit=3.0,tileGridSize=(6,8)).apply((glob*255).astype(np.uint8)).astype(np.float32)/255.
tone=0.5*glob+0.5*cl
# unsharp for fine features (fingers, watch, embroidery)
tone=np.clip(tone+0.55*(tone-cv2.GaussianBlur(tone,(0,0),4)),0,1)
tone=np.clip(tone,0,1)**1.05
# --- edges
s2=cv2.GaussianBlur(g,(0,0),1.8)
gx=cv2.Sobel(s2,cv2.CV_32F,1,0); gy=cv2.Sobel(s2,cv2.CV_32F,0,1)
edge=np.hypot(gx,gy); edge/=np.percentile(edge,99)
edge=np.clip(edge,0,1.5)
# local std of tone
mu=cv2.GaussianBlur(tone,(0,0),4); var=cv2.GaussianBlur(tone*tone,(0,0),4)-mu*mu
std=np.sqrt(np.maximum(var,0))
# --- importance map: feature-sensitive (face / hand / watch / embroidery get extra density)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def blob(cx,cy,rx,ry,a): return a*np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2))
imp=1+blob(540,540,260,230,0.9)+blob(330,560,150,260,0.7)+blob(430,760,110,90,1.0)
detail=(0.55*cv2.GaussianBlur(edge,(0,0),3)+1.4*std)*imp
np.save('/tmp/detail.npy',detail)
# --- quadtree
ROOT=64; MIN=4
TH={64:0.16,32:0.23,16:0.31,8:0.62}   # split thresholds (tuned for ~20k leaves)
mean_t=cv2.integral(tone); mean_d=cv2.integral(detail)
def avg(ii,x,y,s):
    if x>=W or y>=H: return 0
    x1=min(x+s,W); y1=min(y+s,H)
    a=(ii[y1,x1]-ii[y,x1]-ii[y1,x]+ii[y,x]); return a/max((x1-x)*(y1-y),1)
leaves=[]
def rec(x,y,s):
    d=avg(mean_d,x,y,s)
    if s>MIN and (s>16 or d>TH[s]):
        h=s//2
        for dx in(0,h):
            for dy in(0,h): rec(x+dx,y+dy,h)
    else: leaves.append((x,y,s))
for y in range(0,H,ROOT):
    for x in range(0,W,ROOT): rec(x,y,ROOT)
rng=np.random.default_rng(7)
words=[0,1,2]; letters=[3,4,5,6,7,8,9]; hearts=[10,11,12,13,14]
pw={64:.0,32:.25,16:.22,8:.12,4:.07}
out=[]
for x,y,s in leaves:
    if x>=W or y>=H: continue
    w=min(s,W-x); h=min(s,H-y)
    t=float(tone[y:y+h,x:x+w].mean())
    # small cells: bias toward local min/max to keep line detail (finger edges, watch)
    if s<=16:
        blk=tone[y:y+h,x:x+w]; t=0.8*t+0.2*(blk.max() if t>0.5 else blk.min())
    cx=x+w/2+rng.uniform(-.07,.07)*s; cy=y+h/2+rng.uniform(-.07,.07)*s
    r=rng.random()
    if r<pw[s]: gl=int(rng.choice(words,p=[.12,.48,.40]))
    elif r<pw[s]+(1-pw[s])*.42: gl=int(rng.choice(hearts,p=[.3,.3,.2,.1,.1]))
    else: gl=int(rng.choice(letters))
    out.append((cx,cy,s,t,gl))
out=np.array(out); print('leaves',len(out),{s:int((out[:,2]==s).sum()) for s in (64,32,16,8,4)})
buf=bytearray()
for cx,cy,s,t,gl in out:
    buf+=int(cx*8).to_bytes(2,'little')+int(cy*8).to_bytes(2,'little')+bytes([int(s),int(np.clip(t,0,1)*255),int(gl)])
open('particles.b64','w').write(base64.b64encode(bytes(buf)).decode())
json.dump({'w':W,'h':H,'n':len(out)},open('meta.json','w'))
cv2.imwrite('/tmp/tone.png',(tone*255).astype(np.uint8))

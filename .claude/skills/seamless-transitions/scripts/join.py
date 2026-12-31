"""join.py plan.json out.mp4 [--plan-only] : one unbroken picture track from clips that share key pictures.

plan.json: {"fps":30, "overlap":10, "clips":[{"f":path, "in":frame, "out":frame, "speed":1.0,
            "overlap":n (join to next clip), "ease":true (soften the join to the NEXT clip: use when the camera changes direction)}]}
1. trims the frozen frames at each clip's end   2. retimes with optical flow   3. morphs across every join."""
import sys,json,cv2,numpy as np,subprocess,os
from concurrent.futures import ProcessPoolExecutor
P=json.load(open(sys.argv[1])); OUT=sys.argv[2]; FPS=P['fps']; W,H=P.get('size',[1080,1920]); C=P['clips']; EASE=14; CH=90
cv2.setNumThreads(1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def flow(a,b):
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    g=[cv2.cvtColor(cv2.resize(x,(W//2,H//2),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(a,b)]
    return cv2.resize(d.calc(g[0],g[1],None),(W,H))*2
def warp(x,f): return cv2.remap(x,xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def mid(a,b,t):
    t=float(t)
    if t<.02: return a
    if t>.98: return b
    f,g=flow(a,b),flow(b,a)
    return cv2.addWeighted(warp(a,-t*f),1-t,warp(b,-(1-t)*g),t,0)
def load(f,a,b):
    c=cv2.VideoCapture(f); L={}; i=0
    while i<=b:
        ok,x=c.read()
        if not ok: break
        if i>=a: L[i]=x if x.shape[:2]==(H,W) else cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA)
        i+=1
    return L
def plan():
    """source frame position for every output frame of every clip"""
    R=[]
    for i,c in enumerate(C):
        st=c.get('sfps',25)/FPS*c.get('speed',1); ei=i>0 and C[i-1].get('ease'); eo=c.get('ease')
        g=lambda k: .3+.7*(1-np.cos(np.pi*min(k,EASE)/EASE))/2
        s=c['in']; r=[]; back=[]
        if eo:
            b=c['out']; 
            for k in range(EASE): back.append(b); b-=st*g(k)
            end=b
        else: end=c['out']
        k=0
        while s<=end: r.append(s); s+=st*(g(k) if ei else 1); k+=1
        R.append(r+back[::-1])
    return R
ov=lambda k: C[k].get('overlap',P['overlap'])
def at(L,s):
    i=int(s); return mid(L[i],L.get(i+1,L[i]),s-i)
def render(job):
    i,a,b,name=job; R=plan(); r=R[i]; t=ov(i) if i<len(C)-1 else 0; n=len(r)
    L=load(C[i]['f'],int(r[a]),int(r[b-1])+1); B=None
    w=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -threads 1 -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p {name}'.split(),stdin=subprocess.PIPE)
    for k in range(a,b):
        x=at(L,r[k]); j=k-(n-t)
        if t and j>=0:
            if B is None: B=load(C[i+1]['f'],int(R[i+1][0]),int(R[i+1][t])+1)
            u=(j+1)/(t+1); x=mid(x,at(B,R[i+1][j]),u*u*(3-2*u))
        w.stdin.write(x.tobytes())
    w.stdin.close(); w.wait(); return name
if __name__=='__main__':
    R=plan(); pos=0; T=[]; J=[]
    for i,r in enumerate(R):
        h=ov(i-1) if i else 0; T.append(round((pos-(h if i else 0))/FPS,3))
        for a in range(h,len(r),CH): J.append((i,a,min(a+CH,len(r)),f'{OUT}.{len(J):03d}.mp4'))
        pos+=len(r)-h
    print('clip starts',T,'total',round(pos/FPS,2)); json.dump({'starts':T,'total':pos/FPS,'overlap':[ov(k)/FPS for k in range(len(C)-1)]},open(OUT+'.json','w'))
    if '--plan-only' in sys.argv: sys.exit()
    with ProcessPoolExecutor(4) as e: F=list(e.map(render,J))
    open(OUT+'.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in F))
    subprocess.run(f'ffmpeg -v error -y -f concat -safe 0 -i {OUT}.txt -c copy {OUT}'.split(),check=True)
    for f in F: os.remove(f)

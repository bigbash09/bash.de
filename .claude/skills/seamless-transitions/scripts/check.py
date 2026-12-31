"""check.py clip.mp4 [more.mp4 ...] [--strip out.jpg] : find cuts, stutters and frozen ends.

For every clip it prints the frame count, the usable last frame ("out" for the join plan) and any
sudden one-frame jump. With --strip it also saves a 20-picture contact sheet of the first clip."""
import sys,cv2,numpy as np
A=sys.argv[1:]; strip=None
if '--strip' in A: i=A.index('--strip'); strip=A[i+1]; del A[i:i+2]
for n,f in enumerate(A):
    c=cv2.VideoCapture(f); p=None; d=[]; T=[]
    while True:
        ok,x=c.read()
        if not ok: break
        g=cv2.cvtColor(cv2.resize(x,(216,384),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32)
        if p is not None: d.append(np.abs(g-p).mean())
        p=g
        if strip and n==0: T.append(cv2.resize(x,(216,384),interpolation=cv2.INTER_AREA))
    if not d: print(f,'could not be read'); continue
    d=np.array(d); N=len(d)+1
    # walk back from the end past the frozen or stuttering tail (at most 12 frames)
    out=N-1
    for k in range(max(1,N-13),N-1):
        ref=np.median(d[max(0,k-8):k])
        if d[k]<.55*ref: out=k; break
    jumps=[(i+1,round(float(d[i]),2)) for i in range(1,min(out,len(d)-1)) if d[i]>2.5*max(d[i-1],d[i+1],1.0)]
    print(f'{f}: frames {N}, use up to frame {out}, median motion {np.median(d):.2f}, sudden jumps before that: {jumps or "none"}')
    if strip and n==0:
        s=[T[int(i)] for i in np.linspace(0,N-1,20)]
        cv2.imwrite(strip,np.vstack([np.hstack(s[:10]),np.hstack(s[10:])]))

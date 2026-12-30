"""Surfaces for the Kumasi court (1817) and the printing village (1924), all made in numpy.   python africa_textures.py   (after make_ui.js: it uses the stamped signs)"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','..','gallery3d')); import textures as T
from textures import noise,srgb,save_set,blur_wrap,rng
T.OUT=os.path.join(H,'out','africa_tex'); os.makedirs(T.OUT,exist_ok=True); UI=os.path.join(H,'out','ui')
only=set(sys.argv[1:]); want=lambda *n: not only or bool(only&set(n))
def leafy(f):
    """fresh green, and the leaf colour carried into the clear pixels so that far-away leaves do not turn brown"""
    from PIL import Image; import numpy as np; from scipy.ndimage import gaussian_filter
    a=np.asarray(Image.open(f).convert('RGBA')).astype(np.float32); m=(a[...,3]>200).astype(np.float32); c=a[...,:3].copy(); c*=np.array([.93,1.16,.95])
    near=np.zeros_like(c); w=np.zeros_like(m)
    for g in(2,8,40): k=gaussian_filter(m,g); b=np.dstack([gaussian_filter(c[...,j]*m,g) for j in range(3)])/np.maximum(k,1e-6)[...,None]; t=(w==0)&(k>.02); near[t]=b[t]; w[t]=1
    near[w==0]=c[m>0].mean(0); c=np.where(m[...,None]>0,c,near); Image.fromarray(np.dstack([np.clip(c,0,255),a[...,3]]).astype(np.uint8),'RGBA').save(f)
def flat(c,N): return np.broadcast_to(srgb(c)[None,None],(N,N,3)).copy()
def lerp(a,b,t): return a*(1-t[...,None])+b*t[...,None]
def smooth(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
if want('earth'):
    N=2048; lo=noise(N,2.4,1); m=noise(N,1.6,2); f=noise(N,.7,3); sweep=noise(N,1.5,4,aniso=(1,18)); A=lerp(flat('#a4633c',N),flat('#bd7c4d',N),smooth(lo,-1.4,1.4)); A=lerp(A,flat('#7d4a2e',N),.35*smooth(m,.6,2.4))*(1+.05*f+.035*sweep)[...,None]
    r=rng(5); h=.5*m+.35*sweep+.25*f
    for _ in range(900):                                   # small stones pressed into the ground
        x,y,s=r.integers(0,N,2).tolist()+[r.uniform(2,7)]; k=int(s+2); yy,xx=np.mgrid[-k:k+1,-k:k+1]; d=np.clip(1-np.hypot(xx,yy)/s,0,1); iy=(yy+y)%N; ix=(xx+x)%N; h[iy,ix]+=2.2*np.sqrt(d); c=srgb(['#8c5a3b','#c69a70','#6d4a38'][r.integers(3)]); w=(d>0)[...,None]*.6; A[iy,ix]=A[iy,ix]*(1-w)+c*w
    save_set('Earth_Yard',3.2,A,np.clip(.93+.03*m,0,1),h,1.5)
def daub(name,a,b,seed,size,rough,crack=0,v=.05,st=.8):
    N=1024; lo=noise(N,2.3,seed); m=noise(N,1.6,seed+1); hand=noise(N,1.9,seed+2,aniso=(5,1)); f=blur_wrap(noise(N,.6,seed+3),1.); A=lerp(flat(a,N),flat(b,N),smooth(lo,-1.5,1.5))*(1+v*m+.02*f)[...,None]; h=.7*hand+.5*m+.25*f
    if crack: c=smooth(1-np.abs(noise(N,2.5,seed+4))*crack,.0,1); A*=(1-.45*c)[...,None]; h-=1.6*c
    save_set(name,size,A,np.clip(rough+.06*m,0,1),h,st)
if want('daub'):
    daub('Clay_Red','#8e3a22','#a8492a',11,2.0,.42); daub('Clay_White','#e6dfd0','#d6ccb8',21,2.0,.9,v=.03); daub('Mud_Wall','#a5673d','#b97c4e',31,2.4,.95,9.,.06,1.0); daub('Floor_Red','#8a3b25','#9b4a2e',41,2.4,.38)
def relief(name,a,b,seed,rough,size=1.5):
    """bas-relief panels of spirals and lozenges, as on Asante houses"""
    N=1024; im=Image.new('L',(N,N)); d=ImageDraw.Draw(im); W=30
    def spiral(cx,cy,R,turns,sgn,ph=0):
        P=[(cx+R*(1-t)*np.cos(ph+sgn*t*turns*2*np.pi),cy+R*(1-t)*np.sin(ph+sgn*t*turns*2*np.pi)) for t in np.linspace(0,.9,160)]; d.line(P,fill=255,width=W,joint='curve'); [d.ellipse((x-W/2,y-W/2,x+W/2,y+W/2),fill=255) for x,y in(P[0],P[-1])]
    for qx in(0,512):
        for qy in(0,512):
            d.rectangle((qx+12,qy+12,qx+500,qy+500),outline=255,width=22); cx,cy=qx+256,qy+256
            if (qx+qy)%1024==0:
                for sx in(-1,1):
                    for sy in(-1,1): spiral(cx+sx*104,cy+sy*104,88,1.9,sx*sy,np.pi/2*(1-sy)+(0 if sx*sy>0 else 0)+np.pi/2*sy)
            else:
                for k in(196,120,46): d.line([(cx,cy-k),(cx+k,cy),(cx,cy+k),(cx-k,cy),(cx,cy-k),(cx+k,cy)],fill=255,width=W,joint='curve')
                for sx in(-1,1):
                    for sy in(-1,1): spiral(cx+sx*172,cy+sy*172,50,1.2,sx*sy,np.pi/4)
    mk=blur_wrap(np.asarray(im)/255.,4.5); near=blur_wrap(mk,16); m=noise(N,1.6,seed); lo=noise(N,2.3,seed+1); f=blur_wrap(noise(N,.6,seed+2),1.); A=lerp(flat(a,N),flat(b,N),smooth(lo,-1.5,1.5))*(1+.03*m+.02*f)[...,None]; A*=(1-.42*np.clip(near-mk*.9,0,1)*1.6)[...,None]*(1+.06*mk)[...,None]
    save_set(name,size,A,np.clip(rough+.05*m,0,1),mk*17+.5*m+.2*f,1.5)
if want('relief'): relief('Relief_White','#e9e2d3','#dcd2bf',51,.88); relief('Relief_Red','#913c23','#a64a2b',61,.45)
if want('thatch'):
    N=1024; a=noise(N,.9,71,aniso=(1,34)); b=noise(N,1.3,72,aniso=(1,12)); lo=noise(N,2.2,73); A=lerp(flat('#6f5531',N),flat('#a88a55',N),smooth(a*.7+b*.6,-1.5,1.7)); A=lerp(A,flat('#5a5044',N),.22*smooth(lo,.0,2.)); A*=(1-.35*smooth(-a-b*.5,1,2.6))[...,None]; save_set('Thatch',1.1,A,np.full((N,N),.97),1.5*a+b,2.6)
if want('wood'):
    def wood(name,a,b,seed,size,rough,ax=26):
        N=1024; g=noise(N,1.4,seed,aniso=(ax,1)); f=noise(N,.9,seed+1,aniso=(ax*2,1)); lo=noise(N,2.2,seed+2); save_set(name,size,lerp(flat(a,N),flat(b,N),smooth(g*.8+lo*.4,-1.6,1.6))*(1+.05*f)[...,None],np.clip(rough+.05*g,0,1),.6*g+.5*f,.9)
    wood('Wood_Odum','#5a3a20','#7d5532',81,1.0,.55); wood('Wood_Pale','#b48e5c','#caa675',91,.8,.6); wood('Cane','#a37b41','#c39d5d',101,.4,.45,40)
    N=1024; ring=np.sin(np.arange(N)/N*2*np.pi*9)[:,None]*np.ones((1,N)); b=noise(N,1.4,111,aniso=(2,1)); save_set('Palm_Bark',.9,flat('#75644e',N)*(1+.16*ring+.13*b)[...,None],np.full((N,N),.95),2.2*ring+b,1.8)
if want('gourd'):
    N=1024; lo=noise(N,2.3,121); m=noise(N,1.5,122); s=smooth(noise(N,1.2,123),1.7,2.6); A=lerp(flat('#a8692a',N),flat('#c98a42',N),smooth(lo,-1.4,1.4))*(1+.05*m)[...,None]; A=lerp(A,flat('#5d3516',N),.6*s); save_set('Calabash',.5,A,np.clip(.36+.05*m,0,1),.4*m,.4)
    N=512; u=np.arange(N)/N*2*np.pi*20; X,Y=np.meshgrid(u,u); w=np.where((np.floor(X/np.pi)+np.floor(Y/np.pi))%2==0,np.abs(np.sin(X))**.4,np.abs(np.sin(Y))**.4); lo=noise(N,1.6,131); save_set('Raffia_Mat',.7,flat('#b59458',N)*(.62+.42*w+.07*lo)[...,None],np.full((N,N),.9),2.*w+.3*lo,1.5)
def weave(N,n): u=np.arange(N)/N*2*np.pi*n; return np.sin(u)[None]**2*(np.sin(u/2)[:,None]>0)+np.sin(u)[:,None]**2*(np.sin(u/2)[:,None]<=0)
if want('cloth'):
    for n,c,s in(('Cotton_White','#efe7d6',141),('Cotton_Russet','#8f3a20',151),('Rag_Pad','#b9a98c',161)): N=1024; w=weave(N,256); lo=noise(N,2.2,s); f=noise(N,1.1,s+1,aniso=(1,9)); save_set(n,.5,flat(c,N)*(.86+.13*w+.03*lo+.025*f)[...,None],np.full((N,N),.93),w+.3*f,.8)
    G={n:Image.open(f'{UI}/glyph_{n}.png').getchannel('A') for n in('akofena','sankofa','adinkrahene','dwennimmen','gye-nyame','nyame-biribi-wo-soro')}
    def printed(name,c,sig,seed,cols=8,rows=5,cell=150):
        """a finished cloth: comb lines in a grid, one sign repeated in each square"""
        W,Hh=cols*cell,rows*cell; ink=Image.new('L',(W,Hh)); d=ImageDraw.Draw(ink); r=rng(seed)
        for i in range(cols+1): [d.line([(i*cell+o+r.uniform(-1,1),0),(i*cell+o+r.uniform(-1,1),Hh)],fill=230,width=2) for o in(-6,-2,2,6)]
        for i in range(rows+1): [d.line([(0,i*cell+o+r.uniform(-1,1)),(W,i*cell+o+r.uniform(-1,1))],fill=230,width=2) for o in(-6,-2,2,6)]
        for i in range(cols):
            for j in range(rows):
                g=G[sig[(i//2+j)%len(sig)]].resize((60,60),Image.LANCZOS)
                for x,y in((.28,.28),(.72,.28),(.28,.72),(.72,.72)): q=g.rotate(r.uniform(-5,5)).point(lambda v,k=r.uniform(.75,1):int(v*k)); ink.paste(255,(int((i+x)*cell-30+r.uniform(-3,3)),int((j+y)*cell-30+r.uniform(-3,3))),q)
        k=np.asarray(ink)/255.; n=noise(1024,2.0,seed)[:Hh,:W] if W<=1024 else np.tile(noise(1024,2.0,seed),(2,2))[:Hh,:W]; w=np.tile(weave(1024,256),(2,2))[:Hh,:W]; A=srgb(c)[None,None]*(.9+.08*w+.03*n)[...,None]; A=A*(1-.93*k[...,None])+srgb('#17100c')*.93*k[...,None]; Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).save(f'{T.OUT}/{name}.jpg',quality=93)
    printed('Adinkra_Russet','#8f3a20',['adinkrahene','dwennimmen'],171); printed('Adinkra_White','#ece3d0',['sankofa','akofena'],181); printed('Adinkra_Clay','#a9713a',['adinkrahene','sankofa','dwennimmen'],191)
if want('leaf'):
    def save(n,im):
        im.save(f'{T.OUT}/{n}.png')
        if n.startswith('Leaf_'): leafy(f'{T.OUT}/{n}.png')
    r=rng(201); W,Hh=512,1024; im=Image.new('RGBA',(W*2,Hh*2),(60,82,34,0)); d=ImageDraw.Draw(im)         # palm frond: rib with drooping leaflets, tip at the top
    for i in range(74):
        t=i/73; y=2*Hh*(.985-t*.93); L=W*.94*np.sin(np.pi*min(1,.16+t*.92))**.7
        for s in(-1,1): k=r.uniform(.86,1.05); x2=W+s*L*k; y2=y-r.uniform(30,95)-40*t; my=(y+y2)/2-26; c=[(96,120,48),(78,104,40),(112,128,58),(120,122,62)][r.integers(4)]; d.polygon([(W,y+9),(W+s*L*k*.5,my+9),(x2,y2),(W+s*L*k*.5,my-9),(W,y-9)],fill=c+(255,))
    d.polygon([(W-13,2*Hh),(W+13,2*Hh),(W+3,60),(W-3,60)],fill=(140,132,76,255)); save('Leaf_Palm',im.resize((W,Hh),Image.LANCZOS))
    im=Image.new('RGBA',(W*2,Hh*2),(74,104,40,0)); d=ImageDraw.Draw(im); P=[]                                  # plantain leaf: long, torn along its veins
    prof=lambda t:W*.62*np.sin(np.pi*np.clip(t*.96+.03,0,1))**.55
    for s in(-1,1):
        ys=np.linspace(.0,1,44)
        for a,b in zip(ys,ys[1:]):
            tear=r.random()<.3; L=(prof((a+b)/2))*r.uniform(.9,1.02); g=r.uniform(.86,1.1); c=tuple(int(v*g) for v in(104,132,56)); y0,y1=(2*Hh*(.97-.94*v) for v in(a,b)); dy=60; d.polygon([(W,y0),(W+s*L,y0-dy),(W+s*L,y1-dy+(16 if tear else -2)),(W,y1-2)],fill=c+(255,))
    d.polygon([(W-12,2*Hh),(W+12,2*Hh),(W+3,40),(W-3,40)],fill=(168,170,96,255)); save('Leaf_Plantain',im.resize((W,Hh),Image.LANCZOS))
if want('sky'):
    W,Hh=2048,1024
    def sky(name,top,hor,sun_az,sun_el,forest,seed,cloud):
        el=(np.pi/2-(np.arange(Hh)+.5)/Hh*np.pi)[:,None]; az=((np.arange(W)+.5)/W*2*np.pi-np.pi)[None]; t=np.clip(np.sin(np.maximum(el,0)),0,1)**.55; A=srgb(hor)[None,None]*(1-t[...,None])+srgb(top)[None,None]*t[...,None]; A=np.broadcast_to(A,(Hh,W,3)).copy()
        n=noise(2048,2.35,seed)[:Hh]+.45*noise(2048,1.7,seed+1)[:Hh]; c=smooth(n,1-cloud,2.3)*smooth(el,.06,.4)*np.ones((1,W)); A=lerp(A,np.broadcast_to(np.array([1.02,1.,.96]),A.shape),.85*c)
        cs=np.sin(el)*np.sin(sun_el)+np.cos(el)*np.cos(sun_el)*np.cos(az-sun_az); A+=np.array([1.,.86,.62])*(.55*np.clip(cs,0,1)**40+.18*np.clip(cs,0,1)**6)[...,None]
        r=rng(seed)
        for k,(base,amp,hz) in enumerate([(.13,.05,.62),(.085,.065,.36),(.02,.085,.12)]):                       # three hazy lines of forest, the nearest rising from the edge of the clearing
            x=np.zeros(W)+base
            for _ in range([170,130,120][k]): cx,w,hh=r.uniform(0,W),r.uniform(12,44)*(1+k*.45),r.uniform(.2,1.)*amp; dx=np.abs((np.arange(W)-cx+W/2)%W-W/2); x=np.maximum(x,base+hh*np.sqrt(np.clip(1-(dx/w)**2,0,1)))
            x+=.007*noise(2048,1.0,seed+5+k)[0]; lf=noise(2048,1.25,seed+8+k)[:Hh]; cl=noise(2048,1.9,seed+18+k)[:Hh]; m=smooth(x[None]+.006*lf-el,-.001,.002); fc=srgb(forest)[None,None]*np.clip(.96+.07*lf+.16*cl,.55,1.4)[...,None]*(.55+.6*smooth(el-x[None],-.16,0))[...,None]; hzc=srgb(hor)*.82; fc=fc*(1-hz)+hzc*hz; A=lerp(A,fc,m*np.ones((1,W)))
        g=smooth(-el,.085,.12)*np.ones((1,W)); A=lerp(A,np.broadcast_to(srgb('#8a5a3a'),A.shape),g); A=np.clip(A,0,1); Image.fromarray((A*255+rng(1).random(A.shape)*.9).clip(0,255).astype(np.uint8)).save(f'{T.OUT}/{name}.jpg',quality=94)
    sky('Sky_Kumasi','#3f7fc4','#dfe6e2',.9,.9,'#4c6a34',301,.25); sky('Sky_Village','#5b93cb','#ece2cc',-1.0,.75,'#5a7238',331,.45)
if want('silk'):
    for n,cs in(('Silk_A',['#b3261e','#e0a92c','#b3261e','#1f5d46']),('Silk_B',['#d8a02a','#7c1f3a','#d8a02a','#23456f']),('Silk_C',['#1f5d46','#e6c25a','#9c2a1c','#e6c25a'])):
        N=1024; A=np.zeros((N,N,3)); v=np.arange(N)/N; u=np.arange(N)/N
        for i in range(8): A[:,i*128:(i+1)*128]=srgb(cs[i%4])
        for a,b,c in((.66,.70,'#f0d98a'),(.74,.755,'#f0d98a'),(.93,1.,'#f0d98a')): A[int(a*N):int(b*N)]=srgb(c)
        f=noise(N,1.2,401,aniso=(1,10)); A*=(1+.06*f)[...,None]; Image.fromarray((A.clip(0,1)*255).astype(np.uint8)).save(f'{T.OUT}/{n}.jpg',quality=93)
print('done',sorted(only) or 'all')

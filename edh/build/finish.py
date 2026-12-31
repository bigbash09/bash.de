"""Turn raw bakes into headset files: denoised lightmaps, the reflection cube, resized textures.   python finish.py Hub [Bauhaus1 ...]"""
import os, sys, json, struct, glob, ctypes, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, uniform_filter, label, find_objects, distance_transform_edt
H=os.path.dirname(os.path.abspath(__file__)); O=os.path.join(H,'out'); D=os.path.join(O,'unity'); os.makedirs(D,exist_ok=True)
import oidn
from stitch import stitch
dev=oidn.NewDevice(); oidn.CommitDevice(dev)
def denoise(a):
    a=np.ascontiguousarray(a.astype(np.float32)); r=np.zeros_like(a); f=oidn.NewFilter(dev,'RTLightmap'); h,w,_=a.shape
    oidn.SetSharedFilterImage(f,'color',a,oidn.FORMAT_FLOAT3,w,h); oidn.SetSharedFilterImage(f,'output',r,oidn.FORMAT_FLOAT3,w,h); oidn.CommitFilter(f); oidn.ExecuteFilter(f)
    e=oidn.GetDeviceError(dev); assert not e or not e[0],e; oidn.ReleaseFilter(f); return r
def fill(a,mask,n=64):
    """push edge colours outwards so mip-maps never pick up black"""
    a=a*mask[...,None]; m=mask.astype(np.float32); pyr=[]
    while min(a.shape[:2])>4: pyr.append((a,m)); a=a.reshape(a.shape[0]//2,2,a.shape[1]//2,2,3).sum((1,3)); m=m.reshape(m.shape[0]//2,2,m.shape[1]//2,2).sum((1,3)); s=np.maximum(m,1); a=a/s[...,None]; m=(m>0).astype(np.float32)
    low=a/np.maximum(m,1e-6)[...,None]*(m>0)[...,None]+(m==0)[...,None]*a[m>0].mean(0)
    for a,m in reversed(pyr): low=low.repeat(2,0).repeat(2,1); low=np.where(m[...,None]>0,a,low)
    return low
def outline(room,lm,N,skip=None):
    """which light map pixels lie on a surface, from the room file (the bake also smears noisy edge pixels outwards)"""
    b=open(f'{O}/rooms/{room}.edhroom','rb').read(); n=int.from_bytes(b[8:12],'little'); d=json.loads(b[12:12+n]); st=12+n; im=Image.new('1',(N,N)); dr=ImageDraw.Draw(im)
    for m in d['meshes']:
        if m['lightmap']!=lm: continue
        p=np.frombuffer(b,np.float32,m['verts']*11,st+m['vo']).reshape(-1,11)[:,8:10]*[N,-N]+[-.5,N-.5]
        for q in p[np.concatenate([np.frombuffer(b,np.uint32,s['count'],st+s['io']) for s in m['subs'] if not(skip and s['mat'].startswith(skip))]).reshape(-1,3)].tolist(): dr.polygon([tuple(x) for x in q],fill=1)
    return np.array(im)
def around(a,mask,sig):
    """average of nearby surface pixels"""
    w=gaussian_filter(mask.astype(np.float32),sig); return np.dstack([gaussian_filter(a[...,k]*mask,sig) for k in range(3)])/np.maximum(w,1e-6)[...,None],w>1e-3
def grow(a,mask,n=5):
    a=a*mask[...,None]; m=mask.copy()
    for _ in range(n):
        f=uniform_filter(a,(3,3,1)); w=uniform_filter(m.astype(np.float32),3); new=(w>.05)&~m; a[new]=(f/np.maximum(w,1e-6)[...,None])[new]; m|=new
    return a,m
def strips(a,mask,sig=5.):
    """thin strips are too narrow for the denoiser, so average each one along its own length"""
    L,n=label(mask,np.ones((3,3))); near=distance_transform_edt(mask)
    for i,s in enumerate(find_objects(L),1):
        m=L[s]==i; t=near[s][m].max()
        if t>7 and (t>14 or m.sum()>900): continue
        w=gaussian_filter(m.astype(np.float32),sig); k=np.clip((7.5-t)/3,0,1) if t<=7 else .9      # small patches: too few pixels to denoise
        b=np.dstack([gaussian_filter(a[s][...,j]*m,sig) for j in range(3)])/np.maximum(w,1e-6)[...,None]; a[s][m]=(a[s]*(1-k)+b*k)[m]
    return a
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)     # what the headset undoes when it reads the picture
def enc(a,R): return (srgb(a/R)*255+.5).astype(np.uint8)
def dither(a,R): x=srgb(a/R)*255; return np.clip(x+np.random.default_rng(0).random(x.shape),0,255).astype(np.uint8)
def room(n):
    stitch(f'{O}/rooms/{n}.edhroom',f'{D}/{n}.edhroom')
    meta={}
    for p in sorted(glob.glob(f'{O}/raw/{n}_[a-z].npy')):
        a=np.load(p); k=os.path.basename(p)[:-4]; al=a[...,3]; m=al>(.25 if ((al>0)&(al<.99)).any() else 0)     # cut-out leaves: the clear parts hold no light
        c=np.minimum(a[...,:3],40); u=outline(n,k,len(a)); v=outline(n,k,len(a),'Leaf'); fit=(v&m).sum()/v.sum(); assert fit>.98,(k,'does not match its room file',fit); u&=m; c=strips(c,u)
        s_,ok=around(c,u,3.); one=np.maximum(denoise(fill(np.where(u[...,None],c,s_),u|ok)),0)      # first pass: only to get clean borders
        e,g=grow(one,u,9); two=np.maximum(denoise(fill(np.where(u[...,None],c,e),g)),0); c,g=grow(two,u); c=fill(c,g); m=u; R=float(np.clip(np.percentile(c[m],99.8),2,8)); meta[k]=round(R,3)
        Image.fromarray(dither(c,R)).save(f'{D}/{k}.png'); print(k,c.shape,'range %.2f'%R)
    e=np.load(f'{O}/raw/{n}_pano.npy').astype(np.float64); h,w,_=e.shape; R=16.; th=(np.arange(h)+.5)/h*np.pi; ph=(np.arange(w)+.5)/w*2*np.pi-np.pi
    # Blender panorama camera looks along +Y at the centre, +X to the right -> Unity +Z centre, +X right
    dirs=lambda T,P: np.stack([np.sin(T)*np.sin(P),np.cos(T),np.sin(T)*np.cos(P)],-1)
    def look(img,d):
        H_,W_,_=img.shape; u=(np.arctan2(d[...,0],d[...,2])/(2*np.pi)+.5)*W_-.5; v=np.arccos(np.clip(d[...,1],-1,1))/np.pi*H_-.5; x0=np.floor(u).astype(int); y0=np.floor(v).astype(int); fx=(u-x0)[...,None]; fy=(v-y0)[...,None]; y1=np.clip(y0+1,0,H_-1); y0=np.clip(y0,0,H_-1)
        return (img[y0,x0%W_]*(1-fx)+img[y0,(x0+1)%W_]*fx)*(1-fy)+(img[y1,x0%W_]*(1-fx)+img[y1,(x0+1)%W_]*fx)*fy
    small=np.minimum(e,60).reshape(h//8,8,w//8,8,3).mean((1,3)); sh,sw,_=small.shape; T,P=np.meshgrid((np.arange(sh)+.5)/sh*np.pi,(np.arange(sw)+.5)/sw*2*np.pi-np.pi,indexing='ij'); SD=dirs(T,P).reshape(-1,3); SW=np.sin(T).reshape(-1); SC=small.reshape(-1,3)
    N=256; out=[]
    for mip in range(9):
        s=max(N>>mip,1); g=(np.arange(s)+.5)/s*2-1; a,b=np.meshgrid(g,g); o=np.ones_like(a); F=[(o,-b,-a),(-o,-b,a),(a,o,b),(a,-o,-b),(a,-b,o),(-a,-b,-o)]    # +X -X +Y -Y +Z -Z, rows top to bottom
        for f in F:
            d=np.stack(f,-1); d/=np.linalg.norm(d,axis=-1,keepdims=True)
            if mip<2: c=look(e if mip==0 else e.reshape(h//2,2,w//2,2,3).mean((1,3)),d)
            else:
                pw=1. if mip>=6 else 2/max((mip/6.)**4,1e-4); q=d.reshape(-1,3); c=np.empty_like(q)
                for i in range(0,len(q),1024): k=np.maximum(q[i:i+1024]@SD.T,0)**pw*SW; c[i:i+1024]=k@SC/k.sum(1,keepdims=True)
                c=c.reshape(s,s,3)
            out.append(np.dstack([enc(c,R),np.full((s,s),255,np.uint8)]).tobytes())
    open(f'{D}/{n}.edhcube','wb').write(b'EDHC'+struct.pack('<iif',N,9,R)+b''.join(out)); json.dump(dict(maps=[dict(name=k,range=v) for k,v in meta.items()],cubeRange=R),open(f'{D}/{n}_light.json','w')); print('cube done')
def textures():
    q=f'{D}/textures'; os.makedirs(q,exist_ok=True)
    for p in glob.glob(f'{O}/textures/*'):
        im=Image.open(p); b=os.path.basename(p); lim=2048 if any(k in b for k in('Maple_Floor_Base','globe','label','Panel')) else 1024; a='A' in im.getbands()
        if max(im.size)>lim: r=lim/max(im.size); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
        if a: im.save(f'{q}/{b}')
        elif '_Normal' in b: im.convert('RGB').save(f'{q}/{b}')
        else: im.convert('RGB').save(f'{q}/{b[:-4]}.jpg',quality=92)
for n in sys.argv[1:]: room(n)
textures()
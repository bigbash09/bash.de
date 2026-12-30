"""The 25 balloon letters of the floating title. Boxes are measured from the author's own Unity layout (screenshot, 30 Dec): every letter has its own size.
   python letters.py -> out/letters.npz   (metres; x to the visitor's right, y up, z towards the visitor)"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from skimage.measure import marching_cubes
H=os.path.dirname(os.path.abspath(__file__)); F=ImageFont.truetype(H+'/../preview/fonts/Fredoka-Bold.ttf',600)
# left, right, top, bottom of each letter in the 2000 x 841 screenshot
ROWS=[('Experiential',[(381,530,127,293),(504,610,158,270),(607,732,150,322),(727,824,183,293),(820,925,162,308),(925,990,116,300),(983,1085,163,276),(1083,1222,157,297),(1218,1330,141,316),(1316,1376,145,299),(1368,1508,155,297),(1503,1592,99,303)]),
 ('Design',[(679,832,285,450),(832,930,324,428),(924,1030,330,454),(1025,1073,281,424),(1073,1198,316,486),(1198,1307,308,418)]),
 ('History',[(616,757,450,603),(760,810,447,580),(803,900,487,608),(894,993,448,599),(985,1096,477,593),(1092,1196,500,628),(1183,1324,467,640)])]
PPM,CX,HORIZON,EYE=225.,986.5,357.,2.06           # pixels per metre at the title, its middle, the eye line and its height (25 cm up, so the globe hides less of the last word)
def glyph(ch,vox=.029):
    l,t,r,b=F.getbbox(ch); p=60; im=Image.new('L',(r-l+2*p,b-t+2*p)); ImageDraw.Draw(im).text((p-l,p-t),ch,255,font=F); a=np.array(im)>127
    d=(distance_transform_edt(a)-distance_transform_edt(~a))/600+.030; d=gaussian_filter(d,3); R,T=.105,.098
    n=int(np.ceil(T*1.3/vox)); ys=np.arange(0,a.shape[0]/600,vox); xs=np.arange(0,a.shape[1]/600,vox); g=map_coordinates(d,np.stack(np.meshgrid(ys,xs,indexing='ij'))*600,order=1,mode='nearest'); zs=np.arange(-n,n+1)*vox
    f=1-(np.maximum(1-g/R,0)[...,None]**2+(zs/T)**2); v,t_,nr,_=marching_cubes(f,0.,gradient_direction='ascent'); v=np.c_[v[:,1],-v[:,0],v[:,2]-n]*vox
    e=.6; gr=[np.gradient(f,axis=i) for i in range(3)]; q=(np.c_[-v[:,1],v[:,0],v[:,2]]/vox+[0,0,n]).T; N=-np.stack([map_coordinates(gr[1],q,order=1),-map_coordinates(gr[0],q,order=1),map_coordinates(gr[2],q,order=1)],-1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    v[:,:2]-=(v[:,:2].max(0)+v[:,:2].min(0))/2; c=v[t_]; fn=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]); flip=(fn*N[t_].sum(1)).sum(1)<0; t_=t_.copy(); t_[flip]=t_[flip][:,::-1]; return v,N,t_
out={}; k=tri=0
for li,(w,boxes) in enumerate(ROWS):
    for i,(ch,(l,r,t,b)) in enumerate(zip(w,boxes)):
        v,N,f=glyph(ch); a=.05*np.sin(i*2.1+li); W,Hh=(r-l-5)/PPM,(b-t-5)/PPM; s=np.array([1.,1.]); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        for _ in range(12): p=(v[:,:2]*s)@R.T; e=np.ptp(p,axis=0); s*=np.array([W,Hh])/e
        z=float(np.sqrt(s[0]*s[1])); p=(v[:,:2]*s)@R.T; n=np.c_[(N[:,:2]/s)@R.T,N[:,2]/z]; n/=np.linalg.norm(n,axis=1,keepdims=True); c=[((l+r)/2-CX)/PPM,EYE+(HORIZON-(t+b)/2)/PPM]
        out[f'v{k}']=np.c_[p-(p.max(0)+p.min(0))/2,v[:,2]*z].astype(np.float32); out[f'n{k}']=n.astype(np.float32); out[f'f{k}']=f.astype(np.int32); out[f'c{k}']=np.array(c); tri+=len(f); k+=1
np.savez(H+'/out/letters.npz',**out); print(k,'letters',tri,'triangles')

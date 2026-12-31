"""Hub flow previews: welcome panel, globe, six pedestals, floating title, inside the real gallery model.
   python hub_preview.py welcome hub popup [--fast]"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hub_scene import *
from hub_scene import S,C,H,G,A
# ---- cameras ----
def cam(n,l,t,lens):
    c=bpy.data.cameras.new(n); c.lens=lens; c.clip_start=.05; o=bpy.data.objects.new(n,c); C.objects.link(o); o.location=l; o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler(); return o
def panel(img,w,h,l,t):
    f=math.atan2(t[1]-l[1],t[0]-l[0]); r=empty(l,f); box((-.012,0,0),(.02,w+.02,h+.02),mat('bz',(.02,.02,.02),.3),r,.008); quad(w,h,mat(img,(1,1,1),e=1.05,img=img),(0,0,0),0,r); return r
E1,E2,E3=(19.7,6.2,1.6),(17.3,6.0,1.7),(12.9,6.75,1.55); P1=(17.3,5.45,1.5); px,py,_=pos(3); P3=(px+.30,py+.78,1.55)
want=[a for a in sys.argv[1:] if not a.startswith('-')] or ['welcome','hub','popup']; fast='--fast' in sys.argv
r1=panel('welcome.png',1.35,1.35*.64,P1,E1); r3=panel('popup.png',.86,.86*.64,P3,E3)
shots=dict(welcome=(cam('w',E1,(15.0,6.35,1.62),20),r1),hub=(cam('h',E2,(10.6,6.15,1.55),17),None),popup=(cam('p',E3,(px,py+.38,1.40),24),r3))
S.render.engine='CYCLES'; cy=S.cycles; cy.samples=16 if fast else 48; cy.use_denoising=True; cy.max_bounces=6; cy.sample_clamp_indirect=8; cy.use_adaptive_sampling=True
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.35; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=92; S.render.resolution_percentage=100
S.render.resolution_x,S.render.resolution_y=(800,450) if fast else (1600,900)
def show(r,v):
    for o in [r,*r.children_recursive]: o.hide_render=not v
for n in want:
    c,p=shots[n]; [show(x,x is p) for x in(r1,r3)]; S.camera=c; S.render.filepath=os.path.join(H,'renders',('fast_' if fast else 'hub_')+n+'.jpg'); bpy.ops.render.render(write_still=True); print('done',n,flush=True)

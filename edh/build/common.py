"""Models both rooms share: two controllers, the tutorial cube, and a frame that shows a finished contrast study."""
import sys, os, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from edhlib import *
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; cycles(4); pi=math.pi; W=S.collection
w=bpy.data.worlds.new('w'); S.world=w
TX=os.path.join(OUT,'studio_tex'); M={}
SIZE=dict(Studio_Beam=1.2,Felt_Grey=.12,Cloth_Black=.12,Bark=.4,Steel_Plate=.5)
def hexc(h): f=lambda v:((v+.055)/1.055)**2.4 if v>.04045 else v/12.92; return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))
def mat(n,c='cccccc',r=.5,m=0,coat=0):
    if n in M: return M[n]
    k=bpy.data.materials.new(n); k.use_nodes=True; nt=k.node_tree; i=nt.nodes['Principled BSDF'].inputs; i['Base Color'].default_value=(*hexc(c),1); i['Roughness'].default_value=r; i['Metallic'].default_value=m; i['Coat Weight'].default_value=coat; M[n]=k
    def tx(p,cs): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p,check_existing=True); t.image.colorspace_settings.name=cs; return t.outputs[0]
    if n in SIZE:
        TX=globals()['TX'] if os.path.exists(f"{globals()['TX']}/{n}_BaseColor.jpg") else os.path.join(OUT,'studio_tex')
        def tx(p,cs): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p,check_existing=True); t.image.colorspace_settings.name=cs; return t.outputs[0]
        nt.links.new(tx(f'{TX}/{n}_BaseColor.jpg','sRGB'),i['Base Color']); nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tx(f'{TX}/{n}_Normal.png','Non-Color'),nm.inputs['Color']); nt.links.new(nm.outputs[0],i['Normal']); nt.links.new(tx(f'{TX}/{n}_Roughness.jpg','Non-Color'),i['Roughness'])
        if n=='Steel_Plate': i['Metallic'].default_value=1
    return k
P={}
def add(part,m,b,T=Matrix(),smooth=False,seg=2,bevel=0):
    """finish a bmesh, box-map it and file it under a part"""
    if bevel: bmesh.ops.bevel(b,geom=b.edges[:],offset=bevel,segments=seg,profile=.6,affect='EDGES',clamp_overlap=True)
    b.transform(T); b.normal_update(); me=bpy.data.meshes.new(part); uv=b.loops.layers.uv.new('UVMap'); s=SIZE.get(m.name,1)
    for f in b.faces:
        f.smooth=smooth; a=max(range(3),key=lambda i:abs(f.normal[i])); u,v=[(1,2),(0,2),(0,1)][a]
        for l in f.loops: l[uv].uv=(l.vert.co[u]/s,l.vert.co[v]/s)
    b.to_mesh(me); b.free(); me.materials.append(m)
    if smooth: me.set_sharp_from_angle(angle=math.radians(42))
    o=bpy.data.objects.new(part,me); W.objects.link(o); P.setdefault(part,[]).append(o)
def box(part,c,s,m,bevel=.002,rot=(0,0,0),T=Matrix(),seg=2):
    b=bmesh.new(); bmesh.ops.create_cube(b,size=1); b.transform(Matrix.Diagonal((*s,1))); add(part,m,b,T@Matrix.Translation(c)@(Matrix.Rotation(rot[2],4,'Z')@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[0],4,'X')),bevel>.004,seg,bevel)
def lathe(part,prof,m,T=Matrix(),n=28):
    """profile [(radius, height)] turned around Z"""
    b=bmesh.new(); R=[[b.verts.new((r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n),z)) for i in range(n)] if r>1e-5 else [b.verts.new((0,0,z))] for r,z in prof]
    for A,B in zip(R,R[1:]):
        for i in range(n):
            j=(i+1)%n; q=[A[i%len(A)],A[j%len(A)],B[j%len(B)],B[i%len(B)]]; q=[v for k,v in enumerate(q) if v not in q[:k]]
            if len(q)>2: b.faces.new(q)
    bmesh.ops.recalc_face_normals(b,faces=b.faces); add(part,m,b,T,True)
# ---- controllers. Blender +Y is where the pointer aims, +Z is up; the origin is the tracked grip point ----
body=mat('Ctrl_Body','e9e7e1',.45); dark=mat('Ctrl_Dark','2b2b2d',.4); trig=mat('Ctrl_Trigger','ffb000',.35); stick=mat('Ctrl_Stick','2f7fd6',.4)
for h,s in(('Hand_L',-1),('Hand_R',1)):
    grip=Matrix.Rotation(math.radians(-58),4,'X')              # handle runs down and back from the head of the controller
    lathe(h,[(0,-.052),(.012,-.051),(.0165,-.044),(.0175,-.02),(.0185,.01),(.0195,.035),(.017,.046),(0,.049)],body,Matrix.Translation((0,-.038,-.022))@grip@Matrix.Diagonal((1,1.18,1.15,1)),24)
    lathe(h,[(0,-.012),(.019,-.011),(.0245,-.003),(.0245,.004),(.021,.0095),(0,.0105)],body,Matrix.Translation((0,.006,.004))@Matrix.Rotation(math.radians(-14),4,'X')@Matrix.Diagonal((1,1.25,1,1)),32)
    lathe(h,[(.0215,.0092),(.0205,.0108),(0,.0112)],dark,Matrix.Translation((0,.006,.004))@Matrix.Rotation(math.radians(-14),4,'X')@Matrix.Diagonal((.92,1.2,1,1)),32)
    T=Matrix.Translation((-s*.007,.013,.013))@Matrix.Rotation(math.radians(-14),4,'X')
    lathe(h,[(.0035,0),(.0035,.007),(.0085,.0085),(.0092,.0105),(.0078,.0125),(.004,.0117),(0,.0114)],stick,T,24)
    for k in(0,1): lathe(h,[(.0044,0),(.0044,.0018),(.0036,.0024),(0,.0025)],dark if k else body,Matrix.Translation((s*.009,.0+.012*k,.0135-.003*k))@Matrix.Rotation(math.radians(-14),4,'X'),16)
    box(h,(0,.034,-.012),(.017,.018,.024),trig,.0055,(math.radians(-24),0,0),seg=3)
    box(h,(-s*.0165,-.026,-.018),(.006,.024,.014),dark,.0025,(math.radians(-30),0,0))
# ---- tutorial cube ----
box('TutorialCube',(0,0,0),(.17,.17,.17),mat('Cube_Red','c8372d',.22,coat=1),.02,seg=4)
# ---- the study frame on its stand: faces Blender +X, origin on the floor ----
fr=Matrix.Translation((0,0,1.2))@Matrix.Rotation(-.16,4,'Y'); beam=mat('Studio_Beam'); paper=mat('Study_Paper','efe8d8',.85); steel=mat('Stand_Steel','b9bcc0',.3,1); F='StudyFrame'
for s in(-1,1): box(F,(0,s*.335,0),(.035,.03,.5),beam,.002,T=fr); box(F,(0,0,s*.235),(.035,.7,.03),beam,.002,T=fr); box(F,(.002,s*.112,0),(.012,.012,.44),beam,.001,T=fr)
box(F,(-.012,0,0),(.012,.66,.46),paper,.0,T=fr); box(F,(.002,0,0),(.012,.64,.012),beam,.001,T=fr)
lathe('StudyStand',[(0,.0),(.16,0),(.165,.004),(.165,.014),(.158,.018),(.014,.02),(.012,.03),(.012,1.16),(0,1.165)],steel,Matrix.Translation((-.045,0,0))); box('StudyStand',(-.035,0,1.14),(.03,.12,.06),steel,.003)
slots=[fr@Vector((.014,y,z)) for y in(-.224,0,.224) for z in(.112,-.112)]
SC=[('Rough','Bark',.02),('Smooth','Glass_Blue',.012),('Hard','Steel_Plate',.008),('Soft','Felt_Grey',.022),('Light','PaperW',.004),('Dark','Cloth_Black',.008)]; mat('Glass_Blue','6f93a8',.05,coat=1); mat('PaperW','f6f2e8',.8)
for i,(n,m,t) in enumerate(SC): box('Study_'+n,(0,0,0),(.17,.17,t),mat(m),min(.006,t*.3))
# ---- things that travel between rooms ----
AF=os.path.join(OUT,'africa_tex'); TX=AF; SIZE.update(Cotton_White=.5,Cotton_Russet=.5,Wood_Odum=1.); wh,ru,od=mat('Cotton_White'),mat('Cotton_Russet'),mat('Wood_Odum')
for n,m in(('Cloth_White',wh),('Cloth_Russet',ru)):                                    # 1.2 x 0.9 m, lying flat, centre at the origin, top face at z = 0
    box(n,(0,0,-.002),(1.2,.9,.004),m,0)
    for k in range(40):
        for s in(-1,1): box(n,(s*.619,-.44+.88*k/39,-.003),(.04,.006,.003),m,0,(0,0,.05*math.sin(k*2.3)))
lathe('ClothStand',[(0,.0),(.16,0),(.165,.004),(.165,.014),(.158,.018),(.014,.02),(.012,.03),(.012,1.62),(0,1.625)],steel,Matrix.Translation((-.03,0,0))); lathe('ClothStand',[(0,-.64),(.011,-.64),(.011,.64),(0,.64)],steel,Matrix.Translation((-.012,0,1.6))@Matrix.Rotation(pi/2,4,'X'),14)
box('NameTag',(0,0,0),(.13,.008,.055),mat('Tag_Card','efe8d8',.85),.002); box('NameTag',(0,-.0045,.0),(.10,.001,.006),mat('Tag_Ink','1d1a16',.6),0); box('NameTag',(0,-.0045,-.013),(.07,.001,.004),mat('Tag_Ink'),0); lathe('NameTag',[(.004,-.005),(.009,-.005),(.009,.005),(.004,.005),(.004,-.005)],mat('Brass_Ring','a5803f',.35,1),Matrix.Translation((0,0,.02))@Matrix.Rotation(pi/2,4,'X'),16)
box('CompareTable',(0,0,.84),(.62,1.9,.04),od,.008); [box('CompareTable',(a*.24,b*.86,.41),(.05,.05,.82),od,.004) for a in(-1,1) for b in(-1,1)]
R=Room('Common')
for n,os_ in P.items():
    o=join(os_,n); o.hide_render=False; [setattr(x,'hide_render',x is not o) for x in W.objects]; bake_ao(o); R.add(o,name=n)
for i,s in enumerate(slots): R.point('Study_%d'%(i+1),s,0,tilt=round(math.degrees(.16),1))
R.save(floor=[],block=[],blockBoxes=[],exposure=1,ambient=1)

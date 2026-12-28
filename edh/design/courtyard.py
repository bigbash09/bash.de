# python courtyard.py cloth.png glyphdir out.png [samples] : the printing table in a dye courtyard
import bpy,sys,math,random; from mathutils import Vector as V
cl,gd,out=sys.argv[1:4]; N=int(sys.argv[4]) if len(sys.argv)>4 else 24; random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
def mat(n,c,r=.7,bump=0,sc=30,c2=None,m=0,coat=0):
    M=bpy.data.materials.new(n); M.use_nodes=True; t=M.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; b.inputs['Coat Weight'].default_value=coat
    if bump or c2:
        g=t.nodes.new('ShaderNodeTexCoord'); n1=t.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=sc; n1.inputs['Detail'].default_value=8; t.links.new(g.outputs['Object'],n1.inputs['Vector'])
        if c2: x=t.nodes.new('ShaderNodeValToRGB'); x.color_ramp.elements[0].color=(*c,1); x.color_ramp.elements[1].color=(*c2,1); x.color_ramp.elements[0].position=.35; x.color_ramp.elements[1].position=.68; t.links.new(n1.outputs['Fac'],x.inputs[0]); t.links.new(x.outputs[0],b.inputs['Base Color'])
        if bump: u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.02; t.links.new(n1.outputs['Fac'],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal'])
    return M
def fin(o,m,smooth=True,bev=0):
    o.data.materials.append(m)
    if smooth and o.type=='MESH': [setattr(p,'use_smooth',True) for p in o.data.polygons]
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
def box(x,y,z,l,w,h,m,bev=.006,rz=0): bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(0,0,rz)); o=bpy.context.object; o.scale=(l,w,h); bpy.ops.object.transform_apply(location=False,rotation=False); return fin(o,m,False,bev)
def tube(a,b,r,m,r2=None): a,b=V(a),V(b); d=b-a; bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=r2 or r,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler()); return fin(bpy.context.object,m)
def lathe(P,m,loc=(0,0,0),n=72,rot=(0,0,0)):
    me=bpy.data.meshes.new('l'); v=[(r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),z) for r,z in P for k in range(n)]; f=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(P)-1) for k in range(n)]; me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new('l',me); C.objects.link(o); o.location=loc; o.rotation_euler=rot; return fin(o,m)
wood=mat('wood',(.20,.105,.05),.6,.35,9,(.33,.19,.095)); wall=mat('wall',(.50,.235,.10),.95,.6,3,(.62,.32,.15)); earth=mat('earth',(.42,.25,.15),1,.8,5,(.52,.33,.20)); gourd=mat('gourd',(.46,.24,.085),.42,.15,14,(.62,.36,.14)); inside=mat('cut',(.10,.055,.03),.7,.3,40); cane=mat('cane',(.52,.36,.16),.5,.2,18,(.63,.46,.22)); ink=mat('ink',(.012,.007,.005),.08,0,1,None,0,1); pot=mat('pot',(.16,.085,.055),.65,.4,20,(.25,.13,.08)); rag=mat('rag',(.60,.52,.40),1,.5,60); thatch=mat('thatch',(.33,.22,.10),1,1,40,(.46,.33,.16)); dark=mat('dark',(.05,.03,.02),.9)
# table, padding and cloth
T=.86; box(0,.0,T-.05,2.9,1.62,.07,wood); [box(x,y,(T-.08)/2,.09,.09,T-.08,wood) for x in(-1.3,1.3) for y in(-.68,.68)]; box(0,0,T-.002,2.74,1.5,.03,rag,.012)
me=bpy.data.meshes.new('cloth'); nx,ny=120,76; W,H=2.4,1.5; vs=[]; 
for j in range(ny+1):
    for i in range(nx+1):
        x=(i/nx-.5)*W+.05; y=(j/ny-.5)*H-.03; z=T+.019+.0022*math.sin(x*5+y*3)+.0016*math.sin(y*11-x*2)
        if y<-.76: z-=(-.76-y)*3; 
        vs.append((x,y,z))
me.from_pydata(vs,[],[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]); uv=me.uv_layers.new()
for l in me.loops: i=l.vertex_index; uv.data[l.index].uv=((i%(nx+1))/nx,(i//(nx+1))/ny)
M=bpy.data.materials.new('cloth'); M.use_nodes=True; t=M.node_tree; im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(cl); t.links.new(im.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']); t.nodes['Principled BSDF'].inputs['Roughness'].default_value=.95; o=bpy.data.objects.new('cloth',me); C.objects.link(o); fin(o,M)
# a carved calabash stamp: curved shell, raised symbol on the outer face, cane handle tied at the back
def stamp(sym,loc,rot,s=1):
    e=bpy.data.objects.new('st',None); C.objects.link(e); R=.115; P=[(1e-4,0)]+[(R*math.sin(a),R*.42*(1-math.cos(a))) for a in[.12*k for k in range(1,11)]]; rr,zz=P[-1]; P+=[(rr-.004,zz+.007)]+[(r*.90,z+.012) for r,z in reversed(P[1:-1])]+[(1e-4,.012)]
    sh=lathe(P,gourd); sh.parent=e; b=set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=f'{gd}/{sym}.svg'); cu=[o for o in bpy.data.objects if o not in b]
    for c in cu: c.select_set(True)
    bpy.context.view_layer.objects.active=cu[0]
    if len(cu)>1: bpy.ops.object.join()
    c=bpy.context.object; c.data.dimensions='2D'; c.data.fill_mode='BOTH'; c.data.materials.clear(); c.data.materials.append(inside); bpy.context.view_layer.update(); bb=[V(p) for p in c.bound_box]; mid=sum(bb,V())/8; w=max(c.dimensions.x/c.scale.x,c.dimensions.y/c.scale.y); k=.15/w; c.data.extrude=.006/k; c.scale=(k,-k,k); c.rotation_euler=(0,0,0); c.location=(-mid.x*k,mid.y*k,-.004); c.parent=e; c.select_set(False)
    for a in(0,2.1,4.2): u=tube((.06*math.cos(a),.06*math.sin(a),.02),(.008*math.cos(a),.008*math.sin(a),.17),.0055,cane); u.parent=e
    for z in(.165,.176,.187): u=lathe([(.017,z-.005),(.0205,z),(.017,z+.005)],rag); u.parent=e
    h=tube((0,0,.15),(0,0,.30),.013,cane); h.parent=e; e.location=loc; e.rotation_euler=rot; e.scale=(s,s,s); return e
z0=T+.02
stamp('dwennimmen',(-.15,-.03,z0+.07),(.34,.22,.2),1.0)                       # in the hand, about to print
stamp('sankofa',(1.10,.36,z0+.112),(math.radians(-98),0,math.radians(-20)),1.0)   # resting, faces showing
stamp('adinkrahene',(.80,.44,z0+.112),(math.radians(-98),0,math.radians(-6)),1.0)
stamp('akofena',(-1.20,.40,z0+.112),(math.radians(-98),0,math.radians(22)),1.0)
# ink bowl, comb
B=[(1e-4,0),(.09,.004),(.135,.03),(.16,.075),(.165,.10),(.157,.102),(.150,.078),(.125,.036),(1e-4,.014)]; lathe(B,gourd,(1.14,-.20,z0)); lathe([(1e-4,.068),(.147,.068)],ink,(1.14,-.20,z0))
cx,cy=-.86,-.40; h=box(cx,cy,z0+.014,.02,.20,.016,wood,.004,.5); q=.5
for k in range(4):
    d=V((-math.sin(q),math.cos(q),0)); s=V((math.cos(q),math.sin(q),0)); a=V((cx,cy,z0+.014))+d*.09+s*(k*.013-.0195); tube(a,a+d*.10,.0038,wood,.0026)
box(cx-math.sin(q)*.095,cy+math.cos(q)*.095,z0+.014,.06,.024,.016,wood,.004,q)
# courtyard: earth, wall, shelter, pots
bpy.ops.mesh.primitive_plane_add(size=30); fin(bpy.context.object,earth); box(0,4.6,1.25,12,.35,2.5,wall,.05); box(-4.6,1.5,1.25,.35,6.5,2.5,wall,.05); box(1.9,4.4,1.0,1.0,.2,2.0,dark,.01)
for x in(1.32,2.48): tube((x,4.25,0),(x,4.25,2.15),.05,wood)
box(1.9,4.2,2.2,1.6,.5,.12,wood); 
for k in range(9): box(0,4.3-k*.035,2.52+k*.05,12.4,.8-k*.03,.05,thatch,.02)
for x,y,s in((-2.4,3.2,1.25),(-1.45,3.6,.9),(3.3,3.1,1.1),(-3.2,2.2,.85)): lathe([(1e-4,0),(.18*s,.0),(.33*s,.18*s),(.36*s,.34*s),(.27*s,.52*s),(.24*s,.57*s),(.30*s,.62*s),(.28*s,.63*s),(.21*s,.56*s)],pot,(x,y,0)); lathe([(1e-4,.50*s),(.25*s,.50*s)],ink,(x,y,0))
# finished cloths on a line
for i,x in enumerate((-1.7,-.35)):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60,y_subdivisions=30,size=1,location=(x,4.25,1.42),rotation=(math.radians(90),0,0)); o=bpy.context.object; o.scale=(1.2,1.5,1); 
    for v in o.data.vertices: v.co.z=.05*math.sin(v.co.x*22+i)*(0.6-v.co.y)
    fin(o,M if i else mat('rust',(.36,.085,.035),.95,.2,60))
tube((-2.6,4.24,2.17),(.6,4.24,2.17),.008,wood)
S.world=bpy.data.worlds.new('w'); S.world.use_nodes=True; S.world.node_tree.nodes['Background'].inputs[0].default_value=(.62,.74,.95,1); S.world.node_tree.nodes['Background'].inputs[1].default_value=.5
l=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); l.data.energy=3.1; l.data.angle=.012; l.data.color=(1,.86,.66); l.rotation_euler=(math.radians(48),math.radians(-20),math.radians(38)); C.objects.link(l)
c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(c); S.camera=c; c.data.lens=25; c.location=(.02,-1.62,2.02); c.rotation_euler=(V((.02,.42,.80))-c.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES'; S.cycles.samples=N; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.render.resolution_x,S.render.resolution_y=(1600,1000) if N>16 else (800,500); S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=-.35; S.render.filepath=out; bpy.ops.render.render(write_still=True)

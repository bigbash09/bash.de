"""A picture of every exported model, made by opening its .glb.   python render_objects.py 3D_Models out_dir part parts"""
import bpy,sys,os,glob,math
from mathutils import Vector
D,O,k,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(O,exist_ok=True)
fs=sorted(glob.glob(D+'/*/objects/*.glb')); fs=[f for f in fs if os.path.basename(f)[:-4] not in('Sky_Dome','View_Outside','Ground')][k::n]
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in fs:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.outliner.orphans_purge(do_recursive=True); S=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f); ms=[o for o in bpy.data.objects if o.type=='MESH']; assert ms,f
    bpy.context.view_layer.update(); P=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]; a=Vector([min(p[i] for p in P) for i in range(3)]); b=Vector([max(p[i] for p in P) for i in range(3)]); c=(a+b)/2; r=max((b-a).length/2,.01)
    if not S.world: S.world=bpy.data.worlds.new('w')
    S.world.use_nodes=True; S.world.node_tree.nodes['Background'].inputs[0].default_value=(.93,.90,.86,1); S.world.node_tree.nodes['Background'].inputs[1].default_value=.55
    s=b-a; flat=s.z<.25*max(s.x,s.y); thin=s.y<.2*max(s.x,s.z) ; thinx=s.x<.2*max(s.y,s.z)
    d=Vector((.45,-.55,.95) if flat else (.35,-1,.25) if thin else (1,-.35,.25) if thinx else (.75,-1,.5)).normalized()
    cam=bpy.data.cameras.new('c'); cam.lens=70; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.camera=co; S.render.resolution_x=S.render.resolution_y=640
    co.location=c+d*r*6; bpy.context.view_layer.update(); q=[co.matrix_world.inverted()@p for p in P]; e=max(max(abs(v.x),abs(v.y)) for v in q); cam.type='ORTHO'; cam.ortho_scale=e*2.25; cam.clip_start=.0001; cam.clip_end=r*20
    for v,p_,sz in(((-1.2,-1.3,1.7),55,1.6),((1.8,-.6,.8),14,2.2),((.2,1.6,1.6),30,1.2)):
        l=bpy.data.lights.new('l','AREA'); l.energy=p_*r*r*1.5; l.size=sz*r; lo=bpy.data.objects.new('l',l); S.collection.objects.link(lo); lo.location=c+Vector(v)*r*1.6; lo.rotation_euler=(c-lo.location).to_track_quat('-Z','Y').to_euler()
    S.render.engine='CYCLES'; S.cycles.samples=20; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.render.film_transparent=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.threads_mode='FIXED'; S.render.threads=1
    S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=os.path.join(O,f.split(os.sep)[-3]+'__'+os.path.basename(f)[:-4]+'.png'); bpy.ops.render.render(write_still=True)
print('DONE',len(fs))

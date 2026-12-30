"""Save a room as models other programs can open.

    python export_models.py studio /path/to/3D_Models

Runs the room's own build script, stops just before it merges everything into one mesh for the headset, and saves
  <Room>/<Room>.blend  .fbx  .glb     the whole room, every object separate and named
  <Room>/objects/<name>.glb  .fbx     each object by itself, standing on the origin
  textures/                           the pictures the .blend and .fbx files point to (the .glb files carry their own)"""
import sys,os,re,runpy,json,math
HERE=os.path.dirname(os.path.abspath(__file__)); B=os.path.join(HERE,'..','build'); sys.path[:0]=[B,os.path.join(B,'..','preview')]
import edhlib as L, bpy, numpy as np
from mathutils import Vector, Matrix
from PIL import Image
key,DEST=sys.argv[1],os.path.abspath(sys.argv[2])
NAME=dict(hub='Gallery_v1.1',studio='Bauhaus_Studio_1922',court='Kumasi_Court_1817',village='Printing_Village_1924',common='Hands_and_Shared_Objects')[key]
CAM=dict(hub=((19.7,6.2,1.65),(12,6,1.5),18),studio=((4,.7,1.65),(4,7,1.35),17),court=((6,.9,1.65),(6,8,1.5),17),village=((6.5,1.3,1.65),(6.5,8,1.35),17),common=((2,-2.6,1.7),(0,0,.8),35))[key]
SETS=dict(   # clear names for things the build scripts keep under short ones
 studio=dict(Room_Shell='Floor Ceiling Beam Wall_S Wall_E Wall_N Wall_W Sill Win Skirt Rail DoorFrame passage GLASS',Stove='stove pipe scuttle coal',Work_Tables='table',Stools='stool',Easels='easel',Studies_and_Glow='quad',Pigment_Shelf='shelf pig boxes cast tsq GLASSJAR',Coats_and_Hat='hook coat hat',Pots_and_Brushes='pot brush',Paper_Sheets='sheet bits',Hanging_Lamps='lamp cord BULB',Programme_Stand='stand',Timetable_Frame='frame',Material_Box='mb',Shape_Shelf='sh',Plinth='plinth',Lamp_Stand='lampstand',Wall_Hook='hook2',View_Outside='BACKDROP DOORGLOW'),
 court=dict(Court_Houses='plinth step floor back dado panel side col cap beam rafter roof roof_under ridge gable',Court_Walls='wall cope gatepost',Ground='Ground path',Trees='TREE nut LEAF',Umbrella_Poles='pole foot',Drums='drum peg band stick',Asante_Stools='st',Table_with_Gold_Vessels='lt bowl nug kuduo',Pots='pot pot_in',Raffia_Mat='mat',Pedestals='pl rest',Reading_Desks='desk dish',Token_Bench='bench',Cloth_Shelf='shelf',Sky_Dome='SKY'),
 village=dict(Village_Houses='wall base door jamb latch shutter post plate step roof roof_under ridge gable',Fence_and_Gate='fence rail gatepost lintel',Ground='Ground path',Trees='TREE nut LEAF',Printing_Table='board pad leg',Side_Tables='stampside dyeside',Dye_Bowl='bowl dye',Cloth_Bench='bench',Dye_Hearth='ash stone log dyepot paddle EMBER',Pots='pot pot_in',Mortar_and_Pestles='mortar pestle',Badie_Bark_and_Baskets='bark basket',Cloths_on_the_Ground='GC gpad peg',Raffia_Mat='mat',Drying_Lines='lp rope cloth',Lantern_and_Crate='crate lan',Enamel_Basin='basin',Kerosene_Tin='tin',Low_Stools='ls',Firewood='wood',Sky_Dome='SKY'),
 hub=dict(Pedestals_and_Labels='Cube quad',Pedestal_Trim_and_Easel='Torus Cone'),common={})[key]
WHERE={b:n for n,v in SETS.items() for b in v.split()}; base=lambda n:re.sub(r'\.\d+$','',n)
MOVE={'Mat_':'Material_','Frame':'Assembly_Frame','Cast':'Plaster_Form','HandLamp':'Hand_Lamp','Pair_':'Contrast_Pair_','Tone_':'Tone_Card_','Step_':'Course_Step_','Ram':'Brass_Ram','Hang_':'Hanging_Cloth_','Cloth_White':'Folded_Cloth_White','Cloth_Russet':'Folded_Cloth_Russet','Fold_':'Folded_Cloth_','Comb':'Printing_Comb','Sacred_gye':'Plate_Gye_Nyame','Sacred_nyame':'Plate_Nyame_Biribi','Bird_':'Sankofa_Bird_'}
def nice(n):
    if key!='common':
        for a,b in MOVE.items():
            if n==a or (a[-1]=='_' and n.startswith(a)): return b+(n[len(a):] if n!=a else '')
    return n
G={}; real=L.join
def copy(o): x=bpy.data.objects.new('k',o.data.copy()); x.matrix_world=o.matrix_world.copy(); return x
def join(objs,n):
    for o in objs:
        b=base(o.name); t=nice(n) if n not in('Glass','Plain','Sky','Studio','Kumasi','Printing') and not re.fullmatch('Hub_[abcd]',n) else WHERE.get(b,b); G.setdefault(t,[]).append(copy(o))
    return real(objs,n)
def picture(p):
    """1K copy of a texture in the shared folder"""
    d=os.path.join(DEST,'textures'); os.makedirs(d,exist_ok=True); im=Image.open(p); b=os.path.splitext(os.path.basename(p))[0]; a='A' in im.getbands() and im.getchannel('A').getextrema()[0]<250; q=os.path.join(d,b+('.png' if a else '.jpg'))
    if not os.path.exists(q):
        lim=2048 if any(k in b for k in('globe','label','Maple_Floor_Base','Sky')) else 1024; im=im.convert('RGBA' if a else 'RGB'); im.thumbnail((lim,lim),Image.LANCZOS); t=q+f'.{os.getpid()}'+('.png' if a else '.jpg'); im.save(t,quality=92); os.replace(t,q)
    return q
def save(extra=()):
    f=sys._getframe(2).f_locals
    for o in f.get('leaf') or (): G.setdefault('Trees',[]).append(copy(o))
    for n,o in (f.get('made') or {}).items():
        if n.startswith('Letter'): G.setdefault('Title_'+n,[]).append(copy(o))
    S=bpy.context.scene; KEEP=bpy.data.collections.new('Room'); S.collection.children.link(KEEP); out=[]
    for n,v in G.items():
        for x in v: KEEP.objects.link(x); x.hide_render=False
        bpy.context.view_layer.update(); o=real(v,n); o.data.name=n
        for u in [u.name for u in o.data.uv_layers if u.name!='UVMap']: o.data.uv_layers.remove(o.data.uv_layers[u])
        M=o.matrix_world.copy(); o.data.transform(M); o.matrix_world=Matrix(); c=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); a,b=c.min(0),c.max(0); p=Vector(((a[0]+b[0])/2,(a[1]+b[1])/2,a[2])); o.data.transform(Matrix.Translation(-p)); o.location=p
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.material_slot_remove_unused(); out.append((o,[round(float(x),3) for x in b-a]))
    for o in list(bpy.data.objects):
        if o.name not in KEEP.objects and o.type!='LIGHT': bpy.data.objects.remove(o)
    for c in list(bpy.data.collections):
        if c is not KEEP and not c.all_objects: bpy.data.collections.remove(c)
    for n,(o,_) in zip(list(G),out): o.name=n; o.data.name=n
    KEEP.name=NAME; bpy.ops.outliner.orphans_purge(do_recursive=True)
    for im in bpy.data.images:
        if im.source=='FILE' and im.filepath: im.filepath=picture(bpy.path.abspath(im.filepath)); im.name=os.path.basename(im.filepath)
    cd=bpy.data.cameras.new('Visitor view'); cd.lens=CAM[2]; cd.clip_start=.03; cd.clip_end=400; co=bpy.data.objects.new('Visitor view',cd); S.collection.objects.link(co); co.location=CAM[0]; co.rotation_euler=(Vector(CAM[1])-Vector(CAM[0])).to_track_quat('-Z','Y').to_euler(); S.camera=co
    S.unit_settings.system='METRIC'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.3; S.cycles.samples=64; S.cycles.use_denoising=True; S.render.resolution_x,S.render.resolution_y=1920,1080
    R=os.path.join(DEST,NAME); os.makedirs(R+'/objects',exist_ok=True)
    def write(p,objs,embed=True):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]
        bpy.ops.export_scene.gltf(filepath=p+'.glb',use_selection=True,export_format='GLB',export_apply=False,export_yup=True,export_image_format='AUTO',export_cameras=False,export_lights=False)
        bpy.ops.export_scene.fbx(filepath=p+'.fbx',use_selection=True,object_types={'MESH'},path_mode='RELATIVE',apply_scale_options='FBX_SCALE_UNITS',use_space_transform=True,mesh_smooth_type='FACE',add_leaf_bones=False)
    bpy.ops.wm.save_as_mainfile(filepath=f'{R}/{NAME}.blend',compress=True,relative_remap=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
    objs=[o for o,_ in out]; write(f'{R}/{NAME}',objs); letters=[o for o in objs if o.name.startswith('Title_Letter')]
    if letters: write(f'{R}/objects/Floating_Title',letters)
    for im in bpy.data.images:                             # single objects carry half-size pictures, to keep the folder small
        if im.source=='FILE' and im.size[0] and max(im.size)==1024: im.scale(im.size[0]//2,im.size[1]//2)
    for o in objs:
        if o in letters: continue
        p=o.location.copy(); o.location=(0,0,0); bpy.context.view_layer.update(); write(f'{R}/objects/{o.name}',[o]); o.location=p
    json.dump([dict(name=o.name,size_m=s,triangles=sum(len(p.vertices)-2 for p in o.data.polygons),materials=[m.name for m in o.data.materials if m]) for o,s in out],open(f'{R}/objects.json','w'),indent=1)
    print('SAVED',NAME,len(out),'objects'); sys.stdout.flush(); os._exit(0)
L.join=join; L.visible_split=lambda *a,**k: save(); L.Room.save=lambda *a,**k: save()
sys.argv=[key+'.py','--geometry']; runpy.run_path(os.path.join(B,key+'.py'),run_name='__main__')

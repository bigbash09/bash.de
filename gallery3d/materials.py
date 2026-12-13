"""
Material pass: turns the clay structure from build_gallery.py into a fully
surfaced, game-ready model.

    import build_gallery, materials
    build_gallery.build()
    materials.apply()          # textures, materials, UVs, decals, pedestals

What apply() does
  * generates / loads the PBR texture library (textures.py)
  * builds one Principled BSDF material per real-world finish (MAT table)
  * assigns materials per object and, where one object carries several
    finishes (corridor walls, signage), per face by position and facing
  * writes world-scale UVs: one UV unit = one texture tile, so every texture
    keeps its true physical size (Unity tiling stays 1 x 1)
  * replaces the per-strip floor and per-tile VCT geometry with single
    textured slabs (same top heights) - far lighter for VR
  * adds the vinyl logo decal and the white display pedestals
  * adds empties that mark light positions / aims and reflection-probe
    bounds, so Unity can rebuild the lighting without axis guesswork
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import textures  # noqa: E402
import build_gallery as BG  # noqa: E402

TEXDIR = textures.OUT


def lin(hexcol):
    """sRGB hex -> linear RGB tuple"""
    c = [int(hexcol[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# --------------------------------------------------------------------------
# Material table
#   tex      texture set in textures/ (None = constant values)
#   color    sRGB hex for constant materials (or tint when no texture)
#   rough / metal   constants when there is no map
#   origin   world point where texture tile (0,0) sits (aligns tile grids)
#   uv       'box' (world-scale projection) or 'fit' (each face 0..1)
#   emit     (sRGB hex, strength)          surface: opaque / transparent / cutout
# --------------------------------------------------------------------------
GRID_O = (BG.P['GAL_W'] + BG.P['WALL_INT_T'], BG.P['CORR_X0'] - BG.P['CORR_SHIFT'], 0.0)   # corridor tile grid

MAT = {
    # ---- floors
    'Maple_Floor':                 dict(tex='Maple_Floor', note='Select maple strip, 57 mm, polyurethane'),
    'VCT_Tile':                    dict(tex='VCT_Tile', origin=GRID_O, note='12 in vinyl composition tile, waxed'),
    'Concrete_Slab':               dict(tex='Concrete_Slab', note='Structural slab edges (mostly hidden)'),
    'Bronze_Floor_Box':            dict(tex='Bronze_Floor_Box', note='Flush floor box covers'),
    # ---- walls / trim
    'Paint_Gallery_Warm_White':    dict(tex='Paint_Gallery_Warm_White', note='Gallery walls, eggshell latex'),
    'Paint_Gypsum_White':          dict(tex='Paint_Gypsum_White', note='Corridor/lobby white walls, bulkhead, partition'),
    'Paint_Corridor_Blue_Grey':    dict(tex='Paint_Corridor_Blue_Grey', note='Logo wall'),
    'Wallcovering_RL_Grey':        dict(tex='Wallcovering_RL_Grey', origin=(0.0, -5.5, 0.0), note='Monogram vinyl wallcovering, corridor west wall'),
    'Paint_Semigloss_Trim_White':  dict(tex='Paint_Semigloss_Trim_White', note='Baseboards, window stools'),
    'Rubber_Cove_Base':            dict(tex='Rubber_Cove_Base', note='4 in rubber cove base'),
    'Logo_Decal_Vinyl':            dict(tex='Logo_Decal_Vinyl', uv='fit', surface='cutout', note='Cut vinyl logo (approximation)'),
    # ---- ceilings / structure / services
    'Painted_Steel_Cream':         dict(tex='Painted_Steel_Cream', note='Bar joists, deck, girder, duct, pipes'),
    'Insulation_Facing_White':     dict(tex='Insulation_Facing_White', note='Faced insulation between joists'),
    'Ceiling_Tile_Fissured':       dict(tex='Ceiling_Tile_Fissured', origin=GRID_O, note='2x2 ft mineral fibre lay-in'),
    'Enamel_TBar_White':           dict(tex='Enamel_TBar_White', note='Suspended ceiling grid'),
    # ---- lighting
    'Powder_Coat_White':           dict(tex='Powder_Coat_White', note='Track heads, rails, trims, frames'),
    'Anodized_Black':              dict(tex='Anodized_Black', note='Track slots, baffles/bezels, feet'),
    'Lamp_Lens_On':                dict(color='#fff1dc', rough=0.25, emit=('#ffd9a8', 14.0), note='Lit track-head lens, ~3000 K'),
    'Lamp_Lens_Off':               dict(color='#2a2a2c', rough=0.12, metal=0.6, note='Unlit lens / reflector'),
    'Downlight_Lens':              dict(color='#fff6ea', rough=0.3, emit=('#ffe7c9', 9.0), note='Recessed LED downlight, ~3500 K'),
    # ---- doors / windows / metals / glass
    'Wood_Veneer_Door_Amber':      dict(tex='Wood_Veneer_Door_Amber', note='Stained veneer door leaves'),
    'Painted_HM_Frame':            dict(tex='Painted_HM_Frame', note='Hollow-metal door frames'),
    'Satin_Aluminium':             dict(tex='Satin_Aluminium', note='Push bars, closers, hinges, hangers'),
    'Brushed_Stainless':           dict(tex='Brushed_Stainless', note='Kick plates, sprinklers'),
    'Glass_Clear':                 dict(color='#e9f2ef', rough=0.0, transmission=1.0, surface='transparent', alpha=0.14, note='Clear float glass'),
    'Mirror':                      dict(color='#f2f2f2', rough=0.015, metal=1.0, note='Silvered mirror'),
    # ---- furniture / fixtures
    'Butcher_Block_Maple':         dict(tex='Butcher_Block_Maple', note='Reception counter top'),
    'Laminate_Counter_White':      dict(tex='Laminate_Counter_White', note='Reception base, shelves'),
    'Paint_Pedestal_White':        dict(tex='Paint_Pedestal_White', note='Display pedestals'),
    'TV_Bezel_Black_Plastic':      dict(color='#121214', rough=0.32, note='TV housings'),
    'TV_Screen_Black':             dict(color='#050608', rough=0.06, note='TV glass (off)'),
    'Exit_Sign_Face':              dict(tex='Exit_Sign_Face', uv='fit', emit=('#ffffff', 3.0), note='Edge-lit EXIT face'),
    'Fire_Alarm_Red':              dict(color='#c1272d', rough=0.38, note='Pull stations, horn/strobes'),
    'White_Plastic_Gloss':         dict(color='#efefec', rough=0.25, note='Security domes'),
    'Plaque_Black':                dict(tex='Plaque_Black', uv='fit', note='Dedication plaque'),
    'Room_Sign':                   dict(tex='Room_Sign', uv='fit', note='Room 129 sign'),
    'Cork_Board':                  dict(tex='Cork_Board', note='Lobby bulletin board'),
    # ---- exterior context
    'Concrete_Plaza':              dict(tex='Concrete_Plaza', note='Plaza paving'),
    'Brick_Red_Running_Bond':      dict(tex='Brick_Red_Running_Bond', note='Building across the plaza'),
}

# object -> material (default for every face of the object)
OBJ_MAT = {
    'Wall_West': 'Paint_Gallery_Warm_White', 'Wall_North_Windows': 'Paint_Gallery_Warm_White',
    'Wall_South': 'Paint_Gallery_Warm_White', 'Wall_East_Entry': 'Paint_Gallery_Warm_White',
    'Pilasters': 'Paint_Gallery_Warm_White', 'Baseboard': 'Paint_Semigloss_Trim_White',
    'Floor_Slab': 'Concrete_Slab', 'Floor_Maple_Strips': 'Maple_Floor', 'Floor_Boxes': 'Bronze_Floor_Box',
    'Window_Frames': 'Powder_Coat_White', 'Window_Glass': 'Glass_Clear',
    'Window_Sills_Interior': 'Paint_Semigloss_Trim_White',
    'ExitDoor_Frames': 'Powder_Coat_White', 'ExitDoor_Leaves': 'Powder_Coat_White',
    'ExitDoor_Glass': 'Glass_Clear', 'ExitDoor_Hardware': 'Satin_Aluminium',
    'Bar_Joists': 'Painted_Steel_Cream', 'Girder_NS': 'Painted_Steel_Cream', 'Ledger_Angles': 'Painted_Steel_Cream',
    'Metal_Deck': 'Painted_Steel_Cream', 'Sprinkler_Pipes': 'Painted_Steel_Cream',
    'Insulation_Tubes': 'Insulation_Facing_White', 'Roof_Slab_Above_Deck': 'Concrete_Slab',
    'Track_Rails': 'Powder_Coat_White', 'Track_Slots': 'Anodized_Black', 'Track_Hangers': 'Satin_Aluminium',
    'Track_Heads': 'Powder_Coat_White', 'Track_Head_Bezels': 'Anodized_Black',
    'Track_Lenses_On': 'Lamp_Lens_On', 'Track_Lenses_Off': 'Lamp_Lens_Off',
    'Spiral_Duct': 'Painted_Steel_Cream', 'Spiral_Duct_Seams': 'Painted_Steel_Cream',
    'Diffuser_Boxes': 'Painted_Steel_Cream', 'Diffuser_Grilles': 'Powder_Coat_White',
    'Movable_Wall_Panels': 'Paint_Gypsum_White', 'Movable_Wall_Feet': 'Anodized_Black',
    'Reception_Counter_Top': 'Butcher_Block_Maple', 'Reception_Counter_Base': 'Laminate_Counter_White',
    'TV_Gallery': 'TV_Bezel_Black_Plastic', 'TV_Screens': 'TV_Screen_Black',
    'TV_Corridor': 'TV_Bezel_Black_Plastic', 'TV_Corridor_Screen': 'TV_Screen_Black',
    'Pendant_Dish': 'Powder_Coat_White', 'Exit_Signs': 'Powder_Coat_White', 'Exit_Sign_Faces': 'Exit_Sign_Face',
    'Fire_Alarm_Strobes': 'Fire_Alarm_Red', 'Security_Domes': 'White_Plastic_Gloss',
    'Corridor_Walls': 'Paint_Gypsum_White', 'Corridor_Rubber_Base': 'Rubber_Cove_Base',
    'Corridor_Slab': 'Concrete_Slab', 'Corridor_VCT': 'VCT_Tile',
    'Ceiling_TBar_Grid': 'Enamel_TBar_White', 'Ceiling_Tiles': 'Ceiling_Tile_Fissured',
    'Downlight_Trims': 'Powder_Coat_White', 'Downlight_Lenses': 'Downlight_Lens',
    'Ceiling_Sprinklers': 'Brushed_Stainless',
    'Entry_Frame': 'Painted_HM_Frame', 'Office_Door_Frame': 'Painted_HM_Frame',
    'Entry_Door_Leaf': 'Wood_Veneer_Door_Amber', 'Office_Door_Leaf': 'Wood_Veneer_Door_Amber',
    'Entry_Door_Hardware': 'Satin_Aluminium', 'Office_Door_Glass': 'Glass_Clear',
    'Corridor_Mirror': 'Mirror', 'Corridor_Signage_Blanks': 'Plaque_Black',
    'Exterior_Ground': 'Concrete_Plaza', 'Exterior_Building_Across_Plaza': 'Brick_Red_Running_Bond',
    'Pedestals': 'Paint_Pedestal_White', 'Logo_Decal': 'Logo_Decal_Vinyl',
}


# --------------------------------------------------------------------------
# Per-face rules (world-space face centre c, normal n -> material or None)
# --------------------------------------------------------------------------
def _corr():
    W, Ti, CW = BG.P['GAL_W'], BG.P['WALL_INT_T'], BG.P['CORR_W']
    return W + Ti, W + Ti + CW, BG.P['CORR_END_X'] - BG.P['CORR_SHIFT'], BG.P['CORR_CEIL']


def rule_corridor_walls(c, n):
    xW, xE, yEnd, hC = _corr()
    if n[0] < -0.9 and abs(c[0] - xE) < 0.02 and c[1] > -0.05:
        return 'Paint_Corridor_Blue_Grey'                 # logo wall, corridor face
    if n[0] > 0.9 and abs(c[0] - xW) < 0.02:
        return 'Wallcovering_RL_Grey'                     # TV wall, corridor face
    return None


def rule_gallery_east(c, n):
    xW, xE, yEnd, hC = _corr()
    if n[0] > 0.9 and abs(c[0] - xW) < 0.02 and c[1] < yEnd + 0.01:
        return 'Wallcovering_RL_Grey'                     # corridor side of the gallery wall
    return None


def rule_signage(c, n):
    x, y, z = c
    if y < 0.0:
        return 'Cork_Board'                               # lobby bulletin board
    if z > 2.2:
        return 'Fire_Alarm_Red'                           # corridor strobe
    if y > 2.25:
        return 'Room_Sign'
    return 'Plaque_Black'


FACE_RULES = {
    'Corridor_Walls': rule_corridor_walls,
    'Wall_East_Entry': rule_gallery_east,
    'Wall_South': rule_gallery_east,
    'Corridor_Signage_Blanks': rule_signage,
}


# --------------------------------------------------------------------------
# Blender materials
# --------------------------------------------------------------------------
_IMG = {}


def img(name, kind, colorspace):
    for ext in ('jpg', 'png'):
        p = os.path.join(TEXDIR, f'{name}_{kind}.{ext}')
        if os.path.exists(p):
            key = p
            if key not in _IMG:
                im = bpy.data.images.load(p, check_existing=True)
                im.colorspace_settings.name = colorspace
                _IMG[key] = im
            return _IMG[key]
    return None


def mean_linear(path):
    from PIL import Image
    im = Image.open(bpy.path.abspath(path)).convert('RGBA').resize((32, 32))
    a = np.asarray(im, dtype=np.float64) / 255.0
    w = a[..., 3:4] if a[..., 3].min() < 0.99 else np.ones_like(a[..., :1])
    c = (a[..., :3] * w).sum((0, 1)) / max(w.sum(), 1e-6)
    return tuple(float(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)


def build_material(name, spec):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (500, 0)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.location = (150, 0)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    tex = spec.get('tex')
    col = spec.get('color', '#cccccc')
    b.inputs['Base Color'].default_value = (*lin(col), 1.0)
    b.inputs['Roughness'].default_value = spec.get('rough', 0.5)
    b.inputs['Metallic'].default_value = spec.get('metal', 0.0)
    m.diffuse_color = (*lin(col), 1.0)
    y = 300
    if tex:
        uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.location = (-900, 0); uvn.uv_map = 'UVMap'
        bc = img(tex, 'BaseColor', 'sRGB')
        if bc:
            n1 = nt.nodes.new('ShaderNodeTexImage'); n1.image = bc; n1.location = (-500, y); n1.label = 'BaseColor'
            nt.links.new(uvn.outputs['UV'], n1.inputs['Vector'])
            nt.links.new(n1.outputs['Color'], b.inputs['Base Color'])
            if spec.get('surface') == 'cutout':
                nt.links.new(n1.outputs['Alpha'], b.inputs['Alpha'])
            m.diffuse_color = (*mean_linear(bc.filepath), 1.0)        # viewport solid colour
        r = img(tex, 'Roughness', 'Non-Color')
        if r:
            n2 = nt.nodes.new('ShaderNodeTexImage'); n2.image = r; n2.location = (-500, y - 300); n2.label = 'Roughness'
            nt.links.new(uvn.outputs['UV'], n2.inputs['Vector'])
            nt.links.new(n2.outputs['Color'], b.inputs['Roughness'])
        mt = img(tex, 'Metallic', 'Non-Color')
        if mt:
            n3 = nt.nodes.new('ShaderNodeTexImage'); n3.image = mt; n3.location = (-500, y - 600); n3.label = 'Metallic'
            nt.links.new(uvn.outputs['UV'], n3.inputs['Vector'])
            nt.links.new(n3.outputs['Color'], b.inputs['Metallic'])
        nm = img(tex, 'Normal', 'Non-Color')
        if nm:
            n4 = nt.nodes.new('ShaderNodeTexImage'); n4.image = nm; n4.location = (-500, y - 900); n4.label = 'Normal'
            nmap = nt.nodes.new('ShaderNodeNormalMap'); nmap.location = (-150, y - 900)
            nt.links.new(uvn.outputs['UV'], n4.inputs['Vector'])
            nt.links.new(n4.outputs['Color'], nmap.inputs['Color'])
            nt.links.new(nmap.outputs['Normal'], b.inputs['Normal'])
        em = img(tex, 'Emission', 'sRGB')
        if em:
            n5 = nt.nodes.new('ShaderNodeTexImage'); n5.image = em; n5.location = (-500, y - 1200); n5.label = 'Emission'
            nt.links.new(uvn.outputs['UV'], n5.inputs['Vector'])
            nt.links.new(n5.outputs['Color'], b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value = spec.get('emit', ('#ffffff', 3.0))[1]
    if spec.get('emit') and not (tex and img(tex, 'Emission', 'sRGB')):
        b.inputs['Emission Color'].default_value = (*lin(spec['emit'][0]), 1.0)
        b.inputs['Emission Strength'].default_value = spec['emit'][1]
    if spec.get('transmission'):
        b.inputs['Transmission Weight'].default_value = spec['transmission']
        b.inputs['IOR'].default_value = 1.52
    if spec.get('surface') == 'cutout':
        try:
            m.surface_render_method = 'DITHERED'
        except Exception:
            pass
    m['unity_note'] = spec.get('note', '')
    return m


# --------------------------------------------------------------------------
# geometry helpers
# --------------------------------------------------------------------------
def boxes_mesh(name, boxes, coll):
    bm = bmesh.new()
    for x0, y0, z0, x1, y1, z1 in boxes:
        M = Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ \
            Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    old = bpy.data.objects.get(name)
    if old:
        old_me = old.data
        old.data = me
        bpy.data.meshes.remove(old_me)
        return old
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def bisect(ob, co, no):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no)
    bm.to_mesh(ob.data); bm.free()


def simplify_floors():
    """Single textured slabs instead of thousands of strips / tiles."""
    P = BG.P
    W, D, Ti = P['GAL_W'], P['GAL_D'], P['WALL_INT_T']
    ey0, ey1 = BG.entry_world_y()
    g = bpy.data.collections['G_Floor']
    boxes_mesh('Floor_Maple_Strips', [(0, 0, 0, W, D, 0.019), (W, ey0, 0, W + Ti - 0.03, ey1, 0.019)], g)
    xW, xE, yEnd, hC = _corr()
    x0 = P['CORR_X0'] - P['CORR_SHIFT']
    xLob = P['GAL_W'] - P['LOBBY_Y0']
    yLN = P['LOGO_WALL_X0'] - 0.15 - P['CORR_SHIFT']
    c = bpy.data.collections['C_Floor']
    boxes_mesh('Corridor_VCT', [(xW, x0, 0, xE, yEnd, 0.003), (xE, x0, 0, xLob, yLN, 0.003)], c)


def add_pedestals():
    """White MDF display plinths seen in the photos (positions approximate).
    Each has a 20 mm shadow-gap toe so it reads as a built plinth."""
    specs = [  # centre x, centre y, width x, depth y, height
        (15.45, 4.30, 0.46, 0.46, 1.07),       # by the partition end (IMG_5530)
        (16.90, 8.70, 1.22, 0.61, 0.91),       # large display plinth, east windows (IMG_5519)
        (13.30, 10.45, 0.92, 0.61, 0.30),      # low instrument platform near the windows
    ]
    bx = []
    for cx, cy, w, d, h in specs:
        bx.append((cx - w / 2, cy - d / 2, 0.039, cx + w / 2, cy + d / 2, h + 0.019))
        bx.append((cx - w / 2 + 0.015, cy - d / 2 + 0.015, 0.019, cx + w / 2 - 0.015, cy + d / 2 - 0.015, 0.039))
    return boxes_mesh('Pedestals', bx, bpy.data.collections['G_Fixtures'])


def add_logo_decal():
    xW, xE, yEnd, hC = _corr()
    yc, zc, w, h = 1.30, 1.72, 1.70, 1.70 * 1152 / 2048
    x = xE - 0.0015
    me = bpy.data.meshes.new('Logo_Decal')
    vs = [(x, yc + w / 2, zc - h / 2), (x, yc - w / 2, zc - h / 2), (x, yc - w / 2, zc + h / 2), (x, yc + w / 2, zc + h / 2)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new('Logo_Decal', me)
    bpy.data.collections['C_Fixtures'].objects.link(ob)
    return ob


# --------------------------------------------------------------------------
# UVs
# --------------------------------------------------------------------------
def world_uvs(ob):
    me = ob.data
    if not me.polygons:
        return
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uvl = me.uv_layers.active
    npoly = len(me.polygons)
    nloop = len(me.loops)
    nv = np.zeros(npoly * 3); me.polygons.foreach_get('normal', nv); nv = nv.reshape(-1, 3)
    ls = np.zeros(npoly, int); me.polygons.foreach_get('loop_start', ls)
    lt = np.zeros(npoly, int); me.polygons.foreach_get('loop_total', lt)
    mi = np.zeros(npoly, int); me.polygons.foreach_get('material_index', mi)
    lv = np.zeros(nloop, int); me.loops.foreach_get('vertex_index', lv)
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    Mw = np.array(ob.matrix_world)
    co = co @ Mw[:3, :3].T + Mw[:3, 3]
    lp = np.repeat(np.arange(npoly), lt)                   # loop -> poly
    p = co[lv]
    n = nv[lp]
    # per-material size / origin / mode
    sizes = np.ones(len(me.materials) or 1)
    orig = np.zeros((len(me.materials) or 1, 3))
    fit = np.zeros(len(me.materials) or 1, bool)
    for i, m in enumerate(me.materials):
        spec = MAT.get(m.name, {}) if m else {}
        t = spec.get('tex')
        sz = textures.TEX_SIZE.get(t, 1.0) if t else 1.0
        if spec.get('uv') == 'fit' or sz == 'fit':
            fit[i] = True
            sz = 1.0
        sizes[i] = sz
        orig[i] = spec.get('origin', (0.0, 0.0, 0.0))
    mloop = mi[lp]
    q = p - orig[mloop]
    ax = np.abs(n).argmax(1)
    sgn = np.sign(n[np.arange(len(n)), ax])
    u = np.where(ax == 2, q[:, 0], np.where(ax == 0, q[:, 1] * sgn, -q[:, 0] * sgn))
    v = np.where(ax == 2, q[:, 1], q[:, 2])
    s = sizes[mloop]
    u, v = u / s, v / s
    fl = fit[mloop]
    if fl.any():                                          # normalise each face to 0..1
        for pi in np.unique(lp[fl]):
            a, b = ls[pi], ls[pi] + lt[pi]
            uu, vv = u[a:b], v[a:b]
            du, dv = max(uu.max() - uu.min(), 1e-6), max(vv.max() - vv.min(), 1e-6)
            u[a:b] = (uu - uu.min()) / du
            v[a:b] = (vv - vv.min()) / dv
    uv = np.stack([u, v], 1).ravel()
    uvl.data.foreach_set('uv', uv)


# --------------------------------------------------------------------------
def assign(ob, default):
    me = ob.data
    me.materials.clear()
    names = [default]
    rule = FACE_RULES.get(ob.name)
    per = None
    if rule:
        Mw = ob.matrix_world
        per = []
        for poly in me.polygons:
            c = Mw @ poly.center
            nn = (Mw.to_3x3() @ poly.normal).normalized()
            r = rule(tuple(c), tuple(nn)) or default
            if r not in names:
                names.append(r)
            per.append(names.index(r))
    for nme in names:
        me.materials.append(bpy.data.materials[nme])
    if per is not None:
        me.polygons.foreach_set('material_index', per)


def light_markers():
    """Empties for every light (+ aim child) and for reflection-probe bounds."""
    c = bpy.data.collections.get('Unity_Markers') or bpy.data.collections.new('Unity_Markers')
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    out = []
    bpy.context.view_layer.update()                       # make matrix_world current
    for ob in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type in ('SPOT', 'AREA')]:
        d = ob.matrix_world.to_3x3() @ Vector((0, 0, -1))
        e = bpy.data.objects.new('LT_' + ob.name, None)
        e.empty_display_type = 'SINGLE_ARROW'; e.empty_display_size = 0.15
        e.location = ob.matrix_world.translation
        c.objects.link(e)
        a = bpy.data.objects.new('LT_' + ob.name + '_Aim', None)
        a.empty_display_size = 0.05
        a.location = ob.matrix_world.translation + d
        c.objects.link(a)
        L = ob.data
        if L.type == 'SPOT':
            out.append(dict(name=e.name, type='Spot', color=list(L.color), blender_watts=L.energy,
                            spotAngle=math.degrees(L.spot_size), innerSpotAngle=math.degrees(L.spot_size) * (1 - L.spot_blend),
                            range=9.0, intensity=round(L.energy / 230.0 * 6.0, 2), lumens=round(L.energy / 230.0 * 1800)))
        else:
            out.append(dict(name=e.name, type='Spot', color=list(L.color), blender_watts=L.energy,
                            spotAngle=120.0, innerSpotAngle=60.0, range=5.0, intensity=1.6, lumens=900))
    P = BG.P
    xW, xE, yEnd, hC = _corr()
    probes = [('RP_Gallery', (0.0, 0.0, 0.0), (P['GAL_W'], P['GAL_D'], 4.4)),
              ('RP_Corridor', (xW, 0.0, 0.0), (xE, yEnd, hC)),
              ('RP_Lobby', (xW, P['CORR_X0'] - P['CORR_SHIFT'], 0.0), (P['GAL_W'] - P['LOBBY_Y0'], 0.0, hC))]
    for nme, a, b in probes:
        for tag, pt in (('_Min', a), ('_Max', b)):
            e = bpy.data.objects.new(nme + tag, None)
            e.empty_display_size = 0.3
            e.location = pt
            c.objects.link(e)
    return out, [p[0] for p in probes]


def apply():
    textures.generate()
    textures.load_sizes()
    for name, spec in MAT.items():
        build_material(name, spec)
    simplify_floors()
    add_pedestals()
    add_logo_decal()
    bisect(bpy.data.objects['Wall_East_Entry'], (0, _corr()[2] + 0.15, 0), (0, 1, 0))
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        m = OBJ_MAT.get(ob.name)
        if m is None:
            print('  ! no material mapping for', ob.name)
            continue
        assign(ob, m)
        world_uvs(ob)
    # drop clay materials that are no longer used
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)
    return light_markers()

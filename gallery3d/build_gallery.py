"""
Rebecca Randall Bryan Art Gallery: structural massing model (pass 1).

Builds the gallery room, its exposed ceiling (bar joists, girder, metal deck,
insulation tubes), the track lighting grid with heads, the spiral supply duct,
windows and exit doors, the movable partition, the reception counter, and the
blue entry corridor with its 2x2 drop ceiling.

Everything is clay-white on purpose: this pass is about size, alignment and
placement, not finishes. Glass, lamp lenses and the mirror get a minimal
shader so that light behaves believably in renders.

Run it either way:
  * Blender UI: open the Scripting workspace, load this file, press Run Script.
  * Headless:   python make_all.py   (uses the `bpy` module, see README)

Units are meters. Origin = inside south-west corner of the gallery, floor level.
+X runs east along the long exterior window wall, +Y runs north toward it.
All main dimensions live in P below so the space can be tuned and rebuilt.
"""

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

# --------------------------------------------------------------------------
# Parameters (estimates read from the photos; tune here and re-run)
# --------------------------------------------------------------------------
P = dict(
    # Gallery room (inside faces)
    GAL_W=21.0,            # east-west length, along the window wall
    GAL_D=12.0,            # north-south depth
    WALL_INT_T=0.20,       # interior walls (corridor side, west, east)
    WALL_EXT_T=0.35,       # masonry exterior wall with deep window reveals
    WALL_TOP=5.30,
    # Exposed structure
    JOIST_BOT=4.45,        # underside of bar joists
    JOIST_DEPTH=0.62,
    JOIST_SPACING=1.50,    # joists run east-west, spaced along Y
    DECK_Z=5.08,           # underside (trough) of corrugated deck
    GIRDER_X=10.5,         # north-south steel girder on the two pilasters
    TUBE_SPACING=1.05,     # white insulation tubes between joists
    # Track lighting grid
    TRACK_Z=4.02,          # underside of the track rails
    TRACK_PERIM_X=1.5,     # perimeter rails' offset from west/east walls
    TRACK_PERIM_N=1.5,     # from north wall
    TRACK_PERIM_S=2.1,     # from south wall (sits in front of the duct)
    HEAD_SPACING_PERIM=0.75,
    HEAD_SPACING_INNER=1.2,
    AIM_HEIGHT=1.55,       # wall-wash aim point (art centre line)
    # Spiral duct along the south wall
    DUCT_R=0.36, DUCT_Y=1.15, DUCT_Z=3.85,
    # Window wall openings (centre X)
    WINDOWS=[1.5, 4.9, 8.4, 12.6, 16.1, 19.5],
    EXIT_DOORS=[3.2, 17.8],
    WIN_W=0.82, WIN_SILL=0.95, WIN_HEAD=2.35,
    DOOR_W=1.00, DOOR_H=2.20,
    # Entry from the corridor, through the EAST wall (corridor-local X; world Y = X - CORR_SHIFT)
    ENTRY_X0=18.70, ENTRY_X1=20.10, ENTRY_H=2.18,
    # Movable partition behind reception
    PART_X=16.0, PART_PANELS=3, PANEL_W=1.22, PANEL_H=3.35,
    # Corridor / lobby
    CORR_W=2.70, CORR_CEIL=2.74, CORR_X0=10.7, CORR_END_X=20.22,
    LOGO_WALL_X0=16.2, LOBBY_Y0=-6.5,
    # The corridor is built in its own local frame (as first drawn along the south wall)
    # and rotated 90 deg onto the east side: world (x, y) = (GAL_W - y_local, x_local - CORR_SHIFT)
    CORR_SHIFT=16.2,
    TILE=0.3048, CEIL_TILE=0.6096,
    # Floors
    BOARD_W=0.057,
)

random.seed(129)  # room 129, keeps the layout repeatable


def corr_matrix():
    """Corridor-local frame -> world: rotate 90 deg CCW and move onto the east wall."""
    return Matrix(((0, -1, 0, P['GAL_W']), (1, 0, 0, -P['CORR_SHIFT']), (0, 0, 1, 0), (0, 0, 0, 1)))


def cxf(p):
    """Corridor-local point (x, y[, z]) -> world."""
    x, y = p[0], p[1]
    out = (P['GAL_W'] - y, x - P['CORR_SHIFT'])
    return out + tuple(p[2:])


def entry_world_y():
    return P['ENTRY_X0'] - P['CORR_SHIFT'], P['ENTRY_X1'] - P['CORR_SHIFT']

# --------------------------------------------------------------------------
# Scene / collections / materials
# --------------------------------------------------------------------------

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.unit_settings.system = 'METRIC'
    scn.unit_settings.length_unit = 'METERS'
    return scn


COLS = {}


def coll(path):
    """Get or create a nested collection, e.g. 'Gallery/Shell'."""
    if path in COLS:
        return COLS[path]
    parent = bpy.context.scene.collection
    acc = []
    for part in path.split('/'):
        acc.append(part)
        key = '/'.join(acc)
        if key not in COLS:
            c = bpy.data.collections.new(part if len(acc) == 1 else f"{acc[0][0]}_{part}")
            parent.children.link(c)
            COLS[key] = c
        parent = COLS[key]
    return COLS[path]


MATS = {}


def make_mat(name, color=(0.8, 0.8, 0.8), rough=0.55, metal=0.0,
             emit=None, emit_strength=0.0, transmission=0.0, ior=1.45):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if transmission:
        bsdf.inputs['Transmission Weight'].default_value = transmission
        bsdf.inputs['IOR'].default_value = ior
    if emit:
        bsdf.inputs['Emission Color'].default_value = (*emit, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    m.diffuse_color = (*color, 1.0)
    MATS[name] = m
    return m


def setup_materials():
    make_mat('Clay', (0.80, 0.80, 0.80), 0.6)
    make_mat('Clay_Dark', (0.05, 0.05, 0.05), 0.45)       # track slots, rubber base, bezels
    make_mat('Clay_Mid', (0.45, 0.45, 0.45), 0.5)         # hardware, frames
    make_mat('Glass', (1.0, 1.0, 1.0), 0.02, transmission=1.0)
    make_mat('Mirror', (0.9, 0.9, 0.9), 0.03, metal=1.0)
    make_mat('Screen', (0.01, 0.01, 0.01), 0.08)
    make_mat('Lamp_On', (1.0, 1.0, 1.0), 0.3, emit=(1.0, 0.95, 0.88), emit_strength=12.0)
    make_mat('Lamp_Off', (0.12, 0.12, 0.12), 0.2, metal=0.6)
    make_mat('Downlight', (1.0, 1.0, 1.0), 0.3, emit=(1.0, 0.96, 0.9), emit_strength=8.0)
    make_mat('Exit_Sign', (0.9, 0.9, 0.9), 0.4, emit=(1.0, 0.12, 0.05), emit_strength=3.0)


# --------------------------------------------------------------------------
# Mesh builder: accumulate primitives into one bmesh, emit one object
# --------------------------------------------------------------------------

class MB:
    registry = []

    def __init__(self, name, collection, mat='Clay', smooth=False):
        self.name, self.coll, self.mat, self.smooth = name, collection, mat, smooth
        self.bm = bmesh.new()
        MB.registry.append(self)

    def box(self, x0, y0, z0, x1, y1, z1):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        if x1 - x0 < 1e-5 or y1 - y0 < 1e-5 or z1 - z0 < 1e-5:
            return
        M = Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ \
            Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1.0))
        bmesh.ops.create_cube(self.bm, size=1.0, matrix=M)

    def box_m(self, M, sx, sy, sz):
        bmesh.ops.create_cube(self.bm, size=1.0, matrix=M @ Matrix.Diagonal((sx, sy, sz, 1.0)))

    def cyl(self, p0, p1, r, seg=12, cap=True, r2=None):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        L = d.length
        if L < 1e-6:
            return
        rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        M = Matrix.Translation((p0 + p1) / 2) @ rot
        bmesh.ops.create_cone(self.bm, cap_ends=cap, segments=seg, radius1=r,
                              radius2=r if r2 is None else r2, depth=L, matrix=M)

    def sphere(self, c, r, seg=12, rings=6, scale=(1, 1, 1)):
        M = Matrix.Translation(c) @ Matrix.Diagonal((*scale, 1.0))
        bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=r, matrix=M)

    def poly(self, pts):
        vs = [self.bm.verts.new(p) for p in pts]
        self.bm.faces.new(vs)

    def grid_strip(self, rows):
        """rows: list of point-lists of equal length -> quad strip surface."""
        vrows = [[self.bm.verts.new(p) for p in row] for row in rows]
        for a, b in zip(vrows[:-1], vrows[1:]):
            for i in range(len(a) - 1):
                self.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))

    def finish(self):
        if not self.bm.verts:
            self.bm.free()
            return None
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        me.materials.append(MATS[self.mat])
        if self.smooth:
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(40))
        ob = bpy.data.objects.new(self.name, me)
        self.coll.objects.link(ob)
        return ob


def finish_all():
    for mb in MB.registry:
        mb.finish()
    MB.registry.clear()


# --------------------------------------------------------------------------
# Generic wall with rectangular openings
# --------------------------------------------------------------------------

def wall(mb, axis, a0, a1, t0, t1, z0, z1, openings=()):
    """axis 'x': wall runs along X (a = x, t = y). axis 'y': runs along Y.
    openings: (centre, width, z_bottom, z_top)."""
    def put(a, b, za, zb):
        if axis == 'x':
            mb.box(a, t0, za, b, t1, zb)
        else:
            mb.box(t0, a, za, t1, b, zb)
    cur = a0
    for c, w, zb, zt in sorted(openings):
        oa, ob = c - w / 2, c + w / 2
        if oa > cur:
            put(cur, oa, z0, z1)
        if zb > z0:
            put(oa, ob, z0, zb)
        if zt < z1:
            put(oa, ob, zt, z1)
        cur = ob
    if cur < a1:
        put(cur, a1, z0, z1)


def run_segments(a0, a1, gaps):
    """Split [a0, a1] around gaps [(g0, g1)] -> list of (s0, s1)."""
    segs, cur = [], a0
    for g0, g1 in sorted(gaps):
        if g0 > cur:
            segs.append((cur, g0))
        cur = max(cur, g1)
    if cur < a1:
        segs.append((cur, a1))
    return segs


# --------------------------------------------------------------------------
# Gallery shell
# --------------------------------------------------------------------------

def build_gallery_shell():
    W, D, Ti, Te, H = P['GAL_W'], P['GAL_D'], P['WALL_INT_T'], P['WALL_EXT_T'], P['WALL_TOP']
    c = coll('Gallery/Shell')

    south = MB('Wall_South', c)
    south.box(-Ti, -Ti, 0.0, W + Ti, 0.0, H)
    ey0, ey1 = entry_world_y()

    north = MB('Wall_North_Windows', c)
    ops = [(x, P['WIN_W'], P['WIN_SILL'], P['WIN_HEAD']) for x in P['WINDOWS']]
    ops += [(x, P['DOOR_W'], 0.0, P['DOOR_H']) for x in P['EXIT_DOORS']]
    wall(north, 'x', -Ti, W + Ti, D, D + Te, 0.0, H, ops)

    west = MB('Wall_West', c)
    west.box(-Ti, 0, 0, 0, D, H)
    east = MB('Wall_East_Entry', c)
    wall(east, 'y', 0.0, D, W, W + Ti, 0.0, H, [((ey0 + ey1) / 2, ey1 - ey0, 0.0, P['ENTRY_H'])])

    roof = MB('Roof_Slab_Above_Deck', coll('Gallery/Ceiling_Structure'))
    roof.box(-Ti, -Ti, P['DECK_Z'] + 0.08, W + Ti, D + Te, H + 0.12)

    # Pilasters: girder bearings at X=10.5 on both long walls, NE corner column
    pil = MB('Pilasters', c)
    gx = P['GIRDER_X']
    pil.box(gx - 0.30, D - 0.30, 0, gx + 0.30, D, H)
    pil.box(gx - 0.30, 0, 0, gx + 0.30, 0.30, H)
    pil.box(W - 0.45, D - 0.40, 0, W, D, H)

    # White baseboard, 9 cm
    base = MB('Baseboard', c)
    bh, bt = 0.09, 0.012
    for s0, s1 in run_segments(0, W, [(gx - 0.3, gx + 0.3)]):
        base.box(s0, 0, 0, s1, bt, bh)
    gaps = [(x - P['DOOR_W'] / 2, x + P['DOOR_W'] / 2) for x in P['EXIT_DOORS']]
    gaps += [(gx - 0.3, gx + 0.3), (W - 0.45, W)]
    for s0, s1 in run_segments(0, W, gaps):
        base.box(s0, D - bt, 0, s1, D, bh)
    base.box(0, 0, 0, bt, D, bh)
    for s0, s1 in run_segments(0, D - 0.4, [(ey0, ey1)]):
        base.box(W - bt, s0, 0, W, s1, bh)
    for y0, y1, sgn in ((D - 0.30, D, -1), (0, 0.30, 1)):   # wrap the pilasters
        yf = y0 if sgn < 0 else y1
        base.box(gx - 0.30 - bt, min(yf, yf + sgn * bt), 0, gx + 0.30 + bt, max(yf, yf + sgn * bt), bh)
        base.box(gx - 0.30 - bt, y0, 0, gx - 0.30, y1, bh)
        base.box(gx + 0.30, y0, 0, gx + 0.30 + bt, y1, bh)


def build_gallery_floor():
    """Narrow maple strip flooring running east-west, random lengths."""
    W, D, bw = P['GAL_W'], P['GAL_D'], P['BOARD_W']
    c = coll('Gallery/Floor')
    slab = MB('Floor_Slab', c)
    slab.box(-0.2, -0.2, -0.20, W + 0.2, D + 0.35, 0.0)
    boards = MB('Floor_Maple_Strips', c)
    gap = 0.0018
    rows = int(math.ceil(D / bw))
    for r in range(rows):
        y0 = r * bw
        y1 = min(D, y0 + bw - gap)
        x = -random.uniform(0.0, 1.6)
        while x < W:
            L = random.uniform(0.45, 2.3)
            xa, xb = max(0.0, x), min(W, x + L - gap)
            if xb - xa > 0.02:
                boards.box(xa, y0, 0.0, xb, y1, 0.019 + random.uniform(-0.0004, 0.0004))
            x += L
    # Boards continue into the entry threshold
    ey0, ey1 = entry_world_y()
    boards.box(W, ey0, 0, W + P['WALL_INT_T'] - 0.03, ey1, 0.019)
    # Flush electrical floor boxes
    fb = MB('Floor_Boxes', c, 'Clay_Mid')
    for x, y in [(1.1, 5.2), (6.0, 6.2), (9.4, 3.0), (11.5, 8.6), (14.2, 6.0), (6.6, 9.8), (17.4, 7.6)]:
        fb.box(x - 0.11, y - 0.07, 0.0, x + 0.11, y + 0.07, 0.0205)


# --------------------------------------------------------------------------
# Windows and exit doors (north wall)
# --------------------------------------------------------------------------

def build_openings():
    D, Te = P['GAL_D'], P['WALL_EXT_T']
    c = coll('Gallery/Openings')
    frames = MB('Window_Frames', c)
    glass = MB('Window_Glass', c, 'Glass')
    sills = MB('Window_Sills_Interior', c)
    fy0, fy1 = D + 0.19, D + 0.25          # frame plane, set toward the outer face
    w, z0, z1 = P['WIN_W'], P['WIN_SILL'], P['WIN_HEAD']
    for x in P['WINDOWS']:
        a, b = x - w / 2, x + w / 2
        f = 0.05
        frames.box(a, fy0, z0, a + f, fy1, z1)
        frames.box(b - f, fy0, z0, b, fy1, z1)
        frames.box(a + f, fy0, z0, b - f, fy1, z0 + 0.07)                       # (no coincident faces:
        frames.box(a + f, fy0, z1 - f, b - f, fy1, z1)                          #  pieces butt, not overlap)
        frames.box(x - 0.016, fy0 + 0.01, z0 + 0.07, x + 0.016, fy1 - 0.01, z1 - f)   # centre mullion
        for k in (1, 2):                                                         # 2 x 3 lites
            zz = z0 + 0.07 + (z1 - z0 - 0.12) * k / 3
            frames.box(a + f, fy0 + 0.015, zz - 0.012, x - 0.016, fy1 - 0.015, zz + 0.012)
            frames.box(x + 0.016, fy0 + 0.015, zz - 0.012, b - f, fy1 - 0.015, zz + 0.012)
        glass.box(a + f, D + 0.218, z0 + 0.07, b - f, D + 0.222, z1 - f)
        # interior stool + apron, as in the photos
        sills.box(a - 0.07, D - 0.05, z0 - 0.035, b + 0.07, D + 0.19, z0)
        sills.box(a - 0.04, D - 0.018, z0 - 0.12, b + 0.04, D, z0 - 0.035)

    dfr = MB('ExitDoor_Frames', c, 'Clay_Mid')
    dleaf = MB('ExitDoor_Leaves', c)
    dglass = MB('ExitDoor_Glass', c, 'Glass')
    hw = MB('ExitDoor_Hardware', c, 'Clay_Mid')
    dw, dh = P['DOOR_W'], P['DOOR_H']
    for x in P['EXIT_DOORS']:
        a, b = x - dw / 2, x + dw / 2
        jf = 0.05
        dfr.box(a, D + 0.12, 0, a + jf, D + 0.30, dh)
        dfr.box(b - jf, D + 0.12, 0, b, D + 0.30, dh)
        dfr.box(a + jf, D + 0.12, dh - jf, b - jf, D + 0.30, dh)
        la, lb, lt = a + jf + 0.003, b - jf - 0.003, dh - jf - 0.003
        ly0, ly1 = D + 0.20, D + 0.245
        st, tr, br = 0.085, 0.09, 0.14
        dleaf.box(la, ly0, 0.01, la + st, ly1, lt)
        dleaf.box(lb - st, ly0, 0.01, lb, ly1, lt)
        dleaf.box(la + st, ly0, lt - tr, lb - st, ly1, lt)                      # rails butt the stiles
        dleaf.box(la + st, ly0, 0.01, lb - st, ly1, 0.01 + br)
        ga, gb, gz0, gz1 = la + st, lb - st, 0.01 + br, lt - tr
        mx = (ga + gb) / 2
        dleaf.box(mx - 0.012, ly0 + 0.012, gz0, mx + 0.012, ly1 - 0.012, gz1)   # 2 x 4 lites
        for k in (1, 2, 3):
            zz = gz0 + (gz1 - gz0) * k / 4
            dleaf.box(ga, ly0 + 0.012, zz - 0.011, mx - 0.012, ly1 - 0.012, zz + 0.011)
            dleaf.box(mx + 0.012, ly0 + 0.012, zz - 0.011, gb, ly1 - 0.012, zz + 0.011)
        dglass.box(ga, D + 0.2205, gz0, gb, D + 0.2245, gz1)
        # panic bar + closer, interior face
        hw.box(la + 0.05, ly0 - 0.075, 0.98, lb - 0.04, ly0 - 0.045, 1.04)
        hw.box(lb - 0.16, ly0 - 0.09, 0.95, lb - 0.04, ly0, 1.07)
        hw.box(la + 0.05, ly0 - 0.03, 0.99, la + 0.09, ly0, 1.03)
        hw.box(la + 0.10, ly0 - 0.075, lt - 0.10, la + 0.45, ly0 - 0.005, lt - 0.03)
        hw.box(a - 0.02, D, 0, b + 0.02, D + 0.30, 0.012)                       # threshold


# --------------------------------------------------------------------------
# Exposed ceiling: bar joists, girder, deck, insulation tubes, sprinkler mains
# --------------------------------------------------------------------------

def bar_joist(mb, x0, x1, y, zb, zt):
    for s in (-1, 1):
        mb.box(x0, y + s * 0.008, zt - 0.05, x1, y + s * 0.052, zt)        # top chord, double angle
    n = max(2, round((x1 - x0) / 0.62))
    dx = (x1 - x0) / n
    for s in (-1, 1):
        mb.box(x0 + dx / 2, y + s * 0.008, zb, x1 - dx / 2, y + s * 0.042, zb + 0.04)
    for i in range(n):
        xa = x0 + i * dx
        top_a, bot, top_b = (xa, y, zt - 0.035), (xa + dx / 2, y, zb + 0.02), (xa + dx, y, zt - 0.035)
        mb.cyl(top_a, bot, 0.012, seg=6)
        mb.cyl(bot, top_b, 0.012, seg=6)
    for xe in (x0, x1):                                                     # bearing seats
        mb.box(xe - 0.06, y - 0.06, zt - 0.11, xe + 0.06, y + 0.06, zt - 0.05)


def build_ceiling():
    W, D = P['GAL_W'], P['GAL_D']
    c = coll('Gallery/Ceiling_Structure')
    zb, zt = P['JOIST_BOT'], P['JOIST_BOT'] + P['JOIST_DEPTH']
    gx = P['GIRDER_X']

    gir = MB('Girder_NS', c)
    gz0 = zb - 0.05
    gir.box(gx - 0.15, 0, gz0, gx + 0.15, D, gz0 + 0.025)
    gir.box(gx - 0.15, 0, zt - 0.025, gx + 0.15, D, zt)
    gir.box(gx - 0.012, 0, gz0, gx + 0.012, D, zt)

    joists = MB('Bar_Joists', c, smooth=True)
    ys = []
    y = P['JOIST_SPACING'] / 2
    while y < D:
        ys.append(y)
        y += P['JOIST_SPACING']
    for y in ys:
        bar_joist(joists, 0.0, gx - 0.15, y, zb, zt)
        bar_joist(joists, gx + 0.15, W, y, zb, zt)
    # bridging lines, mid-span of each half
    for xb in (gx / 2, gx + (W - gx) / 2):
        joists.box(xb - 0.02, 0, zb + 0.01, xb + 0.02, D, zb + 0.04)
        joists.box(xb - 0.02, 0, zt - 0.06, xb + 0.02, D, zt - 0.03)

    # Corrugated deck: ribs run north-south (perpendicular to the joists)
    deck = MB('Metal_Deck', c)
    z_lo, z_hi = P['DECK_Z'], P['DECK_Z'] + 0.075
    prof = []
    x = -P['WALL_INT_T']
    while x < W + P['WALL_INT_T']:
        for dxp, zz in ((0.0, z_lo), (0.04, z_lo), (0.066, z_hi), (0.126, z_hi)):
            prof.append((x + dxp, zz))
        x += 0.152
    deck.grid_strip([[(px, yy, pz) for px, pz in prof] for yy in (-0.2, D + 0.35)])

    # White insulation / acoustic tubes lying in the joist bays (photos: rows of "logs")
    tubes = MB('Insulation_Tubes', c, smooth=True)
    r = 0.12
    for y0, y1 in zip(ys[:-1], ys[1:]):
        yc = (y0 + y1) / 2
        L = (y1 - y0) - 0.36
        x = 0.55
        while x < W - 0.3:
            if abs(x - gx) > 0.45:
                xj = x + random.uniform(-0.08, 0.08)
                zc = zt - r - 0.01
                tubes.cyl((xj, yc - L / 2, zc), (xj, yc + L / 2, zc), r, seg=14, cap=False)
                tubes.sphere((xj, yc - L / 2, zc), r, seg=14, rings=7)
                tubes.sphere((xj, yc + L / 2, zc), r, seg=14, rings=7)
            x += P['TUBE_SPACING']

    # Sprinkler mains with pendant heads
    spr = MB('Sprinkler_Pipes', c, smooth=True)
    for yy in (3.75, 8.25):
        spr.cyl((0.1, yy, zt - 0.20), (W - 0.1, yy, zt - 0.20), 0.05, seg=12)
        x = 1.6
        while x < W - 1:
            spr.cyl((x, yy, zt - 0.25), (x, yy, zb - 0.10), 0.014, seg=8)
            spr.cyl((x, yy, zb - 0.10), (x, yy, zb - 0.14), 0.03, seg=10, r2=0.012)
            x += 3.0

    # Perimeter ledger angle where the walls meet the joist seats
    led = MB('Ledger_Angles', c)
    zl = zt - 0.11
    led.box(0, 0, zl - 0.1, W, 0.08, zl)
    led.box(0, D - 0.08, zl - 0.1, W, D, zl)
    led.box(0, 0, zl - 0.1, 0.08, D, zl)
    led.box(W - 0.08, 0, zl - 0.1, W, D, zl)


# --------------------------------------------------------------------------
# Track lighting: rails, hangers, heads (and real spot lights for renders)
# --------------------------------------------------------------------------

LIGHT_SPECS = []   # (position, direction, power) collected here, created later


def track_head(body, dark, lens_on, lens_off, base, d, big=False, on=True):
    """base = point on rail underside; d = unit aim direction."""
    r = 0.09 if big else 0.068
    L_back, L_front = (0.13, 0.17) if big else (0.10, 0.14)
    x, y, z = base
    body.box(x - 0.03, y - 0.03, z - 0.045, x + 0.03, y + 0.03, z)               # adapter
    body.cyl((x, y, z - 0.045), (x, y, z - 0.11), 0.012, seg=8)                  # stem
    piv = Vector((x, y, z - 0.11 - r - 0.01))
    side = d.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 1e-3 else Vector((1, 0, 0))
    for s in (-1, 1):                                                             # yoke
        arm = piv + side * s * (r + 0.012)
        body.cyl(Vector((x, y, z - 0.105)) + side * s * (r + 0.012), arm, 0.007, seg=6)
    body.cyl(piv - d * L_back, piv + d * (L_front - 0.012), r, seg=20)          # can
    dark.cyl(piv + d * (L_front - 0.014), piv + d * L_front, r * 1.02, seg=20, cap=False)
    lens = lens_on if on else lens_off
    lens.cyl(piv + d * (L_front - 0.013), piv + d * (L_front - 0.009), r * 0.84, seg=20)
    return piv + d * (L_front + 0.01)


def build_track_lighting():
    W, D = P['GAL_W'], P['GAL_D']
    c = coll('Gallery/Track_Lighting')
    rails = MB('Track_Rails', c)
    slots = MB('Track_Slots', c, 'Clay_Dark')
    hang = MB('Track_Hangers', c, smooth=True)
    body = MB('Track_Heads', c, smooth=True)
    dark = MB('Track_Head_Bezels', c, 'Clay_Dark', smooth=True)
    lon = MB('Track_Lenses_On', c, 'Lamp_On')
    loff = MB('Track_Lenses_Off', c, 'Lamp_Off')
    zt = P['TRACK_Z']
    xw, xe = P['TRACK_PERIM_X'], W - P['TRACK_PERIM_X']
    ys, yn = P['TRACK_PERIM_S'], D - P['TRACK_PERIM_N']

    lines = [  # (axis, fixed, a0, a1, kind)
        ('x', ys, xw, xe, 'S'), ('x', yn, xw, xe, 'N'),
        ('y', xw, ys, yn, 'W'), ('y', xe, ys, yn, 'E'),
        ('x', 4.9, xw, xe, 'I'), ('x', 7.7, xw, xe, 'I'),
        ('y', 5.4, ys, yn, 'I'), ('y', P['GIRDER_X'], ys, yn, 'I'), ('y', 15.6, ys, yn, 'I'),
        ('x', 6.3, 5.4, 15.6, 'I'),
    ]
    hw = 0.024
    for ax, f, a0, a1, kind in lines:
        if ax == 'x':
            rails.box(a0 - hw, f - hw, zt, a1 + hw, f + hw, zt + 0.042)
            slots.box(a0, f - 0.009, zt - 0.002, a1, f + 0.009, zt)
        else:
            rails.box(f - hw, a0 - hw, zt, f + hw, a1 + hw, zt + 0.042)
            slots.box(f - 0.009, a0, zt - 0.002, f + 0.009, a1, zt)
        n = max(2, int(round((a1 - a0) / 2.4)) + 1)
        for i in range(n):
            a = a0 + (a1 - a0) * i / (n - 1)
            p = (a, f) if ax == 'x' else (f, a)
            hang.cyl((p[0], p[1], zt + 0.042), (p[0], p[1], P['DECK_Z']), 0.006, seg=6)

        spacing = P['HEAD_SPACING_INNER'] if kind == 'I' else P['HEAD_SPACING_PERIM']
        a = a0 + 0.45
        while a < a1 - 0.35:
            pos = (a, f) if ax == 'x' else (f, a)
            # keep clear of rail crossings
            if any(abs(pos[0] - xx) < 0.12 for xx in (xw, xe, 5.4, P['GIRDER_X'], 15.6)) and ax == 'x':
                a += 0.2
                continue
            if any(abs(pos[1] - yy) < 0.12 for yy in (ys, yn, 4.9, 7.7)) and ax == 'y':
                a += 0.2
                continue
            base = Vector((pos[0], pos[1], zt - 0.002))
            jit = random.uniform(-0.25, 0.25)
            if kind == 'S':
                tgt = Vector((pos[0] + jit, 0.0, P['AIM_HEIGHT']))
            elif kind == 'N':
                tgt = Vector((pos[0] + jit, D, P['AIM_HEIGHT']))
            elif kind == 'W':
                tgt = Vector((0.0, pos[1] + jit, P['AIM_HEIGHT']))
            elif kind == 'E':
                tgt = Vector((W, pos[1] + jit, P['AIM_HEIGHT']))
            else:
                tilt = math.radians(random.uniform(12, 42))
                az = random.choice([0, 90, 180, 270]) + random.uniform(-25, 25)
                az = math.radians(az)
                tgt = base + Vector((math.sin(tilt) * math.cos(az), math.sin(tilt) * math.sin(az), -math.cos(tilt)))
            d = (tgt - (base - Vector((0, 0, 0.2)))).normalized()
            big = random.random() < 0.3
            on = random.random() < (0.88 if kind != 'I' else 0.45)
            tip = track_head(body, dark, lon, loff, base, d, big=big, on=on)
            if on:
                LIGHT_SPECS.append((tip, d, 230.0 if kind != 'I' else 140.0, 56 if not big else 44))
            a += spacing * random.uniform(0.85, 1.15)


# --------------------------------------------------------------------------
# Spiral supply duct with diffuser boxes (along the south wall)
# --------------------------------------------------------------------------

def build_duct():
    W = P['GAL_W']
    c = coll('Gallery/HVAC')
    duct = MB('Spiral_Duct', c, smooth=True)
    seams = MB('Spiral_Duct_Seams', c, smooth=True)
    boxes = MB('Diffuser_Boxes', c)
    grille = MB('Diffuser_Grilles', c, 'Clay_Mid')
    R, Y, Z = P['DUCT_R'], P['DUCT_Y'], P['DUCT_Z']
    x0, x1 = 0.70, W - 0.45
    duct.cyl((x0, Y, Z), (x1, Y, Z), R, seg=40)
    x = x0 + 0.2
    while x < x1 - 0.1:                       # helical lock seams read as rings
        seams.cyl((x, Y, Z), (x + 0.025, Y, Z), R + 0.009, seg=40)
        x += 0.32
    # west end: terminal box turning into the corner (photo IMG_5526)
    boxes.box(0.20, Y - 0.38, Z - 0.30, 0.72, Y + 0.38, Z + 0.32)
    for k in range(7):
        zz = Z - 0.24 + k * 0.075
        grille.box(0.19, Y - 0.32, zz, 0.20, Y + 0.32, zz + 0.02)
    # hangers: straps to the deck every 3 m
    x = x0 + 0.6
    while x < x1:
        for s in (-1, 1):
            duct.cyl((x, Y + s * (R + 0.01), Z), (x, Y + s * (R + 0.01), P['DECK_Z']), 0.007, seg=6)
        duct.cyl((x, Y - R - 0.05, Z - R - 0.02), (x, Y + R + 0.05, Z - R - 0.02), 0.012, seg=6)
        x += 3.0
    # side-mounted supply boxes facing into the room
    for xc in (3.0, 7.4, 13.6, 18.6):
        bx0, bx1 = xc - 0.33, xc + 0.33
        by0, by1 = Y + 0.12, Y + 0.72
        bz0, bz1 = Z - 0.05, Z + 0.42
        boxes.box(bx0, by0, bz0, bx1, by1, bz1)
        for k in range(8):
            zz = bz0 + 0.05 + k * 0.045
            grille.box(bx0 + 0.04, by1, zz, bx1 - 0.04, by1 + 0.012, zz + 0.022)
        grille.box(bx0 + 0.03, by1, bz0 + 0.03, bx0 + 0.05, by1 + 0.014, bz1 - 0.03)
        grille.box(bx1 - 0.05, by1, bz0 + 0.03, bx1 - 0.03, by1 + 0.014, bz1 - 0.03)


# --------------------------------------------------------------------------
# Movable partition, reception counter, wall-mounted fixtures
# --------------------------------------------------------------------------

def build_partition():
    c = coll('Gallery/Partitions')
    pan = MB('Movable_Wall_Panels', c)
    feet = MB('Movable_Wall_Feet', c, 'Clay_Mid', smooth=True)
    px, pw, ph, t = P['PART_X'], P['PANEL_W'], P['PANEL_H'], 0.10
    zb = 0.05
    y = 0.03
    for i in range(P['PART_PANELS']):
        pan.box(px - t / 2, y, zb, px + t / 2, y + pw - 0.004, zb + ph)
        for yy in (y + 0.08, y + pw - 0.08):
            feet.cyl((px, yy, 0), (px, yy, zb), 0.02, seg=10)
        y += pw
    yr = y - t
    pan.box(px + t / 2, yr, zb, px + t / 2 + pw, yr + t, zb + ph)            # return panel
    for xx in (px + t / 2 + 0.08, px + t / 2 + pw - 0.08):
        feet.cyl((xx, yr + t / 2, 0), (xx, yr + t / 2, zb), 0.02, seg=10)


def build_fixtures():
    D, W = P['GAL_D'], P['GAL_W']
    c = coll('Gallery/Fixtures')
    # Reception counter: L-shape, butcher-block top at ~1.0 m
    top = MB('Reception_Counter_Top', c)
    cab = MB('Reception_Counter_Base', c)
    zt = 0.98
    top.box(16.40, 0.0, zt, 17.70, 0.66, zt + 0.04)
    top.box(17.70, 0.0, zt, 18.40, 2.32, zt + 0.04)
    cab.box(16.40, 0.0, 0.0, 16.43, 0.66, zt)                                 # end support
    cab.box(17.72, 0.66, 0.0, 17.75, 2.30, zt)                                # back panel
    cab.box(17.72, 2.27, 0.0, 18.36, 2.30, zt)                                # end panel
    cab.box(18.33, 0.66, 0.0, 18.36, 2.30, 0.06)                              # toe kick
    for zs in (0.06, 0.37, 0.67):
        cab.box(17.75, 0.66, zs, 18.35, 2.27, zs + 0.022)                     # open shelves (east)
    cab.box(17.72, 0.0, 0.0, 18.36, 0.66, zt)                                 # corner cabinet

    tv = MB('TV_Gallery', c)
    scr = MB('TV_Screens', c, 'Screen')
    gx = P['GIRDER_X']
    tv.box(gx - 0.64, D - 0.30 - 0.07, 1.86, gx + 0.64, D - 0.30, 2.60)
    scr.box(gx - 0.62, D - 0.30 - 0.072, 1.88, gx + 0.62, D - 0.30 - 0.069, 2.58)

    pend = MB('Pendant_Dish', c, smooth=True)
    pend.cyl((gx - 0.75, D - 1.0, 3.25), (gx - 0.75, D - 1.0, P['TRACK_Z']), 0.004, seg=6)
    pend.cyl((gx - 0.75, D - 1.0, 3.10), (gx - 0.75, D - 1.0, 3.25), 0.03, seg=10)
    pend.cyl((gx - 0.75, D - 1.0, 3.04), (gx - 0.75, D - 1.0, 3.10), 0.36, seg=32, r2=0.05)

    ex = MB('Exit_Signs', c)
    exf = MB('Exit_Sign_Faces', c, 'Exit_Sign')
    for x in P['EXIT_DOORS']:
        ex.box(x - 0.17, D - 0.06, 2.60, x + 0.17, D, 2.82)
        exf.box(x - 0.12, D - 0.062, 2.66, x + 0.12, D - 0.06, 2.76)
    ye = sum(entry_world_y()) / 2                                            # above the east entry
    ex.box(W - 0.06, ye - 0.17, 2.48, W, ye + 0.17, 2.70)
    exf.box(W - 0.062, ye - 0.12, 2.54, W - 0.06, ye + 0.12, 2.64)

    fa = MB('Fire_Alarm_Strobes', c, 'Clay_Mid')
    for x in P['EXIT_DOORS']:
        fa.box(x + 0.85, D - 0.05, 2.30, x + 1.0, D, 2.48)
        fa.box(x + 1.08, D - 0.05, 2.32, x + 1.20, D, 2.44)
        fa.box(x + 0.6, D - 0.06, 1.05, x + 0.72, D, 1.25)                    # pull station
    cam = MB('Security_Domes', c, 'Clay_Mid', smooth=True)
    for x in P['EXIT_DOORS']:
        cam.box(x - 0.05, D - 0.12, 3.10, x + 0.05, D, 3.14)
        cam.sphere((x, D - 0.08, 3.08), 0.06, seg=16, rings=8)


# --------------------------------------------------------------------------
# Corridor and lobby stub
# --------------------------------------------------------------------------

def build_corridor():
    Ti = P['WALL_INT_T']
    yN = -Ti                       # corridor face of the gallery wall
    yS = yN - P['CORR_W']          # face of the logo wall
    xE = P['CORR_END_X']
    x0, xL, yL = P['CORR_X0'], P['LOGO_WALL_X0'], P['LOBBY_Y0']
    hC = P['CORR_CEIL']
    c = coll('Corridor/Shell')

    walls = MB('Corridor_Walls', c)
    office = (19.42, 0.95, 0.0, 2.13)
    wall(walls, 'x', xL, xE + 0.15, yS - 0.15, yS, 0.0, hC + 0.3, [office])     # logo wall
    walls.box(xE, yS - 0.15, 0, xE + 0.15, yN, hC + 0.3)                        # end wall
    walls.box(xL - 0.15, yL, 0, xL, yS, hC + 0.3)                               # lobby white wall
    walls.box(xL - 0.40, yS, hC - 0.30, xL, yN, hC + 0.3)                        # bulkhead soffit
    walls.box(x0 - 0.15, yL - 0.15, 0, x0, yN, hC + 0.3)                        # lobby stub, cut wall W
    walls.box(x0 - 0.15, yL - 0.15, 0, xL, yL, hC + 0.3)                        # lobby stub, cut wall S
    walls.box(x0 - 0.15, yN, 0, xL + yN, 0.0, hC + 0.3)                         # TV wall, up to the gallery's south wall

    base = MB('Corridor_Rubber_Base', c, 'Clay_Dark')
    bt, bh = 0.006, 0.10
    for s0, s1 in run_segments(x0, xE, [(P['ENTRY_X0'], P['ENTRY_X1'])]):
        base.box(s0, yN - bt, 0, s1, yN, bh)
    for s0, s1 in run_segments(xL, xE, [(office[0] - 0.475, office[0] + 0.475)]):
        base.box(s0, yS, 0, s1, yS + bt, bh)
    base.box(xE - bt, yS, 0, xE, yN, bh)
    base.box(xL - 0.15 - bt, yL, 0, xL - 0.15, yS, bh)

    # Floor: 12" vinyl composition tile
    cf = coll('Corridor/Floor')
    slab = MB('Corridor_Slab', cf)
    slab.box(x0, yS, -0.20, xE, yN, 0.0)
    slab.box(x0, yL, -0.20, xL, yS, 0.0)
    tiles = MB('Corridor_VCT', cf)
    t, g = P['TILE'], 0.0015
    y = yN
    while y > yL + 1e-6:
        x = x0
        while x < xE - 1e-6:
            xa, xb, ya, yb = x, min(x + t, xE), max(y - t, yL), y
            inside = xa < xL - 0.15 or ya >= yS - 1e-6
            if inside:
                xb2 = min(xb, xL - 0.15) if ya < yS - 1e-6 else xb
                ya2 = max(ya, yS) if xa >= xL - 0.15 else ya
                tiles.box(xa + g, ya2 + g, 0.0, xb2 - g, yb - g, 0.003)
            x += t
        y -= t

    # Drop ceiling: 2'x2' lay-in tiles, T-bar grid, recessed downlights
    cc = coll('Corridor/Ceiling')
    grid = MB('Ceiling_TBar_Grid', cc, 'Clay')
    ctile = MB('Ceiling_Tiles', cc)
    trim = MB('Downlight_Trims', cc, smooth=True)
    dl = MB('Downlight_Lenses', cc, 'Downlight')
    spr = MB('Ceiling_Sprinklers', cc, 'Clay_Mid', smooth=True)
    ct = P['CEIL_TILE']

    def in_ceiling(x, y):
        return (x0 <= x <= xE and yS <= y <= yN) or (x0 <= x <= xL - 0.15 and yL <= y <= yS)

    rects = [(x0, xE, yS, yN), (x0, xL - 0.15, yL, yS)]
    for rx0, rx1, ry0, ry1 in rects:          # tiles clipped to each ceiling rectangle
        x = x0
        while x < rx1 - 1e-6:
            y = yN
            while y > ry0 + 1e-6:
                xa, xb = max(x, rx0), min(x + ct, rx1)
                ya, yb = max(y - ct, ry0), min(y, ry1)
                if xb - xa > 0.03 and yb - ya > 0.03:
                    ctile.box(xa + 0.012, ya + 0.012, hC + 0.004, xb - 0.012, yb - 0.012, hC + 0.02)
                y -= ct
            x += ct
        x = x0
        while x <= rx1 + 1e-6:                 # T-bar grid lines + wall angle
            if x >= rx0 - 1e-6:
                grid.box(x - 0.012, ry0, hC, x + 0.012, ry1, hC + 0.035)
            x += ct
        y = yN
        while y >= ry0 - 1e-6:
            if y <= ry1 + 1e-6:
                grid.box(rx0, y - 0.012, hC - 0.001, rx1, y + 0.012, hC + 0.034)    # offset: no z-fight at crossings
            y -= ct
        for xx in (rx0, rx1):
            grid.box(xx - 0.02, ry0, hC - 0.002, xx + 0.02, ry1, hC + 0.02)
        for yy in (ry0, ry1):
            if ry1 == yS and yy == yS:
                continue                       # shared edge with the corridor rectangle: trimmed once
            grid.box(rx0, yy - 0.02, hC - 0.003, rx1, yy + 0.02, hC + 0.019)

    LIGHT_SPECS_CORR.clear()
    lights_xy = [(x, yN - 0.95) for x in [x0 + 0.9 + 1.83 * i for i in range(7)] if x < xE - 0.5]
    lights_xy += [(x, y) for x in (x0 + 1.5, x0 + 3.9) for y in (yS - 1.0, yL + 1.0)]
    for x, y in lights_xy:
        trim.cyl((x, y, hC - 0.006), (x, y, hC + 0.01), 0.115, seg=28)
        dl.cyl((x, y, hC - 0.008), (x, y, hC - 0.006), 0.085, seg=28)
        LIGHT_SPECS_CORR.append((x, y, hC - 0.02))
    for x in [x0 + 1.8 + 3.66 * i for i in range(4)]:
        y = yN - 1.9
        if in_ceiling(x, y):
            spr.cyl((x, y, hC), (x, y, hC - 0.03), 0.035, seg=12, r2=0.012)
    spr.box(xE - 0.10, yN - 0.12, hC - 0.06, xE, yN, hC - 0.02)                    # dome camera mount
    spr.sphere((xE - 0.08, yN - 0.12, hC - 0.07), 0.055, seg=16, rings=8)

    # Gallery entry: hollow-metal frame, single leaf swung 90 deg into the corridor
    cd = coll('Corridor/Doors')
    fr = MB('Entry_Frame', cd, 'Clay_Mid')
    leaf = MB('Entry_Door_Leaf', cd)
    hw = MB('Entry_Door_Hardware', cd, 'Clay_Mid')
    ex0, ex1, eh = P['ENTRY_X0'], P['ENTRY_X1'], P['ENTRY_H']
    jf = 0.05
    for xa in (ex0, ex1 - jf):
        fr.box(xa, -Ti - 0.015, 0, xa + jf, 0.015, eh)
    fr.box(ex0 + jf, -Ti - 0.015, eh - jf, ex1 - jf, 0.015, eh)
    fr.box(ex0 - 0.03, -Ti - 0.016, 0, ex0, -Ti, eh)                            # casing faces
    fr.box(ex1, -Ti - 0.016, 0, ex1 + 0.03, -Ti, eh)
    fr.box(ex0 - 0.03, -Ti - 0.016, eh, ex1 + 0.03, -Ti, eh + 0.03)
    fr.box(ex0, -Ti - 0.03, 0, ex1, 0.03, 0.012)                                 # saddle
    lw, lt = (ex1 - ex0) - 2 * jf - 0.006, 0.045
    hx = ex1 - jf                                                                # hinge jamb (east)
    lx0, lx1 = hx - lt - 0.005, hx - 0.005
    ly0, ly1 = -Ti - 0.02 - lw, -Ti - 0.02
    leaf.box(lx0, ly0, 0.01, lx1, ly1, eh - jf - 0.004)
    hw.box(lx0 - 0.004, ly0, 0.01, lx0, ly1, 0.26)                               # kick plate
    hw.box(lx0 - 0.075, ly0 + 0.06, 0.98, lx0 - 0.045, ly1 - 0.08, 1.04)         # push bar
    hw.box(lx0 - 0.09, ly0 + 0.03, 0.94, lx0, ly0 + 0.16, 1.08)                  # bar end box
    hw.box(lx0 - 0.03, ly0 + 0.05, 0.08, lx0 - 0.015, ly0 + 0.07, eh - 0.12)     # vertical rod
    hw.box(lx0 - 0.07, ly1 - 0.48, eh - 0.16, lx0, ly1 - 0.05, eh - 0.08)        # closer body
    hw.box(lx0 - 0.04, ly1 - 0.05, eh - 0.13, hx + 0.02, ly1 + 0.01, eh - 0.10)   # closer arm
    for zz in (0.25, 1.05, 1.85):
        hw.box(hx - 0.01, -Ti - 0.035, zz, hx + 0.01, -Ti - 0.005, zz + 0.11)   # hinges

    # Office door on the logo wall (closed, with narrow vision lite)
    ofr = MB('Office_Door_Frame', cd, 'Clay_Mid')
    ol = MB('Office_Door_Leaf', cd)
    og = MB('Office_Door_Glass', cd, 'Glass')
    oa, ob = office[0] - office[1] / 2, office[0] + office[1] / 2
    for xa in (oa, ob - jf):
        ofr.box(xa, yS - 0.165, 0, xa + jf, yS + 0.015, office[3])
    ofr.box(oa + jf, yS - 0.165, office[3] - jf, ob - jf, yS + 0.015, office[3])
    ol.box(oa + jf, yS - 0.10, 0.01, ob - jf, yS - 0.055, office[3] - jf)
    og.box(oa + 0.20, yS - 0.054, 1.05, oa + 0.30, yS - 0.052, 1.85)

    # Corridor fixtures
    fx = coll('Corridor/Fixtures')
    tv = MB('TV_Corridor', fx)
    scr = MB('TV_Corridor_Screen', fx, 'Screen')
    tv.box(14.70, yN - 0.07, 1.05, 16.16, yN, 1.90)
    scr.box(14.72, yN - 0.072, 1.07, 16.14, yN - 0.069, 1.88)
    mir = MB('Corridor_Mirror', fx, 'Mirror')
    mir.box(xE - 0.008, yS + 0.45, 0.85, xE, yS + 1.05, 2.05)
    sig = MB('Corridor_Signage_Blanks', fx, 'Clay_Mid')
    sig.box(17.80, yN - 0.012, 1.55, 18.42, yN, 1.82)                            # dedication plaque
    sig.box(18.50, yN - 0.012, 1.58, 18.64, yN, 1.76)                            # room 129 sign
    sig.box(18.30, yN - 0.06, 2.30, 18.44, yN, 2.48)                             # strobe
    sig.box(xL - 0.16, -4.6, 1.05, xL - 0.15, -3.5, 1.95)                     # bulletin board


LIGHT_SPECS_CORR = []


# --------------------------------------------------------------------------
# Context outside the windows
# --------------------------------------------------------------------------

def build_context():
    c = coll('Context')
    D, Te = P['GAL_D'], P['WALL_EXT_T']
    g = MB('Exterior_Ground', c)
    g.box(-25, D + Te, -0.30, 45, 60, -0.15)
    b = MB('Exterior_Building_Across_Plaza', c)
    b.box(-6, 30, -0.15, 28, 44, 12)
    for x in range(-4, 27, 3):
        b.cyl((x + 0.5, 29.4, -0.15), (x + 0.5, 29.4, 8.0), 0.35, seg=16)       # portico columns


# --------------------------------------------------------------------------
# Lights and cameras
# --------------------------------------------------------------------------

def add_spot(name, loc, direction, power, size_deg, col):
    ld = bpy.data.lights.new(name, 'SPOT')
    ld.energy = power
    ld.spot_size = math.radians(size_deg)
    ld.spot_blend = 0.75
    ld.shadow_soft_size = 0.03
    ld.color = (1.0, 0.95, 0.88)
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
    col.objects.link(ob)


def place_corridor():
    """Rotate everything built in the corridor-local frame onto the east side."""
    M = corr_matrix()
    for key, c in COLS.items():
        if key.startswith('Corridor/'):
            for ob in c.objects:
                if ob.type == 'MESH':
                    ob.data.transform(M)
    LIGHT_SPECS_CORR[:] = [cxf(p) for p in LIGHT_SPECS_CORR]


def build_lights():
    c = coll('Lights')
    for i, (p, d, pw, sz) in enumerate(LIGHT_SPECS):
        add_spot(f"Track_Spot_{i:03d}", p, d, pw, sz, c)
    for i, (x, y, z) in enumerate(LIGHT_SPECS_CORR):
        ld = bpy.data.lights.new(f"Corridor_Downlight_{i:02d}", 'AREA')
        ld.shape = 'DISK'
        ld.size = 0.17
        ld.energy = 20
        ld.color = (1.0, 0.96, 0.9)
        ob = bpy.data.objects.new(ld.name, ld)
        ob.location = (x, y, z)
        c.objects.link(ob)

    w = bpy.data.worlds.new('Dusk_Sky')
    bpy.context.scene.world = w
    bg = w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.42, 0.56, 0.82, 1.0)
    bg.inputs['Strength'].default_value = 1.2
    sun_d = bpy.data.lights.new('Sky_Fill_Sun', 'SUN')
    sun_d.energy = 0.6
    sun_d.color = (0.75, 0.82, 1.0)
    sun_d.angle = math.radians(10)
    sun = bpy.data.objects.new('Sky_Fill_Sun', sun_d)
    sun.rotation_euler = (math.radians(65), 0, math.radians(200))
    c.objects.link(sun)


# Camera stations matched to the reference photos (name, location, target, lens mm, portrait?)
CAMERAS = [
    # corridor stations are given in the corridor-local frame and mapped with cxf()
    ('CAM_01_Corridor_Entry_IMG5541',   cxf((17.25, -2.65, 1.55)), cxf((19.75, -0.25, 1.45)), 15, True),
    ('CAM_02_Corridor_Long_IMG5536',    cxf((13.20, -2.60, 1.55)), cxf((20.2, -1.35, 1.25)), 15, True),
    ('CAM_03_Corridor_TVwall_IMG5538',  cxf((13.60, -2.70, 1.60)), cxf((17.6, -0.25, 1.60)), 15, True),
    ('CAM_04_Gallery_WindowWall_IMG5519', (5.2, 3.0, 1.60), (11.5, 12.0, 2.6), 14, False),
    ('CAM_05_Ceiling_Grid_IMG5520',     (7.5, 3.2, 1.60), (12.5, 10.0, 4.6), 13, False),
    ('CAM_06_West_Corner_IMG5527',      (6.6, 4.6, 1.60), (0.6, 11.4, 1.9), 15, False),
    ('CAM_07_South_Wall_East_IMG5522',  (1.6, 2.6, 1.55), (15.0, 0.4, 1.9), 15, False),
    ('CAM_08_Reception_Entry_IMG5532',  (17.6, 5.2, 1.60), (21.0, 2.9, 2.2), 15, True),
    ('CAM_09_Partition_IMG5530',        (14.4, 6.6, 1.55), (16.6, 1.6, 1.8), 16, True),
    ('CAM_10_Ceiling_Corner_IMG5526',   (4.5, 4.0, 1.55), (0.6, 0.8, 4.4), 14, True),
    ('CAM_11_Axon_Cutaway',             (-1.0, -13.5, 30.0), (12.8, 3.0, 0.0), 30, False),
    ('CAM_12_Plan_Ortho',               (13.7, 3.35, 30.0), (13.7, 3.3501, 0.0), 0, False),
]


def build_cameras():
    c = coll('Cameras')
    for name, loc, tgt, lens, portrait in CAMERAS:
        cd = bpy.data.cameras.new(name)
        if lens == 0:                     # orthographic plan
            cd.type = 'ORTHO'
            cd.ortho_scale = 34.0
        else:
            cd.lens = lens
        cd.sensor_width = 36
        cd.clip_start = 0.05
        cd.clip_end = 200
        ob = bpy.data.objects.new(name, cd)
        ob.location = loc
        d = Vector(tgt) - Vector(loc)
        ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        ob['portrait'] = portrait
        c.objects.link(ob)
    bpy.context.scene.camera = bpy.data.objects[CAMERAS[3][0]]


# --------------------------------------------------------------------------

def build():
    reset_scene()
    COLS.clear()
    MATS.clear()
    LIGHT_SPECS.clear()
    setup_materials()
    build_gallery_shell()
    build_gallery_floor()
    build_openings()
    build_ceiling()
    build_track_lighting()
    build_duct()
    build_partition()
    build_fixtures()
    build_corridor()
    build_context()
    finish_all()
    place_corridor()
    build_lights()
    build_cameras()
    return bpy.context.scene


if __name__ == "__main__":
    build()

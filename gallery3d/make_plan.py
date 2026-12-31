"""
Dimensioned floor plan of the model, drawn from the same parameters (P) that
build_gallery.py uses, so the plan always matches what is built.

    python make_plan.py          # writes plan/floor_plan.svg (+ .png/.pdf via render_plan.js)

Plan conventions: cut at about 1.0 m. Items above the cut (duct, track rails,
girder, joists, bulkhead, downlights) are dashed. Dimensions are in metres to
inside faces. "Model north" is the window wall; it is not true north.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402,F401  (makes bmesh importable outside Blender)
from build_gallery import P, CAMERAS  # noqa: E402

S = 52.0                       # pixels per metre
XMIN, XMAX = -2.4, 29.2
YMIN, YMAX = -8.9, 15.0
W_PX, H_PX = (XMAX - XMIN) * S, (YMAX - YMIN) * S

COL = dict(wall='#1d1d1b', assumed='#9a9892', over='#2a64a8', track='#c27510', cam='#c8322a',
           dim='#3c3b38', grid='#e9e7e1', grid5='#d6d3cb', text='#1d1d1b', fix='#5b5a55')

out = []


def X(x): return (x - XMIN) * S
def Y(y): return (YMAX - y) * S


# The corridor block is drawn in its own local frame (the frame build_corridor()
# uses) and rotated onto the east side of the gallery, exactly as the model is.
TF = [False]


def T(x, y):
    if TF[0]:
        return P['GAL_W'] - y, x - P['CORR_SHIFT']
    return x, y


def rect(x0, y0, x1, y1, fill='none', stroke='none', sw=1, dash=None, extra=''):
    x0, y0 = T(x0, y0); x1, y1 = T(x1, y1)
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
    d = f' stroke-dasharray="{dash}"' if dash else ''
    out.append(f'<rect x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{(x1-x0)*S:.1f}" height="{(y1-y0)*S:.1f}" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d} {extra}/>')


def line(x0, y0, x1, y1, stroke, sw=1, dash=None, extra=''):
    x0, y0 = T(x0, y0); x1, y1 = T(x1, y1)
    d = f' stroke-dasharray="{dash}"' if dash else ''
    out.append(f'<line x1="{X(x0):.1f}" y1="{Y(y0):.1f}" x2="{X(x1):.1f}" y2="{Y(y1):.1f}" '
               f'stroke="{stroke}" stroke-width="{sw}"{d} {extra}/>')


def text(x, y, s, size=12, anchor='middle', fill=None, weight=400, rot=0, px=False):
    fill = fill or COL['text']
    tx, ty = (x, y) if px else (X(x), Y(y))
    r = f' transform="rotate({rot} {tx:.1f} {ty:.1f})"' if rot else ''
    s = s.replace('&', '&amp;').replace('<', '&lt;')
    out.append(f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="{size}" text-anchor="{anchor}" '
               f'fill="{fill}" font-weight="{weight}"{r}>{s}</text>')


def arc(cx, cy, r, a0, a1, stroke, sw=1, dash='5 4'):
    """quarter-style arc in model coords, angles in degrees (CCW from +X)."""
    if TF[0]:
        cx, cy = T(cx, cy); a0 += 90; a1 += 90
    p0 = (X(cx + r * math.cos(math.radians(a0))), Y(cy + r * math.sin(math.radians(a0))))
    p1 = (X(cx + r * math.cos(math.radians(a1))), Y(cy + r * math.sin(math.radians(a1))))
    sweep = 0 if a1 > a0 else 1           # SVG y is flipped
    out.append(f'<path d="M{p0[0]:.1f},{p0[1]:.1f} A{r*S:.1f},{r*S:.1f} 0 0 {sweep} {p1[0]:.1f},{p1[1]:.1f}" '
               f'fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-dasharray="{dash}"/>')


def segs(a0, a1, gaps):
    res, cur = [], a0
    for g0, g1 in sorted(gaps):
        if g0 > cur:
            res.append((cur, g0))
        cur = max(cur, g1)
    if cur < a1:
        res.append((cur, a1))
    return res


def dim_h(x0, x1, y, label=None, ext_from=None, size=11):
    """horizontal dimension line at y; ext_from = y the extension lines start at."""
    c = COL['dim']
    if ext_from is not None:
        for xx in (x0, x1):
            line(xx, ext_from, xx, y + (0.12 if y > ext_from else -0.12), c, 0.6)
    line(x0, y, x1, y, c, 0.8)
    for xx in (x0, x1):
        out.append(f'<line x1="{X(xx)-4:.1f}" y1="{Y(y)+4:.1f}" x2="{X(xx)+4:.1f}" y2="{Y(y)-4:.1f}" stroke="{c}" stroke-width="1.3"/>')
    lab = label if label is not None else f'{abs(x1-x0):.2f}'
    text((x0 + x1) / 2, y + 0.09, lab, size, fill=c)


def dim_v(y0, y1, x, label=None, ext_from=None, size=11):
    c = COL['dim']
    if ext_from is not None:
        for yy in (y0, y1):
            line(ext_from, yy, x + (0.12 if x > ext_from else -0.12), yy, c, 0.6)
    line(x, y0, x, y1, c, 0.8)
    for yy in (y0, y1):
        out.append(f'<line x1="{X(x)-4:.1f}" y1="{Y(yy)+4:.1f}" x2="{X(x)+4:.1f}" y2="{Y(yy)-4:.1f}" stroke="{c}" stroke-width="1.3"/>')
    lab = label if label is not None else f'{abs(y1-y0):.2f}'
    tx, ty = X(x) - 5, Y((y0 + y1) / 2)
    text(tx, ty, lab, size, fill=c, rot=-90, px=True)


def build_svg():
    W, D, Ti, Te = P['GAL_W'], P['GAL_D'], P['WALL_INT_T'], P['WALL_EXT_T']
    gx = P['GIRDER_X']
    ex0, ex1 = P['ENTRY_X0'], P['ENTRY_X1']                 # corridor-local
    ey0, ey1 = ex0 - P['CORR_SHIFT'], ex1 - P['CORR_SHIFT']   # world, on the east wall
    cxw = lambda x, y: T(x, y) if TF[0] else (P['GAL_W'] - y, x - P['CORR_SHIFT'])  # local -> world
    yN = -Ti
    yS = yN - P['CORR_W']
    xE, x0c, xL, yL = P['CORR_END_X'], P['CORR_X0'], P['LOGO_WALL_X0'], P['LOBBY_Y0']
    office_c, office_w = 19.42, 0.95

    # ---- 1 m reference grid -------------------------------------------------
    for gxl in range(-2, 30):
        line(gxl, YMIN + 0.5, gxl, YMAX - 0.9, COL['grid5'] if gxl % 5 == 0 else COL['grid'], 0.8)
        if gxl % 1 == 0 and -1 <= gxl <= 28:
            text(gxl, YMAX - 0.45, f'{gxl}', 10, fill='#8d8a82')
    for gyl in range(-7, 14):
        line(XMIN + 0.6, gyl, XMAX - 0.3, gyl, COL['grid5'] if gyl % 5 == 0 else COL['grid'], 0.8)
        text(XMIN + 0.42, gyl - 0.06, f'{gyl}', 10, anchor='end', fill='#8d8a82')
    text(XMIN + 0.15, YMAX - 0.45, 'X / Y (m)', 10, anchor='start', fill='#8d8a82')

    # ---- floor fills ----------------------------------------------------------
    rect(0, 0, W, D, fill='#fbf7ee')                                     # maple
    TF[0] = True
    rect(x0c, yS, xE, yN, fill='#f3f3f1')                                # VCT corridor
    rect(x0c, yL, xL - 0.15, yS, fill='#f3f3f1')
    TF[0] = False
    rect(W, ey0, W + Ti, ey1, fill='#fbf7ee')                           # threshold

    # ---- overhead (dashed): joists, girder, duct, tracks, bulkhead, downlights
    y = P['JOIST_SPACING'] / 2
    while y < D:
        line(0, y, W, y, '#c9d7ea', 0.8, '2 6')
        y += P['JOIST_SPACING']
    rect(gx - 0.15, 0, gx + 0.15, D, stroke=COL['over'], sw=0.9, dash='10 4 2 4')
    R, DY = P['DUCT_R'], P['DUCT_Y']
    rect(0.70, DY - R, W - 0.45, DY + R, stroke=COL['over'], sw=1.2, dash='7 4')
    rect(0.20, DY - 0.38, 0.72, DY + 0.38, stroke=COL['over'], sw=1.2, dash='7 4')
    for xc in (3.0, 7.4, 13.6, 18.6):
        rect(xc - 0.33, DY + 0.12, xc + 0.33, DY + 0.72, stroke=COL['over'], sw=1.2, dash='7 4')
    xw, xe_ = P['TRACK_PERIM_X'], W - P['TRACK_PERIM_X']
    ys_, yn_ = P['TRACK_PERIM_S'], D - P['TRACK_PERIM_N']
    tracks = [(xw, ys_, xe_, ys_), (xw, yn_, xe_, yn_), (xw, ys_, xw, yn_), (xe_, ys_, xe_, yn_),
              (xw, 4.9, xe_, 4.9), (xw, 7.7, xe_, 7.7), (5.4, ys_, 5.4, yn_), (gx, ys_, gx, yn_),
              (15.6, ys_, 15.6, yn_), (5.4, 6.3, 15.6, 6.3)]
    for t in tracks:
        line(*t, COL['track'], 1.6, '1 3', extra='stroke-linecap="round"')
    TF[0] = True
    rect(xL - 0.40, yS, xL, yN, stroke=COL['over'], sw=1, dash='7 4')         # bulkhead
    TF[0] = False
    lights = [(x0c + 0.9 + 1.83 * i, yN - 0.95) for i in range(7) if x0c + 0.9 + 1.83 * i < xE - 0.5]
    lights += [(x, y) for x in (x0c + 1.5, x0c + 3.9) for y in (yS - 1.0, yL + 1.0)]
    lights = [cxw(*q) for q in lights]
    for lx, ly in lights:
        out.append(f'<circle cx="{X(lx):.1f}" cy="{Y(ly):.1f}" r="{0.115*S:.1f}" fill="none" stroke="{COL["over"]}" stroke-dasharray="3 2"/>')
    out.append(f'<circle cx="{X(gx-0.75):.1f}" cy="{Y(D-1.0):.1f}" r="{0.36*S:.1f}" fill="none" stroke="{COL["over"]}" stroke-dasharray="5 3"/>')

    # ---- walls (cut) ----------------------------------------------------------
    wf = COL['wall']
    rect(-Ti, -Ti, W + Ti, 0, fill=wf)                                   # south wall, solid
    north_gaps = [(x - P['WIN_W'] / 2, x + P['WIN_W'] / 2) for x in P['WINDOWS']]
    north_gaps += [(x - P['DOOR_W'] / 2, x + P['DOOR_W'] / 2) for x in P['EXIT_DOORS']]
    for a, b in segs(-Ti, W + Ti, north_gaps):
        rect(a, D, b, D + Te, fill=wf)
    rect(-Ti, -Ti, 0, D + Te, fill=wf)
    for a, b in segs(-Ti, D + Te, [(ey0, ey1)]):                         # east wall, entry E
        rect(W, a, W + Ti, b, fill=wf)
    for p in ((gx - 0.3, D - 0.3, gx + 0.3, D), (gx - 0.3, 0, gx + 0.3, 0.3), (W - 0.45, D - 0.4, W, D)):
        rect(*p, fill=wf)
    # windows: jamb lines, frame/glass lines, interior stool
    for x in P['WINDOWS']:
        a, b = x - P['WIN_W'] / 2, x + P['WIN_W'] / 2
        rect(a, D, b, D + Te, fill='#ffffff', stroke=wf, sw=0.8)
        line(a, D + 0.19, b, D + 0.19, wf, 0.8); line(a, D + 0.25, b, D + 0.25, wf, 0.8)
        line(a, D + 0.22, b, D + 0.22, '#6aa0d8', 1.4)
        rect(a - 0.07, D - 0.05, b + 0.07, D, fill='#ffffff', stroke=wf, sw=0.7)
    # exit doors: frame, leaf drawn open 90 deg outward (hinge side assumed east)
    for x in P['EXIT_DOORS']:
        a, b = x - P['DOOR_W'] / 2, x + P['DOOR_W'] / 2
        rect(a, D, a + 0.05, D + Te, fill=wf); rect(b - 0.05, D, b, D + Te, fill=wf)
        hx, hy, lw = b - 0.05, D + Te, P['DOOR_W'] - 0.1
        rect(hx - 0.045, hy, hx, hy + lw, fill='#ffffff', stroke=wf, sw=1)
        arc(hx, hy, lw, 180, 90, wf, 0.8)
    # corridor walls (local frame, rotated onto the east side)
    TF[0] = True
    for a, b in segs(xL, xE + 0.15, [(office_c - office_w / 2, office_c + office_w / 2)]):
        rect(a, yS - 0.15, b, yS, fill=wf)
    rect(xE, yS - 0.15, xE + 0.15, yN, fill=wf)
    rect(xL - 0.15, yL, xL, yS, fill=wf)
    hatch = 'url(#hatch)'
    rect(x0c - 0.15, yL - 0.15, x0c, yN, fill=hatch, stroke=COL['assumed'], sw=0.8)
    rect(x0c - 0.15, yL - 0.15, xL, yL, fill=hatch, stroke=COL['assumed'], sw=0.8)
    rect(x0c - 0.15, yN, xL + yN, 0.0, fill=wf)                            # TV wall, south of gallery corner
    # entry door: frame + leaf open 90 deg into corridor, hinge on east jamb
    rect(ex0, -Ti - 0.015, ex0 + 0.05, 0.015, fill=wf); rect(ex1 - 0.05, -Ti - 0.015, ex1, 0.015, fill=wf)
    lw = (ex1 - ex0) - 0.106
    hx = ex1 - 0.05
    rect(hx - 0.05, -Ti - 0.02 - lw, hx - 0.005, -Ti - 0.02, fill='#ffffff', stroke=wf, sw=1.2)
    arc(hx, -Ti, lw, 180, 270, wf, 0.9)
    # office door (closed in model; swing shown into office, assumed)
    oa, ob = office_c - office_w / 2, office_c + office_w / 2
    rect(oa, yS - 0.15, oa + 0.05, yS, fill=wf); rect(ob - 0.05, yS - 0.15, ob, yS, fill=wf)
    line(ob - 0.05, yS - 0.15, ob - 0.05, yS - 0.15 - (office_w - 0.1), wf, 1)
    arc(ob - 0.05, yS - 0.15, office_w - 0.1, 270, 180, wf, 0.8)
    rect(14.70, yN - 0.07, 16.16, yN, fill='#333')                         # TV corridor
    rect(xE - 0.02, yS + 0.45, xE, yS + 1.05, fill='#7fb3dd')              # mirror
    rect(17.80, yN - 0.04, 18.42, yN, fill='#8d8a82')                      # plaque
    rect(xL - 0.19, -4.6, xL - 0.15, -3.5, fill='#8d8a82')                 # bulletin board
    TF[0] = False

    # ---- fixtures --------------------------------------------------------------
    f = COL['fix']
    px, pw = P['PART_X'], P['PANEL_W']
    yy = 0.03
    for i in range(P['PART_PANELS']):
        rect(px - 0.05, yy, px + 0.05, yy + pw - 0.004, fill='#d9d6cf', stroke=f, sw=0.9)
        yy += pw
    rect(px + 0.05, yy - 0.10, px + 0.05 + pw, yy, fill='#d9d6cf', stroke=f, sw=0.9)
    desk = [(16.40, 0), (18.40, 0), (18.40, 2.32), (17.70, 2.32), (17.70, 0.66), (16.40, 0.66)]
    pts = ' '.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in desk)
    out.append(f'<polygon points="{pts}" fill="#efe2c7" stroke="{f}" stroke-width="1"/>')
    for k in range(1, 4):                                                   # shelf hint (open east)
        line(18.36, 0.66 + k * 0.4, 18.2, 0.66 + k * 0.4, f, 0.6)
    rect(gx - 0.64, D - 0.37, gx + 0.64, D - 0.30, fill='#333')           # TV gallery
    for bx, by in [(1.1, 5.2), (6.0, 6.2), (9.4, 3.0), (11.5, 8.6), (14.2, 6.0), (6.6, 9.8), (17.4, 7.6)]:
        rect(bx - 0.11, by - 0.07, bx + 0.11, by + 0.07, fill='#ffffff', stroke=f, sw=0.8)

    # ---- camera stations -------------------------------------------------------
    for name, loc, tgt, lens, portrait in CAMERAS:
        if lens == 0 or 'Axon' in name:
            continue
        n = name[4:6]
        cx, cy = loc[0], loc[1]
        dx, dy = tgt[0] - cx, tgt[1] - cy
        L = math.hypot(dx, dy) or 1
        dx, dy = dx / L, dy / L
        half = math.radians(32)
        for s in (-1, 1):
            ca, sa = math.cos(s * half), math.sin(s * half)
            vx, vy = dx * ca - dy * sa, dx * sa + dy * ca
            line(cx, cy, cx + vx * 1.3, cy + vy * 1.3, COL['cam'], 0.9, '3 2')
        line(cx, cy, cx + dx * 1.0, cy + dy * 1.0, COL['cam'], 1.5)
        out.append(f'<circle cx="{X(cx):.1f}" cy="{Y(cy):.1f}" r="10" fill="{COL["cam"]}"/>')
        text(X(cx), Y(cy) + 4, n, 10, fill='#fff', weight=700, px=True)

    # ---- opening tags ----------------------------------------------------------
    for i, x in enumerate(P['WINDOWS'], 1):
        text(x, D + Te + 0.72, f'W{i}', 11, weight=700)
    for i, x in enumerate(P['EXIT_DOORS'], 1):
        text(x + 0.9, D + Te + 0.72, f'D{i}', 11, weight=700)
    text(20.62, ey0 + 0.62, 'E', 11, weight=700)
    ox, oy = cxw(office_c, yS)
    text(ox + 1.25, oy - 0.08, 'OD', 11, weight=700)

    # ---- room labels -----------------------------------------------------------
    text(8.0, 9.25, 'GALLERY 129', 20, weight=700)
    text(8.0, 8.8, 'maple strip floor, 21.00 × 12.00 m', 12, fill=COL['fix'])
    text(18.5, 3.05, 'RECEPTION', 13, weight=700)
    text(17.1, 0.33, 'desk, top 1.00 m', 9.5, fill=COL['fix'])
    text(18.62, 2.0, 'shelves', 9.5, fill=COL['fix'], rot=-90)
    text(15.72, 2.65, 'partition 3 × 1.22', 9.5, fill=COL['fix'], rot=-90)
    cw0, cw1 = W + Ti, W + Ti + P['CORR_W']                              # corridor, world X
    yEnd = xE - P['CORR_SHIFT']                                          # end wall face, world Y
    xLob = W - yL                                                        # lobby east (cut) face
    yLob = x0c - P['CORR_SHIFT']                                         # lobby south (cut) face
    yLN = xL - 0.15 - P['CORR_SHIFT']                                    # lobby north wall, south face
    cm = (cw0 + cw1) / 2
    text(cm + 0.12, 2.2, 'CORRIDOR', 13, weight=700)
    text(cm + 0.12, 1.86, 'blue walls', 9.5, fill=COL['fix'])
    text(cm + 0.12, 1.6, 'VCT floor', 9.5, fill=COL['fix'])
    text(cm - 0.5, 0.45, 'ceiling 2.74', 9.5, fill=COL['fix'])
    text((cw1 + xLob) / 2 - 0.4, -2.5, 'LOBBY / MAIN HALL', 12, weight=700)
    text((cw1 + xLob) / 2 - 0.4, -2.9, 'extent per your markup', 10, fill=COL['assumed'])
    text(26.3, 2.2, 'OFFICE', 11, weight=700, fill=COL['assumed'])
    text(26.3, 1.82, '(not modelled)', 10, fill=COL['assumed'])
    text(W + Ti + 0.42, -0.78, 'TV', 9.5, fill=COL['fix'], rot=-90)
    text(W + Ti + 0.42, 1.92, 'plaque', 9, fill=COL['fix'], rot=-90)
    text(cw1 - 0.75, yEnd + 0.38, 'mirror', 9, fill=COL['fix'])
    text(cw1 - 0.55, -0.72, 'bulkhead', 9, fill=COL['over'])
    text(25.05, -0.55, 'bulletin', 9, fill=COL['fix'])
    text(gx - 0.75, D - 1.55, 'pendant', 9, fill=COL['over'])

    # ---- dimensions -------------------------------------------------------------
    # overall
    dim_h(0, W, D + Te + 1.45, f'{W:.2f} inside', ext_from=D + Te)
    dim_v(0, D, -1.35, f'{D:.2f} inside', ext_from=-Ti)
    # window wall chain of centres
    stops = sorted([0.0] + P['WINDOWS'] + P['EXIT_DOORS'] + [gx, W])
    for a, b in zip(stops[:-1], stops[1:]):
        dim_h(a, b, D + Te + 1.05, f'{b-a:.2f}', size=10)
    text(-0.15, D + Te + 1.14, 'centres →', 9.5, anchor='end', fill=COL['dim'])
    # tracks
    dim_h(0, xw, 9.6, None, size=9.5)
    dim_v(yn_, D, 2.6, None, size=9.5)
    dim_v(0, ys_, 3.75, None, size=9.5)
    dim_v(0, DY, 0.4, None, size=9.5)
    # partition position from west wall, desk
    dim_h(0, px, 4.25, f'{px:.2f} to partition CL', size=10)
    dim_v(0, yy, 14.85, f'{yy:.2f}', size=9.5)
    # entry E on the east wall, corridor and lobby
    dim_v(0, ey0, 20.15, None, ext_from=W, size=10)
    dim_v(ey0, ey1, 20.15, None, ext_from=W, size=10)
    dim_v(0, yEnd, 19.45, f'{yEnd:.2f} to end wall', ext_from=W, size=9.5)
    dim_h(cw0, cw1, yEnd + 0.95, f'{P["CORR_W"]:.2f}', ext_from=yEnd + 0.15)
    dim_h(cw0, cw1, yLob - 0.8, None, ext_from=yLob - 0.15, size=10)
    dim_h(cw1, xLob, yLob - 0.8, None, ext_from=yLob - 0.15, size=10)
    dim_h(cw0, xLob, yLob - 1.55, None, ext_from=yLob - 0.15)
    dim_v(yLob, yLN, xLob + 0.85, None, ext_from=xLob + 0.15)
    dim_v(yLN, 0, xLob + 0.85, '', ext_from=xLob, size=9)
    dim_v(D, D + Te, 21.95, '0.35', size=9)

    # ---- legend / title block -----------------------------------------------------
    bx0, by0 = X(-1.9), Y(-0.85)
    bw, bh = X(8.2) - bx0, Y(-8.6) - by0
    out.append(f'<rect x="{bx0:.1f}" y="{by0:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="#ffffff" stroke="#bdbab2"/>')
    tx = bx0 + 14
    ty = by0 + 26
    text(tx, ty, 'Rebecca Randall Bryan Art Gallery', 16, anchor='start', weight=700, px=True)
    text(tx, ty + 19, 'Floor plan of 3D model, pass 2: entry on east wall', 12.5, anchor='start', px=True)
    notes = ['Dimensions in metres, to inside faces. Grid = 1 m.',
             'Cut at ~1.0 m. Items above the cut are dashed.',
             'Model north = window wall (not true north).',
             'Drawn from build_gallery.py parameters (P).',
             'Mark changes on this sheet and reference tags',
             '(W1–W6, D1–D2, E, OD) or grid X / Y values.']
    for i, s in enumerate(notes):
        text(tx, ty + 42 + i * 15, s, 10.5, anchor='start', fill=COL['fix'], px=True)
    ly = ty + 142
    items = [('wall', 'Wall, cut'), ('assumed', 'Wall, assumed / outside photos'), ('win', 'Window (glass line)'),
             ('door', 'Door leaf + swing'), ('over', 'Overhead: duct, girder, bulkhead, lights'),
             ('track', 'Track lighting rail @ 4.02 m'), ('joist', 'Bar joist @ 4.45 m (1.50 o.c.)'),
             ('cam', 'Camera station → photo IMG (see list)')]
    for i, (k, lab) in enumerate(items):
        yy0 = ly + i * 17
        sx = tx
        if k == 'wall':
            out.append(f'<rect x="{sx}" y="{yy0-8}" width="26" height="9" fill="{COL["wall"]}"/>')
        elif k == 'assumed':
            out.append(f'<rect x="{sx}" y="{yy0-8}" width="26" height="9" fill="url(#hatch)" stroke="{COL["assumed"]}"/>')
        elif k == 'win':
            out.append(f'<line x1="{sx}" y1="{yy0-4}" x2="{sx+26}" y2="{yy0-4}" stroke="#6aa0d8" stroke-width="2"/>')
        elif k == 'door':
            out.append(f'<path d="M{sx},{yy0} L{sx},{yy0-12} M{sx},{yy0-12} A12,12 0 0 1 {sx+12},{yy0}" fill="none" stroke="{COL["wall"]}" stroke-dasharray="3 2"/>')
        elif k == 'over':
            out.append(f'<rect x="{sx}" y="{yy0-8}" width="26" height="9" fill="none" stroke="{COL["over"]}" stroke-dasharray="5 3"/>')
        elif k == 'track':
            out.append(f'<line x1="{sx}" y1="{yy0-4}" x2="{sx+26}" y2="{yy0-4}" stroke="{COL["track"]}" stroke-width="2" stroke-dasharray="1 3" stroke-linecap="round"/>')
        elif k == 'joist':
            out.append(f'<line x1="{sx}" y1="{yy0-4}" x2="{sx+26}" y2="{yy0-4}" stroke="#9fb7d8" stroke-dasharray="2 5"/>')
        elif k == 'cam':
            out.append(f'<circle cx="{sx+8}" cy="{yy0-4}" r="7" fill="{COL["cam"]}"/>')
        text(sx + 36, yy0, lab, 10.5, anchor='start', px=True)
    cy0 = ly + len(items) * 17 + 10
    text(tx, cy0, 'Camera stations', 11, anchor='start', weight=700, px=True)
    cams = [(c[0][4:6], c[0].split('_IMG')[-1] if 'IMG' in c[0] else '') for c in CAMERAS if 'IMG' in c[0]]
    for i, (n, img) in enumerate(cams):
        col, row = i // 5, i % 5
        text(tx + col * 120, cy0 + 16 + row * 14, f'{n} → IMG_{img}', 10, anchor='start', fill=COL['fix'], px=True)
    # scale bar + north arrow
    sbx, sby = bx0 + bw - 14 - 5 * S, by0 + bh - 18
    for i in range(5):
        out.append(f'<rect x="{sbx + i*S:.1f}" y="{sby-6:.1f}" width="{S:.1f}" height="6" fill="{"#1d1d1b" if i % 2 == 0 else "#fff"}" stroke="#1d1d1b" stroke-width="0.8"/>')
    for i in (0, 1, 5):
        text(sbx + i * S, sby + 12, f'{i} m', 9.5, px=True)
    nx, ny = bx0 + bw - 34, by0 + 40
    out.append(f'<path d="M{nx},{ny-22} L{nx+9},{ny+8} L{nx},{ny+2} L{nx-9},{ny+8} Z" fill="#1d1d1b"/>')
    text(nx, ny + 22, 'N (model)', 9.5, px=True)

    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_PX:.0f}" height="{H_PX:.0f}" '
            f'viewBox="0 0 {W_PX:.0f} {H_PX:.0f}" font-family="Helvetica, Arial, sans-serif">'
            '<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<line x1="0" y1="0" x2="0" y2="6" stroke="#9a9892" stroke-width="1.4"/></pattern></defs>'
            f'<rect width="100%" height="100%" fill="#ffffff"/>')
    return head + '\n'.join(out) + '</svg>'


if __name__ == '__main__':
    d = os.path.join(HERE, 'plan')
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'floor_plan.svg'), 'w') as fh:
        fh.write(build_svg())
    print('wrote', os.path.join(d, 'floor_plan.svg'), f'{W_PX:.0f}x{H_PX:.0f}px')

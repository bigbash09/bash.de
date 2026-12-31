"""
Procedural PBR texture library for the gallery model.

Every map is generated here with numpy + Pillow (no photos, no external
generators), so the set is reproducible and free of licence questions.

    python textures.py            # writes textures/<Material>_<map>.<ext>
    python textures.py --force    # regenerate everything

Maps per material (where they apply):
    _BaseColor.jpg   sRGB albedo
    _Normal.png      tangent-space normal, OpenGL convention (+Y up) = Blender and Unity
    _Roughness.jpg   linear roughness
    _Metallic.png    linear metallic (only when not constant)
    _MaskMap / _MetallicSmoothness.png   Unity packed: R = metallic, A = smoothness
    _Emission.jpg    sRGB emission colour
Decals keep their alpha in _BaseColor.png.

Each texture covers TEX_SIZE[name] metres of real surface. The Blender model
uses world-scale UVs in which 1.0 = one texture tile, so the tiling in Unity
stays at 1 x 1.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'textures')

FONT_DIR = '/usr/share/fonts'
FONTS = dict(
    sans_bold='/usr/share/fonts/opentype/inter/Inter-Bold.otf',
    sans_semi='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',
    sans='/usr/share/fonts/opentype/inter/Inter-Regular.otf',
    serif_bi='/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf',
)

# metres of real surface covered by one texture tile
TEX_SIZE = {}


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def rng(seed):
    return np.random.default_rng(seed)


def noise(n, beta=2.0, seed=0, aniso=(1.0, 1.0), lo=0.0, m=None):
    """Tileable 1/f^beta noise, zero mean, unit std. aniso stretches features:
    aniso=(8, 1) gives streaks running along U (image X).  m = rows if not square."""
    m = m or n
    r = rng(seed)
    w = r.standard_normal((m, n))
    F = np.fft.fft2(w)
    fy = np.fft.fftfreq(m)[:, None] * aniso[1]
    fx = np.fft.fftfreq(n)[None, :] * aniso[0]
    f = np.sqrt(fx ** 2 + fy ** 2)
    f[0, 0] = 1.0
    F = F / f ** beta
    if lo:
        F[f < lo] = 0
    F[0, 0] = 0
    a = np.real(np.fft.ifft2(F))
    return (a - a.mean()) / (a.std() + 1e-9)


def blur_wrap(a, sigma):
    """Gaussian blur with wrap-around (FFT)."""
    m, n = a.shape
    fy = np.fft.fftfreq(m)[:, None]
    fx = np.fft.fftfreq(n)[None, :]
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g))


def normal_from_height(h, strength):
    """h in metres-ish units; strength scales slope. OpenGL (+Y up) encoding."""
    du = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dv = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5     # image rows run downwards
    nx, ny = -du * strength, -dv * strength
    nz = np.ones_like(h)
    L = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    n = np.stack([nx / L, ny / L, nz / L], -1)
    return ((n * 0.5 + 0.5) * 255 + 0.5).clip(0, 255).astype(np.uint8)


def srgb(c):
    """hex or 0-255 tuple -> float array 0..1 (sRGB)"""
    if isinstance(c, str):
        c = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    return np.array(c, dtype=np.float64) / 255.0


def to8(a):
    return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)


def save(name, kind, arr, ext=None, mode=None):
    os.makedirs(OUT, exist_ok=True)
    ext = ext or ('png' if kind in ('Normal', 'MetallicSmoothness', 'Metallic') else 'jpg')
    path = os.path.join(OUT, f'{name}_{kind}.{ext}')
    if arr.dtype != np.uint8:
        arr = to8(arr)
    im = Image.fromarray(arr, mode) if mode else Image.fromarray(arr)
    if ext == 'jpg':
        im.save(path, quality=93, subsampling=0)
    else:
        im.save(path, optimize=True)
    return path


def save_set(name, size_m, albedo, rough, height=None, nstrength=1.0, metal=None, normal=None,
             emission=None, ms_res=1024):
    """Write the standard map set. albedo: HxWx3 (or 4 for alpha) float sRGB 0..1."""
    TEX_SIZE[name] = size_m
    if albedo.shape[-1] == 4:
        save(name, 'BaseColor', albedo, 'png')
    else:
        save(name, 'BaseColor', albedo)
    save(name, 'Roughness', rough)
    if normal is not None:
        save(name, 'Normal', normal)
    elif height is not None:
        save(name, 'Normal', normal_from_height(height, nstrength))
    if metal is not None:
        save(name, 'Metallic', metal)
    if emission is not None:
        save(name, 'Emission', emission)
    # Unity packed metallic (R) + smoothness (A)
    r = rough if rough.ndim == 2 else rough[..., 0]
    mt = metal if metal is not None else np.zeros_like(r)
    ms = np.stack([mt, mt, mt, 1.0 - r], -1)
    im = Image.fromarray(to8(ms), 'RGBA')
    if im.size[0] > ms_res:
        im = im.resize((ms_res, ms_res), Image.LANCZOS)
    im.save(os.path.join(OUT, f'{name}_MetallicSmoothness.png'), optimize=True)


def font(key, size):
    return ImageFont.truetype(FONTS[key], size)


def tile_draw(canvas_size, items_fn, supersample=2):
    """Draw with wrap-around: items_fn(draw, dx, dy, s) is called for the 9
    neighbouring offsets so shapes crossing an edge continue on the far side."""
    W, H = canvas_size
    s = supersample
    im = Image.new('L', (W * s, H * s), 0)
    d = ImageDraw.Draw(im)
    for dx in (-W, 0, W):
        for dy in (-H, 0, H):
            items_fn(d, dx * s, dy * s, s)
    return im.resize((W, H), Image.LANCZOS)


# ---------------------------------------------------------------------------
# materials
# ---------------------------------------------------------------------------

def maple_floor():
    """Select-grade maple strip, 57 mm faces, random lengths, site-finished
    polyurethane. Strips run along U (east-west in the model)."""
    N, rows = 2048, 36
    size = rows * 0.057                                   # 2.052 m
    px_m = N / size
    r = rng(11)
    edges = np.round(np.linspace(0, N, rows + 1)).astype(int)
    alb = np.zeros((N, N, 3))
    hgt = np.zeros((N, N))
    rough = np.zeros((N, N))
    grainA = noise(N, 1.6, 1, aniso=(14, 1))
    grainB = noise(N, 1.2, 2, aniso=(30, 1))
    fleck = noise(N, 0.6, 3, aniso=(6, 1))
    mineral = noise(N, 2.2, 4, aniso=(10, 1))
    wear = noise(N, 2.5, 5)
    base_cols = [srgb(c) for c in ('#dcbb8c', '#d6b282', '#e0c294', '#d3ad7b', '#dcbc8d', '#d0a876', '#e2c69a')]
    cols = np.arange(N)
    for i in range(rows):
        y0, y1 = edges[i], edges[i + 1]
        # board joints for this row (wrap at the tile edge so it tiles)
        x = r.uniform(0, N)
        joints = []
        while len(joints) < 30:
            joints.append(x % N)
            x += r.uniform(0.35, 2.0) * px_m
            if x - joints[0] >= N - 0.30 * px_m:
                break
        joints = sorted(joints)
        board_id = np.searchsorted(joints, cols, side='right') % len(joints)
        nb = len(joints)
        tone = np.array([base_cols[r.integers(len(base_cols))] * r.uniform(0.95, 1.035) for _ in range(nb)])
        shift = r.integers(0, N, nb)
        mineral_amt = np.where(r.random(nb) < 0.18, r.uniform(0.25, 0.6, nb), 0.0)
        for b in range(nb):
            sel = board_id == b
            if not sel.any():
                continue
            xs = cols[sel]
            ys = np.arange(y0, y1)
            g = grainA[np.ix_((ys + shift[b]) % N, xs)] * 0.55 + grainB[np.ix_((ys + shift[b] * 3) % N, xs)] * 0.3
            fl = fleck[np.ix_((ys + shift[b] * 7) % N, xs)]
            mi = mineral[np.ix_((ys + shift[b] * 5) % N, xs)]
            c = tone[b][None, None, :] * (1 + 0.045 * g[..., None])
            c = c * (1 - 0.06 * np.clip(fl - 1.4, 0, 3)[..., None])           # ray flecks
            mstreak = np.clip(mi - 0.6, 0, 2) * mineral_amt[b]
            c = c * (1 - mstreak[..., None] * np.array([0.10, 0.16, 0.24]))   # grey-green mineral streaks
            alb[y0:y1, xs] = c
            hgt[y0:y1, xs] = 0.15 * g
        hgt[y0, :] -= 3.0                                                  # strip side joint
        alb[y0, :] *= 0.62
        for j in joints:                                                   # end joints
            jx = int(j) % N
            hgt[y0:y1, jx] -= 2.0
            alb[y0:y1, jx] *= 0.7
    # slight edge darkening of each strip (finish pooling in the joints)
    edge = np.zeros(N)
    for i in range(rows):
        y0, y1 = edges[i], edges[i + 1]
        t = np.arange(y1 - y0)
        edge[y0:y1] = np.exp(-t / 1.5) + np.exp(-(y1 - y0 - 1 - t) / 1.5)
    alb *= (1 - 0.08 * edge)[:, None, None]
    rough[:] = 0.20 + 0.035 * wear + 0.02 * np.abs(grainB)
    rough += 0.15 * edge[:, None]
    hgt = blur_wrap(hgt, 0.7)
    save_set('Maple_Floor', size, alb, np.clip(rough, 0.08, 0.6), hgt, 1.6)


def vct_tile():
    """12 x 12 in vinyl composition tile, cream with fine chips, buffed wax."""
    N, k = 2048, 4
    size = 0.3048 * k
    r = rng(21)
    tp = N // k
    base = srgb('#e9dfc6')
    alb = np.ones((N, N, 3)) * base
    # per-tile tone and marbling direction (quarter turned like an installer would)
    for i in range(k):
        for j in range(k):
            t = r.uniform(0.975, 1.02)
            alb[i * tp:(i + 1) * tp, j * tp:(j + 1) * tp] *= t
    marb = np.zeros((N, N))
    for i in range(k):
        for j in range(k):
            a = noise(tp, 1.8, 100 + i * k + j, aniso=(5, 1) if (i + j) % 2 else (1, 5))
            marb[i * tp:(i + 1) * tp, j * tp:(j + 1) * tp] = a
    alb *= (1 + 0.025 * marb)[..., None]
    # chips: small irregular flecks in three colours
    for col, count, sz in ((srgb('#b9ad93'), 9000, 1.6), (srgb('#8e8574'), 3500, 1.2), (srgb('#f7f1e2'), 5000, 1.5)):
        mask = np.zeros((N, N))
        ys, xs = r.integers(0, N, count), r.integers(0, N, count)
        mask[ys, xs] = 1.0
        mask = blur_wrap(mask, sz)
        mask = np.clip(mask / mask.max() * 3.2, 0, 1)
        alb = alb * (1 - mask[..., None]) + col * mask[..., None]
    hgt = 0.08 * noise(N, 1.0, 22)
    joint = np.zeros((N, N))
    for i in range(k + 1):
        p = min(i * tp, N - 1)
        joint[:, p] = 1; joint[p, :] = 1
        joint[:, (p - 1) % N] = 0.5; joint[(p - 1) % N, :] = 0.5
    joint = np.maximum(joint, np.roll(joint, 0, 0))
    hgt -= 1.2 * joint
    alb *= (1 - 0.22 * joint)[..., None]
    wax = noise(N, 2.6, 23)
    scuff = np.clip(noise(N, 1.4, 24, aniso=(1, 3)) - 1.8, 0, 2)
    rough = 0.22 + 0.05 * wax + 0.12 * scuff + 0.25 * joint
    hgt = blur_wrap(hgt, 0.6)
    save_set('VCT_Tile', size, alb, np.clip(rough, 0.1, 0.7), hgt, 1.2)


def ceiling_tile():
    """2 x 2 ft fissured mineral-fibre lay-in tile."""
    N = 1024
    size = 0.6096
    r = rng(31)
    base = srgb('#efede6')
    n1 = noise(N, 1.5, 32)
    # short worm-like fissures drawn as random curved strokes (wrap-tiled)
    strokes = []
    for _ in range(2600):
        x, y = r.uniform(0, N), r.uniform(0, N)
        ang = r.uniform(0, 2 * np.pi)
        pts = [(x, y)]
        for _ in range(r.integers(3, 9)):
            ang += r.normal(0, 0.7)
            step = r.uniform(2.5, 5.0)
            x, y = x + np.cos(ang) * step, y + np.sin(ang) * step
            pts.append((x, y))
        strokes.append((pts, r.uniform(1.0, 2.2), r.uniform(0.5, 1.0)))

    def draw_f(d, dx, dy, ss):
        for pts, w, v in strokes:
            d.line([((px + dx / ss) * ss, (py + dy / ss) * ss) for px, py in pts],
                   fill=int(255 * v), width=max(1, int(w * ss)), joint='curve')
    fiss = np.asarray(tile_draw((N, N), lambda d, dx, dy, ss: draw_f(d, dx, dy, ss), 2), dtype=np.float64) / 255.0
    pin = np.zeros((N, N)); pin[r.integers(0, N, 2600), r.integers(0, N, 2600)] = 1
    pin = np.clip(blur_wrap(pin, 1.1) * 25, 0, 1)
    hgt = 0.25 * n1 - 2.0 * fiss - 1.5 * pin + 0.15 * noise(N, 0.6, 35)
    shade = 1 - 0.10 * fiss - 0.14 * pin + 0.012 * n1
    alb = base[None, None, :] * shade[..., None]
    rough = np.clip(0.9 + 0.04 * noise(N, 1.0, 36), 0, 1)
    save_set('Ceiling_Tile_Fissured', size, alb, rough, blur_wrap(hgt, 0.8), 2.4)


def paint(name, hexcol, rough=0.82, seed=41, size=1.0, var=0.012, stipple=0.9):
    """Roller-applied latex paint: fine orange-peel stipple."""
    N = 1024
    st = noise(N, 0.9, seed)
    lo = noise(N, 2.4, seed + 1)
    hgt = blur_wrap(st, 1.2)
    col = srgb(hexcol)
    alb = col[None, None, :] * (1 + var * lo[..., None] + 0.004 * st[..., None])
    rgh = rough + 0.025 * lo + 0.02 * st
    save_set(name, size, alb, np.clip(rgh, 0, 1), hgt, stipple)


def wallcovering_rl():
    """Grey vinyl wallcovering with the repeating 'rl' monogram (approximation
    of the gallery's printed corridor wall)."""
    N = 2048
    size = 1.2192
    px_m = N / size
    bg = srgb('#c3c7cb')
    ink = srgb('#9da2a8')
    glyph_h = int(0.115 * px_m)
    pitch_x, pitch_y = 0.1016 * px_m, 0.1524 * px_m          # 8 x 12 per tile
    f = font('serif_bi', int(glyph_h * 1.25))

    def items(d, dx, dy, s):
        nrow = int(round(N / pitch_y))
        ncol = int(round(N / pitch_x))
        for j in range(nrow):
            off = (pitch_x / 2) if j % 2 else 0
            for i in range(ncol):
                x = (i * pitch_x + off) * s + dx
                y = (j * pitch_y) * s + dy
                d.text((x, y), 'rl', font=ImageFont.truetype(FONTS['serif_bi'], int(glyph_h * 1.25 * s)),
                       fill=255)
    m = np.asarray(tile_draw((N, N), items, 2), dtype=np.float64) / 255.0
    weave = noise(N, 0.3, 51) * 0.5 + noise(N, 0.3, 52, aniso=(3, 1)) * 0.5
    lo = noise(N, 2.3, 53)
    alb = bg[None, None, :] * (1 - m[..., None]) + ink[None, None, :] * m[..., None]
    alb *= (1 + 0.012 * lo[..., None] + 0.01 * weave[..., None])
    hgt = 0.6 * blur_wrap(weave, 0.7) + 0.5 * m
    rough = 0.72 - 0.12 * m + 0.03 * weave
    save_set('Wallcovering_RL_Grey', size, alb, np.clip(rough, 0, 1), hgt, 0.9)


def logo_decal():
    """Black cut-vinyl logo: circle monogram over two lines of condensed caps.
    Proportions follow the corridor photos; swap in the official artwork in
    Unity if it is available (same file name, same aspect)."""
    Wd, Hd = 2048, 1152                                       # 1.70 x 0.956 m decal
    s = 2
    im = Image.new('L', (Wd * s, Hd * s), 0)
    d = ImageDraw.Draw(im)
    cx, cy, R = Wd * s / 2, 300 * s, 270 * s
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=255, width=int(20 * s))
    d.ellipse((cx - R + 40 * s, cy - R + 40 * s, cx + R - 40 * s, cy + R - 40 * s), outline=255, width=int(7 * s))
    fm = ImageFont.truetype(FONTS['serif_bi'], int(400 * s))
    bb = d.textbbox((0, 0), 'rl', font=fm)
    d.text((cx - (bb[2] + bb[0]) / 2, cy - (bb[3] + bb[1]) / 2 - 10 * s), 'rl', font=fm, fill=255)

    def cond_text(txt, fsize, y, squeeze, track):
        f = ImageFont.truetype(FONTS['sans_bold'], int(fsize * s))
        tmp = Image.new('L', (Wd * s * 2, int(fsize * s * 1.6)), 0)
        td = ImageDraw.Draw(tmp)
        x = 0
        for ch in txt:
            td.text((x, 0), ch, font=f, fill=255)
            x += td.textlength(ch, font=f) + track * s
        bb = tmp.getbbox()
        tmp = tmp.crop(bb)
        tmp = tmp.resize((int(tmp.size[0] * squeeze), tmp.size[1]), Image.LANCZOS)
        im.paste(255, (int(cx - tmp.size[0] / 2), int(y * s)), tmp)
    cond_text('REBECCA RANDALL BRYAN', 150, 650, 0.62, 18)
    cond_text('ART GALLERY', 104, 885, 0.62, 22)
    a = np.asarray(im.resize((Wd, Hd), Image.LANCZOS), dtype=np.float64) / 255.0
    rgba = np.zeros((Hd, Wd, 4))
    rgba[..., :3] = srgb('#1c1c1c')
    rgba[..., 3] = a
    TEX_SIZE['Logo_Decal_Vinyl'] = 1.70
    save('Logo_Decal_Vinyl', 'BaseColor', rgba, 'png')
    rough = np.full((256, 256), 0.45)
    save('Logo_Decal_Vinyl', 'Roughness', rough)
    ms = np.zeros((64, 64, 4)); ms[..., 3] = 0.55
    Image.fromarray(to8(ms), 'RGBA').save(os.path.join(OUT, 'Logo_Decal_Vinyl_MetallicSmoothness.png'))


def wood_veneer():
    """Stained birch/maple veneer door (amber), grain running vertically (V)."""
    N = 1024
    size = 1.0
    g1 = noise(N, 1.7, 61, aniso=(1, 18))
    g2 = noise(N, 1.1, 62, aniso=(1, 40))
    cath = noise(N, 2.4, 63, aniso=(1, 4))
    warp = noise(N, 2.6, 65, aniso=(1, 2.5))
    figure = np.sin((np.arange(N)[None, :] / N * 2 * np.pi * 4) + cath * 3.0 + warp * 2.5 + g1 * 0.4)
    base = srgb('#d0802f')
    dark = srgb('#a85d1d')
    t = np.clip(0.45 + 0.12 * figure + 0.16 * g2 + 0.1 * cath, 0, 1)
    alb = base[None, None, :] * (1 - t[..., None] * 0.55) + dark[None, None, :] * (t[..., None] * 0.55)
    alb *= (1 + 0.03 * g1[..., None])
    hgt = 0.2 * g2 + 0.1 * figure
    rough = 0.30 + 0.03 * noise(N, 2.0, 64) + 0.02 * g2
    save_set('Wood_Veneer_Door_Amber', size, alb, np.clip(rough, 0, 1), hgt, 0.5)


def butcher_block():
    """Edge-grain maple butcher-block counter, 38 mm staves along U."""
    N = 1024
    size = 1.216                                             # 32 staves
    r = rng(71)
    staves = 32
    edges = np.round(np.linspace(0, N, staves + 1)).astype(int)
    alb = np.zeros((N, N, 3))
    hgt = np.zeros((N, N))
    gA = noise(N, 1.6, 72, aniso=(16, 1))
    gB = noise(N, 1.0, 73, aniso=(35, 1))
    tones = [srgb(c) for c in ('#d8a66a', '#cf9a5c', '#e0b47c', '#c88f52', '#dcae74', '#b98149')]
    for i in range(staves):
        y0, y1 = edges[i], edges[i + 1]
        tone = tones[r.integers(len(tones))] * r.uniform(0.95, 1.05)
        sh = r.integers(0, N)
        g = np.roll(gA, sh, 0)[y0:y1] * 0.6 + np.roll(gB, sh * 3, 0)[y0:y1] * 0.4
        alb[y0:y1] = tone * (1 + 0.06 * g[..., None])
        hgt[y0:y1] = 0.2 * g
        alb[y0] *= 0.85
        hgt[y0] -= 0.6
    rough = 0.42 + 0.05 * noise(N, 2.2, 74)
    save_set('Butcher_Block_Maple', size, alb, np.clip(rough, 0, 1), blur_wrap(hgt, 0.6), 0.6)


def painted_metal(name, hexcol, rough, seed, size=1.0):
    """Shop-painted steel: very light orange peel, slight sheen variation."""
    N = 512
    st = blur_wrap(noise(N, 0.8, seed), 0.8)
    lo = noise(N, 2.3, seed + 1)
    alb = srgb(hexcol)[None, None, :] * (1 + 0.012 * lo[..., None])
    rgh = rough + 0.04 * lo + 0.015 * st
    save_set(name, size, alb, np.clip(rgh, 0, 1), st, 0.5)


def brushed_metal(name, hexcol, rough, seed, size=0.5):
    """Brushed / satin metal: fine streaks along U, metallic = 1."""
    N = 1024
    br = noise(N, 0.7, seed, aniso=(60, 1))
    lo = noise(N, 2.2, seed + 1)
    alb = srgb(hexcol)[None, None, :] * (1 + 0.035 * br[..., None] + 0.01 * lo[..., None])
    rgh = rough + 0.06 * br + 0.03 * lo
    metal = np.ones((N, N))
    save_set(name, size, alb, np.clip(rgh, 0.02, 1), br, 0.35, metal=metal)


def insulation_facing():
    """White vinyl-faced insulation between the bar joists: scrim weave."""
    N = 512
    size = 0.25
    u = np.arange(N)
    weave = (np.sin(u[None, :] / N * 2 * np.pi * 24) ** 2 + np.sin(u[:, None] / N * 2 * np.pi * 24) ** 2) * 0.5
    lo = noise(N, 2.0, 81)
    alb = srgb('#f5f3ee')[None, None, :] * (1 + 0.015 * lo[..., None] - 0.025 * weave[..., None])
    rough = 0.82 + 0.05 * weave
    save_set('Insulation_Facing_White', size, alb, rough, weave + 0.3 * lo, 1.2)


def rubber_base():
    N = 512
    lo = noise(N, 1.2, 91)
    alb = srgb('#2a2826')[None, None, :] * (1 + 0.05 * lo[..., None])
    save_set('Rubber_Cove_Base', 0.5, alb, np.clip(0.55 + 0.05 * lo, 0, 1), lo, 0.4)


def concrete(name='Concrete_Plaza', hexcol='#a19d95', seed=101, size=2.0, joints=True):
    N = 1024
    n1, n2, n3 = noise(N, 2.2, seed), noise(N, 1.2, seed + 1), noise(N, 0.6, seed + 2)
    alb = srgb(hexcol)[None, None, :] * (1 + 0.06 * n1[..., None] + 0.03 * n2[..., None] + 0.02 * n3[..., None])
    hgt = 0.3 * n2 + 0.2 * n3
    if joints:                                                  # saw-cut control joints, 1 m
        j = np.zeros((N, N)); j[:, 0] = 1; j[0, :] = 1; j[:, N // 2] = 1; j[N // 2, :] = 1
        j = np.clip(blur_wrap(j, 1.0) * 3, 0, 1)
        hgt -= 3 * j
        alb *= (1 - 0.3 * j)[..., None]
    rough = 0.85 + 0.05 * n2
    save_set(name, size, alb, np.clip(rough, 0, 1), hgt, 1.0)


def brick():
    """Red brick, running bond, 10 mm mortar (building across the plaza)."""
    N = 1024
    size = 0.84
    px = N / size
    r = rng(111)
    bl, bh = 0.21, 0.084                                        # module incl. mortar (10 rows)
    mort = 0.010
    alb = np.zeros((N, N, 3))
    hgt = np.zeros((N, N))
    yy, xx = np.mgrid[0:N, 0:N] / px
    row = np.floor(yy / bh).astype(int)
    off = (row % 2) * bl / 2
    col = np.floor((xx + off) / bl).astype(int)
    bid = (row * 97 + col * 13) % 4096
    tones = np.array([srgb(c) for c in ('#9a4a35', '#8c3f2c', '#a85640', '#7e3a2a', '#b05f45', '#94503b')])
    pick = rng(112).integers(0, len(tones), 4096)
    tm = rng(113).uniform(0.9, 1.08, 4096)
    c = tones[pick[bid]] * tm[bid][..., None]
    lo = noise(N, 1.3, 114)
    c *= (1 + 0.07 * lo[..., None])
    fy = (yy % bh) / bh * bh
    fx = ((xx + off) % bl)
    m = ((fy < mort) | (fx < mort)).astype(np.float64)
    m = np.clip(blur_wrap(m, 0.8), 0, 1)
    alb = c * (1 - m[..., None]) + srgb('#b8b0a2') * m[..., None]
    hgt = 0.4 * lo - 2.5 * m
    rough = 0.85 + 0.05 * m
    save_set('Brick_Red_Running_Bond', size, alb, rough, hgt, 1.6)


def cork():
    N = 512
    r = rng(121)
    g = np.zeros((N, N))
    g[r.integers(0, N, 9000), r.integers(0, N, 9000)] = r.uniform(-1, 1, 9000)
    g = blur_wrap(g, 1.6)
    g = g / (np.abs(g).max() + 1e-9)
    lo = noise(N, 1.0, 122)
    alb = srgb('#a77b52')[None, None, :] * (1 + 0.25 * g[..., None] + 0.05 * lo[..., None])
    save_set('Cork_Board', 0.5, alb, np.clip(0.9 + 0.05 * lo, 0, 1), g + 0.3 * lo, 2.0)


def exit_sign():
    """Edge-lit EXIT face: red letters on white, emissive letters."""
    W, H = 1024, 426                                            # 0.24 x 0.10 m
    s = 2
    im = Image.new('L', (W * s, H * s), 0)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONTS['sans_bold'], int(250 * s))
    bb = d.textbbox((0, 0), 'EXIT', font=f)
    d.text(((W * s - (bb[2] - bb[0])) / 2 - bb[0], (H * s - (bb[3] - bb[1])) / 2 - bb[1]), 'EXIT', font=f, fill=255)
    m = np.asarray(im.resize((W, H), Image.LANCZOS), dtype=np.float64) / 255.0
    white, red = srgb('#f4f2ee'), srgb('#d0141a')
    alb = white * (1 - m[..., None]) + red * m[..., None]
    glow = np.asarray(Image.fromarray(to8(m)).filter(ImageFilter.GaussianBlur(3)), dtype=np.float64) / 255.0
    em = np.clip(m + 0.35 * glow, 0, 1)[..., None] * srgb('#ff2a1a')
    TEX_SIZE['Exit_Sign_Face'] = 'fit'
    save('Exit_Sign_Face', 'BaseColor', alb)
    save('Exit_Sign_Face', 'Emission', em)
    save('Exit_Sign_Face', 'Roughness', np.full((64, 64), 0.3))
    ms = np.zeros((64, 64, 4)); ms[..., 3] = 0.7
    Image.fromarray(to8(ms), 'RGBA').save(os.path.join(OUT, 'Exit_Sign_Face_MetallicSmoothness.png'))


def plaque():
    """Dedication plaque: black lacquer, satin-white text block (illegible
    rows stand in for the real wording)."""
    W, H = 1024, 444                                            # 0.62 x 0.27 m
    s = 2
    im = Image.new('L', (W * s, H * s), 0)
    d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(FONTS['sans_bold'], int(40 * s))
    f = ImageFont.truetype(FONTS['sans'], int(30 * s))
    y = 46 * s
    d.text((W * s / 2, y), 'REBECCA RANDALL BRYAN ART GALLERY', font=fb, fill=255, anchor='mt')
    y += 100 * s
    r = rng(131)
    for line in range(6):
        w = r.uniform(0.55, 0.8) * W * s
        for k in range(int(w / (26 * s))):
            x0 = W * s / 2 - w / 2 + k * 26 * s
            d.rectangle((x0, y, x0 + r.uniform(10, 22) * s, y + 14 * s), fill=170)
        y += 38 * s
    m = np.asarray(im.resize((W, H), Image.LANCZOS), dtype=np.float64) / 255.0
    alb = srgb('#141414') * (1 - m[..., None]) + srgb('#e8e4da') * m[..., None]
    TEX_SIZE['Plaque_Black'] = 'fit'
    save('Plaque_Black', 'BaseColor', alb)
    save('Plaque_Black', 'Roughness', 0.28 + 0.2 * m)
    ms = np.zeros((H, W, 4)); ms[..., 3] = 1 - (0.28 + 0.2 * m)
    Image.fromarray(to8(ms), 'RGBA').save(os.path.join(OUT, 'Plaque_Black_MetallicSmoothness.png'))


def room_sign():
    W, H = 256, 330
    s = 4
    im = Image.new('L', (W * s, H * s), 0)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONTS['sans_bold'], int(96 * s))
    d.text((W * s / 2, 70 * s), '129', font=f, fill=255, anchor='mt')
    d.rectangle((40 * s, 220 * s, 216 * s, 226 * s), fill=255)
    for k in range(5):                                           # braille dots
        d.ellipse(((70 + k * 26) * s, 250 * s, (78 + k * 26) * s, 258 * s), fill=255)
    m = np.asarray(im.resize((W, H), Image.LANCZOS), dtype=np.float64) / 255.0
    alb = srgb('#1d1d1f') * (1 - m[..., None]) + srgb('#f2f2f0') * m[..., None]
    TEX_SIZE['Room_Sign'] = 'fit'
    save('Room_Sign', 'BaseColor', alb)
    save('Room_Sign', 'Roughness', np.full((H, W), 0.35))
    save('Room_Sign', 'Normal', normal_from_height(blur_wrap(m * 4, 1.0), 2.0))
    ms = np.zeros((64, 64, 4)); ms[..., 3] = 0.65
    Image.fromarray(to8(ms), 'RGBA').save(os.path.join(OUT, 'Room_Sign_MetallicSmoothness.png'))


def regen(*names):
    """regenerate selected sets (by generator function name)"""
    load_sizes()
    for g in GENERATORS:
        if getattr(g, '__name__', '') in names:
            g()
    import json
    with open(os.path.join(OUT, 'texture_sizes.json'), 'w') as fh:
        json.dump(TEX_SIZE, fh, indent=1, sort_keys=True)


GENERATORS = [
    maple_floor, vct_tile, ceiling_tile, wallcovering_rl, logo_decal, wood_veneer, butcher_block,
    insulation_facing, rubber_base, concrete, brick, cork, exit_sign, plaque, room_sign,
    lambda: paint('Paint_Gallery_Warm_White', '#ece8df', 0.86, 41),
    lambda: paint('Paint_Corridor_Blue_Grey', '#7a8ba0', 0.80, 43),
    lambda: paint('Paint_Gypsum_White', '#eeece6', 0.88, 45),
    lambda: paint('Paint_Semigloss_Trim_White', '#f1efe9', 0.38, 47, var=0.006, stipple=0.4),
    lambda: paint('Paint_Pedestal_White', '#f2f1ed', 0.62, 49, size=0.6, var=0.008, stipple=0.5),
    lambda: paint('Laminate_Counter_White', '#f1f0ec', 0.45, 55, var=0.004, stipple=0.2),
    lambda: painted_metal('Painted_Steel_Cream', '#f0ece3', 0.45, 141),
    lambda: painted_metal('Powder_Coat_White', '#f3f3f0', 0.33, 143),
    lambda: painted_metal('Painted_HM_Frame', '#e1ddd3', 0.36, 145),
    lambda: painted_metal('Enamel_TBar_White', '#f4f4f1', 0.30, 147),
    lambda: brushed_metal('Satin_Aluminium', '#cfd1d3', 0.30, 151),
    lambda: brushed_metal('Brushed_Stainless', '#bcbec0', 0.22, 153),
    lambda: brushed_metal('Anodized_Black', '#1b1c1e', 0.36, 155),
    lambda: brushed_metal('Bronze_Floor_Box', '#6c5a44', 0.42, 157),
    lambda: concrete('Concrete_Slab', '#9c988f', 161, 2.0, joints=False),
]


def generate(force=False):
    marker = os.path.join(OUT, '.complete')
    if os.path.exists(marker) and not force:
        return load_sizes()
    os.makedirs(OUT, exist_ok=True)
    for g in GENERATORS:
        g()
    import json
    with open(os.path.join(OUT, 'texture_sizes.json'), 'w') as fh:
        json.dump(TEX_SIZE, fh, indent=1, sort_keys=True)
    open(marker, 'w').write('ok')
    return TEX_SIZE


def load_sizes():
    import json
    with open(os.path.join(OUT, 'texture_sizes.json')) as fh:
        TEX_SIZE.update(json.load(fh))
    return TEX_SIZE


if __name__ == '__main__':
    import time
    t = time.time()
    generate(force='--force' in sys.argv)
    print(f'{len(TEX_SIZE)} texture sets in {time.time() - t:.1f}s ->', OUT)

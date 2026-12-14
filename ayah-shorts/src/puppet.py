"""Build talking-head sprites from the single narrator cutout.

The narrator is one still (assets/narrator.webp, 864x1152 RGBA). We fake speech
with two families of patches that are drawn over the still each frame:

  mouth_00..mouth_09  jaw-open levels: the lower lip, chin and beard are warped
                      down along the lip line and the gap is filled with a mouth
                      interior (shadow, upper-teeth band, tongue tint).
  eyes_0..eyes_3      blink levels: the upper-lid skin is stretched down over
                      the eye, with a lash line at the lid edge.

Coordinates are in the 864x1152 source. Run: python3 src/puppet.py
"""
import json
import os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "assets", "narrator.webp")
OUT = os.path.join(ROOT, "assets", "puppet")

img = cv2.imread(SRC, cv2.IMREAD_UNCHANGED).astype(np.float32)  # BGRA
H, W = img.shape[:2]

# ---- lip line: quadratic through the corners and centre of the closed mouth
CL, CR = (384.0, 457.5), (503.0, 462.0)
CM = (445.0, 466.0)
A = np.array([[CL[0] ** 2, CL[0], 1], [CM[0] ** 2, CM[0], 1], [CR[0] ** 2, CR[0], 1]])
qa, qb, qc = np.linalg.solve(A, np.array([CL[1], CM[1], CR[1]]))


def lip(x):
    return qa * x * x + qb * x + qc


def lens(x):
    """Opening profile across the mouth: 0 at the corners, 1 in the middle."""
    t = np.clip((x - CL[0]) / (CR[0] - CL[0]), 0, 1)
    return np.clip(np.sin(np.pi * t), 0, 1) ** 0.75


def smooth(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


MOUTH_BOX = (300, 430, 620, 690)  # x0, y0, x1, y1
EYES_BOX = (340, 300, 560, 372)


def mouth_patch(level):
    """level 0..1 -> jaw opening of up to MAXGAP px at the centre."""
    MAXGAP = 21.0
    x0, y0, x1, y1 = MOUTH_BOX
    xs, ys = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32))
    L = lip(xs)
    g = MAXGAP * level * lens(xs)                       # gap height per column
    # jaw (chin/beard) follows the lower lip but with a wider, softer footprint
    jawx = 1 - smooth(70, 120, np.abs(xs - CM[0]))      # 1 inside |dx|<70, 0 past 120
    jaw = np.maximum(g, MAXGAP * level * 0.55 * jawx)
    below = ys - L
    decay = 1 - smooth(0, 175, below - jaw)              # displacement dies out toward the neck
    disp = np.where(below >= 0, jaw * decay, 0).astype(np.float32)
    mapx, mapy = xs, ys - disp
    warped = cv2.remap(img, mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    # mouth interior inside the gap: lens between lip line and lip+g
    inside = (below >= 0) & (below < g)
    depth = np.clip(below / np.maximum(g, 1e-3), 0, 1)
    interior = np.zeros_like(warped)
    base = np.array([28, 22, 52], np.float32)            # BGR deep red-brown
    interior[..., :3] = base * (0.75 + 0.5 * depth[..., None])
    # upper teeth band once the mouth is open enough
    teeth_h = np.clip(g * 0.30, 0, 5.0)
    teeth = (below < teeth_h) & (g > 5)
    tcol = np.array([150, 170, 188], np.float32) * (0.55 + 0.45 * lens(xs) ** 2)[..., None] * (0.8 + 0.2 * np.clip(below / np.maximum(teeth_h, 1e-3), 0, 1))[..., None]
    interior[..., :3] = np.where(teeth[..., None], tcol, interior[..., :3])
    # tongue tint in the lower part
    tongue = (depth > 0.62) & (g > 8)
    interior[..., :3] = np.where(tongue[..., None], np.array([70, 72, 140], np.float32), interior[..., :3])
    interior[..., 3] = 255
    # soft 1px edges
    edge = np.clip(np.minimum(below + 0.8, g - below + 0.8), 0, 1.6) / 1.6
    a = (inside * edge)[..., None].astype(np.float32)
    out = warped * (1 - a) + interior * a
    # slight contact shadow under the upper lip
    shade = ((below >= 0) & (below < g + 3) & (g > 2))[..., None] * 0.0
    return np.clip(out - shade, 0, 255).astype(np.uint8)


EYES = [  # centre x, upper-lid top y, lower-lid y, corner y, half-width
    dict(cx=388.0, top=326.0, bot=351.0, corner=340.0, hw=31.0),
    dict(cx=509.0, top=330.0, bot=356.0, corner=343.0, hw=32.0),
]


def eyes_patch(level):
    """Upper lid slides down: the lid-skin band above the lash line is stretched
    over the eye, and the lash line travels with the lid edge."""
    x0, y0, x1, y1 = EYES_BOX
    xs, ys = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32))
    mapy = ys.copy()
    lash = np.zeros_like(xs)
    for e in EYES:
        t = np.clip(1 - ((xs - e["cx"]) / e["hw"]) ** 2, 0, 1) ** 0.5
        U = e["corner"] - (e["corner"] - e["top"]) * t           # open upper-lid edge
        B = e["corner"] + (e["bot"] - e["corner"]) * t           # lower-lid edge
        E = U + (B - U) * level                                  # lid edge now
        top = U - 11                                             # untouched above here
        band0, band1 = U - 11, U - 3                             # lid skin to stretch
        inreg = (ys >= top) & (ys < E) & (t > 0)
        frac = np.clip((ys - top) / np.maximum(E - top, 1e-3), 0, 1)
        mapy = np.where(inreg, band0 + frac * (band1 - band0), mapy)
        lash = np.maximum(lash, np.exp(-((ys - E) ** 2) / 1.6) * np.clip(t * 1.6, 0, 1) * min(1, level * 4))
    warped = cv2.remap(img, xs, mapy.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    dark = np.array([18, 20, 28, 255], np.float32)
    a = (lash * 0.8)[..., None]
    out = warped * (1 - a) + dark * a
    out[..., 3] = warped[..., 3]
    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    os.makedirs(OUT, exist_ok=True)
    n_mouth = 10
    for i in range(n_mouth):
        cv2.imwrite(os.path.join(OUT, f"mouth_{i:02d}.png"), mouth_patch(i / (n_mouth - 1)))
    blink = [0.0, 0.45, 0.8, 1.0]
    for i, b in enumerate(blink):
        cv2.imwrite(os.path.join(OUT, f"eyes_{i}.png"), eyes_patch(b))
    json.dump({"mouth_box": MOUTH_BOX, "eyes_box": EYES_BOX, "mouth_levels": n_mouth,
               "blink_levels": len(blink), "source": [W, H]},
              open(os.path.join(OUT, "puppet.json"), "w"))
    print("wrote", n_mouth, "mouth and", len(blink), "eye patches")


if __name__ == "__main__":
    main()

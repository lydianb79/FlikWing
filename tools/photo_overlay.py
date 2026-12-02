#!/usr/bin/env python3
"""Draw the model's planform (cad/geom.py) on the underside photo of the real Flik, to check the shape.

    .venv/bin/python tools/photo_overlay.py      ->  docs/images/photo_overlay.png
Scale and centre come from the photo itself: tip-to-tip = 483 mm, nose = first dark row.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cad"))
import geom as G  # noqa: E402

PHOTO = os.path.join(ROOT, "reference", "photos", "4.jpg")


def silhouette(im):
    a = np.asarray(im.convert("RGB")).astype(int)
    lum = a.mean(axis=2)
    m = (lum < 75) | ((a[..., 2] > a[..., 0] + 20) & (lum < 170))
    try:
        from scipy import ndimage
        m = ndimage.binary_opening(m, iterations=2)
        m = ndimage.binary_closing(m, iterations=4)
        lab, n = ndimage.label(m)
        m = lab == (np.argmax(ndimage.sum(m, lab, range(1, n + 1))) + 1)
    except ImportError:
        pass
    return m


def main():
    im = Image.open(PHOTO)
    m = silhouette(im)
    ys, xs = np.nonzero(m)
    s = (xs.max() - xs.min()) / G.SPAN
    cx, ny = (xs.max() + xs.min()) / 2, ys.min()

    def px(x_aft, y):
        return cx + y * s, ny + x_aft * s
    pts = []
    for k in range(0, 41):                       # pod outline ahead of the wing
        x = 60 * k / 40
        pts.append((x, G.pod_at(x)[0]))
    ys_w = [G.pod_at(60)[0] + (G.F - G.pod_at(60)[0]) * k / 60 for k in range(61)]
    le = [(G.le(y), y) for y in ys_w if G.le(y) > 55]
    te = [(G.te(y), y) for y in reversed(ys_w)]
    tail = [(x, G.pod_at(x)[0]) for x in (272.2, 276)]
    half = pts + le + [(G.te(G.F), G.F)] + te + list(reversed(tail))
    outline = [px(x, y) for x, y in half] + [px(x, -y) for x, y in reversed(half)]
    out = im.convert("RGB").copy()
    d = ImageDraw.Draw(out)
    d.line(outline + [outline[0]], fill=(255, 40, 40), width=5)
    hx = [px(G.hinge_x(y), y) for y in (G.ELEVON[0], G.ELEVON[1])]
    d.line(hx, fill=(40, 200, 255), width=4)
    d.line([(cx - (p[0] - cx), p[1]) for p in hx], fill=(40, 200, 255), width=4)
    d.text((30, 30), "red: FlikWing 483 model planform   blue: elevon hinge line   photo: real Flik, underside", fill=(255, 255, 255))
    dest = os.path.join(ROOT, "docs", "images", "photo_overlay.png")
    out.resize((out.width // 2, out.height // 2)).save(dest)
    print(dest, "scale %.2f px/mm" % s)


if __name__ == "__main__":
    main()

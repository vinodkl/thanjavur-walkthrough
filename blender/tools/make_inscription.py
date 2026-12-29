"""Lettering atlas for the inscribed base courses (representative lettering, not a transcription).

  Blender -b --factory-startup --python blender/tools/make_inscription.py

Cuts the carved grooves out of reference/downloads/step3/inscription.jpg (xiquinhosilva, CC BY 4.0) and
writes web/src/assets/inscription.jpg: 8 rows of 2048 x 128, white = groove. The viewer strings random
rows together, so no run of text reads as the original.
"""
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
img = bpy.data.images.load(str(ROOT / "reference/downloads/step3/inscription.jpg"))
img.colorspace_settings.name = "Non-Color"
W, H = img.size
a = np.empty(W * H * 4, np.float32)
img.pixels.foreach_get(a)
grey = (a.reshape(H, W, 4)[::-1, :, :3] @ np.array([0.3, 0.5, 0.2])).astype(np.float64)
s = 1920 / W
ys, xs = (np.arange(int(H * s)) / s).astype(int), (np.arange(1920) / s).astype(int)
grey = grey[np.ix_(ys, xs)]


def blur(x, r):
    for axis in (0, 1):
        pad = [(r + 1, r) if i == axis else (0, 0) for i in range(2)]
        c = np.cumsum(np.pad(x, pad, mode="edge"), axis=axis)
        x = (np.take(c, range(2 * r + 1, c.shape[axis]), axis) - np.take(c, range(c.shape[axis] - 2 * r - 1), axis)) / (2 * r + 1)
    return x


small = blur(blur(grey, 2), 1)
dark = (blur(small, 14) - small) / np.sqrt(blur((small - blur(small, 14)) ** 2, 40) + 1e-6)
mask = dark > 0.75

# drop speckle: keep only connected blobs the size of a stroke
seen = np.zeros(mask.shape, bool)
keep = np.zeros(mask.shape, bool)
h, w = mask.shape
for y0, x0 in zip(*np.nonzero(mask)):
    if seen[y0, x0]:
        continue
    seen[y0, x0] = True
    stack, blob = [(y0, x0)], []
    while stack:
        y, x = stack.pop()
        blob.append((y, x))
        for v, u in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= v < h and 0 <= u < w and mask[v, u] and not seen[v, u]:
                seen[v, u] = True
                stack.append((v, u))
    py, px = [p[0] for p in blob], [p[1] for p in blob]
    if len(blob) > 130 and max(max(py) - min(py), max(px) - min(px)) > 24:
        keep[py, px] = True

# rows: the 8 best separated peaks of ink, about one row pitch apart
ink = blur(keep.astype(float), 12).mean(axis=1)
centres = []
for y in np.argsort(ink)[::-1]:
    if 60 <= y < h - 45 and all(abs(y - c) > 90 for c in centres):
        centres.append(int(y))
    if len(centres) == 8:
        break
atlas = np.zeros((1024, 2048))
soft = np.clip(blur(keep.astype(float), 1) * 1.5, 0, 1)
for i, c in enumerate(sorted(centres)):
    band = soft[c - 55:c + 55]
    yy = (np.arange(128) * 110 / 128).astype(int)
    xx = (np.arange(2048) * 1920 / 2048).astype(int)
    row = band[np.ix_(yy, xx)]
    fade = np.clip(np.minimum(np.arange(128), 127 - np.arange(128)) / 6, 0, 1)
    atlas[i * 128:(i + 1) * 128] = row * fade[:, None]
out = bpy.data.images.new("atlas", 2048, 1024, alpha=False)
out.colorspace_settings.name = "Non-Color"
rgba = np.ones((1024, 2048, 4), np.float32)
rgba[..., :3] = atlas[::-1, :, None]
out.pixels.foreach_set(rgba.ravel())
out.filepath_raw, out.file_format = str(ROOT / "web/src/assets/inscription.jpg"), "JPEG"
out.save(quality=82)
print("rows at", sorted(centres))

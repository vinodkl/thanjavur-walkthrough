"""Paints blender/textures/tree-atlas.png: every leaf and bark picture the trees use, in one cut-out sheet.

Run with the system Python (needs numpy and Pillow): python3 blender/tools/make_tree_textures.py
Nothing here comes from a photograph. buildings/trees.py holds the same cell rectangles.
"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "textures" / "tree-atlas.png"
SIZE, SS, K = 1024, 3, 2  # layout size, supersampling, output pixels per layout pixel


def shade(rgb, k, warm=0.0):
    r, g, b = rgb
    return tuple(int(max(0, min(255, c))) for c in (r * k * (1 + warm), g * k, b * k * (1 - warm)))


def leaf(d, x, y, angle, length, width, colour, teeth=0):
    """A pointed leaf from its stalk at (x, y), with a lighter midrib."""
    ca, sa = math.cos(angle), math.sin(angle)
    left, right = [], []
    for i in range(9):
        t = i / 8
        w = width * 0.5 * math.sin(math.pi * t) ** 0.8 * (1 - 0.3 * t) * (1 + (0.22 if teeth and i % 2 else 0))
        px, py = x + ca * length * t, y + sa * length * t
        left.append((px - sa * w, py + ca * w))
        right.append((px + sa * w, py - ca * w))
    d.polygon(left + right[::-1], fill=colour + (255,))
    d.line([(x, y), (x + ca * length * 0.85, y + sa * length * 0.85)], fill=shade(colour, 1.22) + (255,), width=SS)


def palm(w, h, rng):
    """One coconut frond lying along u: midrib in the middle, narrow leaflets swept toward the tip."""
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    mid = h / 2
    n = 58
    for i in range(n):
        t = i / n
        x = w * (0.04 + 0.93 * t)
        reach = h * 0.49 * min(1.0, 0.35 + 2.6 * t) * (1 - 0.55 * max(0, t - 0.55) / 0.45)
        for side in (-1, 1):
            a = side * math.radians(rng.uniform(48, 62) - 26 * t)
            colour = shade((72, 100, 36), rng.uniform(0.78, 1.18), rng.uniform(-0.03, 0.14))
            leaf(d, x + rng.uniform(-6, 6), mid, a, reach / max(abs(math.sin(a)), 0.4) * rng.uniform(0.82, 1.0),
                 h * rng.uniform(0.062, 0.085), colour)
    d.polygon([(0, mid - h * 0.035), (w * 0.97, mid), (0, mid + h * 0.035)], fill=(128, 132, 58, 255))
    return im


def clump(w, h, rng, kind):
    """A bunch of leafy twigs filling a ragged oval, so that a card has no straight edge."""
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2
    k = w / (512 * SS)
    base = {"neem": (82, 102, 50), "broad": (62, 84, 42), "feather": (116, 132, 90), "oval": (80, 104, 46)}[kind]
    count = {"neem": 135, "broad": 750, "feather": 105, "oval": 100}[kind]
    for i in range(count):
        depth = i / count  # later twigs lie on top and are lighter
        r = math.sqrt(rng.random())
        a = rng.uniform(0, 2 * math.pi)
        x, y = cx + math.cos(a) * r * w * 0.36, cy + math.sin(a) * r * h * 0.36
        light = 0.86 + 0.24 * depth if kind == "feather" else 0.66 + 0.48 * depth + rng.uniform(-0.08, 0.08)
        colour = shade(base, light, rng.uniform(-0.05, 0.05))
        heading = a + rng.uniform(-0.9, 0.9)
        if kind == "broad":
            leaf(d, x, y, heading, rng.uniform(20, 31) * SS * k, rng.uniform(11, 16) * SS * k, colour)
            continue
        if kind == "feather":
            heading = math.pi / 2 + rng.uniform(-0.55, 0.55)  # hanging strands
            y -= h * 0.08
        span = rng.uniform(55, 95) * SS * (w / (384 * SS) if w < 512 * SS else 1)
        ex, ey = x + math.cos(heading) * span, y + math.sin(heading) * span
        ex, ey = min(max(ex, w * 0.07), w * 0.93), min(max(ey, h * 0.07), h * 0.93)
        d.line([(x, y), (ex, ey)], fill=shade((96, 90, 48), light) + (255,), width=SS if kind != "feather" else 2)
        along = math.atan2(ey - y, ex - x)
        pairs = {"neem": 8, "feather": 17, "oval": 6}[kind]
        for j in range(pairs):
            t = (j + 0.5) / pairs
            px, py = x + (ex - x) * t, y + (ey - y) * t
            for side in (-1, 1):
                c = shade(colour, rng.uniform(0.85, 1.15))
                if kind == "neem":
                    leaf(d, px, py, along + side * 0.95, 19 * SS, 6.5 * SS, c, teeth=1)
                elif kind == "feather":
                    leaf(d, px, py, along + side * 1.0, 10 * SS, 3.0 * SS, c)
                else:
                    leaf(d, px, py, along + side * 1.15, 22 * SS, 11 * SS, c)
    return im


def noise(w, h, fx, fy, rng):
    a = np.array([[rng.random() for _ in range(fx)] for _ in range(fy)], np.float32)
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255


def solid(w, h, rng, rgb, layers, rings=0):
    v = np.ones((h, w), np.float32)
    for fx, fy, amount in layers:
        v += (noise(w, h, fx, fy, rng) - 0.5) * amount
    if rings:
        y = np.arange(h, dtype=np.float32)[:, None] / h
        v *= 1 - 0.28 * (np.abs(np.sin(math.pi * rings * y + (noise(w, h, 6, 3, rng) - 0.5) * 0.8)) < 0.22)
    rgba = np.dstack([np.clip(v * c, 0, 255) for c in rgb] + [np.full((h, w), 255.0)])
    return Image.fromarray(rgba.astype(np.uint8), "RGBA")


def bleed(im):
    """Gives see-through pixels the colour of nearby leaf, so that small mip levels get no dark fringe."""
    a = np.asarray(im, np.float32)
    alpha = a[..., 3:] / 255
    mean = (a[..., :3] * alpha).sum((0, 1)) / max(alpha.sum(), 1)
    blur = np.asarray(Image.fromarray(np.dstack([a[..., :3] * alpha, a[..., 3]]).astype(np.uint8), "RGBA")
                      .filter(ImageFilter.BoxBlur(4)), np.float32)
    near = np.where(blur[..., 3:] > 8, blur[..., :3] * 255 / np.maximum(blur[..., 3:], 1), mean)
    rgb = np.where(alpha > 0.5, a[..., :3], np.clip(near, 0, 255))
    return Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA")


def main():
    rng = random.Random(1010)
    atlas = Image.new("RGBA", (SIZE * K, SIZE * K))

    def leaves(box, painter, *extra):
        x0, y0, x1, y1 = box
        im = painter((x1 - x0) * SS, (y1 - y0) * SS, rng, *extra).resize(((x1 - x0) * K, (y1 - y0) * K), Image.LANCZOS)
        atlas.paste(bleed(im), (x0 * K, y0 * K))

    leaves((0, 0, 1024, 256), palm)
    leaves((0, 256, 512, 640), clump, "neem")
    leaves((512, 256, 1024, 640), clump, "broad")
    leaves((0, 640, 384, 1024), clump, "feather")
    leaves((384, 640, 768, 1024), clump, "oval")
    def put(im, x, y):
        atlas.paste(im.resize((im.width * K, im.height * K), Image.BICUBIC), (x * K, y * K))

    put(solid(128, 384, rng, (112, 92, 74), [(20, 7, 0.75), (48, 40, 0.35), (4, 5, 0.3)]), 768, 640)
    put(solid(64, 384, rng, (142, 130, 112), [(10, 30, 0.3), (3, 4, 0.25)], rings=11), 896, 640)
    put(solid(64, 128, rng, (128, 124, 48), [(5, 9, 0.5)]), 960, 640)   # coconuts
    put(solid(64, 128, rng, (104, 122, 52), [(12, 3, 0.35)]), 960, 768)  # green stem
    put(solid(64, 128, rng, (150, 122, 100), [(5, 9, 0.5), (20, 40, 0.3)], rings=4), 960, 896)  # masonry
    atlas.quantize(255, Image.Quantize.FASTOCTREE).save(OUT, optimize=True)  # a third of the size
    print(OUT, OUT.stat().st_size // 1024, "kB")


main()

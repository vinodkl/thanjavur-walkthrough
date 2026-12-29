"""Wall textures of the painted passage: python3 blender/tools/passage_textures.py (needs numpy and Pillow).

mural-wall-a/b.jpg are made here: worn colour on lime plaster, cracks, flaking and soot, with no scene or
figure, and a fine grain cut from the CC0 plaster scan (surface-plaster-color.jpg) tiled over them.
mural-chola-*.jpg are crops of CC0 photographs of the temple museum's Chola mural panels (Rainer Halama,
Wikimedia Commons; reference/downloads/step4/passage), colour cast corrected, softened to old paint and
faded into bare plaster at the edges.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "blender" / "textures"
SOURCES = ROOT / "reference" / "downloads" / "step4" / "passage"
W, H = 3072, 1536  # 9 m along the wall (half a side), 5.3 m high
# scene: (photograph, the part with the figures as fractions left, top, right, bottom)
SCENES = {
    "dakshinamurti": ("Dakshinamurthy-WUS-03440", (0.125, 0.35, 0.875, 0.75)),
    "sundarar": ("The_story_of_Sundarar-WUS-03438", (0.125, 0.34, 0.875, 0.70)),
    "nataraja": ("Siva_as_Nataraja-WUS-02677", (0.135, 0.27, 0.915, 0.72)),
    "tripurantaka": ("Tripurantaka-WUS-02680", (0.125, 0.33, 0.885, 0.68)),
}
SCENE_W = 1536
PLASTER = (166, 144, 112)


def grain(width, height, tile_w, tile_h):
    """Fine plaster grain, mean 0: the scan's detail without its broad light and shade, repeated."""
    scan = Image.open(OUT / "surface-plaster-color.jpg").convert("L").resize((tile_w, tile_h), Image.LANCZOS)
    g = np.asarray(scan, float) - np.asarray(scan.filter(ImageFilter.GaussianBlur(7)), float)
    g /= g.std() + 1e-6
    return np.tile(g, (height // tile_h + 1, width // tile_w + 1))[:height, :width]


def noise(rng, cells_x, cells_y):
    """Smooth value noise over the whole texture, repeating from left to right."""
    grid = rng.random((cells_y + 2, cells_x))
    x = np.arange(W) * cells_x / W
    y = np.arange(H) * cells_y / H
    i, j = x.astype(int), y.astype(int)
    fx, fy = x - i, (y - j)[:, None]
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = grid[j][:, i % cells_x], grid[j][:, (i + 1) % cells_x]
    c, d = grid[j + 1][:, i % cells_x], grid[j + 1][:, (i + 1) % cells_x]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(rng, cells, octaves=6):
    total, weight = 0.0, 0.0
    for o in range(octaves):
        total = total + noise(rng, cells << o, max(1, (cells << o) * H // W)) * 0.55 ** o
        weight += 0.55 ** o
    return total / weight


def step(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def mix(image, colour, alpha):
    a = alpha[..., None] if np.ndim(alpha) else alpha
    return image * (1 - a) + np.array(colour, float) * a


def wall(seed):
    rng = np.random.default_rng(seed)
    img = mix(np.zeros((H, W, 3)) + (172, 154, 124), (146, 128, 100), step(fbm(rng, 24), 0.35, 0.7))
    wear = fbm(rng, 10)
    for colour, cells, lo, strength in (((168, 122, 74), 12, 0.50, 0.55), ((140, 76, 56), 16, 0.55, 0.5),
                                        ((114, 116, 90), 14, 0.56, 0.45), ((196, 186, 160), 20, 0.56, 0.45),
                                        ((150, 108, 70), 48, 0.58, 0.3)):
        field = fbm(rng, cells, 7)
        img = mix(img, colour, step(field, lo, lo + 0.14) * strength * (0.35 + 0.65 * step(wear, 0.3, 0.6)))
    # one set of very faint broken contour lines, as of drawing almost gone
    line = 1 - step(np.abs(fbm(rng, 30, 4) - 0.5), 0.001, 0.007)
    img = mix(img, (100, 60, 46), line * step(fbm(rng, 30), 0.55, 0.68) * 0.2)
    # border bands near the foot and the head, their edges soft
    rows = np.arange(H)[:, None] * (768 / H) + (fbm(rng, 60, 4) - 0.5) * 14
    for centre, half in ((768 - 92, 26), (112, 20)):
        inside = 1 - step(np.abs(rows - centre), half - 10, half + 10)
        worn = 0.25 + 0.75 * step(fbm(rng, 40), 0.35, 0.6)
        img = mix(img, (130, 70, 52), inside * worn * 0.55)
        for offset in (-half - 9, half + 9):
            img = mix(img, (200, 188, 160), (1 - step(np.abs(rows - centre - offset), 1, 8)) * worn * 0.45)
    # flaked patches with ragged edges, a shaded lip along each
    flake = fbm(rng, 16, 8) + (fbm(rng, 120, 3) - 0.5) * 0.12
    bare = step(flake, 0.625, 0.632)
    lip = np.clip(step(np.roll(flake, 10, axis=0), 0.625, 0.632) - bare, 0, 1)
    img = mix(img, (144, 128, 104), bare * 0.9)
    img = mix(img, (66, 54, 44), lip * 0.45)
    img *= (0.90 + 0.20 * fbm(rng, 200, 3))[..., None]
    # hairline cracks
    cracks = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(cracks)
    for _ in range(30):
        x, y, heading = rng.random() * W, rng.random() * H, rng.random() * 6.28
        for _ in range(int(20 + rng.random() * 90)):
            heading += (rng.random() - 0.5) * 0.9
            nx, ny = x + 12 * np.cos(heading), y + 12 * np.sin(heading)
            draw.line((x, y, nx, ny), fill=int(90 + rng.random() * 110), width=1)
            x, y = nx, ny
    img = mix(img, (54, 42, 34), np.asarray(cracks, float) / 255 * 0.45)
    img *= (1 + 0.11 * grain(W, H, 478, 406))[..., None]  # the plaster itself, repeated every 1.4 m
    # soot: a haze under the ceiling and plumes rising over the lamps (the lamps hang 3.1 m up the panel)
    height = 1 - np.arange(H)[:, None] / H
    along = np.arange(W)[None, :] / W * 9 - 4.5
    soot = step(height + (fbm(rng, 18) - 0.5) * 0.3, 0.72, 1.05) * 0.5
    for lamp in (-2.6, 2.1):
        rise = np.clip((height - 0.55) / 0.45, 0, 1)
        spread = 0.25 + rise * 0.9
        soot = soot + np.exp(-((along - lamp + (fbm(rng, 30) - 0.5) * 0.7) / spread) ** 2) * step(rise, 0, 0.3) * 0.4
    img = mix(img, (42, 32, 25), np.clip(soot, 0, 0.68))
    img = mix(img, (90, 70, 52), step(0.14 - height + (fbm(rng, 30) - 0.5) * 0.1, 0, 0.14) * 0.6)  # grime at the foot
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5))


def scene(name, seed):
    photo_name, box = SCENES[name]
    path = SOURCES / f"{photo_name}-large.jpg"
    photo = Image.open(path).convert("RGB")
    w, h = photo.size
    photo = photo.crop((int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3])))
    width, height = SCENE_W, round(SCENE_W * photo.height / photo.width)
    a = np.asarray(photo.resize((width, height), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5)), float)
    light = np.percentile(a.reshape(-1, 3), 93, axis=0)
    a = a * (np.array((188, 166, 126)) / light)  # the photos lean far to blue: bring the lime back to warm
    grey = a.mean(axis=2, keepdims=True)
    a = grey + (a - grey) * 0.62
    mean = np.median(a.reshape(-1, 3), axis=0)
    faint = name == "dakshinamurti"  # the most worn of the four: keep more of its contrast
    soft = np.where(a.mean(axis=2, keepdims=True) < mean.mean(), 0.8 if faint else 0.55, 1.15 if faint else 0.8)  # the dark losses most of all
    a = mean + (a - mean) * soft
    a += (np.array(PLASTER) - mean) * 0.35
    sharp = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(4, 140 if faint else 70, 2))
    a = np.asarray(sharp, float)
    # fade into grained bare plaster along a ragged edge
    rng = np.random.default_rng(seed)
    x = np.minimum(np.arange(width), width - 1 - np.arange(width))[None, :]
    y = np.minimum(np.arange(height), height - 1 - np.arange(height))[:, None]
    coarse = Image.fromarray((rng.random((height // 60 + 2, width // 60 + 2)) * 255).astype(np.uint8))
    fine = Image.fromarray((rng.random((height // 14 + 2, width // 14 + 2)) * 255).astype(np.uint8))
    rag = sum((np.asarray(i.resize((width, height), Image.BICUBIC), float) / 255 - 0.5) * k
              for i, k in ((coarse, 170), (fine, 60)))
    keep = step(np.minimum(x, y) + rag, 45, 150)
    bare = np.array(PLASTER) * (1 + 0.075 * grain(width, height, 640, 640))[..., None]
    a = bare * (1 - keep[..., None]) + a * keep[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


wall(11).save(OUT / "mural-wall-a.jpg", quality=74)
wall(47).save(OUT / "mural-wall-b.jpg", quality=74)
for seed, name in enumerate(SCENES):
    picture = scene(name, seed)
    picture.save(OUT / f"mural-chola-{name}.jpg", quality=80)
    print(name, picture.size)

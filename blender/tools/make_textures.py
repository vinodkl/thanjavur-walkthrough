"""Makes blender/textures/surface-*.jpg from CC0 Poly Haven 1K JPGs. Run once:
  Blender -b --factory-startup --python blender/tools/make_textures.py -- <download dir>
<download dir>/<asset>/{diff,nor,arm}.jpg for each asset below (https://polyhaven.com/a/<asset>, "1k", "jpg";
"nor" is nor_gl). Colour becomes a neutral multiplier around MEAN, so that the material's base colour decides
the hue; roughness is rescaled to average ROUGH.
"""
import sys
from pathlib import Path

import bpy
import numpy as np

SETS = {  # name: (asset, contrast, share of the scan's own colour kept)
    "stone": ("rock_surface", 0.9, 0.35),
    "brick": ("double_brick_floor", 0.85, 0.45),
    "pavers": ("stone_pavers", 0.9, 0.35),
    "plaster": ("yellow_plaster", 0.8, 0.2),
}
MEAN, ROUGH = 0.75, 0.85  # surface.py relies on both
OUT = Path(__file__).resolve().parent.parent / "textures"


def load(path):
    img = bpy.data.images.load(str(path))
    img.colorspace_settings.name = "Non-Color"  # raw file values
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[..., :3].astype(np.float64)


def save(name, rgb, quality):
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw, img.file_format = str(OUT / f"{name}.jpg"), "JPEG"
    img.save(quality=quality)


def flatten(a):
    """Removes variation broader than a third of the tile (it shows as repetition). Stays tileable."""
    h, w = a.shape
    r = np.hypot(np.fft.fftfreq(h)[:, None] * h, np.fft.fftfreq(w)[None, :] * w)
    keep = np.clip((r - 1.0) / 3.0, 0.15, 1.0)
    keep[0, 0] = 1.0
    return np.real(np.fft.ifft2(np.fft.fft2(a) * keep))


src = Path(sys.argv[sys.argv.index("--") + 1])
for name, (asset, contrast, chroma) in SETS.items():
    c = load(src / asset / "diff.jpg")
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    mult = np.stack([flatten(lin[..., i] / lin[..., i].mean()) for i in range(3)], -1)
    grey = mult @ np.array([0.2126, 0.7152, 0.0722])
    mult = grey[..., None] + (mult - grey[..., None]) * chroma
    out = np.clip((1 + (mult - 1) * contrast) * MEAN, 0, 1)
    srgb = np.where(out <= 0.0031308, out * 12.92, 1.055 * out ** (1 / 2.4) - 0.055)
    save(f"surface-{name}-color", srgb, 85)
    save(f"surface-{name}-normal", load(src / asset / "nor.jpg"), 85)
    arm = load(src / asset / "arm.jpg")
    arm[..., 0], arm[..., 2] = 1.0, 0.0
    arm[..., 1] *= ROUGH / arm[..., 1].mean()
    save(f"surface-{name}-arm", arm, 80)

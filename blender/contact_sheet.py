"""Tiles PNGs into review sheets: Blender -b --factory-startup --python blender/contact_sheet.py -- out_dir a.png b.png ..."""
import sys
from pathlib import Path

import bpy
import numpy as np

COLS, ROWS, W, H = 3, 4, 600, 375


def main():
    out, *files = sys.argv[sys.argv.index("--") + 1:]
    for page in range(0, len(files), COLS * ROWS):
        sheet = np.zeros((ROWS * H, COLS * W, 4), np.float32)
        sheet[..., 3] = 1
        for i, name in enumerate(files[page:page + COLS * ROWS]):
            img = bpy.data.images.load(name)
            img.scale(W - 4, H - 4)
            px = np.array(img.pixels[:], np.float32).reshape(H - 4, W - 4, 4)
            r, c = divmod(i, COLS)
            y = (ROWS - 1 - r) * H  # image rows run bottom-up
            sheet[y:y + H - 4, c * W:c * W + W - 4] = px
        res = bpy.data.images.new("sheet", COLS * W, ROWS * H, alpha=True)
        res.pixels = sheet.ravel()
        res.filepath_raw = str(Path(out) / f"sheet-{page // (COLS * ROWS) + 1}.png")
        res.file_format = "PNG"
        res.save()
        print(res.filepath_raw, [Path(f).stem for f in files[page:page + COLS * ROWS]])


main()

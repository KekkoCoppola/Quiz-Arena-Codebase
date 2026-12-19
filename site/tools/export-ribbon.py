"""Grade the ribbon render and save the WebP files used by the page.

Usage, from the repository root:  python site/tools/export-ribbon.py <render.png> [preview.png]

The render comes out a little violet and equally grainy everywhere. Here the
blue moves to azure, and the grain fades on the shaded side, so the frost only
sparkles where the light hits. Needs Pillow and numpy.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

src = Image.open(sys.argv[1]).convert('RGBA')
px = src.width / 1632                      # render pixels per page pixel
a = np.asarray(src, dtype=np.float32) / 255
rgb, alpha = a[..., :3], a[..., 3:]


def blur(img, radius):
    """Gaussian blur that ignores what is outside the ribbon."""
    def one(ch):
        im = Image.fromarray(np.uint8(np.clip(ch, 0, 1) * 255))
        return np.asarray(im.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255
    weight = np.maximum(one(alpha[..., 0]), 1e-3)
    return np.stack([one(img[..., k] * alpha[..., 0]) / weight for k in range(img.shape[-1])], -1)


def smoothstep(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


light = (blur(rgb, 20 * px) @ np.array([.25, .55, .2], dtype=np.float32))[..., None]
lit = smoothstep(light, .37, .56)
rgb = blur(rgb, 2.2 * px) * (1 - lit) * .86 + rgb * (.14 + .86 * lit)   # calm the shaded side
rgb *= .80 + .26 * lit                                                  # and deepen it
r, g, b = np.moveaxis(rgb, -1, 0)
r = r * (.12 + .88 * smoothstep(r, .10, .80))                           # violet to azure
g = np.clip(g * 1.04, 0, 1)
b = np.clip(b * 1.06, 0, 1)
out = Image.fromarray(np.uint8(np.clip(np.concatenate([np.stack([r, g, b], -1), alpha], -1), 0, 1) * 255), 'RGBA')

if len(sys.argv) > 2:
    sheet = Image.new('RGBA', out.size, (220, 238, 255, 255))
    sheet.alpha_composite(out)
    sheet.convert('RGB').save(sys.argv[2])
else:
    for name, width in (('ribbon', 2040), ('ribbon-sm', 1100)):
        path = f'site/img/{name}.webp'
        out.resize((width, round(out.height * width / out.width)), Image.LANCZOS).save(path, quality=66, alpha_quality=85, method=6)
        print(path, os.path.getsize(path) // 1024, 'KB')

"""Composite transparent renders over a soft studio gradient."""
import sys
from PIL import Image, ImageDraw, ImageFilter
def comp(src, dst, top=(244, 246, 249), bottom=(206, 211, 218), vignette=True):
    im = Image.open(src).convert('RGBA')
    W, H = im.size
    bg = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / max(1, H - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)) + (255,)
        d.line([(0, y), (W, y)], fill=c)
    if vignette:
        v = Image.new('L', (W, H), 0)
        dv = ImageDraw.Draw(v)
        dv.ellipse((-W * 0.25, -H * 0.2, W * 1.25, H * 1.25), fill=255)
        v = v.filter(ImageFilter.GaussianBlur(W * 0.12))
        dark = Image.new('RGBA', (W, H), (150, 156, 166, 255))
        bg = Image.composite(bg, dark, v)
    out = Image.alpha_composite(bg, im).convert('RGB')
    out.save(dst, quality=95)
if __name__ == '__main__':
    for a in sys.argv[1:]:
        comp(a, a.replace('.png', '_final.png'))

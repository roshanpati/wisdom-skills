"""Turn generated/photographed subjects into collectible-UI assets (PIL only; webp via cwebp afterwards).
usage:
  python3 -I sticker_tools.py trim     IN.png OUT.png [max_px]      # crop to alpha bbox + pad, fit
  python3 -I sticker_tools.py sil      IN.png OUT.png [r,g,b]       # flat silhouette from alpha ("not caught yet")
  python3 -I sticker_tools.py sticker  IN.png OUT.png [border_px]   # die-cut sticker: white border around the alpha
  python3 -I sticker_tools.py hole     IN.png OUT.png [border_px]   # the hole a peeled sticker leaves (paper + inner shade)
Input must already have a transparent background (generate with transparent bg, or run a background remover first).
System PIL often lacks webp: convert with `cwebp -q 88 -alpha_q 100 x.png -o x.webp` / `dwebp x.webp -o x.png`.
"""
import sys
from PIL import Image, ImageChops, ImageFilter


def trim(im, pad=6):
    bb = im.split()[-1].point(lambda a: 255 if a > 24 else 0).getbbox()
    im = im.crop(bb)
    c = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    c.paste(im, (pad, pad))
    return c


def die_mask(im, pad, r):
    c = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    c.paste(im, (pad, pad), im)
    m = c.split()[-1].point(lambda v: 255 if v > 90 else 0)
    for _ in range(max(1, r // 2)):
        m = m.filter(ImageFilter.MaxFilter(5))
    m = m.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: 255 if v > 120 else 0).filter(ImageFilter.GaussianBlur(1.0))
    return c, m


def main():
    cmd, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
    arg = sys.argv[4] if len(sys.argv) > 4 else None
    im = Image.open(src).convert("RGBA")
    if cmd == "trim":
        im = trim(im)
        im.thumbnail((int(arg or 520),) * 2, Image.LANCZOS)
        im.save(out)
    elif cmd == "sil":
        rgb = tuple(int(x) for x in (arg or "255,246,234").split(","))
        s = Image.new("RGBA", im.size, rgb + (0,))
        s.putalpha(im.split()[-1])
        s.save(out)
    elif cmd in ("sticker", "hole"):
        r = int(arg or 12)
        c, m = die_mask(im, r + 4, r)
        if cmd == "sticker":
            base = Image.new("RGBA", c.size, (255, 253, 249, 0))
            base.putalpha(m)
            base.alpha_composite(c)
            base.save(out)
        else:
            hole = Image.new("RGBA", c.size, (241, 228, 212, 0))
            hole.putalpha(m)
            shade = Image.new("RGBA", c.size, (120, 90, 60, 0))
            inner = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(15)).filter(ImageFilter.GaussianBlur(6)))
            shade.putalpha(inner.point(lambda v: int(v * 0.35)))
            hole.alpha_composite(shade)
            hole.save(out)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

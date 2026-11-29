# /// script
# requires-python = ">=3.9"
# dependencies = ["pillow"]
# ///
"""Measure the dominant colors of one or more images.

Usage:  uv run palette.py IMG [IMG ...] [--colors 10] [--json]
   or:  python3 palette.py ...   (needs Pillow: pip install pillow)

For each image, and for all images combined, prints the dominant colors as hex
with their share of the pixels, plus lightness and saturation, so the colors
can be assigned roles (background, surface, text, accent, ...).
"""
import argparse
import colorsys
import json
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is missing. Run with `uv run` or install it: pip install pillow")


def dominant(images, n):
    # Scale every image to the same height and stitch them side by side, so the
    # quantizer sees all pixels at once without padding.
    H = 256
    thumbs = []
    for img in images:
        im = img.convert("RGB")
        w = max(1, round(im.width * H / im.height))
        # Cap very wide images so one panorama doesn't dominate the mix.
        thumbs.append(im.resize((min(w, 4 * H), H)))
    strip = Image.new("RGB", (sum(t.width for t in thumbs), H))
    x = 0
    for t in thumbs:
        strip.paste(t, (x, 0))
        x += t.width
    total = strip.width * strip.height
    q = strip.quantize(colors=n, method=Image.Quantize.MEDIANCUT)  # deterministic
    pal = q.getpalette()[: n * 3]
    rows = []
    for count, idx in sorted(q.getcolors(n * 4) or [], reverse=True):
        r, g, b = pal[idx * 3 : idx * 3 + 3]
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        rows.append({
            "hex": f"#{r:02X}{g:02X}{b:02X}",
            "share": round(count / total * 100, 1),
            "lightness": round(l * 100),
            "saturation": round(s * 100),
            "hue": round(h * 360),
        })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+")
    ap.add_argument("--colors", type=int, default=10)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    opened = {p: Image.open(p) for p in a.images}
    result = {p: dominant([im], a.colors) for p, im in opened.items()}
    if len(opened) > 1:
        result["ALL"] = dominant(list(opened.values()), a.colors)

    if a.json:
        print(json.dumps(result, indent=2))
        return
    for name, rows in result.items():
        print(f"\n== {name}")
        print(f"{'hex':8} {'share%':>6} {'L':>4} {'S':>4} {'hue':>4}")
        for r in rows:
            print(f"{r['hex']:8} {r['share']:6} {r['lightness']:4} {r['saturation']:4} {r['hue']:4}")


if __name__ == "__main__":
    main()

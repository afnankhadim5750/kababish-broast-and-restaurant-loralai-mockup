#!/usr/bin/env python3
"""Convert downloaded Pexels sources to WebP 1600 + 800, each < 250 KB.
Applies the film-border crop to 25381424 (dining-lamps).
Usage: python3 convert-images.py
Reads /tmp/full/<id>-1600.<ext> and /tmp/cand/<id>-800.jpg (fallback for 800px).
Writes images/<slug>-1600.webp and images/<slug>-800.webp next to this script's site dir.
"""
import os, sys
from PIL import Image

SITE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SITE, "images")
os.makedirs(OUT, exist_ok=True)

# slug -> (pexels id, ext for 1600 source)
IMAGES = {
    "hero-broast": ("20408459", "jpg"),
    "broast-closeup": ("38915910", "jpg"),
    "broast-platter": ("14686443", "jpg"),
    "kebab-fire": ("25570427", "jpg"),
    "biryani-pot": ("9609856", "jpg"),
    "kebab-green": ("29173123", "jpg"),
    "roti-dark": ("12737802", "jpg"),
    "tea-mint": ("36228279", "jpg"),
    "spices-dark": ("31280796", "jpg"),
    "kitchen-seasoning": ("5779788", "jpg"),
    "grill-night": ("31459993", "jpg"),
    "dining-modern": ("29222614", "jpg"),
    "dining-booths": ("11923047", "jpg"),
    "dining-lamps": ("25381424", "jpg"),
    "broast-plate": ("12261162", "png"),
    "biryani-top": ("17696655", "jpg"),
    "dining-bulbs": ("4091080", "jpg"),
    "roti-fire": ("36840077", "jpg"),
}

FULL = "/tmp/full"
CAND = "/tmp/cand"
LIMIT = 250 * 1024

def load_source(pid, ext, width):
    """Return a PIL image at the requested width (1600 from /tmp/full, 800 from /tmp/cand)."""
    if width == 1600:
        path = os.path.join(FULL, f"{pid}-1600.{ext}")
    else:
        path = os.path.join(CAND, f"{pid}.jpg")
        if not os.path.exists(path):
            path = os.path.join(CAND, f"{pid}.png")
        if not os.path.exists(path):
            path = os.path.join(FULL, f"{pid}-1600.{ext}")
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGB")
    return im, path

def crop_film_borders(im):
    """25381424 has 'KODAK PORTRA 160' film edges; crop left 5% and right 6%."""
    w, h = im.size
    return im.crop((int(w * 0.05), 0, int(w * 0.94), h))

def save_webp(im, target_w, out_path):
    """Resize to target width (only downscale), then quality ladder until < 250 KB."""
    w, h = im.size
    if w > target_w:
        im = im.resize((target_w, int(h * target_w / w)), Image.LANCZOS)
    for q in (82, 76, 70, 62, 55):
        im.save(out_path, "WEBP", quality=q, method=6)
        if os.path.getsize(out_path) <= LIMIT:
            return q
    return q

def main():
    failures = []
    for slug, (pid, ext) in IMAGES.items():
        try:
            im1600, src = load_source(pid, ext, 1600)
            if pid == "25381424":
                im1600 = crop_film_borders(im1600)
            q = save_webp(im1600, 1600, os.path.join(OUT, f"{slug}-1600.webp"))
            im800, _ = load_source(pid, ext, 800)
            if pid == "25381424":
                im800 = crop_film_borders(im800)
            q8 = save_webp(im800, 800, os.path.join(OUT, f"{slug}-800.webp"))
            s16 = os.path.getsize(os.path.join(OUT, f"{slug}-1600.webp"))
            s8 = os.path.getsize(os.path.join(OUT, f"{slug}-800.webp"))
            with Image.open(os.path.join(OUT, f"{slug}-1600.webp")) as chk:
                dims = chk.size
            print(f"{slug}: 1600={s16//1024}KB q{q} {dims} | 800={s8//1024}KB q{q8}")
        except Exception as e:
            print(f"{slug}: FAIL {e}")
            failures.append(slug)
    if failures:
        print("FAILURES:", ", ".join(failures))
        sys.exit(1)
    print("All 18 images converted.")

if __name__ == "__main__":
    main()

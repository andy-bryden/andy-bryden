#!/usr/bin/env python3
"""
Batch-convert JPG images 101..122 to WebP, keeping the same names.
Originals are left untouched.

Usage:
  python convert_pride.py            # dry run
  python convert_pride.py --write    # convert
"""
import argparse, re
from pathlib import Path

SRC = r"C:\Users\Andy Bryden\source\repos\andy-bryden\images\pride"
FIRST, LAST = 101, 122

ap = argparse.ArgumentParser()
ap.add_argument("--src", default=SRC, help="Folder containing the JPG images")
ap.add_argument("--out", help="Output folder (default: same as --src)")
ap.add_argument("--quality", type=int, default=85, help="WebP quality (0-100)")
ap.add_argument("--write", action="store_true")
a = ap.parse_args()

src = Path(a.src)
out = Path(a.out) if a.out else src

if not src.is_dir():
    raise SystemExit(f"Source folder not found: {src}")

if a.write:
    from PIL import Image, ImageOps
    out.mkdir(parents=True, exist_ok=True)

found = set()
for f in sorted(src.iterdir()):
    # Matches 101.jpg, and also prefixed names such as pride_101.jpg
    m = re.fullmatch(r"(?:.*\D)?(\d{3})\.jpe?g", f.name, re.I)
    if not m or not FIRST <= int(m[1]) <= LAST:
        continue
    dest = out / f"{f.stem}.webp"
    found.add(int(m[1]))
    print(f"{f.name} -> {dest}")
    if a.write:
        with Image.open(f) as im:
            # Apply the camera's rotation flag so photos don't come out sideways
            ImageOps.exif_transpose(im).save(dest, "WEBP", quality=a.quality, method=6)

missing = [f"{i:03d}" for i in range(FIRST, LAST + 1) if i not in found]
if missing:
    print("Missing:", ", ".join(missing))

print(f"Matched {len(found)}/{LAST - FIRST + 1} images." + ("" if a.write else " Dry run - re-run with --write to apply."))

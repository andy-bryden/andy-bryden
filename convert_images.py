#!/usr/bin/env python3
"""
Batch-convert and rename Erysichthon_001..107 to WebP.
Originals in --src are left untouched.

Usage:
  python convert_images.py --src path/to/originals           # dry run
  python convert_images.py --src path/to/originals --write   # convert + rename
"""
import argparse, re, shutil
from pathlib import Path

MAP = {
    1: "ch01.12.webp", 2: "ch01.19.webp", 3: "ch01.27.webp", 4: "ch01.56.webp",
    5: "ch02.04.webp",
    6: "ch03.05.webp", 7: "ch03.14.webp", 8: "ch03.26.webp",
    9: "ch04.02.webp", 10: "ch04.08.webp", 11: "ch04.13.webp", 12: "ch04.14.webp", 13: "ch04.33.webp",
    14: "ch05.02.webp", 15: "ch05.14.webp", 16: "ch05.18.webp", 17: "ch05.21.webp", 18: "ch05.31.webp",
    19: "ch06.03.webp", 20: "ch06.07.webp", 21: "ch06.18.webp", 22: "ch06.23.webp",
    23: "ch07.01.webp", 24: "ch07.05.webp", 25: "ch07.11.webp", 26: "ch07.25.webp", 27: "ch07.35.webp", 28: "ch07.38.webp",
    29: "ch08.03.webp", 30: "ch08.27.webp", 31: "ch08.38.webp", 32: "ch08.45.webp",
    33: "ch09.04.webp", 34: "ch09.19.webp", 35: "ch09.32.webp", 36: "ch09.34.webp",
    37: "ch10.05.webp", 38: "ch10.44.webp", 39: "ch10.58.webp",
    40: "ch11.03.webp", 41: "ch11.09.webp", 42: "ch11.15.webp",
    43: "ch12.03.webp", 44: "ch12.12.webp", 45: "ch12.38.webp", 46: "ch12.68.webp",
    47: "ch13.04.webp", 48: "ch13.13.webp", 49: "ch13.26.webp", 50: "ch13.28.webp", 51: "ch13.30.webp", 52: "ch13.35.webp", 53: "ch13.47.webp",
    54: "ch14.03.webp", 55: "ch14.21.webp", 56: "ch14.27.webp", 57: "ch14.28.webp",
    58: "ch15.04.webp", 59: "ch15.17.webp", 60: "ch15.26.webp", 61: "ch15.32.webp", 62: "ch15.47.webp",
    63: "ch16.03.webp", 64: "ch16.12.webp", 65: "ch16.25.webp",
    66: "ch17.02.webp", 67: "ch17.16.webp", 68: "ch17.26.webp", 69: "ch17.28.webp", 70: "ch17.33.webp", 71: "ch17.38.webp", 72: "ch17.40.webp",
    73: "ch18.03.webp", 74: "ch18.06.webp", 75: "ch18.12.webp", 76: "ch18.17.webp", 77: "ch18.23.webp", 78: "ch18.29.webp", 79: "ch18.32.webp", 80: "ch18.34.webp", 81: "ch18.41.webp",
    82: "ch19.05.webp",
    83: "ch20.05.webp", 84: "ch20.11.webp", 85: "ch20.15.webp", 86: "ch20.46.webp",
    87: "ch21.03.webp", 88: "ch21.28.webp",
    89: "ch22.04.webp", 90: "ch22.12.webp", 91: "ch22.16.webp", 92: "ch22.19.webp", 93: "ch22.26.webp", 94: "ch22.29.webp", 95: "ch22.51.webp",
    96: "ch23.03.webp", 97: "ch23.06.webp", 98: "ch23.09.webp", 99: "ch23.12.webp", 100: "ch23.17.webp",
    101: "ch24.04.webp", 102: "ch24.17.webp", 103: "ch24.22.webp",
    104: "epilogue.03.webp", 105: "epilogue.15.webp", 106: "epilogue.33.webp", 107: "epilogue.35.webp",
}

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True, help="Folder containing Erysichthon_001..107")
ap.add_argument("--out", default="images/erysichthon", help="Output folder for WebP files")
ap.add_argument("--quality", type=int, default=85, help="WebP quality (0-100)")
ap.add_argument("--write", action="store_true")
a = ap.parse_args()

if a.write:
    from PIL import Image
    Path(a.out).mkdir(parents=True, exist_ok=True)

found = 0
for f in sorted(Path(a.src).iterdir()):
    m = re.fullmatch(r"erysichthon_(\d+)\.(webp|png|jpe?g)", f.name, re.I)
    if not m:
        continue
    idx = int(m[1])
    if idx not in MAP:
        print(f"SKIP (unmapped index {idx}): {f.name}")
        continue
    dest = Path(a.out) / MAP[idx]
    found += 1
    print(f"{f.name} -> {dest}")
    if a.write:
        if f.suffix.lower() == ".webp":
            shutil.copy2(f, dest)
        else:
            with Image.open(f) as im:
                im.save(dest, "WEBP", quality=a.quality, method=6)

print(f"Matched {found}/{len(MAP)} images." + ("" if a.write else " Dry run—re-run with --write to apply."))
#!/usr/bin/env python3
"""
Convert the JPG images in images/{lorch,pride,ghosts,ovid} to WebP.
Each WebP is saved next to its original with the same name
(images/lorch/lorch_01.jpg -> images/lorch/lorch_01.webp).
Originals are left untouched. Requires Pillow: pip install Pillow

Usage (run from the folder that contains "images"):
  python convert_to_webp.py              # dry run
  python convert_to_webp.py --write      # convert
  python convert_to_webp.py --write --overwrite   # redo existing WebPs
"""
import argparse
from pathlib import Path

FOLDERS = ["lorch", "pride", "ghosts", "ovid"]

ap = argparse.ArgumentParser()
ap.add_argument("--root", default="images", help="Folder containing the four image folders")
ap.add_argument("--quality", type=int, default=85, help="WebP quality (0-100)")
ap.add_argument("--write", action="store_true", help="Actually convert (default is a dry run)")
ap.add_argument("--overwrite", action="store_true", help="Replace existing WebP files")
a = ap.parse_args()

if a.write:
    from PIL import Image, ImageOps

done = skipped = failed = 0
for name in FOLDERS:
    folder = Path(a.root) / name
    if not folder.is_dir():
        print(f"MISSING folder: {folder}")
        continue

    for src in sorted(folder.iterdir()):
        if src.suffix.lower() not in (".jpg", ".jpeg"):
            continue
        dest = src.with_suffix(".webp")
        if dest.exists() and not a.overwrite:
            print(f"SKIP (exists): {dest}")
            skipped += 1
            continue

        print(f"{src} -> {dest.name}")
        if a.write:
            try:
                with Image.open(src) as im:
                    icc = im.info.get("icc_profile")
                    im = ImageOps.exif_transpose(im)  # keep camera rotation
                    if im.mode not in ("RGB", "CMYK"):
                        im = im.convert("RGB")
                    elif im.mode == "CMYK":
                        im, icc = im.convert("RGB"), None
                    im.save(dest, "WEBP", quality=a.quality, method=6, icc_profile=icc)
            except Exception as e:
                print(f"  FAILED: {e}")
                failed += 1
                continue
        done += 1

verb = "Converted" if a.write else "Would convert"
print(f"\n{verb} {done}, skipped {skipped}, failed {failed}."
      + ("" if a.write else " Dry run: re-run with --write to apply."))

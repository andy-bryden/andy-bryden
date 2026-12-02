#!/usr/bin/env python3
"""
Insert chXX.YY.webp and epilogue.YY.webp images into erysichthon.html.

XX = chapter number, YY = Nth text paragraph after the section header.
Only <p> lines count; <p class="scene-break"> lines and char-guide divs are skipped.
Image is placed AFTER paragraph YY.

Usage:
  python insert_images.py                 # dry run (report only)
  python insert_images.py --write         # writes html (backup saved as .bak)
"""
import argparse, re, shutil
from collections import defaultdict
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--html", default="erysichthon.html")
ap.add_argument("--dir", default="images/erysichthon")
ap.add_argument("--write", action="store_true")
a = ap.parse_args()

try:
    from PIL import Image
except ImportError:
    Image = None

html_path = Path(a.html)
img_dir = Path(a.dir)

# Collect images: chXX.YY.webp and epilogue.YY.webp
imgs = defaultdict(list)
for f in sorted(img_dir.glob("*.webp")):
    m_ch = re.fullmatch(r"ch(\d+)\.(\d+)[a-z]?\.webp", f.name, re.I)
    m_ep = re.fullmatch(r"epilogue\.(\d+)[a-z]?\.webp", f.name, re.I)
    if m_ch:
        imgs[(int(m_ch[1]), int(m_ch[2]))].append(f)
    elif m_ep:
        imgs[("epilogue", int(m_ep[1]))].append(f)
    else:
        print(f"SKIP (name doesn't match): {f.name}")

def figure(sec, f):
    size = ""
    if Image:
        try:
            with Image.open(f) as im:
                size = f' width="{im.width}" height="{im.height}"'
        except Exception:
            pass
    src = f"{a.dir.rstrip('/')}/{f.name}"
    label = "epilogue" if sec == "epilogue" else f"chapter {sec}"
    return (f'<figure class="scene-img"><img src="{src}" '
            f'alt="Erysichthon, {label}" loading="lazy" decoding="async"{size}></figure>')

HDR = re.compile(r'<div class="section-header" id="([^"]+)">')
PARA = re.compile(r'^\s*<p(?:\s[^>]*)?>')

lines = html_path.read_text(encoding="utf-8").split("\n")
out, sec, count, placed = [], None, 0, set()

for line in lines:
    h = HDR.search(line)
    if h:
        m = re.fullmatch(r"ch-(\d+)", h[1])
        if m:
            sec = int(m[1])
        elif h[1] == "epilogue":
            sec = "epilogue"
        else:
            sec = None
        count = 0
    out.append(line)
    if sec is None or h:
        continue
    if PARA.match(line) and "scene-break" not in line:
        count += 1
        for f in imgs.get((sec, count), []):
            out.append(figure(sec, f))
            placed.add(f.name)

# Report
all_names = {f.name for fs in imgs.values() for f in fs}
missed = sorted(all_names - placed)
print(f"Images found: {len(all_names)}  placed: {len(placed)}")
if missed:
    print("NOT PLACED (paragraph number out of range or section missing):")
    for n in missed:
        print("  ", n)

# CSS (once)
css = """
 /* Scene images */
 figure.scene-img { margin: 24px 0; text-align: center; }
 figure.scene-img img { display: block; max-width: 100%; height: auto; margin: 0 auto;
   border: 2px solid var(--rust); border-radius: 12px; }
"""
text = "\n".join(out)
if "figure.scene-img" not in text:
    text = text.replace("</style>", css + "</style>", 1)

if a.write:
    shutil.copy(html_path, html_path.with_suffix(".html.bak"))
    html_path.write_text(text, encoding="utf-8")
    print(f"Written {html_path} (backup: {html_path.with_suffix('.html.bak').name})")
else:
    print("Dry run. Re-run with --write to apply.")
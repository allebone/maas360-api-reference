#!/usr/bin/env python3
"""Draw the 1280x640 GitHub social preview banner from the built collection.

Usage: make_banner.py <collection.json> <out.png>

Counts and the guide version come from the collection, so the banner stays
current after each rebuild. Upload the result under Settings -> General ->
Social preview (GitHub has no API for it).
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 640
BG = (13, 17, 23)
GRID = (18, 23, 30)
PANEL = (22, 27, 34)
LINE = (48, 54, 61)
TEXT = (240, 246, 252)
MUTED = (139, 148, 158)
ACCENT = (56, 189, 248)
GREEN = (63, 185, 80)
ORANGE = (240, 136, 62)

# Helvetica Neue on macOS; DejaVu on most Linux systems; Pillow's built-in font otherwise.
FONT_CANDIDATES = {
    "bold": [("/System/Library/Fonts/HelveticaNeue.ttc", 1),
             ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0)],
    "regular": [("/System/Library/Fonts/HelveticaNeue.ttc", 0),
                ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0)],
}


def font(weight, size):
    for path, index in FONT_CANDIDATES[weight]:
        if Path(path).exists():
            return ImageFont.truetype(path, size, index=index)
    return ImageFont.load_default(size)


def collection_stats(path):
    col = json.loads(Path(path).read_text())

    def count(items):
        return sum(count(i["item"]) if "item" in i else 1 for i in items)

    version = re.search(r"v(\d+\.\d+)", col["info"]["name"])
    return count(col["item"]), len(col["item"]), version.group(1) if version else ""


def draw(requests, folders, guide_version, out):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    for y in range(256, 512, 32):
        d.line([(790, y), (W, y)], fill=GRID)

    d.rectangle([72, 96, 80, 248], fill=ACCENT)
    d.text((104, 92), "MaaS360 Web Services API", font=font("bold", 64), fill=TEXT)
    d.text((104, 176), "Every Endpoint, Ready To Run In Postman", font=font("regular", 36), fill=MUTED)

    x = 104
    for big, small in [(str(requests), "Requests"), (str(folders), "Folders"), ("Auto", "Sign-In")]:
        d.rounded_rectangle([x, 300, x + 200, 420], radius=14, fill=PANEL, outline=LINE, width=2)
        d.text((x + 22, 318), big, font=font("bold", 52), fill=ACCENT)
        d.text((x + 22, 380), small, font=font("regular", 24), fill=MUTED)
        x += 224

    y = 278
    for method, color, path in [("POST", ORANGE, "/auth/2.0/authenticate"),
                                ("GET", GREEN, "/devices/2.0/search"),
                                ("POST", ORANGE, "/actions/1.0/.../device")]:
        d.rounded_rectangle([820, y, 1208, y + 64], radius=12, fill=PANEL, outline=LINE, width=2)
        d.text((842, y + 18), method, font=font("bold", 24), fill=color)
        d.text((930, y + 20), path, font=font("regular", 22), fill=TEXT)
        y += 76

    d.line([(72, 520), (W - 72, 520)], fill=LINE, width=2)
    footer = f"Guide v{guide_version}  \u00b7  Validated On Every Change  \u00b7  MIT License"
    d.text((72, 548), footer, font=font("regular", 26), fill=MUTED)
    d.text((W - 72, 548), "Unofficial Community Project", font=font("regular", 26), fill=MUTED, anchor="ra")

    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)


def main():
    requests, folders, version = collection_stats(sys.argv[1])
    draw(requests, folders, version, sys.argv[2])
    print(f"banner: {requests} requests, {folders} folders, guide v{version} -> {sys.argv[2]}")


if __name__ == "__main__":
    main()

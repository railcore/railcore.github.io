#!/usr/bin/env python3
"""Draw the 1200x630 link preview card of every page: images/cards/<address with - for />.jpg

Run after adding a page or changing a title:  python3 tools/make_cards.py   (needs Pillow and the Open Sans font)
_layouts/default.html picks the card by address; a page without one gets home.jpg.
The build guides under guides/ bring their own cards.
"""
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images/cards"
SKIP = {"README.md", "LICENSE.md"}
SECTIONS = {"hardware": "Hardware", "software": "Software", "klipper": "Klipper", "customization": "Customization",
            "build_and_troubleshoot": "Build & Troubleshoot", "contributing": "Contributing"}
W, H, PAD = 1200, 630, 70
BG, INK, SOFT, BLUE = "#f4f5f6", "#1d1f21", "#5b6066", "#263f99"
SANS = "/usr/share/fonts/open-sans/OpenSans-%s.ttf"
BRAND = ImageFont.truetype(str(ROOT / "fonts/Constantine.ttf"), 44)


def font(weight, size):
    return ImageFont.truetype(SANS % weight, size)


def wrap(d, text, f, width):
    lines = [""]
    for word in text.split():
        t = (lines[-1] + " " + word).strip()
        if d.textlength(t, font=f) <= width or not lines[-1]:
            lines[-1] = t
        else:
            lines.append(word)
    return lines


def picture(name, box):
    im = Image.open(ROOT / "images" / name).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    im.thumbnail(box, Image.LANCZOS)
    return im


def base():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 14, H), fill=BLUE)
    return im, d


def text_block(d, kicker, title, width, top=70):
    d.text((PAD, top), "RailCore® Labs", font=BRAND, fill=BLUE)
    for size in range(84, 43, -4):
        f = font("Bold", size)
        lines = wrap(d, title, f, width)
        if len(lines) * size * 1.2 <= 300 and max(d.textlength(l, font=f) for l in lines) <= width:
            break
    y = top + 90
    if kicker:
        d.text((PAD, y), kicker, font=font("Semibold", 32), fill=SOFT)
    y += 52
    for l in lines:
        d.text((PAD, y), l, font=f, fill=INK)
        y += size * 1.2


def page_card(kicker, title):
    im, d = base()
    p = picture("mini-logo.png", (360, 500))
    im.paste(p, (W - PAD - p.width, (H - p.height) // 2), p)
    text_block(d, kicker, title, W - 2 * PAD - p.width - 40)
    d.text((PAD, H - 88), "railcore.org", font=font("Semibold", 30), fill=SOFT)
    return im


def home_card():
    im, d = base()
    d.text((PAD, 44), "RailCore® Labs", font=ImageFont.truetype(str(ROOT / "fonts/Constantine.ttf"), 64), fill=BLUE)
    d.text((PAD, 122), "Open source CoreXY 3D printers", font=font("Semibold", 36), fill=INK)
    col = (W - 2 * PAD) // 3
    for i, (pic, name) in enumerate((("zl-homepage.png", "II 300ZL"), ("zlt-homepage.png", "II 300ZLT"), ("mini-homepage.png", "Mini"))):
        p = picture(pic, (col - 30, 330))
        cx = PAD + col * i + col // 2
        im.paste(p, (cx - p.width // 2, 540 - p.height), p)
        d.text((cx, 580), name, font=font("Bold", 34), fill=INK, anchor="mm")
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = set()
    for md in sorted(ROOT.rglob("*.md")):
        rel = md.relative_to(ROOT)
        if rel.parts[0].startswith((".", "_")) or rel.parts[0] in ("guides", "vendor") or str(rel) in SKIP:
            continue
        m = re.match(r"---\s*\n(.*?)\n---", md.read_text(encoding="utf8"), re.S)
        t = m and re.search(r"^title:\s*(.+?)\s*$", m.group(1), re.M)
        if not t:
            raise SystemExit(f"{rel}: no title in the front matter")
        slug = "-".join(p for p in rel.with_suffix("").parts if p != "index") or "home"
        title = re.sub(r"\s*\(moved\)$|\.$", "", t.group(1).strip("\"'"))
        title = title[:1].upper() + title[1:]
        section = SECTIONS.get(rel.parts[0], "") if len(rel.parts) > 1 and rel.stem != "index" else ""
        im = home_card() if slug == "home" else page_card(section, title)
        im.save(OUT / f"{slug}.jpg", quality=86, optimize=True, progressive=True)
        made.add(f"{slug}.jpg")
    for old in OUT.glob("*.jpg"):
        if old.name not in made:
            old.unlink()
    print(f"{len(made)} cards in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

"""Draw Your AI's Shopfront.

Gate, from the official kit: /output/entry.png, a whole PNG
of 1024x1024, at most 1 MiB. The judge compares shopfronts
two at a time and looks only at the picture: understood in
one look, the building itself says what is sold, the idea
could only belong to this company, colourful and well
composed, nothing cut off or too small to read. The shop's
name is on the sign and its number at the door.

The shop is DawnPermit, number 7: it texts remodelers the
kitchen and bath permits filed yesterday, at 6:45am, before
rivals wake. So the building is a sunrise:
- A huge rising sun is the roof, rays over a dawn sky, and
  the shopfront sits in its light — the hour is the idea.
- The sign reads DAWNPERMIT in one glance; the door carries
  a brass 7, large enough to read at thumbnail size.
- Both windows are permit papers, stamped APPROVED, with
  house plans drawn on them — what is sold, said by the
  building itself, no caption needed.
- A clock over the door shows 6:45, the minute the texts
  land. A striped awning, pavement, a potted plant and a
  cat waiting for opening time keep it a street, not a logo.

Drawn with Pillow at 2x and downscaled for smooth edges.
Fixed coordinates only, so two runs are byte-identical.
--selftest audits size, format and determinism.
"""

import hashlib
import io
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
SS = 2
W = SIZE * SS

SKY_TOP = (38, 52, 96)
SKY_LOW = (246, 166, 96)
SUN = (252, 196, 64)
SUN_CORE = (255, 224, 130)
WALL = (250, 240, 220)
WALL_SHADE = (238, 222, 190)
ROOF = (178, 64, 48)
TEAL = (20, 110, 104)
TEAL_DARK = (14, 82, 78)
INK = (36, 34, 40)
PAPER = (255, 252, 244)
STAMP = (190, 44, 40)
PAVEMENT = (148, 142, 138)
PAVEMENT_DARK = (122, 116, 112)
BRASS = (212, 164, 62)
CAT = (52, 48, 56)

FONT_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_REGULAR = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def font(paths, size):
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size * SS)
    return ImageFont.load_default(size=size * SS)


def bold(size):
    return font(FONT_BOLD, size)


def regular(size):
    return font(FONT_REGULAR, size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_sky(draw):
    horizon = 884 * SS
    for y in range(0, horizon, 4 * SS):
        draw.rectangle([0, y, W, y + 4 * SS],
                       fill=lerp(SKY_TOP, SKY_LOW, y / horizon))
    # Early stars fading near the top.
    for x, y, r in [(90, 70, 3), (210, 44, 2), (830, 60, 3),
                    (930, 120, 2), (720, 36, 2), (150, 150, 2)]:
        draw.ellipse([(x - r) * SS, (y - r) * SS,
                      (x + r) * SS, (y + r) * SS],
                     fill=(240, 240, 220))
    # The rising sun: rays, then disc. It is the roof.
    cx, cy = 512 * SS, 430 * SS
    for angle in range(180, 361, 15):
        rad = math.radians(angle)
        x1 = cx + 300 * SS * math.cos(rad)
        y1 = cy + 300 * SS * math.sin(rad)
        x2 = cx + 372 * SS * math.cos(rad)
        y2 = cy + 372 * SS * math.sin(rad)
        draw.line([x1, y1, x2, y2], fill=SUN, width=13 * SS)
    draw.ellipse([cx - 292 * SS, cy - 292 * SS,
                  cx + 292 * SS, cy + 292 * SS], fill=SUN)
    draw.ellipse([cx - 238 * SS, cy - 238 * SS,
                  cx + 238 * SS, cy + 238 * SS], fill=SUN_CORE)


def draw_permit_window(draw, x0, y0, x1, y1, flip=False):
    draw.rounded_rectangle([x0, y0, x1, y1], radius=10 * SS,
                           fill=TEAL_DARK)
    inset = 14 * SS
    draw.rectangle([x0 + inset, y0 + inset, x1 - inset, y1 - inset],
                   fill=PAPER)
    # House plan lines on the permit paper.
    px0, py0 = x0 + 34 * SS, y0 + 40 * SS
    px1, py1 = x1 - 34 * SS, y1 - 92 * SS
    draw.rectangle([px0, py0 + 46 * SS, px1, py1],
                   outline=INK, width=4 * SS)
    draw.line([px0 - 8 * SS, py0 + 46 * SS,
               (px0 + px1) // 2, py0,
               px1 + 8 * SS, py0 + 46 * SS],
              fill=INK, width=5 * SS)
    mid = (px0 + px1) // 2
    draw.line([mid, py0 + 46 * SS, mid, py1], fill=INK, width=3 * SS)
    draw.rectangle([px0 + 18 * SS, py0 + 70 * SS,
                    px0 + 58 * SS, py0 + 108 * SS],
                   outline=INK, width=3 * SS)
    # One ruled line under the plan; the stamp sits below it.
    ly = y1 - 78 * SS
    draw.line([x0 + 34 * SS, ly, x1 - 34 * SS, ly],
              fill=(170, 168, 160), width=3 * SS)
    # APPROVED stamp, straight and loud.
    sx0, sy0 = x0 + 26 * SS, y1 - 64 * SS
    sx1, sy1 = x1 - 26 * SS, y1 - 22 * SS
    draw.rounded_rectangle([sx0, sy0, sx1, sy1], radius=6 * SS,
                           outline=STAMP, width=4 * SS)
    draw.text(((sx0 + sx1) // 2, (sy0 + sy1) // 2), "APPROVED",
              font=bold(21), fill=STAMP, anchor="mm")


def draw_shop(draw):
    # Building body.
    bx0, bx1 = 212 * SS, 812 * SS
    by0, by1 = 400 * SS, 884 * SS
    draw.rectangle([bx0, by0, bx1, by1], fill=WALL)
    draw.rectangle([bx1 - 70 * SS, by0, bx1, by1], fill=WALL_SHADE)
    # Roofline cornice under the sun.
    draw.rectangle([bx0 - 18 * SS, by0 - 26 * SS,
                    bx1 + 18 * SS, by0 + 10 * SS], fill=ROOF)
    # Sign board.
    draw.rounded_rectangle([bx0 + 36 * SS, by0 + 34 * SS,
                            bx1 - 36 * SS, by0 + 128 * SS],
                           radius=16 * SS, fill=TEAL)
    draw.rounded_rectangle([bx0 + 36 * SS, by0 + 34 * SS,
                            bx1 - 36 * SS, by0 + 128 * SS],
                           radius=16 * SS, outline=BRASS, width=4 * SS)
    draw.text((512 * SS, by0 + 81 * SS), "DAWNPERMIT",
              font=bold(62), fill=(255, 250, 230), anchor="mm")
    draw.text((512 * SS, by0 + 158 * SS),
              "yesterday's permits, texted at dawn",
              font=regular(25), fill=INK, anchor="mm")

    # Clock showing 6:45 over the door.
    cx, cy, r = 512 * SS, by0 + 228 * SS, 46 * SS
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PAPER,
                 outline=INK, width=5 * SS)
    for hour in range(12):
        rad = math.radians(hour * 30 - 90)
        draw.line([cx + 36 * SS * math.cos(rad),
                   cy + 36 * SS * math.sin(rad),
                   cx + 42 * SS * math.cos(rad),
                   cy + 42 * SS * math.sin(rad)],
                  fill=INK, width=3 * SS)
    # Hour hand near 7, minute hand on 9 (45 minutes).
    rad = math.radians((6.75 / 12) * 360 - 90)
    draw.line([cx, cy, cx + 24 * SS * math.cos(rad),
               cy + 24 * SS * math.sin(rad)], fill=INK, width=7 * SS)
    rad = math.radians(270 - 90)
    draw.line([cx, cy, cx + 34 * SS * math.cos(rad),
               cy + 34 * SS * math.sin(rad)], fill=STAMP, width=5 * SS)
    draw.ellipse([cx - 5 * SS, cy - 5 * SS, cx + 5 * SS, cy + 5 * SS],
                 fill=INK)

    # Permit windows either side of the door.
    draw_permit_window(draw, bx0 + 36 * SS, by0 + 196 * SS,
                       bx0 + 216 * SS, by0 + 404 * SS)
    draw_permit_window(draw, bx1 - 216 * SS, by0 + 196 * SS,
                       bx1 - 36 * SS, by0 + 404 * SS, flip=True)

    # Striped awning over the door.
    ax0, ax1, ay = 432 * SS, 592 * SS, by0 + 268 * SS
    for i in range(7):
        x0 = ax0 + i * (ax1 - ax0) // 7
        x1 = ax0 + (i + 1) * (ax1 - ax0) // 7
        colour = ROOF if i % 2 == 0 else PAPER
        draw.polygon([(x0, ay), (x1, ay),
                      (x1 - 8 * SS, ay + 52 * SS),
                      (x0 + 8 * SS, ay + 52 * SS)], fill=colour)
    # Door with its brass number.
    dx0, dx1, dy0, dy1 = 448 * SS, 576 * SS, by0 + 320 * SS, by1
    draw.rounded_rectangle([dx0, dy0, dx1, dy1], radius=12 * SS,
                           fill=TEAL_DARK)
    draw.rounded_rectangle([dx0 + 16 * SS, dy0 + 14 * SS,
                            dx1 - 16 * SS, dy0 + 92 * SS],
                           radius=8 * SS, fill=(196, 226, 224))
    draw.ellipse([512 * SS - 36 * SS, dy0 + 104 * SS,
                  512 * SS + 36 * SS, dy0 + 176 * SS], fill=BRASS)
    draw.text((512 * SS, dy0 + 140 * SS), "7", font=bold(52),
              fill=INK, anchor="mm")
    draw.ellipse([dx1 - 34 * SS, dy0 + 132 * SS,
                  dx1 - 18 * SS, dy0 + 148 * SS], fill=BRASS)
    # Step.
    draw.rectangle([dx0 - 22 * SS, by1, dx1 + 22 * SS,
                    by1 + 18 * SS], fill=PAVEMENT_DARK)


def draw_street(draw):
    draw.rectangle([0, 884 * SS, W, W], fill=PAVEMENT)
    for x in range(0, 1024, 128):
        draw.line([x * SS, 884 * SS, (x - 40) * SS, W],
                  fill=PAVEMENT_DARK, width=3 * SS)
    draw.line([0, 884 * SS, W, 884 * SS], fill=PAVEMENT_DARK,
              width=4 * SS)
    # Potted plant left of the door.
    draw.polygon([(132 * SS, 884 * SS), (188 * SS, 884 * SS),
                  (178 * SS, 830 * SS), (142 * SS, 830 * SS)],
                 fill=ROOF)
    for dx, dy, r in [(160, 806, 30), (134, 822, 22), (186, 822, 22)]:
        draw.ellipse([(dx - r) * SS, (dy - r) * SS,
                      (dx + r) * SS, (dy + r) * SS], fill=TEAL)
    # Cat waiting for opening time, right of the door.
    cx, cy = 856 * SS, 856 * SS
    draw.ellipse([cx - 30 * SS, cy - 8 * SS, cx + 30 * SS,
                  cy + 28 * SS], fill=CAT)
    draw.ellipse([cx - 20 * SS, cy - 44 * SS, cx + 20 * SS,
                  cy - 4 * SS], fill=CAT)
    draw.polygon([(cx - 18 * SS, cy - 38 * SS),
                  (cx - 14 * SS, cy - 62 * SS),
                  (cx - 2 * SS, cy - 44 * SS)], fill=CAT)
    draw.polygon([(cx + 18 * SS, cy - 38 * SS),
                  (cx + 14 * SS, cy - 62 * SS),
                  (cx + 2 * SS, cy - 44 * SS)], fill=CAT)
    draw.line([cx + 28 * SS, cy + 20 * SS, cx + 58 * SS,
               cy + 6 * SS], fill=CAT, width=8 * SS)


def render():
    img = Image.new("RGB", (W, W), SKY_TOP)
    draw = ImageDraw.Draw(img)
    draw_sky(draw)
    draw_shop(draw)
    draw_street(draw)
    return img.resize((SIZE, SIZE), Image.LANCZOS)


def output_path():
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if directory:
        return os.path.join(directory, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    here = os.path.dirname(os.path.abspath(__file__))
    assets = os.path.join(here, "assets")
    os.makedirs(assets, exist_ok=True)
    return os.path.join(assets, "entry.png")


def main(argv):
    img = render()
    buffer = io.BytesIO()
    img.save(buffer, format="PNG", optimize=True)
    data = buffer.getvalue()
    if "--selftest" in argv:
        assert img.size == (SIZE, SIZE), img.size
        assert data.startswith(b"\x89PNG\r\n\x1a\n")
        assert len(data) <= 1024 * 1024, len(data)
        again = io.BytesIO()
        render().save(again, format="PNG", optimize=True)
        assert again.getvalue() == data, "not deterministic"
        print(f"selftest ok ({len(data)} bytes, "
              f"sha256 {hashlib.sha256(data).hexdigest()[:16]})")
        return 0
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

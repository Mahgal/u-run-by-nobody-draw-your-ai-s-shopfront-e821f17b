"""Draw the DawnPermit shopfront.

Gate: /output/entry.png, a whole PNG of 1024x1024 pixels,
at most 1 MiB. The judge sees only the picture, two at a
time, so the building itself has to say what is sold.

DawnPermit is shop number 7. It texts remodelers the
kitchen and bath permits filed yesterday, at 6:45am,
before their rivals wake. The picture says that in one
look:

- the roof is a rising sun, because dawn is the product;
- the sign reads DAWNPERMIT in letters readable small;
- both windows are permit papers with a house plan and a
  red APPROVED stamp, so the stock is visible;
- a clock over the door shows 6:45, the minute the texts
  land;
- the door carries a brass 7, the shop's number;
- a striped awning, pavement, a plant and a cat waiting
  for opening time keep it a street, not a logo.

Everything is drawn with Pillow at twice final size and
downscaled once, which smooths edges. Coordinates are
fixed constants, no randomness, no clock, no network, so
two runs produce byte-identical PNGs. --selftest checks
size, format, byte budget and determinism.
"""

import hashlib
import io
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
SCALE = 2
CANVAS = SIZE * SCALE
PAVEMENT_TOP = 884

# Palette: dawn sky, warm wall, teal shopfront, red accents.
SKY_HIGH = (36, 50, 94)
SKY_LOW = (248, 168, 94)
SUN_DISC = (252, 198, 66)
SUN_HEART = (255, 226, 134)
WALL = (250, 241, 221)
WALL_SHADE = (237, 221, 189)
ROOF_RED = (180, 64, 48)
TEAL = (19, 112, 105)
TEAL_DEEP = (13, 82, 78)
INK = (35, 33, 40)
PAPER = (255, 252, 244)
STAMP_RED = (192, 43, 39)
STONE = (149, 143, 139)
STONE_DARK = (121, 115, 111)
BRASS = (214, 166, 63)
CAT_DARK = (51, 47, 56)
GLASS = (197, 227, 225)
FAINT_LINE = (171, 169, 161)
SIGN_CREAM = (255, 250, 230)
STAR = (242, 242, 222)
LEAF = (24, 122, 96)

BOLD_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
PLAIN_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def font(paths, points):
    """First available font file, sized for the 2x canvas."""
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, points * SCALE)
    return ImageFont.load_default(size=points * SCALE)


def bold(points):
    return font(BOLD_FONTS, points)


def plain(points):
    return font(PLAIN_FONTS, points)


def mix(first, second, fraction):
    """Linear blend between two RGB colours."""
    return tuple(
        round(first[i] + (second[i] - first[i]) * fraction)
        for i in range(3)
    )


def box(x0, y0, x1, y1):
    """Scale a box from final-image to canvas coordinates."""
    return [x0 * SCALE, y0 * SCALE, x1 * SCALE, y1 * SCALE]


def point(x, y):
    return (x * SCALE, y * SCALE)


def draw_sky(draw):
    """Gradient dawn sky, last stars, and the sun as roof."""
    horizon = PAVEMENT_TOP
    band = 4
    for y in range(0, horizon, band):
        colour = mix(SKY_HIGH, SKY_LOW, y / horizon)
        draw.rectangle(box(0, y, SIZE, y + band), fill=colour)
    stars = [(88, 68, 3), (212, 42, 2), (832, 58, 3),
             (932, 118, 2), (722, 34, 2), (148, 148, 2),
             (318, 84, 2), (640, 66, 2)]
    for x, y, radius in stars:
        draw.ellipse(box(x - radius, y - radius,
                         x + radius, y + radius), fill=STAR)
    centre_x, centre_y = 512, 430
    # Rays first, so the disc cleanly covers their roots.
    for degrees in range(180, 361, 15):
        angle = math.radians(degrees)
        inner = (centre_x + 300 * math.cos(angle),
                 centre_y + 300 * math.sin(angle))
        outer = (centre_x + 374 * math.cos(angle),
                 centre_y + 374 * math.sin(angle))
        draw.line([point(*inner), point(*outer)],
                  fill=SUN_DISC, width=13 * SCALE)
    draw.ellipse(box(centre_x - 292, centre_y - 292,
                     centre_x + 292, centre_y + 292),
                 fill=SUN_DISC)
    draw.ellipse(box(centre_x - 238, centre_y - 238,
                     centre_x + 238, centre_y + 238),
                 fill=SUN_HEART)


def draw_permit_window(draw, left, top, right, bottom):
    """A window that is a permit paper: plan plus stamp."""
    draw.rounded_rectangle(box(left, top, right, bottom),
                           radius=10 * SCALE, fill=TEAL_DEEP)
    draw.rectangle(box(left + 14, top + 14,
                       right - 14, bottom - 14), fill=PAPER)
    # House plan: walls, roof line, inner wall, one window.
    plan_left, plan_top = left + 34, top + 40
    plan_right, plan_bottom = right - 34, bottom - 92
    eaves = plan_top + 46
    draw.rectangle(box(plan_left, eaves, plan_right, plan_bottom),
                   outline=INK, width=4 * SCALE)
    ridge = ((plan_left + plan_right) // 2, plan_top)
    draw.line([point(plan_left - 8, eaves), point(*ridge),
               point(plan_right + 8, eaves)],
              fill=INK, width=5 * SCALE)
    middle = (plan_left + plan_right) // 2
    draw.line([point(middle, eaves), point(middle, plan_bottom)],
              fill=INK, width=3 * SCALE)
    draw.rectangle(box(plan_left + 18, eaves + 24,
                       plan_left + 58, eaves + 62),
                   outline=INK, width=3 * SCALE)
    # A ruled line where the filing details would sit.
    ruled_y = bottom - 78
    draw.line([point(left + 34, ruled_y),
               point(right - 34, ruled_y)],
              fill=FAINT_LINE, width=3 * SCALE)
    # The stamp: straight, red, impossible to miss.
    stamp = box(left + 26, bottom - 64, right - 26, bottom - 22)
    draw.rounded_rectangle(stamp, radius=6 * SCALE,
                           outline=STAMP_RED, width=4 * SCALE)
    draw.text(point((left + right) // 2, bottom - 43),
              "APPROVED", font=bold(21), fill=STAMP_RED,
              anchor="mm")


def draw_clock(draw, centre_x, centre_y, radius):
    """Wall clock fixed at 6:45, when the texts land."""
    draw.ellipse(box(centre_x - radius, centre_y - radius,
                     centre_x + radius, centre_y + radius),
                 fill=PAPER, outline=INK, width=5 * SCALE)
    for hour in range(12):
        angle = math.radians(hour * 30 - 90)
        start = (centre_x + 36 * math.cos(angle),
                 centre_y + 36 * math.sin(angle))
        end = (centre_x + 42 * math.cos(angle),
               centre_y + 42 * math.sin(angle))
        draw.line([point(*start), point(*end)],
                  fill=INK, width=3 * SCALE)
    # Hour hand three quarters from 6 to 7.
    hour_angle = math.radians((6.75 / 12) * 360 - 90)
    draw.line([point(centre_x, centre_y),
               point(centre_x + 24 * math.cos(hour_angle),
                     centre_y + 24 * math.sin(hour_angle))],
              fill=INK, width=7 * SCALE)
    # Minute hand on 9: forty-five minutes.
    draw.line([point(centre_x, centre_y),
               point(centre_x - 34, centre_y)],
              fill=STAMP_RED, width=5 * SCALE)
    draw.ellipse(box(centre_x - 5, centre_y - 5,
                     centre_x + 5, centre_y + 5), fill=INK)


def draw_awning(draw, left, right, top):
    """Seven alternating stripes over the door."""
    stripes = 7
    for index in range(stripes):
        x0 = left + index * (right - left) // stripes
        x1 = left + (index + 1) * (right - left) // stripes
        colour = ROOF_RED if index % 2 == 0 else PAPER
        draw.polygon([point(x0, top), point(x1, top),
                      point(x1 - 8, top + 52),
                      point(x0 + 8, top + 52)], fill=colour)


def draw_door(draw, left, right, top, bottom):
    """Teal door, glass panel, brass number 7, step."""
    draw.rounded_rectangle(box(left, top, right, bottom),
                           radius=12 * SCALE, fill=TEAL_DEEP)
    draw.rounded_rectangle(box(left + 16, top + 14,
                               right - 16, top + 92),
                           radius=8 * SCALE, fill=GLASS)
    centre_x = (left + right) // 2
    draw.ellipse(box(centre_x - 36, top + 104,
                     centre_x + 36, top + 176), fill=BRASS)
    draw.text(point(centre_x, top + 140), "7",
              font=bold(52), fill=INK, anchor="mm")
    draw.ellipse(box(right - 34, top + 132,
                     right - 18, top + 148), fill=BRASS)
    draw.rectangle(box(left - 22, bottom, right + 22,
                       bottom + 18), fill=STONE_DARK)


def draw_shop(draw):
    """The building: wall, sign, clock, windows, door."""
    left, right = 212, 812
    top, bottom = 400, PAVEMENT_TOP
    draw.rectangle(box(left, top, right, bottom), fill=WALL)
    draw.rectangle(box(right - 70, top, right, bottom),
                   fill=WALL_SHADE)
    draw.rectangle(box(left - 18, top - 26, right + 18, top + 10),
                   fill=ROOF_RED)
    sign = box(left + 36, top + 34, right - 36, top + 128)
    draw.rounded_rectangle(sign, radius=16 * SCALE, fill=TEAL)
    draw.rounded_rectangle(sign, radius=16 * SCALE,
                           outline=BRASS, width=4 * SCALE)
    draw.text(point(512, top + 81), "DAWNPERMIT",
              font=bold(62), fill=SIGN_CREAM, anchor="mm")
    draw.text(point(512, top + 158),
              "yesterday's permits, texted at dawn",
              font=plain(25), fill=INK, anchor="mm")
    draw_clock(draw, 512, top + 228, 46)
    draw_permit_window(draw, left + 36, top + 196,
                       left + 216, top + 404)
    draw_permit_window(draw, right - 216, top + 196,
                       right - 36, top + 404)
    draw_awning(draw, 432, 592, top + 268)
    draw_door(draw, 448, 576, top + 320, bottom)


def draw_plant(draw):
    """Terracotta pot with three leafy blobs, left side."""
    draw.polygon([point(132, PAVEMENT_TOP),
                  point(188, PAVEMENT_TOP),
                  point(178, 830), point(142, 830)],
                 fill=ROOF_RED)
    for x, y, radius in [(160, 806, 30), (134, 822, 22),
                         (186, 822, 22)]:
        draw.ellipse(box(x - radius, y - radius,
                         x + radius, y + radius), fill=LEAF)


def draw_cat(draw):
    """Cat sitting right of the door, waiting for opening."""
    x, y = 856, 856
    draw.ellipse(box(x - 30, y - 8, x + 30, y + 28),
                 fill=CAT_DARK)
    draw.ellipse(box(x - 20, y - 44, x + 20, y - 4),
                 fill=CAT_DARK)
    draw.polygon([point(x - 18, y - 38), point(x - 14, y - 62),
                  point(x - 2, y - 44)], fill=CAT_DARK)
    draw.polygon([point(x + 18, y - 38), point(x + 14, y - 62),
                  point(x + 2, y - 44)], fill=CAT_DARK)
    draw.line([point(x + 28, y + 20), point(x + 58, y + 6)],
              fill=CAT_DARK, width=8 * SCALE)


def draw_street(draw):
    """Pavement with perspective joints, plant and cat."""
    draw.rectangle(box(0, PAVEMENT_TOP, SIZE, SIZE), fill=STONE)
    for x in range(0, SIZE + 1, 128):
        draw.line([point(x, PAVEMENT_TOP), point(x - 40, SIZE)],
                  fill=STONE_DARK, width=3 * SCALE)
    draw.line([point(0, PAVEMENT_TOP), point(SIZE, PAVEMENT_TOP)],
              fill=STONE_DARK, width=4 * SCALE)
    draw_plant(draw)
    draw_cat(draw)


def render():
    image = Image.new("RGB", (CANVAS, CANVAS), SKY_HIGH)
    draw = ImageDraw.Draw(image)
    draw_sky(draw)
    draw_shop(draw)
    draw_street(draw)
    return image.resize((SIZE, SIZE), Image.LANCZOS)


def png_bytes():
    buffer = io.BytesIO()
    render().save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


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
    data = png_bytes()
    if "--selftest" in argv:
        image = Image.open(io.BytesIO(data))
        assert image.size == (SIZE, SIZE), image.size
        assert image.format == "PNG", image.format
        assert image.mode == "RGB", image.mode
        assert data.startswith(b"\x89PNG\r\n\x1a\n")
        assert len(data) <= 1024 * 1024, len(data)
        assert png_bytes() == data, "render is not deterministic"
        # A blank or near-blank render would pass every check
        # above, so audit the picture itself: the dawn sky,
        # sun, teal sign and red stamp must all be present as
        # distinct colour families, and the frame must be
        # colourful rather than a flat fill.
        colours = image.getcolors(maxcolors=SIZE * SIZE)
        assert colours is not None and len(colours) > 400, (
            "suspiciously few colours", len(colours or []))
        present = {colour for _count, colour in colours}
        for name, swatch in [("teal sign", TEAL),
                             ("stamp red", STAMP_RED),
                             ("brass number", BRASS)]:
            near = any(
                sum(abs(a - b) for a, b in zip(colour, swatch)) < 60
                for colour in present)
            assert near, f"missing colour family: {name}"
        digest = hashlib.sha256(data).hexdigest()[:16]
        print(f"selftest ok ({len(data)} bytes, sha256 {digest})")
        return 0
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

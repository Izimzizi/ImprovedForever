"""The Binding tab's controller (ic_controller, 512 x 256): a gamepad body in
the panel's dark fill and bronze rim, its shoulders and triggers as
separate pieces above it, and recesses where the D-pad, the face buttons,
the sticks, the touchpad and the small buttons sit. The game's glyphs are
laid over it in game (BindEditor.lua, whose SPOTS match the places here).

ic_controller_steam (512 x 256): the 2026 Steam Controller, its outline and its
buttons' places taken from Valve's CAD model of it (STEAM_OUTLINE): the D-pad
and the face buttons outside the sticks, View / Menu above, the Steam button
between, the two square trackpads below with Quick Access between them, the
triggers behind the bumpers, and the four back buttons drawn as tabs off the
grips (BindEditor.lua's SPOTS' steam places).

Run: python3 tools/make_controller.py   (needs Pillow)
"""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "..", "ImprovedForever", "textures")
W, H, SS = 512, 256, 4

FILL = (22, 17, 12, 225)
RIM = (122, 93, 54, 255)
BEVEL = (74, 58, 38, 255)
WELL = (9, 7, 5, 235)
WELL_RIM = (90, 70, 46, 255)


def s(v):
    return [x * SS for x in v]


def mask():
    return Image.new("L", (W * SS, H * SS), 0)


def body():
    m = mask()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle(s((64, 60, 448, 178)), radius=48 * SS, fill=255)
    # The grips: thick round-ended strokes down and out
    for (x1, y1), (x2, y2) in (((118, 132), (100, 206)), ((394, 132), (412, 206))):
        d.line(s((x1, y1, x2, y2)), fill=255, width=80 * SS)
        for x, y in ((x1, y1), (x2, y2)):
            d.ellipse(s((x - 40, y - 40, x + 40, y + 40)), fill=255)
    return m


def piece(box, radius):
    m = mask()
    ImageDraw.Draw(m).rounded_rectangle(s(box), radius=radius * SS, fill=255)
    return m


def erode(m, px):
    return m.filter(ImageFilter.MinFilter(px * 2 * SS + 1)) if px else m


def paint(img, m, fill, rim, bevel=None, width=3):
    """A shape: its fill, a rim `width` wide, a 1 px bevel inside the rim."""
    inner = erode(m, width)
    img.paste(Image.new("RGBA", img.size, fill), (0, 0), inner)
    img.paste(Image.new("RGBA", img.size, rim), (0, 0), ImageChops.subtract(m, inner))
    if bevel:
        img.paste(Image.new("RGBA", img.size, bevel), (0, 0), ImageChops.subtract(inner, erode(m, width + 1)))


def well(img, box, radius, round_=False):
    m = mask()
    d = ImageDraw.Draw(m)
    if round_:
        d.ellipse(s(box), fill=255)
    else:
        d.rounded_rectangle(s(box), radius=radius * SS, fill=255)
    paint(img, m, WELL, WELL_RIM, width=2)


def main():
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    # Triggers, then shoulders, then the body over their lower edges
    for box in ((108, 6, 188, 38), (324, 6, 404, 38)):
        paint(img, piece(box, 14), FILL, RIM, BEVEL)
    for box in ((98, 40, 198, 72), (314, 40, 414, 72)):
        paint(img, piece(box, 12), FILL, RIM, BEVEL)
    paint(img, body(), FILL, RIM, BEVEL)
    # Recesses: D-pad, face buttons, sticks, touchpad, the small buttons
    well(img, (128 - 44, 110 - 44, 128 + 44, 110 + 44), 0, True)
    well(img, (384 - 46, 110 - 46, 384 + 46, 110 + 46), 0, True)
    for x in (196, 316):
        well(img, (x - 30, 158 - 30, x + 30, 158 + 30), 0, True)
    well(img, (206, 68, 306, 124), 10)
    for x in (178, 334):
        well(img, (x - 14, 66, x + 14, 82), 8)
    well(img, (256 - 11, 148 - 11, 256 + 11, 148 + 11), 0, True)
    img.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "ic_controller.tga"))
    print("wrote ic_controller")
    steam()


# The Steam Controller's outline, its left half (the drawing's pixels, y down), traced from Valve's
# CAD model of it (sc_solid_stl_20260429.stl, the front seen straight on: 0.294 px a model pixel),
# the right half its mirror. The bumpers are the bumps at its top corners.
STEAM_OUTLINE = [
    (167.8, 44.6), (155.7, 48.1), (149.9, 51.6), (145.5, 56.9), (143.7, 62.2), (136.9, 71),
    (134.3, 76.3), (128.1, 95.7), (119.3, 127.5), (113.4, 152.2), (110.5, 168.1), (108.4, 187.5),
    (108.4, 203.3), (110.2, 217.5), (112.8, 226.3), (115.2, 231.6), (118.7, 236.9), (123.7, 242.2),
    (129, 245.7), (139.6, 249.2), (154, 249.2), (160.2, 245.7), (163.1, 242.2), (170.4, 228),
    (172.8, 224.5), (177.2, 219.2), (179.3, 217.5), (181.6, 215.7), (186, 213.9), (256, 212.2),
    (256, 49.9), (191.6, 48.1), (190.4, 46.4), (188.1, 44.6),
]


def steam_body():
    m = mask()
    d = ImageDraw.Draw(m)
    d.polygon([(x * SS, y * SS) for x, y in STEAM_OUTLINE], fill=255)
    d.polygon([((512 - x) * SS, y * SS) for x, y in STEAM_OUTLINE], fill=255)
    # (the straight runs between the traced points softened)
    m = m.filter(ImageFilter.GaussianBlur(1.5 * SS))
    return m.point(lambda v: 255 if v >= 128 else 0)


# The back buttons' tabs, drawn off the grips at their height on the back (upper: L4 / R4,
# lower: L5 / R5)
STEAM_BACK = ((96, 154), (93, 192), (416, 154), (419, 192))


def tilted_well(img, cx, cy, half, radius, angle):
    """A rounded square recess turned by angle degrees (counter-clockwise)."""
    m = mask()
    ImageDraw.Draw(m).rounded_rectangle(s((cx - half, cy - half, cx + half, cy + half)), radius=radius * SS, fill=255)
    m = m.rotate(angle, resample=Image.BICUBIC, center=(cx * SS, cy * SS))
    paint(img, m.point(lambda v: 255 if v >= 128 else 0), WELL, WELL_RIM, width=2)


def steam():
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    # The triggers behind the bumpers, the back buttons' tabs behind the grips
    for x in (168, 344):
        paint(img, piece((x - 26, 8, x + 26, 48), 12), FILL, RIM, BEVEL)
    for x, y in STEAM_BACK:
        paint(img, piece((x - 15, y - 10, x + 15, y + 10), 9), FILL, RIM, BEVEL)
    paint(img, steam_body(), FILL, RIM, BEVEL)
    # The D-pad, a cross
    m = mask()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle(s((165 - 24, 92 - 9, 165 + 24, 92 + 9)), radius=4 * SS, fill=255)
    d.rounded_rectangle(s((165 - 9, 92 - 24, 165 + 9, 92 + 24)), radius=4 * SS, fill=255)
    paint(img, m, WELL, WELL_RIM, width=2)
    # The face buttons
    for x, y in ((347, 74), (347, 109), (330, 92), (364, 92)):
        well(img, (x - 9, y - 9, x + 9, y + 9), 0, True)
    # The sticks
    for x in (213, 299):
        well(img, (x - 16, 113 - 16, x + 16, 113 + 16), 0, True)
    # View / Menu, the Steam button, Quick Access
    for x in (203, 309):
        well(img, (x - 10, 66, x + 10, 75), 5)
    well(img, (256 - 9, 92 - 9, 256 + 9, 92 + 9), 0, True)
    well(img, (256 - 12, 165, 256 + 12, 174), 5)
    # The trackpads, each turned a little toward the middle
    tilted_well(img, 200, 169, 31, 9, 6.5)
    tilted_well(img, 312, 169, 31, 9, -6.5)
    img.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "ic_controller_steam.tga"))
    print("wrote ic_controller_steam")

if __name__ == "__main__":
    main()

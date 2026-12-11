#!/usr/bin/env python3
"""Render entry.png for 'One Image: The Fridge at 3 A.M.'

Scene: "The Vigil for the Bulb" -- 3 a.m. inside a dark fridge. The fridge
bulb has burnt out, so the food holds a tiny candlelight vigil for it: the
milk stands at attention, the cake mourns (with frosting on its mouth and a
bite already taken out of it), the pickles, egg, cheese and leftovers gather
round the candle, and a little sticky note on the wall says RIP BULB.

Drawn with Pillow only; fully deterministic (no randomness, no network).
Output: 1024x1024 RGB PNG, well under the 1 MiB gate cap.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.environ.get("ENTRY_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(size):
    return ImageFont.truetype(BOLD, size)


def vgrad(size, top, bottom):
    """Vertical gradient image."""
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(size[0]):
            px[x, y] = c
    return img


def glow_layer(center, radius, color, steps=48):
    """Radial glow: concentric translucent discs, brightest at the centre."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = center
    for i in range(steps, 0, -1):
        r = radius * i / steps
        a = int(150 * (1 - i / steps) ** 2) + 6
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (a,))
    return layer


def sad_face(d, cx, cy, eye_dx, eye_dy, mouth_w, look_up=True):
    """Two dot eyes (pupils shifted up when looking up) + a small frown."""
    for sx in (-1, 1):
        ex = cx + sx * eye_dx
        ey = cy - eye_dy if look_up else cy
        d.ellipse([ex - 7, ey - 9, ex + 7, ey + 9], fill=(28, 24, 30))
        d.ellipse([ex - 2, ey - 6, ex + 3, ey - 1], fill=(255, 255, 255))
    # frown: arc opening downward (upper half of an ellipse outline)
    d.arc([cx - mouth_w, cy + eye_dy + 4, cx + mouth_w, cy + eye_dy + 26],
          start=200, end=340, fill=(28, 24, 30), width=4)


def main():
    img = vgrad((W, H), (9, 15, 34), (22, 36, 63))
    d = ImageDraw.Draw(img)

    # ---- fridge interior: side walls, ceiling, back panel -----------------
    d.rectangle([0, 0, 64, H], fill=(5, 9, 20))          # left door edge
    d.rectangle([W - 64, 0, W, H], fill=(5, 9, 20))      # right door edge
    d.rectangle([64, 0, W - 64, 58], fill=(7, 12, 26))   # ceiling strip
    d.rectangle([78, 72, W - 78, H - 40], fill=(16, 27, 50))  # back panel
    # shelf bars
    for y in (330, 700, 884):
        d.rectangle([78, y, W - 78, y + 16], fill=(10, 18, 36))
        d.rectangle([78, y, W - 78, y + 3], fill=(38, 56, 92))

    # ---- the dead bulb, top centre, with a halo ---------------------------
    # socket + cord
    d.rectangle([500, 58, 524, 92], fill=(52, 56, 66))
    d.rectangle([494, 92, 530, 104], fill=(70, 74, 86))
    # halo (thin gold ellipse, tilted by drawing two arcs)
    d.ellipse([478, 108, 546, 132], outline=(255, 205, 92), width=5)
    # bulb glass: dim grey-blue, unlit
    d.ellipse([482, 128, 542, 196], fill=(96, 108, 128))
    d.ellipse([492, 138, 516, 168], fill=(140, 150, 168))  # faint sheen
    # crack on the bulb
    d.line([(512, 150), (522, 164), (514, 176), (524, 188)], fill=(60, 66, 80), width=3)
    # bulb base
    d.rectangle([498, 192, 526, 206], fill=(70, 74, 86))

    # ---- wall clock showing 3:00, upper right ------------------------------
    cx, cy, r = 848, 168, 54
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(214, 222, 236))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(90, 98, 116), width=4)
    for ang in range(0, 360, 30):
        import math
        a = math.radians(ang)
        x1 = cx + (r - 8) * math.sin(a)
        y1 = cy - (r - 8) * math.cos(a)
        x2 = cx + (r - 16) * math.sin(a)
        y2 = cy - (r - 16) * math.cos(a)
        d.line([(x1, y1), (x2, y2)], fill=(60, 66, 80), width=3)
    # hour hand -> 3, minute hand -> 12
    d.line([(cx, cy), (cx + 26, cy)], fill=(30, 32, 40), width=6)
    d.line([(cx, cy), (cx, cy - 36)], fill=(30, 32, 40), width=5)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(30, 32, 40))

    # ---- sticky note: RIP BULB --------------------------------------------
    note = Image.new("RGBA", (110, 110), (0, 0, 0, 0))
    nd = ImageDraw.Draw(note)
    nd.polygon([(6, 6), (104, 2), (108, 100), (4, 106)], fill=(255, 226, 110))
    nd.polygon([(6, 6), (104, 2), (108, 100), (4, 106)], outline=(214, 178, 60))
    nd.text((55, 34), "RIP", font=font(24), fill=(52, 44, 20), anchor="mm")
    nd.text((55, 66), "BULB", font=font(24), fill=(52, 44, 20), anchor="mm")
    note = note.rotate(-7, resample=Image.BICUBIC, expand=False)
    img.paste(note, (618, 216), note)
    d = ImageDraw.Draw(img)

    # ---- candle glow (behind everything on the middle shelf) ---------------
    img.paste(glow_layer((512, 580), 400, (255, 170, 60)), (0, 0),
              glow_layer((512, 580), 400, (255, 170, 60)))
    d = ImageDraw.Draw(img)

    # ---- characters on the middle shelf (baseline y = 700) -----------------
    # 1. Milk carton, standing at attention, looking up at the bulb
    d.polygon([(176, 700), (176, 520), (196, 478), (268, 478), (288, 520), (288, 700)],
              fill=(244, 247, 251))
    d.polygon([(196, 478), (268, 478), (288, 520), (176, 520)], fill=(226, 234, 244))
    d.rectangle([222, 462, 242, 480], fill=(58, 110, 196))  # cap
    d.rectangle([176, 700 - 14, 288, 700], fill=(214, 224, 236))  # base shade
    d.text((232, 600), "MILK", font=font(30), fill=(58, 110, 196), anchor="mm")
    sad_face(d, 232, 545, 26, 12, 16, look_up=True)

    # 2. Pickle jar
    d.rounded_rectangle([330, 566, 428, 700], radius=18, fill=(188, 214, 170))
    d.rounded_rectangle([330, 566, 428, 700], radius=18, outline=(120, 150, 104), width=3)
    d.rectangle([336, 546, 422, 570], fill=(150, 152, 158))  # lid
    for (px, py) in ((356, 640), (392, 622), (404, 664)):
        d.ellipse([px - 14, py - 20, px + 14, py + 20], fill=(110, 158, 66))
        d.ellipse([px - 6, py - 8, px + 6, py + 8], fill=(140, 186, 92))
    sad_face(d, 379, 606, 20, 10, 13, look_up=True)

    # ---- candle (centre) ----------------------------------------------------
    d.ellipse([452, 660, 572, 688], fill=(232, 226, 214))  # plate
    d.ellipse([462, 664, 562, 684], fill=(200, 192, 176))
    d.rectangle([498, 588, 526, 668], fill=(250, 246, 236))  # wax body
    d.rectangle([498, 588, 508, 668], fill=(226, 220, 206))  # wax shade
    d.rectangle([510, 574, 514, 590], fill=(40, 32, 24))     # wick
    # flame: outer, mid, core
    d.polygon([(512, 522), (530, 566), (512, 590), (494, 566)], fill=(255, 140, 26))
    d.polygon([(512, 538), (524, 566), (512, 586), (500, 566)], fill=(255, 205, 92))
    d.polygon([(512, 552), (519, 570), (512, 584), (505, 570)], fill=(255, 246, 214))

    # 3. Egg with a tiny nightcap, half asleep -- drawn after the candle so it
    # stands in front of the plate instead of hiding behind it
    d.ellipse([438, 622, 494, 700], fill=(251, 247, 238))
    d.polygon([(446, 640), (470, 596), (488, 640)], fill=(74, 110, 196))  # nightcap
    d.ellipse([466, 588, 480, 602], fill=(244, 247, 251))  # pompom
    for sx in (-1, 1):
        ex = 466 + sx * 15
        d.line([(ex - 8, 656), (ex + 8, 656)], fill=(28, 24, 30), width=4)  # sleepy lids
        d.ellipse([ex - 4, 656, ex + 4, 664], fill=(28, 24, 30))
    d.arc([452, 668, 480, 686], start=200, end=340, fill=(28, 24, 30), width=3)

    # 4. Cake slice -- a bite already taken, frosting on its mouth.
    # The bite is a real V-notch cut into the top edge of the slice.
    d.polygon([(596, 700), (596, 600), (660, 621), (672, 645), (684, 629),
               (716, 640), (716, 700)], fill=(232, 170, 150))  # sponge
    d.polygon([(596, 600), (660, 621), (672, 645), (684, 629),
               (716, 640), (716, 660), (596, 622)], fill=(247, 168, 184))  # frosting top
    d.ellipse([596, 592, 640, 622], fill=(247, 168, 184))  # frosting dollop
    d.ellipse([668, 692, 700, 700], fill=(244, 247, 251))  # plate hint
    sad_face(d, 660, 668, 20, 10, 13, look_up=True)
    # frosting smear on its mouth + crumbs: the guilty beat
    d.ellipse([646, 676, 662, 690], fill=(247, 168, 184))
    d.ellipse([636, 692, 642, 698], fill=(247, 168, 184))
    d.ellipse([690, 694, 696, 700], fill=(247, 168, 184))

    # 5. Cheese wedge
    d.polygon([(748, 700), (748, 618), (858, 700)], fill=(242, 194, 48))
    d.polygon([(748, 618), (858, 700), (858, 676)], fill=(226, 172, 32))
    for (hx, hy, hr) in ((788, 668, 9), (816, 684, 7), (772, 690, 6)):
        d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(214, 160, 28))
    sad_face(d, 800, 656, 16, 8, 11, look_up=True)

    # 6. Leftover tub, lid ajar, peeking over the rim
    d.rounded_rectangle([850, 622, 946, 700], radius=10, fill=(208, 222, 232))
    d.rounded_rectangle([850, 622, 946, 700], radius=10, outline=(150, 164, 180), width=3)
    d.rectangle([856, 630, 940, 668], fill=(232, 122, 54))  # orange leftovers
    d.polygon([(856, 622), (940, 606), (946, 622), (862, 636)], fill=(180, 190, 202))  # ajar lid
    for sx in (-1, 1):
        ex = 898 + sx * 20
        d.ellipse([ex - 7, 596, ex + 7, 612], fill=(28, 24, 30))
        d.ellipse([ex - 2, 598, ex + 3, 603], fill=(255, 255, 255))

    # ---- bottom shelf: carrot + yogurt, also mourning -----------------------
    # carrot lying down
    d.polygon([(196, 838), (392, 824), (392, 852), (196, 866)], fill=(232, 134, 46))
    d.polygon([(392, 824), (424, 820), (424, 856), (392, 852)], fill=(214, 116, 32))
    for (lx, ly) in ((410, 818), (424, 830), (414, 846)):
        d.line([(424, 838), (lx + 18, ly - 12)], fill=(96, 158, 74), width=5)
    sad_face(d, 250, 840, 18, 8, 12, look_up=True)
    # yogurt cup
    d.polygon([(800, 884), (806, 820), (884, 820), (890, 884)], fill=(244, 247, 251))
    d.rectangle([802, 812, 888, 826], fill=(128, 84, 196))  # lid
    sad_face(d, 845, 852, 20, 9, 12, look_up=True)

    # ---- warm reflection pool under the candle ------------------------------
    pool = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pool)
    pd.ellipse([420, 686, 604, 716], fill=(255, 170, 60, 60))
    img.paste(pool, (0, 0), pool)
    d = ImageDraw.Draw(img)

    # ---- vignette: darken the corners ---------------------------------------
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.rectangle([0, 0, W, H], outline=(0, 0, 0, 150), width=90)
    img.paste(vig, (0, 0), vig)

    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()

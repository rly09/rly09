"""Turn assets/profile.png into assets/portrait.txt. Run it again only when the photo changes.

    pip install pillow
    python make_portrait.py

Each character in portrait.txt is a brightness from 0 (dark) to 9 (bright).
Spaces are the background.
"""
from PIL import Image, ImageDraw, ImageFilter

CROP = (50, 8, 410, 368)  # head and shoulders
COLUMNS, ROWS = 100, 52
# Brightness of the photo -> brightness of the character. Steep around the skin
# tones, so the eyes and the smile stand out from the face.
CURVE = [(0, 0), (35, 1), (70, 2), (100, 3), (125, 5), (150, 7), (185, 8), (256, 10)]


def level(value):
    for (x0, y0), (x1, y1) in zip(CURVE, CURVE[1:]):
        if value < x1:
            return min(9, int(y0 + (value - x0) * (y1 - y0) / (x1 - x0)))


photo = Image.open("assets/profile.png").convert("RGBA")
flat = Image.new("RGBA", photo.size, (255, 255, 255, 255))
flat.alpha_composite(photo)
flat = flat.convert("RGB")

# The background is whatever white connects to the top corners.
marker = (255, 0, 255)
cut = flat.copy()
for corner in ((0, 0), (cut.width - 1, 0)):
    ImageDraw.floodfill(cut, corner, marker, thresh=40)
pixels = cut.load()
mask = Image.new("L", cut.size, 255)
for y in range(cut.height):
    for x in range(cut.width):
        if pixels[x, y] == marker:
            mask.putpixel((x, y), 0)

# Thicken the drawn lines a little first, or they vanish when the photo shrinks.
grey = flat.convert("L")
grey = Image.blend(grey, grey.filter(ImageFilter.MinFilter(3)), 0.7)
grey = grey.crop(CROP).resize((COLUMNS, ROWS), Image.Resampling.BOX)
mask = mask.crop(CROP).resize((COLUMNS, ROWS), Image.Resampling.BOX)

lines = []
for y in range(ROWS):
    row = "".join(
        str(level(grey.getpixel((x, y)))) if mask.getpixel((x, y)) >= 170 else " "
        for x in range(COLUMNS)
    )
    lines.append(row.rstrip())
with open("assets/portrait.txt", "w") as f:
    f.write("\n".join(lines) + "\n")

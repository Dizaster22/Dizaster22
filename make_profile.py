"""Builds profile.svg and README.md from details.json and photo.jpg."""
import json, math, os
from xml.sax.saxutils import escape

with open("details.json", encoding="utf-8") as f:
    INFO = json.load(f)
ROWS = INFO["skills"][:4]
COLS, LINES, STEP = 22, 27, 9

def brightness():
    if os.path.exists("photo.jpg"):
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open("photo.jpg")).convert("L")
        im = ImageOps.autocontrast(ImageOps.fit(im, (COLS, LINES)))
        return lambda c, r: im.getpixel((c, r)) / 255
    def stand_in(c, r):
        x, y = c * STEP, r * STEP
        if math.hypot((x - 94) / 48, (y - 76) / 60) < 1:
            return max(.35, 1 - math.hypot(x - 72, y - 56) / 160)
        if math.hypot((x - 94) / 96, (y - 236) / 98) < 1:
            return .35
        return .08
    return stand_in

def text(x, y, s, size=14, fill="#969cab", serif=False):
    font = "Georgia,serif" if serif else "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-family="{font}">{escape(s)}</text>'

v = brightness()
dots = "".join(f'<circle cx="{36+c*STEP}" cy="{32+r*STEP}" r="{v(c,r)*4.4:.1f}"/>'
               for r in range(LINES) for c in range(COLS))
out = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="680" height="380" viewBox="0 0 680 380">',
    '<style>#d{animation:in 1.4s ease-out both}@keyframes in{from{opacity:0}}'
    '@media (prefers-reduced-motion:reduce){#d{animation:none}}</style>',
    '<rect width="680" height="380" rx="8" fill="#12151c"/>',
    f'<g id="d" fill="#e8e6df">{dots}</g>',
    text(32, 300, INFO["address"], 13, "#e8e6df"),
    text(32, 322, INFO["email"], 13),
    text(32, 344, INFO["insta"], 13),
    text(272, 66, INFO["name"], 44, "#e8e6df", True),
    text(272, 98, INFO["role"] + ", open to new work", 17, "#7aa2ff", True),
    text(272, 132, INFO["tagline"], 15, "#b9bdc8", True),
]
for i, (title, desc) in enumerate(ROWS):
    y = 158 + i * 50
    out += [f'<path d="M272 {y}H648" stroke="#2a303d"/>',
            text(272, y + 21, title, 14, "#e8e6df"), text(272, y + 40, desc, 13)]
open("profile.svg", "w", encoding="utf-8").write("".join(out) + "</svg>")

alt = escape(f'{INFO["name"]}, {INFO["role"]}, open to new work. Manual and API testing.', {'"': "&quot;"})
open("README.md", "w", encoding="utf-8").write(f'''<p align="center"><img src="profile.svg" width="100%" alt="{alt}"></p>

<p align="center">
  <a href="mailto:{INFO["email"]}">Email</a> &nbsp;&nbsp;
  <a href="https://instagram.com/{INFO["insta"].lstrip("@")}">Instagram</a>
</p>
''')
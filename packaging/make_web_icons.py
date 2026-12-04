"""Erzeugt die Symbole für die Web-App (Home-Bildschirm iPad/iPhone, Android).

Ergebnis in static/icons/ – die PNG-Dateien liegen im Repo, damit Router und
Desktop-Versionen sie ohne Pillow ausliefern können. Nur nach einer Änderung
am Motiv neu erzeugen:

    python packaging/make_web_icons.py

iPadOS/iOS runden die Ecken selbst ab und füllen Transparenz schwarz. Die
Symbole sind deshalb randlos quadratisch und ohne Transparenz; das Motiv
liegt innerhalb der inneren 80 % (sichere Zone für "maskable"-Symbole).
"""

import math
import os

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT, "static", "icons")

BG_TOP = (24, 28, 34)        # etwas heller oben
BG_BOTTOM = (11, 13, 16)     # --bg
GRID = (38, 43, 51)          # --border
ACCENT = (53, 208, 186)      # --accent (Türkis)
AMBER = (255, 184, 77)       # --amber (Sonne)

# Dateiname -> Kantenlänge in Pixeln
SIZES = {
    "apple-touch-icon.png": 180,          # iPhone (Standard für iOS/iPadOS)
    "apple-touch-icon-167.png": 167,      # iPad Pro
    "apple-touch-icon-152.png": 152,      # iPad, iPad mini
    "apple-touch-icon-120.png": 120,      # ältere iPhones
    "icon-192.png": 192,                  # Android / Chrome
    "icon-512.png": 512,                  # Android / Chrome, Startbildschirm
    "icon-maskable-512.png": 512,         # Android "maskable"
    "favicon-32.png": 32,                 # Browser-Tab (Rückfall zu icon.svg)
}

MASTER = 2048  # in großer Auflösung zeichnen, dann verkleinern


def draw_master():
    s = MASTER
    img = Image.new("RGB", (s, s), BG_BOTTOM)

    # senkrechter Verlauf
    grad = Image.new("RGB", (1, s))
    for y in range(s):
        t = y / (s - 1)
        grad.putpixel((0, y), tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3)))
    img.paste(grad.resize((s, s)))

    d = ImageDraw.Draw(img)

    # Lattice-Raster, zur Mitte hin sichtbarer
    grid = Image.new("L", (s, s), 0)
    gd = ImageDraw.Draw(grid)
    step = s // 11
    for x in range(step, s, step):
        gd.line((x, 0, x, s), fill=255, width=max(2, s // 512))
        gd.line((0, x, s, x), fill=255, width=max(2, s // 512))
    mask = Image.new("L", (s, s), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((-s * 0.15, -s * 0.25, s * 1.15, s * 1.05), fill=150)
    mask = mask.filter(ImageFilter.GaussianBlur(s // 8))
    grid = Image.composite(grid, Image.new("L", (s, s), 0), mask)
    img.paste(Image.new("RGB", (s, s), GRID), (0, 0), grid)

    u = s / 64.0

    # Sonne oben rechts (Hinweis auf das Wetter)
    cx, cy, r = 45.5 * u, 15.5 * u, 5.2 * u
    glow = Image.new("L", (s, s), 0)
    ImageDraw.Draw(glow).ellipse((cx - r * 2.4, cy - r * 2.4, cx + r * 2.4, cy + r * 2.4), fill=90)
    glow = glow.filter(ImageFilter.GaussianBlur(int(r)))
    img.paste(Image.new("RGB", (s, s), AMBER), (0, 0), glow)
    d = ImageDraw.Draw(img)
    for k in range(8):
        a = k * math.pi / 4
        x1, y1 = cx + math.cos(a) * r * 1.45, cy + math.sin(a) * r * 1.45
        x2, y2 = cx + math.cos(a) * r * 2.05, cy + math.sin(a) * r * 2.05
        d.line((x1, y1, x2, y2), fill=AMBER, width=int(u * 1.3))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=AMBER)

    # T-Shirt: weicher Schein, gefüllte Fläche, kräftiger Umriss
    shirt = [(23, 17), (10.5, 24.5), (15.5, 34.5), (21, 31.5), (21, 54), (43, 54), (43, 31.5),
             (48.5, 34.5), (53.5, 24.5), (41, 17), (37, 20.5), (27, 20.5)]
    pts = [(x * u, (y - 0.5) * u) for x, y in shirt]

    halo = Image.new("L", (s, s), 0)
    ImageDraw.Draw(halo).line(pts + [pts[0]], fill=110, width=int(u * 6), joint="curve")
    halo = halo.filter(ImageFilter.GaussianBlur(int(u * 3)))
    img.paste(Image.new("RGB", (s, s), ACCENT), (0, 0), halo)

    fill = Image.new("L", (s, s), 0)
    ImageDraw.Draw(fill).polygon(pts, fill=48)
    img.paste(Image.new("RGB", (s, s), ACCENT), (0, 0), fill)

    d = ImageDraw.Draw(img)
    d.line(pts + [pts[0]], fill=ACCENT, width=int(u * 2.8), joint="curve")
    # Ausschnitt-Bogen am Kragen
    d.arc((27 * u, 15.5 * u, 37 * u, 25 * u), start=20, end=160, fill=ACCENT, width=int(u * 2.2))
    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    master = draw_master()
    for name, size in SIZES.items():
        out = master.resize((size, size), Image.LANCZOS)
        out.save(os.path.join(OUT_DIR, name), optimize=True)
        print(f"{name:26} {size:4d} px")


if __name__ == "__main__":
    main()

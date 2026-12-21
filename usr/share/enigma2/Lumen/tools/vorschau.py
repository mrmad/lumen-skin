#!/usr/bin/python3
# Lumen: preview images for the settings plugin, drawn from the screens of skin.xml.
# Runs on a computer, not on the receiver:  python3 vorschau.py <folder for the images>
# Texts are drawn as bars, pictures as tiles: the images show the layout and the colour, not a programme.
import os
import re
import sys
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFilter

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import optionen  # noqa: E402
import varianten  # noqa: E402

BREIT, HOCH = 1040, 585
SCREEN = {"colour": "InfoBar", "infobar": "InfoBar", "eventview": "EventView", "epg": "EPGSelection", "channellist": "ChannelSelectionDefault",
	"glass": "InfoBar", "secondinfobar": "SecondInfoBar"}
# Small changes get a closer look: screen and the part of it (16:9) that is shown
NAH = {"picons": ("InfoBar", (40, 820, 1000, 1360)), "badges": ("InfoBar", (900, 960, 1540, 1320)), "rating": ("InfoBar", (1200, 900, 2160, 1440))}
LUMEN = os.path.join(HIER, "..")


def echtes_bild(e, farbe):
	"""The image a pixmap widget shows, recoloured like on the box, or None."""
	name = e.get("pixmap") or ""
	if not name and e.get("pixmaps"):
		liste = e.get("pixmaps").split(",")
		name = liste[1] if len(liste) > 1 else liste[0]
	pfad = os.path.join(LUMEN, name)
	if not name.endswith(".png") or not os.path.isfile(pfad):
		return None
	if farbe != "amber" and not name.startswith(optionen.NICHT_FAERBEN):
		ziel = "/tmp/lumen-vorschau.png"
		if optionen.grafik(pfad, ziel, farbe):
			pfad = ziel
	return Image.open(pfad).convert("RGBA")


def farbe(farben, name, standard=None):
	w = farben.get(name, name) if name else None
	if not w or not w.startswith("#") or len(w) != 9:
		return standard
	return tuple(int(w[i:i + 2], 16) for i in (3, 5, 7)) + (255 - int(w[1:3], 16),)


def zahl(t):
	return tuple(int(x) for x in t.split(",")) if t and re.fullmatch(r"-?\d+,-?\d+", t) else None


def hintergrund(hell=False):
	"""Calm evening picture instead of a TV programme: sky, hills, a little light.
	hell: a bright scene behind the bars, so that the glass strength can be seen."""
	b = Image.new("RGB", (2560, 1440))
	d = ImageDraw.Draw(b)
	for y in range(1440):
		t = y / 1439
		d.line((0, y, 2560, y), fill=(int(38 + 40 * t), int(52 + 30 * t), int(86 - 10 * t)))
	d.ellipse((1700, 220, 2100, 620), fill=(240, 200, 150))
	for i, (h, f) in enumerate(((820, (44, 56, 70)), (960, (30, 40, 52)), (1120, (20, 26, 34)))):
		pts = [(x, h + int(90 * __import__("math").sin(x / (380 - 60 * i) + i))) for x in range(0, 2561, 40)]
		d.polygon(pts + [(2560, 1440), (0, 1440)], fill=f)
	if hell:
		d.ellipse((-200, 760, 1500, 1700), fill=(236, 176, 120))
		d.ellipse((1300, 900, 2800, 1700), fill=(120, 170, 220))
	return b.filter(ImageFilter.GaussianBlur(6)).convert("RGBA")


def zeichnen(wurzel, name, farben, ton="amber", ausschnitt=None, hell=False):
	screens = {s.get("name"): s for s in wurzel.iter("screen")}

	def kinder(s, tiefe=0):
		for e in s:
			if e.tag == "panel" and e.get("name") in screens and tiefe < 5:
				yield from kinder(screens[e.get("name")], tiefe + 1)
			else:
				yield e
	s = screens[name]
	vollbild = (farbe(farben, s.get("backgroundColor")) or (0, 0, 0, 0))[3] > 200
	bild = Image.new("RGBA", (2560, 1440), farbe(farben, s.get("backgroundColor"))) if vollbild else hintergrund(hell)
	akzent = farbe(farben, "lAccent")
	for e in sorted(kinder(s), key=lambda e: int(e.get("zPosition") or 0)):
		p, g = zahl(e.get("position")), zahl(e.get("size"))
		if not p or not g or g[0] <= 0 or g[1] <= 0 or p[0] >= 2560 or p[1] >= 1440:
			continue
		schicht = Image.new("RGBA", bild.size, (0, 0, 0, 0))
		d = ImageDraw.Draw(schicht)
		r = (p[0], p[1], p[0] + g[0] - 1, p[1] + g[1] - 1)
		rad = int(e.get("cornerRadius") or 0)
		bg = farbe(farben, e.get("backgroundColor"))
		fg = farbe(farben, e.get("foregroundColor"), farbe(farben, "lText"))
		render = e.get("render") or ""
		if e.tag == "eLabel" and not e.get("text"):
			if bg:
				d.rounded_rectangle(r, radius=rad, fill=bg, outline=farbe(farben, e.get("borderColor")), width=int(e.get("borderWidth") or 0))
		elif render in ("LumenPoster", "Picon", "XPicon", "Pixmap") or e.tag == "ePixmap" or render == "Pig":
			echt = echtes_bild(e, ton) if render == "Pixmap" or e.tag == "ePixmap" else None
			if echt:
				schicht.paste(echt.resize(g, Image.LANCZOS), p)
			elif g[0] < 60 or g[1] < 40:
				d.rounded_rectangle(r, radius=6, fill=(120, 124, 136, 200))
			elif render == "Pig":
				schicht.paste(hintergrund().resize(g), p)
			else:
				m = min(g) // 4
				if render in ("Picon", "XPicon"):  # a logo on a transparent picon
					d.ellipse((p[0] + g[0] // 2 - m * 2, p[1] + g[1] // 2 - m, p[0] + g[0] // 2, p[1] + g[1] // 2 + m), fill=(70, 140, 220, 255))
					d.rounded_rectangle((p[0] + g[0] // 2 + 6, p[1] + g[1] // 2 - m // 2, p[0] + g[0] // 2 + m * 2, p[1] + g[1] // 2 + m // 2), radius=m // 2, fill=(200, 60, 70, 255))
				else:
					d.rounded_rectangle(r, radius=max(12, rad, int(e.get("radius") or 0)), fill=(54, 58, 70, 255))
					d.ellipse((p[0] + g[0] // 2 - m, p[1] + g[1] // 2 - m, p[0] + g[0] // 2 + m, p[1] + g[1] // 2 + m), fill=(78, 82, 96, 255))
		elif render == "Progress":
			d.rounded_rectangle(r, radius=g[1] // 2, fill=(60, 62, 70, 255))
			d.rounded_rectangle((r[0], r[1], r[0] + g[0] * 2 // 5, r[3]), radius=g[1] // 2, fill=fg or akzent)
		elif render == "Listbox" or e.get("name") in ("list", "config"):
			zeile = 112 if name != "EPGSelection" else 80
			for i, y in enumerate(range(p[1], p[1] + g[1] - zeile + 1, zeile)):
				if i == 1:
					a, b = farbe(farben, "lSelect"), farbe(farben, "lSelectEnd")
					verlauf = Image.new("RGBA", (r[2] - r[0], zeile - 8))
					vd = ImageDraw.Draw(verlauf)
					for x in range(verlauf.width):
						q = x / max(1, verlauf.width - 1)
						vd.line((x, 0, x, verlauf.height), fill=tuple(int(a[k] + (b[k] - a[k]) * q) for k in range(3)) + (255,))
					maske = Image.new("L", verlauf.size, 0)
					ImageDraw.Draw(maske).rounded_rectangle((0, 0, verlauf.width - 1, verlauf.height - 1), radius=20, fill=255)
					schicht.paste(verlauf, (r[0], y), maske)
				d.rounded_rectangle((r[0] + 24, y + zeile // 2 - 12, r[0] + min(g[0] - 48, 120 + (i * 137) % 400), y + zeile // 2 + 12), radius=12, fill=(246, 239, 228, 220) if i == 1 else (180, 176, 170, 140))
		else:
			if bg and e.get("transparent") != "1":
				d.rounded_rectangle(r, radius=rad, fill=bg)
			gr = int((e.get("font") or "x;30").split(";")[-1] or 30)
			h = max(8, min(g[1] - 4, int(gr * 0.55)))
			laenge = min(g[0], max(40, int(g[0] * (0.35 + (p[0] * 7 + p[1]) % 50 / 100))))
			if e.get("halign") == "right":
				x0 = r[2] - laenge
			elif e.get("halign") == "center":
				x0 = p[0] + (g[0] - laenge) // 2
			else:
				x0 = p[0]
			y0 = p[1] + (g[1] - h) // 2 if e.get("valign") != "top" else p[1] + 6
			zeilen = max(1, min(6, g[1] // max(1, gr + 10))) if g[1] > 2 * gr else 1
			for z in range(zeilen):
				ende = x0 + (laenge if z < zeilen - 1 or zeilen == 1 else laenge * 3 // 5)
				d.rounded_rectangle((x0, y0 + z * (gr + 10), ende, y0 + z * (gr + 10) + h), radius=h // 2, fill=fg[:3] + (min(fg[3], 230),))
		bild = Image.alpha_composite(bild, schicht)
	if ausschnitt:
		bild = bild.crop(ausschnitt)
	return bild.convert("RGB").resize((BREIT, HOCH), Image.LANCZOS)


def main(ziel):
	os.makedirs(ziel, exist_ok=True)
	skin = open(os.path.join(HIER, "..", "skin.xml"), encoding="utf-8").read()
	wahl = dict(optionen.VORGABE)
	arten = list(optionen.WAHL.items()) + [("rating", (True, False))]
	for art, werte in arten:
		for wert in werte:
			w = dict(wahl, **{art: wert})
			text = optionen.palette(varianten.anwenden(skin, w), w["colour"])
			wurzel = ET.fromstring(text)
			farben = {c.get("name"): c.get("value") for c in wurzel.iter("color")}
			screen, teil = NAH.get(art, (SCREEN.get(art), None))
			datei = "%s_%s.png" % (art, ("on" if wert else "off") if isinstance(wert, bool) else wert)
			zeichnen(wurzel, screen, farben, w["colour"], teil, art == "glass").save(os.path.join(ziel, datei), optimize=True)
			print(datei)


if __name__ == "__main__":
	main(sys.argv[1])

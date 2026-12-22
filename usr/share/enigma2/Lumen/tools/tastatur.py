"""Lumen keys for the on-screen keyboard: tiles in three parts (left, middle, right) and the symbols on them."""
import os
from PIL import Image, ImageDraw

K = 4
H = 91
HELL = (246, 239, 228, 255)
FLAECHE, RAND = (35, 38, 47, 255), (58, 62, 74, 255)
FARBEN = {"red": (239, 68, 88, 255), "green": (94, 224, 138, 255), "yellow": (255, 209, 102, 255), "blue": (91, 157, 255, 255)}


def S(v):
	return int(v * K)


def hex4(farbe):
	return tuple(int(farbe[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def kachel(flaeche, rand, breite=3):
	"""One wide tile, cut into left end, a strip of the middle and right end."""
	b = 44 + 44 + 40
	im = Image.new("RGBA", (S(b), S(H)), (0, 0, 0, 0))
	ImageDraw.Draw(im).rounded_rectangle((S(4), S(4), S(b - 4) - 1, S(H - 5) - 1), radius=S(18), fill=flaeche, outline=rand, width=S(breite))
	im = im.resize((b, H), Image.LANCZOS)
	return im.crop((0, 0, 44, H)), im.crop((60, 0, 63, H)), im.crop((b - 44, 0, b, H))


def speichern(im, weg):
	if os.path.islink(weg):
		os.remove(weg)
	im.save(weg + ".neu.png", optimize=True)
	os.replace(weg + ".neu.png", weg)


def teile(ordner, name, flaeche, rand, breite=3):
	for teil, im in zip("lmr", kachel(flaeche, rand, breite)):
		speichern(im, ordner + "vkey_%s_%s.png" % (name, teil))


def auswahl(ordner, akzent, auswahlfarbe):
	"""The selected key follows the colour of the skin. Called again after a change of colour."""
	# OpenATV draws this tile over the character of the key, so only the frame is solid and the fill lets it shine through
	teile(ordner, "sel", hex4(auswahlfarbe)[:3] + (77,), hex4(akzent), 4)


def symbol(name):
	im = Image.new("RGBA", (S(71), S(51)), (0, 0, 0, 0))
	d = ImageDraw.Draw(im)
	w = S(4.5)

	def linie(pts, farbe=HELL, breite=w):
		d.line([(S(x), S(y)) for x, y in pts], fill=farbe, width=breite, joint="curve")
		for x, y in (pts[0], pts[-1]):
			d.ellipse((S(x) - breite // 2, S(y) - breite // 2, S(x) + breite // 2, S(y) + breite // 2), fill=farbe)

	def pfeil(x0, x1, y=25):  # arrow from x0 to x1
		r = 9 if x1 > x0 else -9
		linie([(x0, y), (x1, y)])
		linie([(x1 - r, y - 9), (x1, y), (x1 - r, y + 9)])

	def hoch(farbe=None, rand=HELL):  # shift arrow
		pts = [(35.5, 8), (56, 28), (45, 28), (45, 43), (26, 43), (26, 28), (15, 28)]
		d.polygon([(S(x), S(y)) for x, y in pts], fill=farbe)
		linie(pts + [pts[0]], rand)

	if name == "left":
		pfeil(52, 19)
	elif name == "right":
		pfeil(19, 52)
	elif name == "first":
		pfeil(56, 24); linie([(15, 14), (15, 36)])
	elif name == "last":
		pfeil(15, 47); linie([(56, 14), (56, 36)])
	elif name == "tab":
		pfeil(12, 46); linie([(57, 14), (57, 36)])
	elif name == "backspace":
		linie([(26, 10), (60, 10), (60, 40), (26, 40), (11, 25), (26, 10)])
		linie([(34, 18), (48, 32)]); linie([(48, 18), (34, 32)])
	elif name == "delete":
		linie([(45, 10), (11, 10), (11, 40), (45, 40), (60, 25), (45, 10)])
		linie([(23, 18), (37, 32)]); linie([(37, 18), (23, 32)])
	elif name == "clear":
		linie([(20, 12), (51, 12)]); linie([(26, 12), (29, 42), (42, 42), (45, 12)]); linie([(30, 6), (41, 6)])
	elif name == "enter":
		linie([(56, 10), (56, 30), (16, 30)]); linie([(26, 20), (16, 30), (26, 40)])
	elif name == "exit":
		linie([(24, 13), (47, 38)]); linie([(47, 13), (24, 38)])
	elif name == "locale":
		d.ellipse((S(17.5), S(7.5), S(53.5), S(43.5)), outline=HELL, width=w)
		d.ellipse((S(28), S(7.5), S(43), S(43.5)), outline=HELL, width=S(3))
		linie([(18, 25.5), (53, 25.5)], breite=S(3))
	elif name in ("space", "space_alt"):
		linie([(14, 24), (14, 36), (57, 36), (57, 24)])
	elif name in ("shift", "shift0"):
		hoch()
	elif name == "shift1":
		hoch(HELL)
	elif name == "shift2":
		hoch(FARBEN["yellow"], FARBEN["yellow"])
	elif name == "shift3":
		hoch(FARBEN["blue"], FARBEN["blue"])
	return im.resize((71, 51), Image.LANCZOS)


SYMBOLE = ("backspace", "clear", "delete", "enter", "exit", "first", "last", "left", "locale", "right", "shift", "shift0", "shift1", "shift2", "shift3", "space", "space_alt", "tab")


def alle(ordner, akzent="ffb36b", auswahlfarbe="a4552c"):
	teile(ordner, "bg", FLAECHE, RAND)
	for name, farbe in FARBEN.items():
		teile(ordner, name, FLAECHE, farbe)
	auswahl(ordner, akzent, auswahlfarbe)
	for name in SYMBOLE:
		speichern(symbol(name), ordner + "vkey_%s.png" % name)


if __name__ == "__main__":
	import sys
	alle(sys.argv[1])

# Lumen: the images of the tinted progress area, one per percent. Each is as wide as its share of the area,
# strong on the left and transparent at the progress point, with the round corners of the card on the left.
import os
import re


AUSLAUF = 260  # pixels of the fade at the progress point


def masse(skin):
	"""Size and corner radius of the area as the InfoBar of this build wants it, or None."""
	m = re.search(r'<widget[^>]*render="LumenFill"[^>]*>', skin)
	if not m:
		return None
	b, h = (int(t) for t in re.search(r'size="(\d+),(\d+)"', m.group(0)).groups())
	r = re.search(r'radius="(\d+)"', m.group(0))
	zahl = lambda n, v: int(re.search(n + r'="(\d+)"', m.group(0)).group(1)) if re.search(n + r'="(\d+)"', m.group(0)) else v
	return b, h, int(r.group(1)) if r else 0, zahl("start", 0), zahl("spur", b)


def schreiben(ordner, breite, hoehe, radius, farbe, start=0, spur=None, farbe2=None):
	"""start and spur: where the thin bar begins inside the area and how long its track is; the edge of the area follows the bar."""
	spur = spur or breite - start
	from PIL import Image, ImageChops, ImageDraw
	os.makedirs(ordner, exist_ok=True)
	rgb = tuple(int(farbe[i:i + 2], 16) for i in (0, 2, 4))
	ziel = tuple(int(farbe2[i:i + 2], 16) for i in (0, 2, 4)) if farbe2 else None  # two colours: the tint runs from the first into the second

	def verlauf(b):
		"""Both colours inside the filled part, whatever the progress: the first at the left edge, the second at the progress point."""
		zeile = Image.new("RGB", (b, 1))
		zeile.putdata([tuple(int(a + (e - a) * (x / max(1, b - 1)) ** 1.3 + 0.5) for a, e in zip(rgb, ziel)) for x in range(b)])
		return zeile.resize((b, hoehe)).convert("RGBA")

	ecken = Image.new("L", (breite, hoehe), 0)
	ImageDraw.Draw(ecken).rounded_rectangle((0, 0, breite - 1, hoehe - 1), radius, fill=255)  # the corners of the card
	for prozent in range(1, 101):
		b = max(2, min(breite, start + spur * prozent // 100))
		aus = min(AUSLAUF, b)  # the tint grows towards the progress point and ends in a soft fade, so the point stays readable

		def staerke(x):
			if x < b - aus:
				return 0.12 + 0.22 * x / max(1, b - aus)
			u = (b - x) / aus
			return 0.34 * u * u * (3 - 2 * u)  # eased, no visible edge

		zeile = Image.new("L", (b, 1))
		zeile.putdata([int(255 * staerke(x) + 0.5) for x in range(b)])
		alpha = ImageChops.multiply(zeile.resize((b, hoehe)), ecken.crop((0, 0, b, hoehe)))  # no noise: it made the images 30 MB
		bild = verlauf(b) if ziel else Image.new("RGBA", (b, hoehe), rgb + (0,))
		bild.putalpha(alpha)
		bild.save(ordner + "%03d.png" % prozent, optimize=False)
	# Fine grain over the whole area. In the framebuffer the tint is smooth (steps of one or two levels), but on the way
	# to the screen such dark ramps turn into visible bands. Grain hides them, and one static image is enough for it.
	korn = Image.effect_noise((breite, hoehe), 2.6).point(lambda v: max(0, min(9, v - 124)))
	bild = Image.new("RGBA", (breite, hoehe), (255, 255, 255, 0))
	bild.putalpha(Image.composite(korn, Image.new("L", (breite, hoehe), 0), ecken))
	bild.save(ordner + "grain.png")
	return 100

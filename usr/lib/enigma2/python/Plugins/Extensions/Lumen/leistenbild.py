# Lumen: the preview of the adjustable infobar, put together from the parts that are chosen right now.
# One picture per option could only ever show one set of elements. previews/bars holds a base for each place of clock and logo
# and each kind of picture, and for every option the pieces it changes (index.json knows where they go).
import json
import os

ORDNER = os.path.dirname(os.path.abspath(__file__)) + "/previews/bars/"
ZIEL = "/tmp/lumen-preview/"


def teile(w):
	"""The base and the names of the pieces for these choices: clock, place of the logo and pictures make the base."""
	nummer = w.get("number")
	if nummer not in ("line", "off"):
		nummer = "card"
	ecke = w.get("corner") if w.get("corner") in ("left", "below") else "right"
	uhr = "card" if w.get("clock") == "card" else "bar"
	platz = "top" if nummer == "card" and w.get("logo", "top") == "top" else "bottom"  # without the card the logo stays in the bar
	bilder = w.get("artwork") if w.get("artwork") in ("backdrop", "poster", "both") else "off"
	grund, namen = "%s-%s-%s" % (uhr, platz, bilder), []
	for name, an in (("facts", w.get("facts") == "line"), ("pills", w.get("badges") == "pills"), ("norating", not w.get("rating", True))):
		if an:
			namen.append((grund + "-" + name, name))
	if not w.get("weather", True):
		namen.append((uhr + "-noweather", "noweather"))
	if uhr == "bar" and w.get("nextcard") == "line":
		namen.append(("bar-next", "next"))
	zahl = "nonumber" if nummer == "off" else "line-" + ecke if nummer == "line" else ecke
	if zahl != "right":
		namen.append(("%s-%s-%s" % (uhr, platz, zahl), zahl))
	return grund, namen


def leiste_bild(infobar, werte):
	"""The picture of any infobar with what is chosen for it: put together for the adjustable one, for the standard and the compact one with or without backdrop."""
	if infobar in ("A", "B") and werte.get("artwork") in ("backdrop", "both"):
		infobar = {"A": "D", "B": "F"}[infobar]
	return leistenbild(infobar, werte) or os.path.dirname(os.path.abspath(__file__)) + "/previews/infobar_%s.jpg" % infobar


def leistenbild(infobar, werte):
	"""The finished picture for these choices, or "" when this infobar has no parts or Pillow is missing: then the caller keeps its own."""
	if infobar != "I":
		return ""
	try:
		grund, namen = teile(werte)
		ziel = ZIEL + "-".join([grund] + [kurz for _, kurz in namen]) + ".jpg"
		index = ORDNER + "index.json"
		if os.path.isfile(ziel) and os.path.getmtime(ziel) >= os.path.getctime(index):  # after an update the parts are new
			return ziel
		from PIL import Image
		with open(index) as f:
			orte = json.load(f)
		bild = Image.open(ORDNER + grund + ".jpg").convert("RGB")
		for name, _ in namen:
			for datei, x, y in orte[name]:
				bild.paste(Image.open(ORDNER + datei).convert("RGB"), (x, y))
		os.makedirs(ZIEL, exist_ok=True)
		bild.save(ziel + ".neu", "JPEG", quality=92)
		os.replace(ziel + ".neu", ziel)
		return ziel
	except Exception as fehler:
		print("[Lumen] preview", type(fehler).__name__)
		return ""

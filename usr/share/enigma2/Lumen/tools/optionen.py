#!/usr/bin/python3
# Lumen: the choices of the Lumen settings (Extensions > Lumen) before the skin is built.
# Reads /etc/enigma2/lumen.json. Every build starts from the files as they came with the skin (folder "original"),
# so a colour or view can be changed back at any time. Called by build.py.
import colorsys
import json
import os
import re
import shutil

ETC = os.environ.get("LUMEN_ETC", "/etc/enigma2")
DATEI = ETC + "/lumen.json"

# accent, selected row (start and end of the gradient), programme title in the list, selected icon tile
FARBEN = {
	"amber": ("ffb36b", "a4552c", "4d2f5c", "cea070", "7a3f2a"),
	"blue": ("6bb3ff", "2c5ea4", "2f325c", "70a4ce", "2a467a"),
	"mint": ("5ee0b2", "2ca47a", "2f4d5c", "70cead", "2a7a5c"),
	"violet": ("b296ff", "5a2ca4", "5c2f57", "9e8ace", "4a2a7a"),
}
VORGABE = {"colour": "amber", "infobar": "A", "secondinfobar": "A", "eventview": "A", "epg": "A", "channellist": "A", "folders": "list",
	"glass": "medium", "picons": "free", "badges": "icons", "progress": "bar", "rating": True, "updates": True, "xtra": False, "posters": "auto", "preload": "off"}
WAHL = {"colour": tuple(FARBEN), "infobar": ("A", "B", "C"), "secondinfobar": ("A", "B", "C"), "eventview": ("A", "B", "C"), "epg": ("A", "B", "C", "D"),
	"channellist": ("A", "B", "C", "D"), "folders": ("content", "list"), "glass": ("light", "medium", "strong"), "picons": ("free", "tile"), "badges": ("icons", "pills"), "progress": ("bar", "area", "both"),
	"preload": ("off",) + tuple(str(h) for h in range(24))}
SCHALTER = ("rating", "updates", "xtra")
# "xtra": also use the pictures xtraEvent has collected. Off by default: its picture search returns anything for sport and shows
# "channellist" D: list with live TV, a screen of its own; the plugin sets OpenATV's "Channel Selection Screen" for it
# "posters": where the poster store lives. "auto" (stick, card or SSD, never a spinning disk), "off" (memory only), "internal" (the box's flash) or a mount point
# "preload": load the pictures of the coming programmes ahead, every day at this full hour ("off" or "0" to "23")
OHNE_BAU = ("updates", "posters", "xtra", "preload")  # changing these needs no rebuild of the skin
# transparency of the glass panels (first byte: 00 opaque, ff invisible)
GLAS = {"light": ("58", "60"), "medium": ("12", "1a"), "strong": ("00", "00")}
ORIGINAL = ("skin.xml", "channellist.xml", "graphics", "VERSION")
# orange of MetrixHD in screens of other plugins (PiconManager, Webradio): gets the accent too, except with amber
METRIX_ORANGE = ("f47d19", "fba207")
NICHT_FAERBEN = ("graphics/placeholders/", "graphics/icons/w44_", "graphics/icons/w64_", "graphics/icons/w148_", "graphics/border/", "graphics/radio_glow")  # genre colours, weather, grey frames
# colour keys and status marks keep their own colour: yellow and red sit close to amber on the colour wheel
FESTE_FARBE = re.compile(r"(?:^|_)(?:yellow|red|green|blue|grey)(?:_[lmr])?\.png$")
FESTE_BILDER = ("graphics/lists/remove.png", "graphics/lists/installed.png", "graphics/lists/install.png", "graphics/lists/installable.png",
	"graphics/lists/Software_Manager.png", "graphics/lists/Softcam.png", "graphics/lists/System.png", "graphics/lists/Mounts.png", "graphics/lists/Network.png",
	"graphics/lists/AV_Setup.png", "graphics/lists/Tuner_Setup.png", "graphics/lists/Plugins.png", "graphics/lists/Harddisk.png", "graphics/lists/InfoPanel.png",
	"graphics/lists/aoff.png", "graphics/lists/ared.png", "graphics/lists/ayellow.png", "graphics/lists/agreen.png")  # quick launch menu: light like the menu symbols


def lesen():
	wahl = dict(VORGABE)
	try:
		with open(DATEI, encoding="utf-8") as datei:
			gelesen = json.load(datei)
		for k, v in gelesen.items():
			if k in WAHL and v in WAHL[k] or k in SCHALTER and isinstance(v, bool):
				wahl[k] = v
			elif k == "posters" and isinstance(v, str) and (v in ("auto", "off", "internal", "/data") or v.startswith("/media/")):
				wahl[k] = v
	except (OSError, ValueError):
		pass
	return wahl


def schreiben(wahl):
	os.makedirs(ETC, exist_ok=True)
	with open(DATEI + ".new", "w", encoding="utf-8") as datei:
		json.dump({k: wahl[k] for k in VORGABE}, datei, indent=1)
	os.replace(DATEI + ".new", DATEI)
	sichern_extern()


# ---------- copy on the hard disk or USB stick: survives flashing a new image ----------
SICHERN = ("lumen.json", "lumen_tmdb.txt")


def laufwerk():
	"""Backup folder on the first writable local drive below /media, hard disk first (as the posters)."""
	orte = []
	try:
		with open(os.environ.get("LUMEN_MOUNTS", "/proc/mounts"), encoding="utf-8") as datei:
			for zeile in datei:
				geraet, ort, art, rechte = zeile.split()[:4]
				if geraet.startswith("/dev/") and ort.startswith("/media/") and art not in ("iso9660", "udf", "squashfs") and "rw" in rechte.split(","):
					orte.append(ort.replace("\\040", " "))
	except OSError:
		return ""
	for ort in sorted(orte, key=lambda o: (o != "/media/hdd", not o.startswith("/media/usb"), o)):
		if os.access(ort, os.W_OK):
			return ort + "/lumen-skin/backup/"
	return ""


def sichern_extern():
	ziel = laufwerk()
	if not ziel:
		return False
	try:
		os.makedirs(ziel, exist_ok=True)
		for name in SICHERN:
			if os.path.isfile(ETC + "/" + name):
				shutil.copyfile(ETC + "/" + name, ziel + name + ".neu")
				os.chmod(ziel + name + ".neu", 0o600)
				os.replace(ziel + name + ".neu", ziel + name)
		return True
	except OSError as fehler:
		print("Backup not written:", type(fehler).__name__)
		return False


def zurueckholen(immer=False):
	"""After a new image: the settings come back from the drive. With immer, also over existing ones."""
	quelle = laufwerk()
	geholt = []
	for name in SICHERN:
		if quelle and os.path.isfile(quelle + name) and (immer or not os.path.exists(ETC + "/" + name)):
			try:
				os.makedirs(ETC, exist_ok=True)
				shutil.copyfile(quelle + name, ETC + "/" + name + ".neu")
				os.chmod(ETC + "/" + name + ".neu", 0o600)
				os.replace(ETC + "/" + name + ".neu", ETC + "/" + name)
				geholt.append(name)
			except OSError:
				pass
	return geholt


def _lesen(name):
	try:
		with open(name, encoding="utf-8") as datei:
			return datei.read().strip()
	except OSError:
		return ""


def version(z="/usr/share/enigma2/Lumen/"):
	return _lesen(z + "VERSION")


def sichern(z):
	"""Keeps the files as they came with the skin. An installation brings fresh files, then the copy is made again."""
	o = z + "original/"
	if os.path.isfile(o + "skin.xml") and _lesen(o + "VERSION") == _lesen(z + "VERSION"):
		return
	shutil.rmtree(o, ignore_errors=True)  # an update brought new files: they are the originals now
	os.makedirs(o + ".neu", exist_ok=True)
	for name in ORIGINAL:
		if not os.path.exists(z + name):
			continue
		if os.path.isdir(z + name):
			shutil.copytree(z + name, o + ".neu/" + name, symlinks=True)
		else:
			shutil.copy2(z + name, o + ".neu/" + name)
	for name in ORIGINAL:
		if os.path.exists(o + ".neu/" + name):
			os.replace(o + ".neu/" + name, o + name)
	os.rmdir(o + ".neu")


def palette(text, farbe):
	for alt, neu in zip(FARBEN["amber"], FARBEN[farbe]):
		text = re.sub(alt, neu, text, flags=re.I)
	return text


# ---------- graphics ----------
def _farbton(hexwert):
	r, g, b = (int(hexwert[i:i + 2], 16) / 255 for i in (0, 2, 4))
	return colorsys.rgb_to_hsv(r, g, b)


def grafik(quelle, ziel, farbe):
	"""Gives the accent parts of an image the new colour. Returns True if something changed."""
	from PIL import Image, ImageChops
	qh, qs, qv = _farbton(FARBEN["amber"][0])
	zh, zs, zv = _farbton(FARBEN[farbe][0])
	bild = Image.open(quelle)
	bild.load()
	if bild.mode not in ("RGB", "RGBA"):
		bild = bild.convert("RGBA")
	alpha = bild.getchannel("A") if bild.mode == "RGBA" else None
	rgb = bild.convert("RGB")
	h, s, v = rgb.convert("HSV").split()
	mitte = qh * 255

	def nah(x):  # 1 within 16 degrees of the accent, 0 from 32 degrees: gradients and soft edges change completely
		d = abs((x - mitte + 128) % 256 - 128) * 360 / 256
		return int(255 * max(0.0, min(1.0, 1 - (d - 16) / 16)))
	maske = ImageChops.multiply(h.point(nah), s.point(lambda x: int(255 * max(0.0, min(1.0, (x / 255 - 0.12) / 0.18)))))
	maske = ImageChops.multiply(maske, v.point(lambda x: int(255 * max(0.0, min(1.0, (x / 255 - 0.18) / 0.15)))))
	if alpha is not None:
		maske = ImageChops.multiply(maske, alpha.point(lambda x: 255 if x else 0))
	if not maske.getbbox():
		return False
	neu = Image.merge("HSV", (
		Image.new("L", bild.size, int(round(zh * 255)) % 256),
		s.point(lambda x: min(255, int(x * zs / qs))),
		v.point(lambda x: min(255, int(x * zv / qv))),
	)).convert("RGB")
	ergebnis = Image.composite(neu, rgb, maske)
	if alpha is not None:
		ergebnis.putalpha(alpha)
	ergebnis.save(ziel + ".neu.png")
	os.replace(ziel + ".neu.png", ziel)
	return True


def grafiken(z, farbe):
	"""Copies the images of the skin back from the original and recolours the accent ones."""
	o = z + "original/"
	geaendert = 0
	for wurzel, _, dateien in os.walk(o + "graphics"):
		for name in dateien:
			q = os.path.join(wurzel, name)
			rel = os.path.relpath(q, o)
			ziel = z + rel
			if os.path.islink(q) or not os.path.isfile(q):
				continue
			os.makedirs(os.path.dirname(ziel), exist_ok=True)
			if farbe != "amber" and name.endswith(".png") and not rel.startswith(NICHT_FAERBEN) and not FESTE_FARBE.search(name) and rel not in FESTE_BILDER:
				try:
					if grafik(q, ziel, farbe):
						geaendert += 1
						continue
				except ImportError:
					print("Note: python3-pillow is missing, the images keep the amber colour")
					farbe = "amber"
				except Exception as fehler:  # one broken image must not stop the build
					print("Image not recoloured:", rel, type(fehler).__name__)
			if not os.path.exists(ziel) or os.path.getsize(ziel) != os.path.getsize(q) or open(ziel, "rb").read() != open(q, "rb").read():
				shutil.copy2(q, ziel + ".neu")
				os.replace(ziel + ".neu", ziel)
	if farbe != "amber":
		try:
			schein(z + "graphics/radio_glow.png", farbe)
		except Exception as fehler:
			print("Radio background not recoloured:", type(fehler).__name__)
	return geaendert


def schein(ziel, farbe):
	"""Background of the radio screen: a soft glow of the accent colour behind the clock."""
	from PIL import Image
	akzent = tuple(int(FARBEN[farbe][0][i:i + 2], 16) for i in (0, 2, 4))
	grund = (16, 17, 23)
	glut = tuple(int(g + (a * 0.28 - g)) for g, a in zip(grund, akzent))
	maske = Image.radial_gradient("L").point(lambda x: int(255 * max(0.0, 1 - x / 128) ** 1.6))
	maske = maske.resize((int(2560 * 1.1), int(1440 * 1.5)), Image.BICUBIC)
	voll = Image.new("L", (2560, 1440), 0)
	voll.paste(maske, ((2560 - maske.width) // 2, int(1440 * 0.36) - maske.height // 2))
	bild = Image.composite(Image.new("RGB", voll.size, glut), Image.new("RGB", voll.size, grund), voll)
	bild.quantize(64, dither=Image.Dither.FLOYDSTEINBERG).convert("RGB").save(ziel + ".neu.png", optimize=True)
	os.replace(ziel + ".neu.png", ziel)


# ---------- views ----------
def anwenden(z):
	"""Before the build: original files back, then colour and views of the settings. Returns the choices."""
	import varianten
	sichern(z)
	geholt = zurueckholen()
	if geholt:
		print("Settings taken from the backup:", ", ".join(geholt))
	wahl = lesen()
	o = z + "original/"
	skin = open(o + "skin.xml", encoding="utf-8").read()
	skin = varianten.anwenden(skin, wahl)
	for name, text in (("skin.xml", palette(skin, wahl["colour"])), ("channellist.xml", palette(open(o + "channellist.xml", encoding="utf-8").read(), wahl["colour"]))):
		with open(z + name + ".neu", "w", encoding="utf-8") as datei:
			datei.write(text)
		os.replace(z + name + ".neu", z + name)
	print("Settings: " + ", ".join(f"{k} {v}" for k, v in wahl.items()))
	print("Images recoloured:", grafiken(z, wahl["colour"]))
	return wahl


def nachziehen(z, wahl):
	"""After the build: the generated files get the colour too."""
	try:
		import symbole
		os.makedirs(z + "icons", exist_ok=True)
		symbole.schreiben(z + "icons/", FARBEN[wahl["colour"]][0])
		import flaeche
		mass = flaeche.masse(open(z + "skin.xml", encoding="utf-8").read())
		if mass:
			print("Progress area images:", flaeche.schreiben(z + "fill/", mass[0], mass[1], mass[2], FARBEN[wahl["colour"]][0], mass[3], mass[4]))
		import tastatur
		tastatur.auswahl(z + "buttons/", FARBEN[wahl["colour"]][0], FARBEN[wahl["colour"]][1])
	except ImportError:
		print("Note: python3-pillow is missing, the quick launch menu keeps the image symbols.")
	if wahl["colour"] == "amber":
		return
	dateien = [z + "skin_base.lumen.xml", z + "skinTemplates.xml"] + [z + "screens/" + n for n in os.listdir(z + "screens") if n.endswith(".xml")]
	for name in dateien:
		if os.path.isfile(name) and not os.path.islink(name):
			text = open(name, encoding="utf-8").read()
			neu = palette(text, wahl["colour"])
			for orange in METRIX_ORANGE:
				neu = re.sub(orange, FARBEN[wahl["colour"]][0], neu, flags=re.I)
			if neu != text:
				with open(name, "w", encoding="utf-8") as datei:
					datei.write(neu)

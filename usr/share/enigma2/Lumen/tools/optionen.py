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
	"coral": ("ff7a6b", "a4382c", "5c2f4a", "ce7a71", "7a2f2a"),
	"turquoise": ("4fd6e8", "2c93a4", "2f465c", "70c2ce", "2a6f7a"),
	"ice": ("dfe6f2", "5f6f8c", "3a3f52", "c4cbd8", "4a5468"),
	"rose": ("ff86b8", "a42c68", "5c2f5a", "ce709a", "7a2a4f"),
	"lime": ("b9e45c", "6f9a2a", "2f5c3d", "b2ce70", "587a2a"),
	# Two colours: the sixth value is a second accent for the right part of the infobars, the progress area runs from one to the other
	"lucia": ("ff6ec7", "b0307c", "b8612a", "f5a56b", "6a2a7a", "ff9a4d"),  # neon pink into orange
	"jason": ("ff6ec7", "b0307c", "2c7f96", "7fd0e0", "6a2a7a", "4fd6e8"),  # neon pink into turquoise
}
VORGABE = {"colour": "amber", "infobar": "A", "secondinfobar": "A", "eventview": "A", "epg": "A", "channellist": "A", "folders": "list",
	"glass": "medium", "badges": "icons", "progress": "bar", "rating": True, "weather": True, "number": "pill", "ecmbar": "top", "nextcard": "picture", "logo": "top", "corner": "right", "clock": "bar", "facts": "columns", "artwork": "off", "updates": True, "mainmenu": False, "posters": "auto", "preload": "off", "preloaddays": "3", "keep": "1", "storelimit": "10", "resolution": "1440"}
WAHL = {"colour": tuple(FARBEN), "infobar": ("A", "B", "C", "E", "H", "I"), "secondinfobar": ("A", "B", "C", "D", "E"), "eventview": ("A", "B", "C"), "epg": ("A", "B", "C", "D"),
	"channellist": ("A", "B", "C", "D"), "folders": ("content", "list"), "glass": ("light", "medium", "strong"), "badges": ("icons", "pills"), "progress": ("bar", "area", "both"), "ecmbar": ("top", "bottom", "off"), "number": ("pill", "bar", "off", "card", "line"), "nextcard": ("picture", "line"), "logo": ("top", "bottom"), "corner": ("right", "left", "below"), "clock": ("bar", "card"), "facts": ("columns", "line"), "artwork": ("off", "backdrop", "poster", "both"),
	"preload": ("off",) + tuple(str(h) for h in range(24)), "preloaddays": ("1", "3", "7"), "keep": ("1", "3", "7", "14", "30", "60"), "storelimit": ("2", "5", "10", "20"), "resolution": ("1440", "1080")}
SCHALTER = ("mainmenu", "rating", "updates", "weather")
# "channellist" D: list with live TV, a screen of its own; the plugin sets OpenATV's "Channel Selection Screen" for it
# "clock", "facts", "artwork": the adjustable infobar (I): clock in the bar or in a card above it, the technical facts in columns or in one row,
# and the backdrop or the poster of the programme
# "posters": where the poster store lives. "auto" (stick, card or SSD, never a spinning disk), "off" (memory only), "internal" (the box's flash) or a mount point
# "preload": load the pictures of the coming programmes ahead, every day at this full hour ("off" or "0" to "23")
# "preloaddays": load ahead every day, every 3 days or once a week; the programme is then read that many days ahead
# "keep": days after which a picture nobody asked for leaves the store; "storelimit": most the store may hold on a drive, in GB
OHNE_BAU = ("updates", "mainmenu", "posters", "preload", "preloaddays", "keep", "storelimit")  # changing these needs no rebuild of the skin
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


# "resolution": Lumen is drawn for 2560x1440. "1080" lets the image scale every screen down to 1920x1080 (tools/aufloesung.py).
# 2560x1440 is only offered on OpenATV 8.1 or newer; every other image gets 1080, whatever the settings file says.
INFO = os.environ.get("LUMEN_INFO", "/usr/lib/enigma.info")


def angaben():
	"""All entries of enigma.info; empty if it cannot be read."""
	werte = {}
	try:
		with open(INFO, encoding="utf-8", errors="replace") as datei:
			for zeile in datei:
				name, gleich, wert = zeile.partition("=")
				if gleich:
					werte[name.strip()] = wert.strip().strip("'\"")
	except OSError:
		pass
	return werte


def image():
	"""(distro, version, wqhdskin, chip family) of the image, e.g. ("openatv", "8.1.0~beta", "True", "bcm7252"); empty strings if unknown."""
	werte = angaben()
	return werte.get("distro", "").lower(), werte.get("imageversion", ""), werte.get("wqhdskin", ""), werte.get("socfamily", "").lower()


def zu_gross():
	"""True on a Zgemma H9 (HiSilicon). They report wqhdskin=True, but two H9 Twin (SE) with OpenATV 8.1.0 stopped at the startup screen with a
	skin in 2560x1440 (forum, 27.12.2026). An Octagon SF8008 with the same chip runs in 2560x1440 (forum, Lumen 1.1), so the name decides, not the chip.
	A HiSilicon box without a readable name stays in 1920x1080."""
	werte = angaben()
	name = " ".join(werte.get(k, "") for k in ("displaymodel", "machinebuild", "model")).lower().strip()
	return werte.get("socfamily", "").lower().startswith("hisi") and (not name or "h9" in name)


def darf_1440():
	"""2560x1440 only where it is tested: OpenATV from 8.1 on. The test builds on the Mac (LUMEN_ETC set, no enigma.info) count as 8.1."""
	if "LUMEN_ETC" in os.environ and "LUMEN_INFO" not in os.environ:
		return True
	distro, stand, wqhd = image()[:3]
	zahl = re.match(r"(\d+)\.(\d+)", stand)
	return distro == "openatv" and wqhd == "True" and not zu_gross() and bool(zahl) and (int(zahl.group(1)), int(zahl.group(2))) >= (8, 1)


def laufschrift_anstossen():
	"""True on images before OpenATV 8.1: their labels do not start a running text again when a window is shown a second time."""
	if "LUMEN_ETC" in os.environ and "LUMEN_INFO" not in os.environ:
		return False
	zahl = re.match(r"(\d+)\.(\d+)", image()[1])
	return bool(zahl) and (int(zahl.group(1)), int(zahl.group(2))) < (8, 1)


def lesen():
	wahl = dict(VORGABE)
	try:
		with open(DATEI, encoding="utf-8") as datei:
			gelesen = json.load(datei)
		if "clock" not in gelesen:  # a test version of 2.3: there view I came as two views, I and J
			karte = gelesen.get("infobar") == "J"
			gelesen["artwork"] = gelesen.get("artwork", "backdrop") if karte else "backdrop" if gelesen.get("picture") else "off"
			if karte:
				gelesen.update(infobar="I", clock="card", facts="line")
		if gelesen.get("infobar") in ("D", "F"):  # up to 2.2 views of their own: the standard and the compact infobar with the backdrop
			gelesen.update(infobar={"D": "A", "F": "B"}[gelesen["infobar"]], artwork="backdrop")
		for k, v in gelesen.items():
			if k in WAHL and v in WAHL[k] or k in SCHALTER and isinstance(v, bool):
				wahl[k] = v
			elif k == "posters" and isinstance(v, str) and (v in ("auto", "off", "internal", "/data") or v.startswith("/media/")):
				wahl[k] = v
	except (OSError, ValueError):
		pass
	if not darf_1440():
		wahl["resolution"] = "1080"
	return wahl


def schreiben(wahl):
	os.makedirs(ETC, exist_ok=True)
	with open(DATEI + ".new", "w", encoding="utf-8") as datei:
		json.dump({k: wahl[k] for k in VORGABE}, datei, indent=1)
	os.replace(DATEI + ".new", DATEI)
	sichern_extern()


# ---------- copy on the hard disk or USB stick: survives flashing a new image ----------
SICHERN = ("lumen.json", "lumen_tmdb.txt", "lumen_tvdb.txt", "lumen_fanart.txt", "lumen_ahead.json")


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


def zweite_farbe(z, farbe):
	"""A colour with a second accent: in the infobars everything from the middle to the right takes it."""
	zweite = (FARBEN[farbe] + (None,))[5]
	if not zweite:
		return
	skin = open(z + "skin.xml", encoding="utf-8").read()
	skin, n = re.subn(r'(<color name="lAccent" value="[^"]*" />)', r'\1\n\t\t<color name="lAccent2" value="#00%s" />' % zweite, skin, count=1)
	# the channel number takes the second accent of the other two-colour theme, so it stands apart from both colours here
	dritte = next((f[5] for name, f in FARBEN.items() if name != farbe and len(f) > 5 and f[5] and f[5] != zweite), None)
	if dritte:
		skin = skin.replace('<color name="lAccent2" value="#00%s" />' % zweite, '<color name="lAccent2" value="#00%s" />\n\t\t<color name="lAccent3" value="#00%s" />' % (zweite, dritte), 1)

	def rechts(m):
		ort = re.search(r'position="(\d+),', m.group(0))
		return m.group(0).replace('"lAccent"', '"lAccent2"') if ort and int(ort.group(1)) >= 1500 else m.group(0)

	# These themes set titles and channel number in a poster face. Fonts of your own win: put them on the box as
	# /etc/enigma2/lumen-fonts/title.ttf (titles, numbers on pills) and text.ttf (everything else); they are not part of the skin.
	eigene = ETC + "/lumen-fonts/"
	if not os.path.exists(ETC + "/lumen-lab"):  # own faces are an optional extra behind a switch file; the themes keep the fonts of the skin
		pass
	elif os.path.exists(eigene + "title.ttf"):
		skin = re.sub(r'filename="[^"]*" name="LTitle"', 'filename="%stitle.ttf" name="LTitle"' % eigene, skin)
	elif os.path.exists(z + "fonts/passion_one.ttf"):
		skin = skin.replace('fonts/sora.ttf" name="LTitle"', 'fonts/passion_one.ttf" name="LTitle"')
	if 'fonts/sora.ttf" name="LTitle"' not in skin:  # the clock keeps the smooth face of the skin
		skin = re.sub(r'(\t*)(<font filename="[^"]*" name="LTitle"[^>]*/>)', lambda m: m.group(0) + '\n' + m.group(1) + '<font filename="%sfonts/sora.ttf" name="LClock" scale="100" />' % "/usr/share/enigma2/Lumen/", skin, count=1)
		skin = re.sub(r'<widget source="global\.CurrentTime"[^>]*>\s*<convert type="ClockToText">Default</convert>', lambda m: m.group(0).replace('font="LTitle;', 'font="LClock;'), skin)
	if os.path.exists(ETC + "/lumen-lab") and os.path.exists(eigene + "text.ttf"):
		skin = re.sub(r'filename="[^"]*" name="(LText|LNumber)"', lambda m: 'filename="%stext.ttf" name="%s"' % (eigene, m.group(1)), skin)
	for name in ("InfoBar", "SecondInfoBar"):
		block = re.search(r'<screen name="%s"[ >].*?</screen>' % name, skin, re.S)
		if block and n:
			skin = skin[:block.start()] + re.sub(r"<(?:widget|eLabel)\b[^>]*>", rechts, block.group(0)) + skin[block.end():]
	with open(z + "skin.xml.neu", "w", encoding="utf-8") as datei:
		datei.write(skin)
	os.replace(z + "skin.xml.neu", z + "skin.xml")


def nachziehen(z, wahl):
	"""After the build: the generated files get the colour too."""
	zweite_farbe(z, wahl["colour"])
	try:
		import symbole
		os.makedirs(z + "icons", exist_ok=True)
		symbole.schreiben(z + "icons/", FARBEN[wahl["colour"]][0])
		import flaeche
		mass = flaeche.masse(open(z + "skin.xml", encoding="utf-8").read())
		if mass:
			print("Progress area images:", flaeche.schreiben(z + "fill/", mass[0], mass[1], mass[2], FARBEN[wahl["colour"]][0], mass[3], mass[4], (FARBEN[wahl["colour"]] + (None,))[5]))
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

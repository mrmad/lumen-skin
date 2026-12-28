# Lumen: the skin in 1920x1080. Every screen is drawn for 2560x1440; here the output becomes 1920x1080 and each screen says
# which size it was drawn for, so the image scales positions, sizes and fonts itself (skin.py: attribute "resolution").
# Images are not scaled by that, so every image widget gets scale="1". Runs last in the build; "1440" changes nothing.
import glob
import re

VOLL = "2560,1440"
BILD = re.compile(r'<(ePixmap|widget)\b([^>]*?)(\s*/?>)')
EIGENE = ("LumenPoster", "LumenMark", "LumenNoPicon", "LumenBadge")  # not LumenFill: its images are narrower than the widget, fuellung() shrinks them instead


def _bild(m):
	art, rest, ende = m.groups()
	ist_bild = art == "ePixmap" or re.search(r'\bpixmap="', rest) or any('render="%s"' % r in rest for r in EIGENE) or 'render="Pixmap"' in rest
	if not ist_bild or re.search(r'\bscale="', rest) or "buttons/key_" in rest:  # the keys are made smaller themselves, see tasten()
		return m.group(0)
	return '<%s%s scale="1"%s' % (art, rest, ende)


# Fonts the image scales with a screen; every other "...Font" attribute is read by its component as it stands (EPG lists, timers, movie lists)
SKALIERT = ("font", "fontscale", "entryfont", "headerfont", "valuefont", "secondfont")


def _listenschrift(m):
	name, schrift, zahl = m.groups()
	return m.group(0) if name.lower() in SKALIERT else ' %s="%s;%d"' % (name, schrift, klein(zahl))


def _schirm(m):
	if 'resolution="' in m.group(0):
		return m.group(0)
	ende = "/>" if m.group(0).endswith("/>") else ">"  # a screen without content closes itself
	return m.group(0)[:-len(ende)].rstrip() + ' resolution="%s"%s' % (VOLL, " />" if ende == "/>" else ">")


# ---------- what the image does not scale: everything that belongs to no screen ----------
F = 0.75
ZAHL = re.compile(r"(?<![\w.#;])\d+(?![\w.%])")
MASSE = ("position", "size", "itemHeight", "itemWidth", "cornerRadius", "borderWidth", "spacing", "padding", "offset", "shadowOffset",
	"entryLeftOffset", "headerLeftOffset", "height", "width")
SCHRIFTEN = ("fonts", "headerFont", "entryFont", "valueFont")
OHNE_MASS = ("AllowUserDatesAndTimes",)  # parameters that are no pixels


def klein(n):
	n = int(n)
	return max(1, int(round(n * F))) if n > 0 else n


def _zahlen(wert):
	return ZAHL.sub(lambda m: str(klein(m.group(0))), wert)


def _schrift(wert):
	return re.sub(r";(\d+)", lambda m: ";%d" % klein(m.group(1)), wert)


def _attribute(text, namen, wie):
	return re.sub(r'\b(%s)="([^"]*)"' % "|".join(namen), lambda m: '%s="%s"' % (m.group(1), wie(m.group(2))), text)


def _vorlagen(text):
	"""Rows of the channel list: OpenATV reads them without the scale of a screen."""
	return _attribute(_attribute(text, MASSE, _zahlen), SCHRIFTEN, _schrift)


def _parameter(m):
	name, wert = m.group(1), m.group(2)
	if name in OHNE_MASS or "0x" in wert or "*" in wert or "#" in wert:
		return m.group(0)
	return m.group(0).replace('value="%s"' % wert, 'value="%s"' % (_schrift(wert) if ";" in wert else _zahlen(wert)))


def _global(text):
	"""Aliases, parameters, window style and subtitles outside the screens."""
	text = re.sub(r"<alias\b[^>]*>", lambda m: _attribute(m.group(0), ("size", "height", "width"), _zahlen), text)
	text = re.sub(r'<parameter\s+name="([^"]*)"\s+value="([^"]*)"', _parameter, text)
	text = re.sub(r"<(?:title|configList)\b[^>]*>", lambda m: _attribute(_attribute(m.group(0), ("offset", "entryLeftOffset", "headerLeftOffset"), _zahlen), ("font",) + SCHRIFTEN, _schrift), text)
	return re.sub(r"<sub\b[^>]*>", lambda m: _attribute(_attribute(m.group(0), ("shadowOffset", "borderWidth"), _zahlen), ("font",), _schrift), text)


def tasten(ordner, wahl):
	"""Keys of the on-screen keyboard and of the remote control: OpenATV draws them as they are, also in lists. The full size is kept in buttons/vkey_full."""
	return _kleiner(ordner + "buttons/", ordner + "buttons/vkey_full/", ("vkey_*.png", "key_*.png"), wahl) + _kleiner(ordner + "icons/", ordner + "icons/full/", ("*.png",), wahl)


def _kleiner(ordner, voll, muster, wahl):
	"""Pictures that lists draw without a scale: smaller in 1080, back to full size otherwise."""
	import os
	import shutil
	bilder = sorted(b for m in muster for b in glob.glob(ordner + m) if os.path.exists(b))
	if wahl.get("resolution") != "1080":
		for datei in glob.glob(voll + "*.png"):  # back from 1080: the full keys return, the selection is drawn anew by every build
			ziel = ordner + os.path.basename(datei)
			if not os.path.basename(datei).startswith("vkey_sel") and not os.path.islink(ziel):  # a link already shows the full picture
				shutil.copyfile(datei, ziel)
		shutil.rmtree(voll, ignore_errors=True)
		return 0
	try:
		from PIL import Image
	except ImportError:
		return 0
	os.makedirs(voll, exist_ok=True)
	for datei in bilder:
		name = os.path.basename(datei)
		if name.startswith("vkey_sel") or os.path.islink(datei) or not os.path.exists(voll + name):
			shutil.copyfile(os.path.realpath(datei), voll + name)
		bild = Image.open(voll + name).convert("RGBA")
		bild = bild.resize((klein(bild.width), klein(bild.height)), Image.LANCZOS)
		if os.path.islink(datei):
			os.remove(datei)
		bild.save(datei + ".neu.png")
		os.replace(datei + ".neu.png", datei)
	return len(bilder)


def fuellung(ordner):
	"""The tinted progress area: one image per percent, each as wide as its share. Stretching would fill the whole card, so the images shrink."""
	try:
		from PIL import Image
	except ImportError:
		return 0
	bilder = glob.glob(ordner + "fill/*.png")
	for datei in bilder:
		bild = Image.open(datei).convert("RGBA")
		bild.resize((klein(bild.width), klein(bild.height)), Image.LANCZOS).save(datei)
	return len(bilder)


def _applet(m):
	"""The small programs in the skin (the message window sizes and centres itself) count in 2560x1440 pixels: every measure is scaled."""
	if "2560" not in m.group(2):
		return m.group(0)
	return m.group(1) + re.sub(r"(?<![\w.])(\d{2,4})(?![\w.])", lambda z: str(klein(int(z.group(1)))) if int(z.group(1)) >= 16 else z.group(1), m.group(2)) + m.group(3)


def anwenden(ordner, wahl):
	tasten(ordner, wahl)
	if wahl.get("resolution") != "1080":
		return 0
	zahl = 0
	if wahl.get("progress") in ("area", "both"):  # drawn anew in full size by every build that uses it
		fuellung(ordner)
	for datei in sorted(set(glob.glob(ordner + "screens/*.xml") + glob.glob(ordner + "*.xml"))):
		text = open(datei, encoding="utf-8").read()
		neu = text.replace('xres="2560" yres="1440"', 'xres="1920" yres="1080"')
		neu = re.sub(r'<widget\b[^>]*render="MetrixHDRunningText"[^>]*>', lambda m: re.sub(r' font="([^";]+);(\d+)"', lambda f: ' font="%s;%d"' % (f.group(1), klein(f.group(2))), m.group(0)), neu)  # reads its font without the scale
		neu = re.sub(r'(<screen name="MovieSelection[^"]*".*?</screen>)', lambda m: re.sub(r'(<widget name="list"[^>]*? font="[^";]+;)(\d+)"', lambda f: '%s%d"' % (f.group(1), klein(f.group(2))), m.group(1)), neu, flags=re.S)  # so does the list of recordings
		neu = re.sub(r'(<widget name="(?:bouquetlist|timeline_text)"[^>]*? font="[^";]+;)(\d+)"', lambda f: '%s%d"' % (f.group(1), klein(f.group(2))), neu)  # and the guide's bouquet list
		neu = re.sub(r"<screen\b[^>]*>", _schirm, neu)
		neu = BILD.sub(_bild, neu)
		neu = re.sub(r"(<applet\b[^>]*>)(.*?)(</applet>)", _applet, neu, flags=re.S)
		neu = re.sub(r' (\w*[Ff]ont\w*)="([^";]+);(\d+)"', _listenschrift, neu)
		name = datei.rsplit("/", 1)[-1]
		if name in ("channellist.xml", "skinTemplates.xml"):
			neu = _vorlagen(neu)
		elif "/screens/" not in datei:
			neu = _global(neu)
		if neu != text:
			zahl += len(re.findall(r"<screen\b", neu))
			with open(datei, "w", encoding="utf-8") as f:
				f.write(neu)
	return zahl

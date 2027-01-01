#!/usr/bin/python3
# Lumen: converts the 1280x720 screens of the installed MetrixHD to 2560x1440.
# This way the skin contains no file of MetrixHD, and after an update of MetrixHD everything fits again.
# Reads MetrixHD/skinfiles, writes only to Lumen/base.
import os
import re

TEILE = ("unchecked", "templates", "design", "infobar", "infobarlite", "secondinfobar", "secondinfobarecm", "channelselection", "openatv", "plugins", "movieplayer", "emc")
# Attributes with sizes. Everything else (zPosition, transparent, colours ...) stays as it is.
MASSE = {
	"size", "position", "height", "width", "xres", "yres", "offset", "shadowOffset", "colPosition", "itemHeight", "itemWidth", "itemSpacing", "iconMargin",
	"listMarginLeft", "listMarginRight", "fieldMargins", "itemsDistances", "progressbarHeight", "progressBarWidth", "satPosLeft", "rowSplit", "rowSplit1",
	"rowSplit2", "rowHeight",
}
FEST = "resolution_HD"  # the name skin_base.xml includes; see schreiben()
ATTRIBUT = re.compile(r'([\w:]+)(\s*=\s*)"([^"]*)"')
SCHALTER = re.compile(r"cf#_#(start|stop|rename)")
# Variants MetrixHD uses for large screens by default
VARIANTEN = {"template1_2layer-1": "template1_2layer-3s", "INFOBAREPGWIDGET_Layer-1": "INFOBAREPGWIDGET_Layer-3s", "QuickMenu_Layer-1": "QuickMenu_Layer-3s"}


def doppelt(wert):
	return re.sub(r"-?\d+", lambda m: str(int(m.group()) * 2), wert)


def schrift(wert):  # "Regular;24" -> "Regular;48", a bare number refers to a font of the template and stays
	return re.sub(r"(;\s*)(\d+)", lambda m: m.group(1) + str(int(m.group(2)) * 2), wert)


def zeile_gross(zeile, parameter):
	def ersetzen(m):
		name, gleich, wert = m.groups()
		if name in MASSE or (parameter and name == "value" and "#" not in wert):
			wert = doppelt(wert)
		elif ";" in wert and ("font" in name.lower()):
			wert = schrift(wert)
		return f'{name}{gleich}"{wert}"'
	zeile = ATTRIBUT.sub(ersetzen, zeile)
	if "MultiContent" in zeile or "gFont(" in zeile or '"itemHeight"' in zeile or '"template' in zeile:  # old list templates in Python notation
		zeile = re.sub(r"((?:pos|size)\s*=\s*\()([^)]*)(\))", lambda m: m.group(1) + doppelt(m.group(2)) + m.group(3), zeile)
		zeile = re.sub(r'(gFont\("[^"]+",\s*)(\d+)', lambda m: m.group(1) + str(int(m.group(2)) * 2), zeile)
		zeile = re.sub(r'("itemHeight":\s*)(\d+)', lambda m: m.group(1) + str(int(m.group(2)) * 2), zeile)
	# named templates carry their row height in front: "default": (30, [ ... ]
	zeile = re.sub(r'("\w+"\s*:\s*\(\s*)(\d+)(\s*,\s*\[)', lambda m: m.group(1) + str(int(m.group(2)) * 2) + m.group(3), zeile)
	if "pixmap=\"buttons/" in zeile and 'size="162,80"' in zeile:  # buttons at the bottom right: below the cards
		zeile = re.sub(r'position="(\d+),1200"', r'position="\1,1270"', zeile)
	return zeile


def umrechnen(text):
	zeilen, art = [], "stop"
	for zeile in text.split("\n"):
		schalter = SCHALTER.search(zeile)
		if schalter:
			art = schalter.group(1)
		elif art == "start":
			if not zeile.lstrip().startswith("<!--"):
				zeile = zeile_gross(zeile, "<parameter " in zeile)
		elif art == "rename":  # blocks per resolution: the version for 2560x1440 gets the name without suffix
			name = re.search(r'<(?:screen|parameter) name="([^"]+)"', zeile)
			if name:
				alt = name.group(1)
				neu = alt.replace("#_WQHDscreen", "") if "#_" in alt else alt + "#_HDscreen"
				zeile = zeile.replace(f'name="{alt}"', f'name="{neu}"', 1)
		for alt, neu in VARIANTEN.items():
			zeile = zeile.replace(f'<panel name="{alt}" />', f'<panel name="{neu}" />')
		zeilen.append(zeile)
	return "\n".join(zeilen)


def schreiben(quelle, ziel):
	os.makedirs(ziel, exist_ok=True)
	for teil in TEILE:
		with open(f"{quelle}/skin_{teil}.xml", encoding="utf-8") as datei:
			text = umrechnen(datei.read())
		with open(f"{ziel}/skin_{teil}.mySkin.xml", "w", encoding="utf-8") as datei:
			datei.write(text)
	# MetrixHD since 30 December 2026: screens with fixed values (timer list, wizard, background of the channel list ...) are in a
	# file of their own per resolution, skin_base.xml includes the one for 1280x720. The 2560x1440 one takes its place, as it is.
	fest, gross = f"{ziel}/skin_{FEST}.mySkin.xml", f"{quelle}/skin_resolution_WQHD.xml"
	if os.path.exists(gross):
		with open(gross, encoding="utf-8") as datei:
			text = umrechnen(datei.read())
		with open(fest, "w", encoding="utf-8") as datei:
			datei.write(text)
	elif os.path.exists(fest):
		os.remove(fest)  # an older MetrixHD again: no file left over from the newer one
	with open(f"{quelle}/skin_base.xml", encoding="utf-8") as datei:
		text = umrechnen(datei.read())
	text = text.replace('xres="1280" yres="720"', 'xres="2560" yres="1440"')
	text = re.sub(r'(skinfiles/skin_\w+)\.xml', r'\1.mySkin.xml', text)
	text = text.replace('scrollbarWidth="10"', 'scrollbarWidth="12"')
	with open(f"{ziel}/skin_base.MySkin.xml", "w", encoding="utf-8") as datei:
		datei.write(text)
	return len(TEILE) + 1

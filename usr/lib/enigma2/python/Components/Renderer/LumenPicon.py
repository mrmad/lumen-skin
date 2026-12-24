# Channel logo, scaled down by Lumen itself. The box scales a picon to the size of its field without smoothing,
# which turns thin lines into steps (sixx HD, for one). Here the file is scaled once with a proper filter,
# keeps its shape whatever the picon set, and is kept in /tmp. If anything fails, the picon is shown as before.
# Only used when /etc/enigma2/lumen-picons-smooth exists (see tools/build.py).
import re
from hashlib import md5
from os import listdir, makedirs, remove, rename
from os.path import exists, getmtime, getsize, join

from Components.config import config
from Components.Renderer.Picon import Picon, getDABImage, getPiconName
from ServiceReference import ServiceReference

ORDNER = "/tmp/lumen-picons"
SCHAERFE = 1  # 1 = none. 1.75 (the value of MetrixHD) was tried and looked harder, not better


def weich(pfad, breite, hoehe):
	try:
		from PIL import Image
		kennung = md5(("%s|%s|%s" % (pfad, getmtime(pfad), getsize(pfad))).encode()).hexdigest()[:16]
		ziel = join(ORDNER, "%s-%dx%d-s%d.png" % (kennung, breite, hoehe, SCHAERFE * 100))
		if exists(ziel):
			return ziel
		bild = Image.open(pfad)
		makedirs(ORDNER, exist_ok=True)
		if len(listdir(ORDNER)) > 800:  # the folder lives in memory: start over instead of growing
			for name in listdir(ORDNER):
				remove(join(ORDNER, name))
		bild = bild.convert("RGBA").convert("RGBa")  # premultiplied: no dark fringe from transparent pixels
		k = min(breite / bild.width, hoehe / bild.height)
		nb, nh = max(1, round(bild.width * k)), max(1, round(bild.height * k))
		klein = (bild if bild.size == (nb, nh) else bild.resize((nb, nh), Image.LANCZOS)).convert("RGBA")
		if SCHAERFE != 1:
			from PIL import ImageEnhance
			klein = ImageEnhance.Sharpness(klein).enhance(SCHAERFE)
		feld = Image.new("RGBA", (breite, hoehe), (0, 0, 0, 0))
		feld.paste(klein, ((breite - nb) // 2, (hoehe - nh) // 2))
		feld.save(ziel + ".tmp", "PNG")
		rename(ziel + ".tmp", ziel)
		return ziel
	except Exception as fehler:
		print("[LumenPicon]", pfad, fehler)
		return ""


# ---------- a logo for streams: IPTV channels borrow the picon of the DVB channel with the same name ----------
NAMEN = {}  # shortened channel name -> service references of the DVB channels called like that
TREFFER = {}  # reference of a stream -> picon file or ""
ALIAS = {"ard": "daserste", "erste": "daserste", "rtl2": "rtlzwei", "rtlii": "rtlzwei", "pro7": "prosieben", "pro7maxx": "prosiebenmaxx", "kabel1": "kabeleins",
	"kabel1doku": "kabeleinsdoku", "kabeleinsdoku": "kabeleinsdoku", "sat1": "sat1", "n24doku": "n24doku", "welt": "welt", "ntv": "ntv", "tele5": "tele5", "servustv": "servustv",
	"servustvdeutschland": "servustv", "zdfinfo": "zdfinfo", "zdfinfokanal": "zdfinfo", "superrtl": "superrtl", "toggo": "superrtl", "toggoplus": "toggoplus", "nitro": "nitro", "rtlnitro": "nitro"}
FUELL = re.compile(r"\b(u?hd|fhd|qhd|sd|4k|8k|hevc|h\.?26[45]|raw|\d{3,4}p|\d{2}fps|backup|multi|de|ger|german|deu|deutsch|deutschland)\b|[\(\[][^\)\]]*[\)\]]")


def kurz(name):
	name = FUELL.sub(" ", name.lower().replace("+", " plus "))
	return re.sub(r"[^a-z0-9\u00e4\u00f6\u00fc]", "", name)


def namen_lesen(datei="/etc/enigma2/lamedb"):
	NAMEN[""] = []  # read once, also when the file is missing
	try:
		zeilen = open(datei, encoding="utf-8", errors="ignore").read().split("\n")
		i = zeilen.index("services") + 1
		while i + 2 < len(zeilen) and zeilen[i] != "end":
			f = zeilen[i].split(":")
			if len(f) >= 5:
				sid, ns, tsid, onid, typ = int(f[0], 16), int(f[1], 16), int(f[2], 16), int(f[3], 16), int(f[4])
				name = zeilen[i + 1].replace("\x86", "").replace("\x87", "")
				rang = (0 if re.search(r"\bhd\b", name.lower()) else 1, 0 if ns >> 16 == 0xC0 else 1)  # HD first, Astra 19.2 first
				NAMEN.setdefault(kurz(name), []).append((rang, "1:0:%X:%X:%X:%X:%X:0:0:0:" % (typ, sid, tsid, onid, ns)))
			i += 3
		for liste in NAMEN.values():
			liste.sort()
	except Exception as fehler:
		print("[LumenPicon] names:", type(fehler).__name__)


def logo(ref, mode=None):
	"""The picon of a channel. A stream without one gets the picon of the DVB channel with the same name."""
	name = getPiconName(ref, mode) if mode is not None else getPiconName(ref)
	if (name and exists(name)) or not ref or "//" not in ref.lower().replace("%3a", ":"):
		return name
	if ref not in TREFFER:
		if not NAMEN:
			namen_lesen()
		if len(TREFFER) > 400:
			TREFFER.clear()
		titel = kurz(ServiceReference(ref).getServiceName())
		TREFFER[ref] = ""
		for _, kandidat in NAMEN.get(ALIAS.get(titel, titel), ())[:6] if titel else ():
			bild = getPiconName(kandidat, mode) if mode is not None else getPiconName(kandidat)
			if bild and exists(bild):
				TREFFER[ref] = bild
				break
	return TREFFER[ref] or name


class LumenPicon(Picon):
	def applySkin(self, desktop, parent):
		# ohneLogo="hide": a channel without a picon shows nothing here instead of the placeholder picture,
		# because its name stands in this place (Components/Renderer/LumenNoPicon.py)
		self.leer = any(a == "ohneLogo" and w == "hide" for a, w in self.skinAttributes or ())
		self.skinAttributes = [(a, w) for a, w in self.skinAttributes or () if a != "ohneLogo"]
		return Picon.applySkin(self, desktop, parent)

	def changed(self, what):
		if not self.instance or what[0] not in (1, 3):
			return Picon.changed(self, what)
		try:
			name = getDABImage(self.source.text) or logo(self.source.text, self.mode)
			if not exists(name):
				name = "" if getattr(self, "leer", False) else self.defaultpngname
			elif not config.usage.showpicon.value:
				name = self.nopicon
			merke = (name, getmtime(name), getsize(name)) if name and exists(name) else name
			if self.pngname == merke:
				return
			if name:
				feld = self.instance.size()
				glatt = weich(name, feld.width(), feld.height())
				self.instance.setScale(0 if glatt else 1)
				self.instance.setPixmapFromFile(glatt or name)
				self.instance.show()
			else:
				self.instance.hide()
			self.pngname = merke
		except Exception as fehler:
			print("[LumenPicon]", fehler)
			self.pngname = ""
			Picon.changed(self, what)

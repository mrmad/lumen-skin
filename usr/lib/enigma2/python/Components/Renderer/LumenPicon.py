# Channel logo, scaled down by Lumen itself. The box scales a picon to the size of its field without smoothing,
# which turns thin lines into steps (sixx HD, for one). Here the file is scaled once with a proper filter,
# keeps its shape whatever the picon set, and is kept in /tmp. If anything fails, the picon is shown as before.
# Only used when /etc/enigma2/lumen-picons-smooth exists (see tools/build.py).
from hashlib import md5
from os import listdir, makedirs, remove, rename
from os.path import exists, getmtime, getsize, join

from Components.config import config
from Components.Renderer.Picon import Picon, getDABImage, getPiconName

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
			name = getDABImage(self.source.text) or getPiconName(self.source.text, self.mode)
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

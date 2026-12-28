# Lumen: long rows in lists of settings. OpenATV writes name and value over the whole row, so a long name ran into its value.
# Such a name now ends with "…" before the value; while the row is marked, the full name stands above its explanation.
# Only what is drawn changes: every page still gets its own rows back, names included. When anything fails, the rows stay as they were.
import re

from enigma import eLabel, eSize

FARBCODE = re.compile(r"\\c[0-9a-fA-F]{8}")
LUFT = 28  # least distance between name and value, on 2560 pixels


def breite(font, text):
	return eLabel.calculateTextSize(font, FARBCODE.sub("", text), eSize(4000, 200), True).width()


def schriften(liste, scale):
	"""Fonts of the name and of the value, as the skin sets them for this list."""
	from skin import parseFont
	angaben = dict(liste.skinAttributes or [])
	name = angaben.get("font")
	if not name:
		return None
	return parseFont(name, scale), parseFont(angaben.get("valueFont") or angaben.get("secondfont") or name, scale), int(LUFT * scale[0][0] / scale[0][1])


def gekuerzt(liste, zeile):
	"""The row as it is drawn: the same one, or a copy with a shorter name."""
	if not isinstance(zeile, tuple) or len(zeile) < 2 or not isinstance(zeile[0], str) or not zeile[0]:
		return zeile
	art = zeile[1].getMulti(False)
	if not art or art[0] not in ("text", "mtext") or not isinstance(art[1], str) or not art[1]:
		return zeile
	namensfont, wertfont, luft = liste.lumen_schriften
	name = zeile[0]
	einzug = (len(name) - len(name.lstrip(" "))) and luft
	platz = liste.instance.size().width() - breite(wertfont, art[1]) - 3 * luft - einzug  # both edges and the distance; the scroll bar takes from the right
	if platz < 200 or breite(namensfont, name) <= platz:
		return zeile
	kurz, lang = 1, len(name)
	while lang - kurz > 1:
		mitte = (kurz + lang) // 2
		if breite(namensfont, name[:mitte].rstrip() + "…") <= platz:
			kurz = mitte
		else:
			lang = mitte
	neu = (name[:kurz].rstrip(" ,") + "…",) + zeile[1:]
	liste.lumen_kurz[id(neu)] = (neu, zeile)
	return neu


def zeichnen(liste):
	"""Gives the drawing side its own list; the page keeps the list it made."""
	if liste.instance is None or getattr(liste, "lumen_schriften", None) is None:
		return
	liste.lumen_kurz = {}
	zeilen = liste.list or []
	neu = [gekuerzt(liste, z) for z in zeilen]
	liste.lumen_gezeigt = neu if liste.lumen_kurz else None
	if liste.lumen_kurz:
		liste.l.setList(neu)


def einrichten():
	from Components import ConfigList as Modul
	from Components.config import config
	from Screens.Setup import Setup
	K = Modul.ConfigList
	if not config.skin.primary_skin.value.startswith("Lumen/") or getattr(K, "lumen", False):
		return
	alt_setzen, alt_skin, alt_aktuell, alt_neu, alt_text = K.setList, K.applySkin, K.getCurrent, K.invalidateCurrent, Setup.getCurrentDescription

	def sicher(liste, was):
		try:
			was()
		except Exception as fehler:
			print("[Lumen] setting rows", type(fehler).__name__, fehler)
			if getattr(liste, "lumen_gezeigt", None):
				liste.l.setList(liste.list)
			liste.lumen_schriften, liste.lumen_kurz, liste.lumen_gezeigt = None, {}, None

	def setList(self, neu):
		alt_setzen(self, neu)
		self.lumen_gezeigt = None
		sicher(self, lambda: zeichnen(self))

	def applySkin(self, desktop, parent):
		fertig = alt_skin(self, desktop, parent)

		def los():
			self.lumen_schriften = schriften(self, parent.scale)
			zeichnen(self)
		sicher(self, los)
		return fertig

	def ganz(self, zeile):
		fund = getattr(self, "lumen_kurz", {}).get(id(zeile))
		return fund[1] if fund and fund[0] is zeile else zeile

	def getCurrent(self, full=True):
		zeile = self.l.getCurrentSelection()
		echt = ganz(self, zeile)
		return alt_aktuell(self, full) if echt is zeile else echt  # a shortened row always has a plain name, nothing to unpack

	def invalidateCurrent(self):
		def los():  # the value has changed: the name may need more or less room now
			nr, zeilen = self.l.getCurrentSelectionIndex(), self.list or []
			if getattr(self, "lumen_schriften", None) is None or self.instance is None or not 0 <= nr < len(zeilen):
				return
			gezeigt = getattr(self, "lumen_gezeigt", None)
			if gezeigt is None or len(gezeigt) != len(zeilen):
				if gekuerzt(self, zeilen[nr]) is not zeilen[nr]:
					zeichnen(self)
			else:
				gezeigt[nr] = gekuerzt(self, zeilen[nr])
		sicher(self, los)
		alt_neu(self)

	def getCurrentDescription(self):
		text = alt_text(self)
		try:
			liste = self["config"]
			zeile = liste.l.getCurrentSelection()
			echt = ganz(liste, zeile)
			if echt is not zeile:
				return "%s\n\n%s" % (echt[0].strip(), text or "")
		except Exception as fehler:
			print("[Lumen] setting rows", type(fehler).__name__, fehler)
		return text

	K.setList, K.applySkin, K.getCurrent, K.invalidateCurrent, Setup.getCurrentDescription = setList, applySkin, getCurrent, invalidateCurrent, getCurrentDescription
	K.list = property(K.getList, setList)
	K.lumen = True

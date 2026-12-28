# Lumen: the rows of the multi EPG and of the vertical EPG, drawn by Lumen instead of OpenATV.
# Multi EPG: a title too long for its column gets a smaller font, or two lines, instead of being cut off.
# Vertical EPG: time in the accent colour, day only when it is not today, title in two lines, a bar in the running programme, no boxes and lines.
# Only with the skin Lumen; when anything is missing or fails, the row of OpenATV is drawn as before.
from time import localtime, time

from enigma import RT_HALIGN_LEFT, RT_HALIGN_RIGHT, RT_VALIGN_CENTER, RT_VALIGN_TOP, RT_WRAP, eLabel, eListboxPythonMultiContent, eSize, gFont

TEXT, BILD = eListboxPythonMultiContent.TYPE_TEXT, eListboxPythonMultiContent.TYPE_PIXMAP_ALPHABLEND

GRUND = 0x4a4d58  # the part of a bar still to come


def farbe(name):
	from skin import parseColor
	return parseColor(name).argb()


def mit_rueckfall(eigene, alte):
	"""Lumen's row; the row of OpenATV when it fails."""
	def zeile(self, *args):
		if not getattr(self, "lumen_aus", False):
			try:
				return eigene(self, *args)
			except Exception as fehler:
				self.lumen_aus = True
				print("[Lumen] guide row", type(fehler).__name__, fehler)
		return alte(self, *args)
	return zeile


def multi(alte_zeile, alte_hoehe):
	def hoehe(self, *args):
		alte_hoehe(self, *args)
		gross = self.eventFontSizeMulti + self.epgConfig.eventfs.value - 4
		self.lumen_breiten, self.lumen_stufen = {}, []
		for nummer, teil in ((2, 0.92), (3, 0.84)):  # a little smaller, still one line
			self.lumen_stufen.append((nummer, gFont(self.eventFontNameMulti, int(gross * teil))))
		self.lumen_stufen.append((4, gFont(self.eventFontNameMulti, max(12, min(int(gross * 0.8), int(self.itemHeight * 0.38))))))  # two lines fill the row
		for nummer, font in self.lumen_stufen:
			self.l.setFont(nummer, font)
		self.lumen_stufen.insert(0, (1, gFont(self.eventFontNameMulti, gross)))

	def zeile(self, changecount, service, eventId, beginTime, duration, EventName, nowTime, service_name):
		res = alte_zeile(self, changecount, service, eventId, beginTime, duration, EventName, nowTime, service_name)
		if beginTime is None:
			return res
		if not hasattr(self, "lumen_farben"):
			self.lumen_farben = {n: farbe(n) for n in ("lText", "lAccent")}
		f = self.lumen_farben
		for i, teil in enumerate(res):
			if teil and teil[0] == eListboxPythonMultiContent.TYPE_PROGRESS:  # thin and filled like the bars of Lumen, without a frame
				x, y, lang, hoch = teil[1:5]
				dick = max(4, hoch // 2)
				y += (hoch - dick) // 2
				res[i] = (TEXT, x, y, lang, dick, 0, 0, "", None, None, GRUND, GRUND)
				if teil[5] > 0:
					res.append((TEXT, x, y, max(dick, lang * min(100, teil[5]) // 100), dick, 0, 0, "", None, None, f["lAccent"], f["lText"]))
		for i, teil in enumerate(res):
			if teil and teil[0] == TEXT and EventName and teil[7] == EventName and teil[1] == self.descr_rect.x:
				platz = teil[3] - 4
				stufe = self.lumen_breiten.get((EventName, platz))
				if stufe is None:  # the largest font the title fits in on one line, else two lines
					stufe = next((n for n, font in self.lumen_stufen[:-1] if eLabel.calculateTextSize(font, EventName, eSize(4000, 200), True).width() <= platz), 4)
					self.lumen_breiten[(EventName, platz)] = stufe
				if stufe > 1:
					res[i] = teil[:5] + (stufe, RT_HALIGN_LEFT | RT_VALIGN_CENTER | (RT_WRAP if stufe == 4 else 0)) + teil[7:]
		return res
	return zeile, hoehe


def vertikal(alte_zeile):
	def zeile(self, service, eventId, beginTime, duration, EventName):
		if self.listSizeWidth != self.l.getItemSize().width():
			self.recalcEntrySize()
		breit, hoch = self.l.getItemSize().width(), self.l.getItemSize().height()
		if beginTime is None:
			return [None, (TEXT, 20, 0, breit - 40, hoch, 1, RT_HALIGN_LEFT | RT_VALIGN_CENTER | RT_WRAP, EventName or "")]
		if not hasattr(self, "lumen_farben"):
			self.lumen_farben = {n: farbe(n) for n in ("lText", "lDim", "lAccent", "lLine")}
		f, jetzt = self.lumen_farben, time()
		ende = beginTime + (duration or 0)
		laeuft, vorbei = beginTime <= jetzt < ende, ende <= jetzt
		rand = max(8, breit // 22)
		zeit_h = int(self.timeFontSizeVertical * 1.35)
		titel_h = int(self.eventFontSizeVertical * 1.28) * 2
		balken = max(4, hoch // 26)
		oben = max(2, (hoch - zeit_h - titel_h) // 2)
		t, heute = localtime(beginTime), localtime(jetzt)
		uhr = "%02d:%02d" % (t[3], t[4])
		res = [None, (TEXT, rand, oben, breit - 2 * rand, zeit_h, 0, RT_HALIGN_LEFT | RT_VALIGN_CENTER, uhr, f["lDim"] if vorbei else f["lAccent"], f["lText"])]
		if t[:3] != heute[:3]:
			res.append((TEXT, rand + int(self.timeFontSizeVertical * 3.1), oben, breit // 2, zeit_h, 0, RT_HALIGN_LEFT | RT_VALIGN_CENTER, "%s %d.%d." % (self.days[t[6]], t[2], t[1]), f["lDim"], f["lText"]))
		uhren, x = self.getPixmapForEntry(service, eventId, beginTime, duration), breit - rand
		for bild in ([self.clocks[uhren]] if uhren else []) + list(self.getIcons(uhren, service, beginTime)):
			x -= self.picx + self.posx
			res.append((BILD, x, oben + (zeit_h - self.picy) // 2, self.picx, self.picy, bild))
		res.append((TEXT, rand, oben + zeit_h, breit - 2 * rand, titel_h, 1, RT_HALIGN_LEFT | RT_VALIGN_TOP | RT_WRAP, EventName or "", f["lDim"] if vorbei else f["lText"], f["lText"]))
		if laeuft and duration:
			links = rand + int(self.timeFontSizeVertical * 3.1)  # beside the time, so that the title keeps its two lines
			lang, y = x - links - (rand if x < breit - rand else 0), oben + (zeit_h - balken) // 2
			res.append((TEXT, links, y, lang, balken, 0, 0, "", None, None, GRUND, GRUND))
			res.append((TEXT, links, y, max(balken, int(lang * (jetzt - beginTime) / duration)), balken, 0, 0, "", None, None, f["lAccent"], f["lText"]))
		return res
	return zeile


def spalte(alte_groesse):
	"""Graphical and infobar guide: OpenATV gives the channels 250 pixels in every resolution. In 2560x1440 that cuts names off, so the
	untouched values grow with the resolution. Whoever has set a width of their own keeps it."""
	def groesse(self):
		from Components.EpgList import Rect
		from enigma import getDesktop
		alte_groesse(self)
		if getDesktop(0).size().width() < 2560:
			return
		werte = [(self.showServiceTitle, self.epgConfig.servicewidth), (self.showPicon, self.epgConfig.piconwidth)]
		name, logo = [(f.value * 4 // 3 if str(f.value) == str(f.default) else f.value) if da else 0 for da, f in werte]
		hoch, breit = self.service_rect.h, name + logo
		self.service_rect = Rect(0, 0, breit, hoch)
		self.event_rect = Rect(breit, 0, self.listSizeWidth - breit, hoch)
		self.picon_size = eSize(min(logo, breit - 2 * self.serviceBorderWidth), hoch - 2 * self.serviceBorderWidth)
	return groesse


def einrichten():
	"""Once at the start, before the first guide opens."""
	from Components import EpgList
	from Components.config import config
	if not config.skin.primary_skin.value.startswith("Lumen/") or getattr(EpgList, "lumen", False):
		return
	m, v = getattr(EpgList, "EPGListMulti", None), getattr(EpgList, "EPGListVertical", None)
	if m is not None and hasattr(m, "buildMultiEntry"):
		zeile, hoehe = multi(m.buildMultiEntry, m.setItemsPerPage)
		m.buildMultiEntry, m.setItemsPerPage = mit_rueckfall(zeile, m.buildMultiEntry), mit_rueckfall(hoehe, m.setItemsPerPage)
	if v is not None and hasattr(v, "buildVerticalEntry"):
		v.buildVerticalEntry = mit_rueckfall(vertikal(v.buildVerticalEntry), v.buildVerticalEntry)
	g = getattr(EpgList, "EPGListGrid", None)
	if g is not None and hasattr(g, "recalcEntrySize"):
		g.recalcEntrySize = mit_rueckfall(spalte(g.recalcEntrySize), g.recalcEntrySize)
	EpgList.lumen = True

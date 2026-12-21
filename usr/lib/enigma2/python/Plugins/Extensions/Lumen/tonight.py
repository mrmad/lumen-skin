# Lumen: "Tonight", the programmes of the first TV favourites at 20:15 as a wall of posters.
# Yellow switches to what runs now. OK switches to the channel. The posters come from the
# same search as in the skin (Components/Renderer/LumenPoster.py), with its cache and its title cards.
import os
from time import localtime, mktime, strftime, time

from enigma import eEPGCache, ePoint, eServiceCenter, eServiceReference, eTimer

from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.Language import language
from Components.Pixmap import Pixmap
from Components.Sources.StaticText import StaticText
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

SPALTEN, ZEILEN = 6, 2
B, H = 304, 456  # the size of the bundled genre placeholders
X0, Y0, ABSTAND, ZEILE = 258, 150, 44, 590
BOUQUETS = "/etc/enigma2/"
PRIMETIME = (20, 15)

WORTE = {
	"Tonight": ("Heute Abend", "Stasera", "Esta noche", "Ce soir", "Сегодня вечером", "الليلة"),
	"Now": ("Jetzt", "Adesso", "Ahora", "Maintenant", "Сейчас", "الآن"),
	"Close": ("Beenden", "Chiudi", "Cerrar", "Fermer", "Закрыть", "إغلاق"),
	"Switch": ("Umschalten", "Sintonizza", "Cambiar", "Regarder", "Переключить", "تبديل"),
	"No favourites with programme data found.": ("Keine Favoriten mit Programmdaten gefunden.", "Nessun preferito con dati EPG.", "No hay favoritos con datos EPG.", "Aucun favori avec données EPG.", "Нет избранного с EPG.", "لا توجد مفضلة ببيانات البرنامج."),
}


def t(text):
	try:
		nr = ("de", "it", "es", "fr", "ru", "ar").index(language.getLanguage()[:2])
		return WORTE[text][nr]
	except (ValueError, KeyError, AttributeError):
		return text


def favoriten(grenze=72):
	"""Channels of the first TV bouquet: (reference, name). Markers and sub-bouquets are left out."""
	try:
		with open(BOUQUETS + "bouquets.tv", encoding="utf-8", errors="replace") as datei:
			zeilen = datei.read().splitlines()
		erster = next(z.split('"')[1] for z in zeilen if z.startswith("#SERVICE") and 'FROM BOUQUET "' in z)
		with open(BOUQUETS + erster, encoding="utf-8", errors="replace") as datei:
			eintraege = [z[9:].strip() for z in datei if z.startswith("#SERVICE ")]
	except (OSError, StopIteration, IndexError):
		return []
	sender, center = [], eServiceCenter.getInstance()
	for eintrag in eintraege:
		teile = eintrag.split(":")
		if len(teile) < 10 or not teile[1].isdigit() or int(teile[1]) & (7 | 64 | 256 | 512):  # directory, marker, numbered marker, invisible
			continue
		ref = eServiceReference(eintrag)
		info = center.info(ref)
		name = (info and info.getName(ref)) or (teile[10] if len(teile) > 10 else "")
		sender.append((eintrag, name.replace("\x86", "").replace("\x87", "")))
		if len(sender) >= grenze:
			break
	return sender


def zeitpunkt(jetzt):
	if jetzt:
		return int(time())
	heute = list(localtime())
	heute[3:6] = [PRIMETIME[0], PRIMETIME[1], 0]
	return int(mktime(tuple(heute)))


def sendungen(sender, zeit, jetzt):
	"""For every channel the programme at that time: (reference, channel, begin, title, text)."""
	epg = eEPGCache.getInstance()
	liste = []
	for ref, name in sender:
		try:
			treffer = epg.lookupEvent(["IBDTSE", (ref, 0, zeit, -1)]) or []
		except Exception:
			treffer = []
		if not treffer or not treffer[0][3]:
			continue
		_, beginn, dauer, titel, kurz, lang = treffer[0]
		# at 20:15 a programme that started long before and ends soon is not what the evening is about
		if not jetzt and beginn < zeit - 20 * 60 and beginn + dauer <= zeit + 45 * 60:
			try:
				folgend = epg.lookupEvent(["IBDTSE", (ref, 0, beginn + dauer + 1, -1)]) or []
			except Exception:
				folgend = []
			if folgend and folgend[0][3]:
				_, beginn, dauer, titel, kurz, lang = folgend[0]
		liste.append((ref, name, beginn, titel.strip(), "%s %s" % (kurz or "", (lang or "")[:300])))
	return liste


def farben():
	try:
		import optionen  # the settings plugin puts the tools folder of the skin on the path
		return optionen.FARBEN[optionen.lesen()["colour"]][0]
	except Exception:
		return "ffb36b"


class LumenTonight(Screen):
	def __init__(self, session):
		akzent = farben()
		karten = ""
		for nr in range(SPALTEN * ZEILEN):
			x, y = X0 + (nr % SPALTEN) * (B + ABSTAND), Y0 + (nr // SPALTEN) * ZEILE
			karten += f'''
			<widget name="poster{nr}" position="{x},{y}" size="{B},{H}" alphatest="blend" zPosition="2" />
			<widget name="kanal{nr}" position="{x},{y + H + 12}" size="{B},40" font="Regular;28" foregroundColor="#00{akzent}" backgroundColor="#00101117" noWrap="1" transparent="1" zPosition="2" />
			<widget name="titel{nr}" position="{x},{y + H + 52}" size="{B},84" font="Regular;32" foregroundColor="#00f6efe4" backgroundColor="#00101117" transparent="1" zPosition="2" />'''
		self.skin = f"""
		<screen name="LumenTonight" position="0,0" size="2560,1440" resolution="2560,1440" title="Lumen" flags="wfNoBorder" backgroundColor="#00101117">
			<widget source="Title" render="Label" position="64,36" size="1600,84" font="Regular;60" foregroundColor="#00f6efe4" backgroundColor="#00101117" transparent="1" />
			<widget name="seite" position="1700,40" size="500,76" font="Regular;36" foregroundColor="#00a39d95" backgroundColor="#00101117" halign="right" valign="center" transparent="1" />
			<widget source="global.CurrentTime" render="Label" position="2300,36" size="204,84" font="Regular;60" foregroundColor="#00f6efe4" backgroundColor="#00101117" halign="right" valign="center" transparent="1">
				<convert type="ClockToText">Default</convert>
			</widget>
			<widget name="auswahl" position="{X0 - 10},{Y0 - 10}" size="{B + 20},{H + 20}" backgroundColor="#00{akzent}" cornerRadius="26" zPosition="1" />
			<widget name="leer" position="0,600" size="2560,120" font="Regular;44" foregroundColor="#00a39d95" backgroundColor="#00101117" halign="center" valign="center" transparent="1" />{karten}
			<eLabel position="64,1376" size="16,16" backgroundColor="#00ef4458" cornerRadius="8" />
			<widget source="key_red" render="Label" position="92,1362" size="400,44" font="Regular;32" foregroundColor="#00f6efe4" backgroundColor="#00101117" transparent="1" />
			<eLabel position="520,1376" size="16,16" backgroundColor="#00ffd23f" cornerRadius="8" />
			<widget source="key_yellow" render="Label" position="548,1362" size="400,44" font="Regular;32" foregroundColor="#00f6efe4" backgroundColor="#00101117" transparent="1" />
			<widget source="key_ok" render="Label" position="976,1362" size="600,44" font="Regular;32" foregroundColor="#00a39d95" backgroundColor="#00101117" transparent="1" />
		</screen>"""
		Screen.__init__(self, session)
		for nr in range(SPALTEN * ZEILEN):
			self["poster%d" % nr] = Pixmap()
			self["kanal%d" % nr] = Label("")
			self["titel%d" % nr] = Label("")
		self["auswahl"] = Label("")
		self["leer"] = Label("")
		self["seite"] = Label("")
		self["key_red"] = StaticText(t("Close"))
		self["key_yellow"] = StaticText("")
		self["key_ok"] = StaticText("OK  " + t("Switch"))
		self["actions"] = ActionMap(["OkCancelActions", "ColorActions", "DirectionActions"], {
			"ok": self.umschalten, "cancel": self.close, "red": self.close, "yellow": self.wechseln,
			"left": lambda: self.gehen(-1), "right": lambda: self.gehen(1),
			"up": lambda: self.gehen(-SPALTEN), "down": lambda: self.gehen(SPALTEN),
		}, -1)
		self.jetzt, self.liste, self.stelle, self.angezeigt, self.fertig = False, [], 0, {}, {}
		self.sender = []
		self.uhr = eTimer()
		self.uhr.callback.append(self.bilder)
		self.onLayoutFinish.append(self.laden)
		self.onClose.append(self.uhr.stop)

	def laden(self):
		if not self.sender:
			self.sender = favoriten()
		zeit = zeitpunkt(self.jetzt)
		self.liste = sendungen(self.sender, zeit, self.jetzt)
		self.stelle = 0
		self.setTitle(t("Now") if self.jetzt else "%s  ·  %s" % (t("Tonight"), strftime("%H:%M", localtime(zeit))))
		self["key_yellow"].setText(t("Tonight") if self.jetzt else t("Now"))
		self["leer"].setText("" if self.liste else t("No favourites with programme data found."))
		self.zeigen()

	def wechseln(self):
		self.jetzt = not self.jetzt
		self.laden()

	def gehen(self, schritt):
		if not self.liste:
			return
		neu = self.stelle + schritt
		if 0 <= neu < len(self.liste):
			alte_seite = self.stelle // (SPALTEN * ZEILEN)
			self.stelle = neu
			if neu // (SPALTEN * ZEILEN) != alte_seite:
				self.zeigen()
			else:
				self.markieren()

	def zeigen(self):
		"""Fills the cards of the page with the selection and asks the poster search for their images."""
		from Components.Renderer import LumenPoster as suche
		pro_seite = SPALTEN * ZEILEN
		anfang = self.stelle // pro_seite * pro_seite
		self.angezeigt, self.fertig, plan = {}, {}, []
		for nr in range(pro_seite):
			if anfang + nr < len(self.liste):
				ref, name, beginn, titel, text = self.liste[anfang + nr]
				wertung = ""
				try:
					w = suche.wertung(titel)
					if w:
						wertung = "  ★ %.1f" % float(w)
						if language.getLanguage()[:2] != "en":
							wertung = wertung.replace(".", ",")
				except Exception:
					pass
				self["kanal%d" % nr].setText("%s  %s%s" % (strftime("%H:%M", localtime(beginn)), name, wertung))
				self["titel%d" % nr].setText(titel)
				masse = (B, H, 18, 0, 0)
				ziel = suche.zielname(titel, "poster", masse)
				self.angezeigt[nr] = (ziel, suche.platzhalter(titel, text, masse))
				if ziel and not os.path.exists(ziel) and suche.ohne.get(ziel, 0) < time():
					plan.append((titel, text, beginn, 0, ziel, masse))
				self.bild(nr, None)
			else:
				for teil in ("kanal", "titel"):
					self["%s%d" % (teil, nr)].setText("")
				self["poster%d" % nr].hide()
		seiten = max(1, (len(self.liste) + pro_seite - 1) // pro_seite)
		self["seite"].setText("%d / %d" % (anfang // pro_seite + 1, seiten) if seiten > 1 else "")
		if plan:
			suche.stand["voraus"] = plan + [p for p in suche.stand["voraus"] if p not in plan]
			suche.anstossen()
		self.markieren()
		self.bilder()

	def bild(self, nr, datei):
		ziel, ersatz = self.angezeigt[nr]
		karte = ziel[:-4] + "-card.png" if ziel else ""
		for kandidat in (datei, ziel, karte, ersatz):
			if kandidat and os.path.exists(kandidat):
				try:
					self["poster%d" % nr].instance.setPixmap(LoadPixmap(kandidat))
					self["poster%d" % nr].show()
				except Exception as fehler:
					print("[Lumen] tonight", type(fehler).__name__)
				return kandidat in (ziel, karte)
		self["poster%d" % nr].hide()
		return False

	def bilder(self):
		"""Looks every 600 ms whether the search has finished images of this page."""
		offen = False
		for nr, (ziel, _) in list(self.angezeigt.items()):
			if self.fertig.get(nr) == ziel:
				continue
			if ziel and os.path.exists(ziel):
				self.bild(nr, ziel)
				self.fertig[nr] = ziel
			else:
				offen = True
		if offen:
			self.uhr.start(600, True)

	def markieren(self):
		if not self.liste:
			self["auswahl"].hide()
			return
		nr = self.stelle % (SPALTEN * ZEILEN)
		x, y = X0 + (nr % SPALTEN) * (B + ABSTAND), Y0 + (nr // SPALTEN) * ZEILE
		self["auswahl"].instance.move(ePoint(x - 10, y - 10))
		self["auswahl"].show()

	def umschalten(self):
		if self.liste:
			self.session.nav.playService(eServiceReference(self.liste[self.stelle][0]))
			self.close()

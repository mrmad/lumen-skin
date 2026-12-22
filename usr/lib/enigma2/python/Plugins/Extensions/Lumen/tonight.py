# Lumen: "Tonight", the programmes of the first TV favourites at 20:15 as a wall of posters.
# Yellow switches to what runs now. OK switches to the channel; for a programme that has not started
# it offers a reminder or a recording. The three best rated get a mark, blue puts the best first. The posters come from the
# same search as in the skin (Components/Renderer/LumenPoster.py), with its cache and its title cards.
import os
from time import localtime, mktime, strftime, time

from enigma import eEPGCache, ePoint, eServiceCenter, eServiceReference, eTimer

from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.Language import language
from Components.Pixmap import Pixmap
from Components.Sources.StaticText import StaticText
from Screens.ChoiceBox import ChoiceBox
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

SPALTEN, ZEILEN = 6, 2
B, H = 304, 456  # the size of the bundled genre placeholders
X0, Y0, ABSTAND, ZEILE = 258, 150, 44, 590
BOUQUETS = "/etc/enigma2/"
PRIMETIME = (20, 15)
TIPPS, AB_WERTUNG = 3, 7.0  # how many programmes get the mark, and the rating they need

WORTE = {
	"Tonight": ("Heute Abend", "Stasera", "Esta noche", "Ce soir", "Сегодня вечером", "الليلة"),
	"Now": ("Jetzt", "Adesso", "Ahora", "Maintenant", "Сейчас", "الآن"),
	"Close": ("Beenden", "Chiudi", "Cerrar", "Fermer", "Закрыть", "إغلاق"),
	"Switch": ("Umschalten", "Sintonizza", "Cambiar", "Regarder", "Переключить", "تبديل"),
	"TIP": ("TIPP", "DA VEDERE", "DESTACADO", "À VOIR", "СОВЕТ", "مُقترح"),
	"Best first": ("Beste zuerst", "Migliori prima", "Mejores primero", "Meilleurs d’abord", "Сначала лучшие", "الأفضل أولًا"),
	"Channel order": ("Senderfolge", "Ordine canali", "Orden de canales", "Ordre des chaînes", "По каналам", "ترتيب القنوات"),
	"Choose": ("Auswählen", "Scegli", "Elegir", "Choisir", "Выбрать", "اختيار"),
	"Switch to the channel now": ("Jetzt auf den Sender schalten", "Passa ora al canale", "Cambiar ahora al canal", "Passer à la chaîne maintenant", "Переключить на канал сейчас", "الانتقال إلى القناة الآن"),
	"Remind me: switch at the start": ("Erinnern: zum Beginn umschalten", "Promemoria: passa al canale all’inizio", "Recordar: cambiar al empezar", "Rappel : basculer au début", "Напомнить: переключить к началу", "تذكير: الانتقال عند البداية"),
	"Record": ("Aufnehmen", "Registra", "Grabar", "Enregistrer", "Записать", "تسجيل"),
	"Reminder set.": ("Erinnerung gesetzt.", "Promemoria impostato.", "Recordatorio creado.", "Rappel créé.", "Напоминание создано.", "تم ضبط التذكير."),
	"Recording planned.": ("Aufnahme geplant.", "Registrazione programmata.", "Grabación programada.", "Enregistrement programmé.", "Запись запланирована.", "تمت جدولة التسجيل."),
	"There is already a timer for this programme.": ("Für diese Sendung gibt es schon einen Timer.", "Esiste già un timer per questo programma.", "Ya hay un temporizador para este programa.", "Un minuteur existe déjà pour cette émission.", "Таймер для этой передачи уже есть.", "يوجد مؤقت لهذا البرنامج بالفعل."),
	"The timer overlaps with another one and was not set.": ("Der Timer überschneidet sich mit einem anderen und wurde nicht gesetzt.", "Il timer si sovrappone a un altro e non è stato impostato.", "El temporizador se solapa con otro y no se ha creado.", "Le minuteur chevauche un autre et n’a pas été créé.", "Таймер пересекается с другим и не создан.", "المؤقت يتداخل مع آخر ولم يُضبط."),
	"The timer could not be set.": ("Der Timer konnte nicht gesetzt werden.", "Impossibile impostare il timer.", "No se pudo crear el temporizador.", "Impossible de créer le minuteur.", "Не удалось создать таймер.", "تعذّر ضبط المؤقت."),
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
	"""For every channel the programme at that time: (reference, channel, begin, title, text, event id, duration)."""
	epg = eEPGCache.getInstance()
	liste = []
	for ref, name in sender:
		try:
			treffer = epg.lookupEvent(["IBDTSE", (ref, 0, zeit, -1)]) or []
		except Exception:
			treffer = []
		if not treffer or not treffer[0][3]:
			continue
		eit, beginn, dauer, titel, kurz, lang = treffer[0]
		# at 20:15 a programme that started long before and ends soon is not what the evening is about
		if not jetzt and beginn < zeit - 20 * 60 and beginn + dauer <= zeit + 45 * 60:
			try:
				folgend = epg.lookupEvent(["IBDTSE", (ref, 0, beginn + dauer + 1, -1)]) or []
			except Exception:
				folgend = []
			if folgend and folgend[0][3]:
				eit, beginn, dauer, titel, kurz, lang = folgend[0]
		liste.append((ref, name, beginn, titel.strip(), "%s %s" % (kurz or "", (lang or "")[:300]), eit, dauer))
	return liste


def note(titel):
	"""Rating out of 10 that the poster search has already brought, else 0."""
	try:
		from Components.Renderer import LumenPoster as suche
		return float(suche.wertung(titel) or 0)
	except Exception:
		return 0.0


def tipps(liste):
	"""Titles of the best rated programmes of the evening: at most TIPPS, only from AB_WERTUNG up."""
	gut = sorted(((note(e[3]), e[3]) for e in liste), reverse=True)
	namen = []
	for wert, titel in gut:
		if wert >= AB_WERTUNG and titel not in namen:
			namen.append(titel)
	return set(namen[:TIPPS])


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
			<widget name="tipp{nr}" position="{x + 14},{y + 14}" size="150,44" font="Regular;24" foregroundColor="#00101117" backgroundColor="#00{akzent}" cornerRadius="22" halign="center" valign="center" zPosition="4" />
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
			<eLabel position="976,1376" size="16,16" backgroundColor="#004ea3ff" cornerRadius="8" />
			<widget source="key_blue" render="Label" position="1004,1362" size="400,44" font="Regular;32" foregroundColor="#00f6efe4" backgroundColor="#00101117" transparent="1" />
			<widget source="key_ok" render="Label" position="1432,1362" size="600,44" font="Regular;32" foregroundColor="#00a39d95" backgroundColor="#00101117" transparent="1" />
		</screen>"""
		Screen.__init__(self, session)
		for nr in range(SPALTEN * ZEILEN):
			self["poster%d" % nr] = Pixmap()
			self["kanal%d" % nr] = Label("")
			self["titel%d" % nr] = Label("")
			self["tipp%d" % nr] = Label(t("TIP"))
		self["auswahl"] = Label("")
		self["leer"] = Label("")
		self["seite"] = Label("")
		self["key_red"] = StaticText(t("Close"))
		self["key_yellow"] = StaticText("")
		self["key_blue"] = StaticText("")
		self["key_ok"] = StaticText("")
		self["actions"] = ActionMap(["OkCancelActions", "ColorActions", "DirectionActions"], {
			"ok": self.umschalten, "cancel": self.close, "red": self.close, "yellow": self.wechseln, "blue": self.ordnen,
			"left": lambda: self.gehen(-1), "right": lambda: self.gehen(1),
			"up": lambda: self.gehen(-SPALTEN), "down": lambda: self.gehen(SPALTEN),
		}, -1)
		self.jetzt, self.liste, self.stelle, self.angezeigt, self.fertig = False, [], 0, {}, {}
		self.sender, self.beste, self.gut = [], False, set()
		self.uhr = eTimer()
		self.uhr.callback.append(self.bilder)
		self.onLayoutFinish.append(self.laden)
		self.onClose.append(self.uhr.stop)

	def laden(self):
		if not self.sender:
			self.sender = favoriten()
		zeit = zeitpunkt(self.jetzt)
		self.liste = sendungen(self.sender, zeit, self.jetzt)
		if self.beste:  # best rated first, the rest keeps the order of the channels
			self.liste.sort(key=lambda e: -note(e[3]))
		self.stelle = 0
		self.setTitle(t("Now") if self.jetzt else "%s  ·  %s" % (t("Tonight"), strftime("%H:%M", localtime(zeit))))
		self["key_yellow"].setText(t("Tonight") if self.jetzt else t("Now"))
		self["key_blue"].setText(t("Channel order") if self.beste else t("Best first"))
		self["key_ok"].setText("OK  " + (t("Switch") if self.jetzt else t("Choose")))
		self["leer"].setText("" if self.liste else t("No favourites with programme data found."))
		self.zeigen()

	def wechseln(self):
		self.jetzt = not self.jetzt
		self.laden()

	def ordnen(self):
		self.beste = not self.beste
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
		self.gut = tipps(self.liste)
		for nr in range(pro_seite):
			if anfang + nr < len(self.liste):
				ref, name, beginn, titel, text = self.liste[anfang + nr][:5]
				self["tipp%d" % nr].show() if titel in self.gut else self["tipp%d" % nr].hide()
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
				self["tipp%d" % nr].hide()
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
		neu = tipps(self.liste)
		if neu != self.gut:
			self.gut = neu
			anfang = self.stelle // (SPALTEN * ZEILEN) * SPALTEN * ZEILEN
			for nr in range(SPALTEN * ZEILEN):
				if anfang + nr < len(self.liste):
					self["tipp%d" % nr].show() if self.liste[anfang + nr][3] in neu else self["tipp%d" % nr].hide()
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
		if not self.liste:
			return
		eintrag = self.liste[self.stelle]
		if self.jetzt or eintrag[2] <= time():  # already running: nothing to plan
			self.schalten(eintrag)
			return
		punkte = [(t("Switch to the channel now"), "schalten"), (t("Remind me: switch at the start"), "erinnern"), (t("Record"), "aufnehmen")]
		self.session.openWithCallback(lambda wahl: self.gewaehlt(eintrag, wahl), ChoiceBox, title="%s  ·  %s" % (strftime("%H:%M", localtime(eintrag[2])), eintrag[3]), list=punkte)

	def schalten(self, eintrag):
		self.session.nav.playService(eServiceReference(eintrag[0]))
		self.close()

	def gewaehlt(self, eintrag, wahl):
		if not wahl:
			return
		if wahl[1] == "schalten":
			self.schalten(eintrag)
		else:
			self.melden(*self.planen(eintrag, wahl[1] == "erinnern"))

	def melden(self, text, gut):
		self.session.open(MessageBox, t(text), MessageBox.TYPE_INFO if gut else MessageBox.TYPE_ERROR, timeout=5)

	def planen(self, eintrag, erinnern):
		"""Sets a timer for the programme: a reminder switches at its start, otherwise it is recorded
		with the margins set in OpenATV. Returns (message, success)."""
		ref, _, beginn, _, _, eit, dauer = eintrag
		try:
			from RecordTimer import RecordTimerEntry, parseEvent
			from ServiceReference import ServiceReference
			plan = self.session.nav.RecordTimer
			for alt in list(plan.timer_list) + list(plan.processed_timers):
				if alt.eit == eit and str(alt.service_ref) == ref and not alt.disabled:
					return "There is already a timer for this programme.", False
			ereignis = eEPGCache.getInstance().lookupEventId(eServiceReference(ref), eit)
			if ereignis is None:
				return "The timer could not be set.", False
			neu = RecordTimerEntry(ServiceReference(ref), checkOldTimers=True, *parseEvent(ereignis))
			if erinnern:
				neu.justplay = True
				neu.begin, neu.end = beginn, beginn + dauer
			if plan.record(neu):  # a list of the timers it collides with
				return "The timer overlaps with another one and was not set.", False
			return ("Reminder set." if erinnern else "Recording planned."), True
		except Exception as fehler:
			print("[Lumen] tonight timer", type(fehler).__name__, fehler)
			return "The timer could not be set.", False

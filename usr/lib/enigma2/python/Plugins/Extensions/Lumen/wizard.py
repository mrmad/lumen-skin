# Lumen: setup assistant. Eleven pages: welcome, colour, infobar, progress, second infobar, channel list, programme
# details, EPG, weather, posters, overview. Every page with a choice shows the picture of the marked choice.
# The look changes only on the last page: "Apply" writes /etc/enigma2/lumen.json and builds the skin once.
# The weather place and the TMDB key need no build and are saved as soon as they are entered. Both are optional.
# Everything else stays at its default and is found in the settings. Green or OK goes on, red goes back,
# EXIT leaves without a change. Opens once after the first installation, later under "More" in the settings.
import os

from enigma import eConsoleAppContainer
from Components.ActionMap import ActionMap
from Components.MenuList import MenuList
from Components.Pixmap import Pixmap
from Components.Sources.StaticText import StaticText
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Screens.Standby import TryQuitMainloop
from Tools.LoadPixmap import LoadPixmap

from Screens.VirtualKeyBoard import VirtualKeyBoard

from .plugin import BILDER, LUMEN, OrtWahl, optionen, ort_gesetzt, schluessel_gesetzt, schluessel_pruefen, schluessel_speichern, senderliste_ansicht, t, zweite_infobar_zeigen

OHNE_WAHL = {"resolution": "infobar_A.jpg", "welcome": "channellist_A.jpg", "weather": "infobar_A.jpg", "poster": "secondinfobar_B.jpg"}


def seiten():
	a = t("Standard")
	return [
		("welcome", t("Welcome"), t("Lumen is installed and runs with its defaults. In a few steps you choose how it should look. Everything can be changed later under Extensions › Lumen."),
			[("start", t("Let's go")), ("skip", t("Continue with the defaults"))]),
		("resolution", t("Resolution"), t("Lumen is drawn in 2560x1440. Boxes that are slow with it can use 1920x1080."),
			[("1440", t("2560x1440, as drawn")), ("1080", t("1920x1080, scaled down"))]) if optionen.darf_1440() else
		("resolution", t("Resolution"), t("This image is %s. 2560x1440 needs OpenATV 8.1 or newer, so Lumen runs in 1920x1080 here.") % (" ".join(x for x in optionen.image()[:2] if x) or t("unknown")),
			[("1080", t("1920x1080, scaled down"))]),
		("colour", t("Colour"), t("The accent colour of the selection, the symbols and the bars."),
			[("amber", t("Amber")), ("blue", t("Blue")), ("mint", t("Mint")), ("violet", t("Violet")), ("coral", t("Coral")), ("turquoise", t("Turquoise")), ("ice", t("Ice grey")), ("rose", t("Rosé")), ("lime", t("Lime")), ("lucia", "Lucia"), ("jason", "Jason")]),
		("infobar", t("Infobar"), t("What appears when you switch channels."),
			[("A", a), ("B", t("Compact, one bar")), ("C", t("With poster and short text")), ("D", t("Standard with backdrop")), ("E", t("Backdrop, clock on the left")), ("F", t("Compact with backdrop")), ("H", t("Corner card"))]),
		("progress", t("Progress in the infobar"), t("How the infobar shows how far the programme has run."),
			[("bar", t("Thin bar")), ("area", t("Tinted area")), ("both", t("Area and bar"))]),
		("secondinfobar", t("Second infobar"), t("What a second press of OK shows: now and next with the description."),
			[("A", a), ("B", t("With posters")), ("C", t("With backdrop")), ("D", t("Tall, with backdrop and guide")), ("E", t("Poster page at the right edge"))]),
		("channellist", t("Channel list"), t("What stands to the right of the channels."),
			[("A", a), ("B", t("Without poster")), ("C", t("Only the list")), ("D", t("With live TV"))]),
		("eventview", t("Programme details"), t("The page of one programme, opened with INFO."),
			[("A", a), ("B", t("Text only")), ("C", t("With backdrop"))]),
		("epg", t("EPG of one channel"), t("The programme of one channel as a list."),
			[("A", a), ("B", t("Wide list without image")), ("C", t("Portrait poster")), ("D", t("With backdrop"))]),
		("weather", t("Weather"), t("For which place should Lumen show the weather? Without a place the weather stays empty, unless one is set in the OpenATV weather."),
			[("next", t("Keep %s") % ort_gesetzt()), ("set", t("Enter the place"))] if ort_gesetzt() else [("set", t("Enter the place")), ("next", t("Continue without a place"))]),
		("poster", t("Posters"), t("A key is already set. After a new image Lumen brings it back from its backup on your drive.") if schluessel_gesetzt() else t("Lumen finds posters for series and the public channels by itself. A free key from themoviedb.org adds films and ratings. It is optional."),
			[("next", t("Keep the key that is set") if schluessel_gesetzt() else t("Continue without a key")), ("set", t("Enter a TMDB key"))]),
		("summary", t("Overview"), t("Lumen is now built once with your choice, that takes about a minute. Then the interface restarts."),
			[("apply", t("Apply and build"))]),
	]


# the first choice the assistant offers after a first installation
VORSCHLAG = {"progress": "area", "secondinfobar": "C", "eventview": "C", "epg": "D"}


class LumenWizard(OrtWahl, Screen):
	# the screen itself is in the skin (LumenWizard); this is only for a skin without it
	skin = """
	<screen name="LumenWizard" position="center,center" size="1600,900" title="Lumen">
		<widget source="headline" render="Label" position="40,30" size="900,70" font="Regular;48" />
		<widget source="step" render="Label" position="1300,30" size="260,70" font="Regular;36" halign="right" />
		<widget source="text" render="Label" position="40,120" size="760,200" font="Regular;30" />
		<widget name="list" position="40,340" size="760,440" itemHeight="60" font="Regular;34" />
		<widget name="preview" position="840,120" size="720,405" alphatest="blend" scale="1" />
		<widget source="hint" render="Label" position="840,550" size="720,240" font="Regular;28" />
		<widget source="status" render="Label" position="840,800" size="720,50" font="Regular;30" />
		<widget source="key_red" render="Label" position="40,830" size="300,44" font="Regular;30" />
		<widget source="key_green" render="Label" position="360,830" size="300,44" font="Regular;30" />
		<widget source="key_exit" render="Label" position="40,790" size="700,36" font="Regular;26" />
	</screen>"""

	def __init__(self, session, erstmals=False):
		Screen.__init__(self, session)
		self.setTitle(t("Set up Lumen"))
		self.wahl = optionen.lesen()
		if erstmals:  # after a first installation the new views are picked in advance; nothing changes before "Apply"
			self.wahl.update(VORSCHLAG)
		self.seiten = seiten()
		self.nr = 0
		self.laeuft = False
		self.ausgabe = []
		self["list"] = MenuList([])
		self["preview"] = Pixmap()
		for name in ("headline", "step", "text", "hint", "status", "key_red", "key_green"):
			self[name] = StaticText("")
		self["key_exit"] = StaticText("EXIT  " + t("Leave without a change"))
		self["actions"] = ActionMap(["OkCancelActions", "ColorActions", "DirectionActions"], {
			"ok": self.weiter, "green": self.weiter, "red": self.zurueck, "cancel": self.schliessen,
			"up": self["list"].up, "down": self["list"].down,
		}, -2)
		self["list"].onSelectionChanged.append(self.vorschau)
		self.onLayoutFinish.append(self.zeigen)

	def unveraendert(self):
		return self.wahl == optionen.lesen() and os.path.exists(optionen.DATEI)

	def zeigen(self):
		art, titel, text, punkte = self.seiten[self.nr]
		fertig = art == "summary" and self.unveraendert()
		if fertig:  # nothing to build: say so instead of closing without a word
			text = t("Your choice matches what is already built. Nothing has to be built, the weather place and the key are saved.")
			punkte = [("apply", t("Done"))]
		self["headline"].setText(titel)
		self["step"].setText("%d / %d" % (self.nr + 1, len(self.seiten)))
		self["text"].setText(text)
		self["status"].setText("")
		self["list"].setList([(name, wert) for wert, name in punkte])
		werte = [wert for wert, _ in punkte]
		self["list"].moveToIndex(werte.index(self.wahl[art]) if self.wahl.get(art) in werte else 0)
		self["key_red"].setText(t("Later") if self.nr == 0 else t("Back"))
		self["key_green"].setText(t("Start") if self.nr == 0 else t("Done") if fertig else t("Apply") if art == "summary" else t("Continue"))
		self["hint"].setText(self.uebersicht() if art == "summary" else "")
		self.vorschau()

	def uebersicht(self):
		zeilen = []
		for art, titel, _, punkte in self.seiten:
			namen = dict(punkte)
			if art in self.wahl and self.wahl[art] in namen:
				zeilen.append("%s:  %s" % (titel, namen[self.wahl[art]]))
		zeilen.append("%s:  %s" % (t("Weather"), ort_gesetzt() or "–"))
		zeilen.append("%s:  %s" % (t("TMDB key"), t("set") if schluessel_gesetzt() else "–"))
		return "\n".join(zeilen)

	def vorschau(self):
		"""Picture of the marked choice; the overview shows the chosen colour."""
		try:
			art = self.seiten[self.nr][0]
			jetzt = self["list"].getCurrent()
			datei = ""
			if art in ("colour", "infobar", "progress", "secondinfobar", "channellist", "eventview", "epg") and jetzt:
				datei = BILDER + "%s_%s.jpg" % (art, jetzt[1])
			elif art == "summary":
				datei = BILDER + "colour_%s.jpg" % self.wahl["colour"]
			elif art in OHNE_WAHL:  # pages without a choice still show what Lumen looks like
				datei = BILDER + OHNE_WAHL[art]
			if datei and os.path.exists(datei):
				self["preview"].instance.setPixmap(LoadPixmap(datei))
				self["preview"].show()
			else:
				self["preview"].hide()
		except Exception as fehler:
			print("[Lumen] assistant", type(fehler).__name__)

	def weiter(self):
		if self.laeuft:
			return
		art = self.seiten[self.nr][0]
		jetzt = self["list"].getCurrent()
		wert = jetzt[1] if jetzt else None
		if art == "welcome" and wert == "skip":
			self.close()
		elif art == "weather" and wert == "set":
			self.ort_fragen()
		elif art == "poster" and wert == "set":
			self.session.openWithCallback(self.schluessel_getippt, VirtualKeyBoard, title=t("Key from themoviedb.org (API key v3)"), text="")
		elif art == "summary":
			self.anwenden()
		else:
			if art in self.wahl and wert is not None:
				self.wahl[art] = wert
			self.nr += 1
			self.zeigen()

	def nach_eingabe(self, meldung):
		# the page is built again so that its entries name the new state, then the next page follows
		nr = self.nr
		self.seiten = seiten()
		self.nr = nr + 1
		self.zeigen()
		self["status"].setText(meldung)

	def ort_fertig(self, name):
		if name:
			self.nach_eingabe(t("Weather for %s") % name)

	def schluessel_getippt(self, text):
		if text is None or not text.strip():
			return
		if not schluessel_pruefen(text):
			self["status"].setText(t("That does not look like a TMDB key. Nothing was saved."))
			return
		try:
			schluessel_speichern(schluessel_pruefen(text))
		except OSError as fehler:
			print("[Lumen] assistant", type(fehler).__name__)
			return
		self.nach_eingabe(t("TMDB key saved."))

	def zurueck(self):
		if self.laeuft:
			return
		if self.nr == 0:
			self.close()
		else:
			self.nr -= 1
			self.zeigen()

	def schliessen(self):
		if not self.laeuft:
			self.close()

	def anwenden(self):
		if self.unveraendert():
			zweite_infobar_zeigen()
			self.close()  # nothing chosen that differs: no build, no restart (the page says so)
			return
		alt = optionen.lesen()
		optionen.schreiben(self.wahl)
		senderliste_ansicht(self.wahl["channellist"], alt.get("channellist"))
		zweite_infobar_zeigen()  # the assistant asked for a view of the second infobar: make OpenATV show it
		self.laeuft = True
		self["status"].setText(t("Applying, this takes about a minute ..."))
		self.ausgabe = []
		self.bau = eConsoleAppContainer()
		self.bau.dataAvail.append(lambda d: self.ausgabe.append(d.decode(errors="replace") if isinstance(d, bytes) else d))
		self.bau.appClosed.append(self.gebaut)
		self.bau.execute("python3 " + LUMEN + "tools/build.py")

	def gebaut(self, code):
		self.laeuft = False
		self["status"].setText("")
		if code:
			zeilen = "".join(self.ausgabe).strip().splitlines()[-4:]
			self.session.open(MessageBox, t("The skin could not be built, nothing was changed:") + "\n" + "\n".join(zeilen), MessageBox.TYPE_ERROR)
			return
		# No question any more: with a timeout the box stayed hidden until the screen closed, so nothing seemed to happen.
		# TryQuitMainloop asks by itself if a recording is running.
		self.session.open(TryQuitMainloop, 3)

	def neustart(self, ja):
		if ja:
			self.session.open(TryQuitMainloop, 3)
		else:
			self.close()

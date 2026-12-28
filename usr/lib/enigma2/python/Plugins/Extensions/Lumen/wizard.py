# Lumen: setup assistant. One step per screen, as a carousel: the picture of the marked choice stands large in the middle,
# the neighbours small beside it, LEFT and RIGHT browse. The steps: welcome, resolution, style, colour, weather, posters,
# overview. A style sets infobar, second infobar, channel list, programme details, EPG and progress together; the last
# entry "Set it up yourself" opens the single steps for these instead.
# The look changes only on the last page: "Apply" writes /etc/enigma2/lumen.json and builds the skin once.
# The weather place and the TMDB key need no build and are saved as soon as they are entered. Both are optional.
# Green or OK goes on, red goes back, EXIT leaves without a change. Opens once after the first installation, later
# under "More" in the settings.
import os

from enigma import eConsoleAppContainer
from Components.ActionMap import ActionMap
from Components.ProgressBar import ProgressBar
from Components.Label import Label
from Components.Pixmap import Pixmap
from Components.Sources.StaticText import StaticText
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Screens.Standby import TryQuitMainloop
from Tools.LoadPixmap import LoadPixmap

from Screens.VirtualKeyBoard import VirtualKeyBoard

from .leistenbild import leiste_bild, leistenbild
from .plugin import BILDER, LUMEN, OrtWahl, optionen, ort_gesetzt, schluessel_gesetzt, schluessel_pruefen, schluessel_speichern, senderliste_ansicht, t, zweite_infobar_zeigen

from . import plugin as _geladen  # after an update without a restart this is still the plugin of the version before: take new names with a fallback

SCHLUESSEL = getattr(_geladen, "SCHLUESSEL", "/etc/enigma2/lumen_tmdb.txt")
SCHLUESSEL_FANART = getattr(_geladen, "SCHLUESSEL_FANART", "/etc/enigma2/lumen_fanart.txt")
SCHLUESSEL_TVDB = getattr(_geladen, "SCHLUESSEL_TVDB", "/etc/enigma2/lumen_tvdb.txt")

OHNE_WAHL = {"number": "infobar_A.jpg", "ecmbar": "infobar_A.jpg", "resolution": "infobar_A.jpg", "welcome": "channellist_A.jpg", "weather": "infobar_A.jpg", "poster": "secondinfobar_B.jpg"}


# A style is a set of views that go together. Only views that exist as single choices too.
STILE = {
	"classic": {"infobar": "A", "artwork": "off", "secondinfobar": "A", "channellist": "A", "eventview": "A", "epg": "A", "progress": "bar"},
	"cinema": {"infobar": "E", "secondinfobar": "D", "channellist": "A", "eventview": "C", "epg": "D", "progress": "both"},
	"bigpicture": {"infobar": "H", "secondinfobar": "E", "channellist": "C", "eventview": "B", "epg": "B", "progress": "bar"},
	"cards": {"infobar": "I", "clock": "card", "facts": "line", "artwork": "backdrop", "secondinfobar": "C", "channellist": "A", "eventview": "C", "epg": "D", "progress": "both"},
	"poster": {"infobar": "C", "secondinfobar": "B", "channellist": "A", "eventview": "A", "epg": "C", "progress": "bar"},
}
EINZELN = ("infobar", "elements", "artwork", "number", "ecmbar", "progress", "secondinfobar", "channellist", "eventview", "epg")  # the steps behind "Set it up yourself"
MIT_BILD = ("style", "colour") + EINZELN
GEWAEHLT = ("resolution", "colour") + EINZELN  # pages whose marked entry is a value of lumen.json


def stil_von(wahl):
	for name, werte in STILE.items():
		if all(wahl.get(k) == v for k, v in werte.items()):
			return name
	return "custom"


# Which picture of the programme a view shows: "" none, "p" poster, "b" backdrop, "pb" both. Said on a sign above the preview.
SENDUNGSBILD = {
	"infobar": {"A": "", "B": "", "C": "p", "E": "b", "H": "", "I": ""},
	"artwork": {"off": "", "backdrop": "b"},
	"secondinfobar": {"A": "", "B": "p", "C": "b", "D": "b", "E": "p"},
	"channellist": {"A": "p", "B": "", "C": "", "D": "p"},
	"eventview": {"A": "pb", "B": "", "C": "b"},
	"epg": {"A": "b", "B": "", "C": "p", "D": "b"},
}


def sendungsbild(art, wert, bilder="off"):
	"""(text, has a picture) for the sign, or None on pages where the question does not arise. A style is judged by its infobar."""
	stil = art == "style" and wert in STILE
	bild = SENDUNGSBILD.get("infobar" if stil else art, {}).get(STILE[wert]["infobar"] if stil else wert)
	if (STILE[wert]["infobar"] if stil else wert if art == "infobar" else "") == "I":  # the adjustable infobar shows what is chosen for it
		bild = {"backdrop": "b", "poster": "p", "both": "pb"}.get(STILE[wert].get("artwork") if stil else bilder, "")
	elif art == "infobar" and wert in ("A", "B"):  # these two have a switch for the backdrop
		bild = "b" if bilder in ("backdrop", "both") else ""
	if bild is None:
		return None
	text = {"": t("Without a picture of the programme"), "p": t("With poster of the programme"), "b": t("With backdrop of the programme"), "pb": t("With poster and backdrop")}[bild]
	return ("%s: %s" % (t("Infobar"), text) if stil else text), bool(bild)


def stil_text():
	return {
		"classic": t("The standard views: clear bars, logo and clock. Only the channel list, the EPG and the details show pictures."),
		"cinema": t("The backdrop of the programme in the infobar, the second infobar and the programme details."),
		"bigpicture": t("As much of the picture as possible: a small card in the corner, the list without panels."),
		"cards": t("The infobar as one card with the backdrop, the next programme and the channel number in cards of their own."),
		"poster": t("Posters in the infobar, the second infobar and the EPG."),
		"custom": t("Choose every view yourself, step by step."),
	}


def KEYS():
	"""The keys the poster page asks for: entry, name, file, title of the keyboard."""
	return [
		("set", t("TMDB key"), SCHLUESSEL, t("Key from themoviedb.org (API key v3)")),
		("tvdb", t("TheTVDB key"), SCHLUESSEL_TVDB, t("Key from thetvdb.com (API key v4)")),
		("fanart", t("fanart.tv key"), SCHLUESSEL_FANART, t("Key from fanart.tv (personal API key)")),
	]


def seiten(einzeln=False, infobar=""):
	"""The pages. "infobar" is the view chosen so far: the pages after it offer only what this view has."""
	from . import plugin
	orte, teile = getattr(plugin, "NUMMER_IN", {}), getattr(plugin, "ELEMENT_IN", {})  # right after an update the plugin in memory is the one before
	a = t("Standard")
	alle = [
		("welcome", t("Welcome"), t("Lumen is installed and runs with its defaults. In a few steps you choose how it should look. Everything can be changed later under Extensions › Lumen."),
			[("start", t("Let's go"))]),  # one entry only: a second one that closes the assistant was chosen by mistake while browsing
		("resolution", t("Resolution"), t("Lumen is drawn in 2560x1440. Boxes that are slow with it can use 1920x1080."),
			[("1440", t("2560x1440, as drawn")), ("1080", t("1920x1080, scaled down"))]) if optionen.darf_1440() else
		("resolution", t("Resolution"), t("This image is %s. 2560x1440 needs OpenATV 8.1 or newer, so Lumen runs in 1920x1080 here.") % (" ".join(x for x in optionen.image()[:2] if x) or t("unknown")),
			[("1080", t("1920x1080, scaled down"))]),
		("style", t("Style"), t("How Lumen should look. One choice sets all views together."),
			[("classic", t("Classic")), ("cinema", t("Cinema")), ("cards", t("Cards")), ("bigpicture", t("Big picture")), ("poster", t("Posters")), ("custom", t("Set it up yourself"))]),
		("colour", t("Colour"), t("The accent colour of the selection, the symbols and the bars."),
			[("amber", t("Amber")), ("blue", t("Blue")), ("mint", t("Mint")), ("violet", t("Violet")), ("coral", t("Coral")), ("turquoise", t("Turquoise")), ("ice", t("Ice grey")), ("rose", t("Rosé")), ("lime", t("Lime")), ("lucia", "Lucia"), ("jason", "Jason")]),
		("infobar", t("Infobar"), t("What appears when you switch channels."),
			infoleisten_wenn_da()),
		("elements", t("Elements of the infobar"), t("Adjust this infobar: channel number, clock, technical facts, pictures and more. All of it can be changed later in the settings."),
			[("open", t("Choose the elements")), ("next", t("Continue"))]),
		("artwork", t("Pictures of the programme"), t("The backdrop of the programme behind this infobar, or none."),
			[("off", t("None")), ("backdrop", t("Backdrop"))]),
		("number", t("Channel number"), t("Where the infobar shows the number of the channel."),
			[(k, n) for k, n in (("pill", t("Under the logo")), ("bar", t("In the bar above")), ("card", t("Card in the corner")), ("line", t("Large with a line")), ("off", t("Off"))) if infobar in orte.get(k, infobar)]),
		("ecmbar", t("Technical bar"), t("The narrow bar with encryption, picture, sound and network."),
			[("top", t("Above the infobar")), ("bottom", t("Below the infobar")), ("off", t("Off"))]),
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
		("poster", t("Posters"), t("Lumen finds posters for series and the public channels by itself. Free keys add more: TMDB brings films and ratings, TheTVDB daily shows, fanart.tv backdrops without lettering. All three are optional."),
			[(art, name + ":  " + (t("set") if schluessel_gesetzt(ziel) else t("not set"))) for art, name, ziel, _ in KEYS()] + [("next", t("Continue"))]),
		("summary", t("Overview"), t("Lumen is now built once with your choice, that takes about a minute. Then the interface restarts."),
			[("apply", t("Apply and build"))]),
	]
	leer = [name for name, da in (("number", any(infobar in o for o in orte.values()) or not orte), ("ecmbar", infobar in teile.get("ecmbar", infobar))) if not da]
	leer += [] if infobar in ("A", "B", "") else ["artwork"]  # the adjustable infobar has it in its list, the others are fixed
	leer.append("number" if infobar in teile.get("clock", "") and infobar else "elements")  # the adjustable infobar has its list, the number is in it
	return [s for s in alle if (einzeln or s[0] not in EINZELN) and s[0] not in leer]


# the first choice the assistant offers after a first installation
VORSCHLAG = "cinema"  # the style marked on the style page


def schluessel_stand():
	"""All three keys with their state in one line: shown on the poster page and in the overview."""
	kurz = {"set": "TMDB", "tvdb": "TheTVDB", "fanart": "fanart.tv"}
	return "  ·  ".join("%s:  %s" % (kurz.get(art, name), t("set") if schluessel_gesetzt(ziel) else t("not set")) for art, name, ziel, _ in KEYS())


def infoleisten_wenn_da():
	"""Right after an update the interface still runs the plugin of the version before; a name that is new there must not stop the assistant."""
	from . import plugin
	return getattr(plugin, "infoleisten", lambda: [("A", t("Standard"))])()


class LumenWizard(OrtWahl, Screen):
	# the screen itself is in the skin (LumenWizard); this is only for a skin without it
	skin = """
	<screen name="LumenWizard" position="center,center" size="1600,900" title="Lumen">
		<widget name="bar" position="0,0" size="1600,6" />
		<widget source="step" render="Label" position="40,20" size="700,36" font="Regular;28" />
		<widget source="headline" render="Label" position="40,56" size="900,60" font="Regular;44" />
		<widget name="prev" position="20,330" size="250,141" alphatest="blend" scale="1" />
		<widget name="preview" position="300,130" size="1000,563" alphatest="blend" scale="1" />
		<widget name="next" position="1330,330" size="250,141" alphatest="blend" scale="1" />
		<widget source="hint" render="Label" position="340,170" size="920,480" font="Regular;28" />
		<widget source="choice" render="Label" position="300,700" size="1000,60" font="Regular;44" halign="center" />
		<widget source="text" render="Label" position="200,764" size="1200,36" font="Regular;26" halign="center" />
		<widget source="count" render="Label" position="300,802" size="1000,30" font="Regular;24" halign="center" />
		<widget source="status" render="Label" position="300,832" size="1000,30" font="Regular;24" halign="center" />
		<widget source="key_red" render="Label" position="40,856" size="300,36" font="Regular;26" />
		<widget source="key_green" render="Label" position="360,856" size="300,36" font="Regular;26" />
		<widget source="key_exit" render="Label" position="800,856" size="760,36" font="Regular;24" halign="right" />
	</screen>"""

	def __init__(self, session, erstmals=False):
		Screen.__init__(self, session)
		self.setTitle(t("Set up Lumen"))
		self.wahl = optionen.lesen()
		# after a first installation the style page marks a suggestion; nothing changes before "Apply"
		self.stil = VORSCHLAG if erstmals else stil_von(self.wahl)
		self.seiten = seiten(self.stil == "custom", self.wahl["infobar"])
		self.nr = 0
		self.punkte, self.pos = [], 0
		self.laeuft = False
		self.ausgabe = []
		self["bar"] = ProgressBar()
		for name in ("prev", "preview", "next"):
			self[name] = Pixmap()
		for name in ("sign_with", "sign_without"):
			self[name] = Label("")
		for name in ("headline", "step", "text", "hint", "status", "choice", "count", "key_red", "key_green"):
			self[name] = StaticText("")
		self["key_exit"] = StaticText("‹ ›  " + t("Browse") + "      EXIT  " + t("Leave without a change"))
		self["actions"] = ActionMap(["OkCancelActions", "ColorActions", "DirectionActions"], {
			"ok": self.weiter, "green": self.weiter, "red": self.zurueck, "cancel": self.schliessen,
			"left": lambda: self.blaettern(-1), "right": lambda: self.blaettern(1), "up": lambda: self.blaettern(-1), "down": lambda: self.blaettern(1),
		}, -2)
		self.onLayoutFinish.append(self.zeigen)

	def blaettern(self, schritt):
		if self.laeuft or len(self.punkte) < 2:
			return
		self.pos = (self.pos + schritt) % len(self.punkte)
		self.vorschau()

	def unveraendert(self):
		return self.wahl == optionen.lesen() and os.path.exists(optionen.DATEI)

	def zeigen(self):
		art, titel, text, punkte = self.seiten[self.nr]
		fertig = art == "summary" and self.unveraendert()
		if fertig:  # nothing to build: say so instead of closing without a word
			text = t("Your choice matches what is already built. Nothing has to be built, the weather place and the key are saved.")
			punkte = [("apply", t("Done"))]
		self["headline"].setText(titel)
		self["step"].setText(t("Step %d of %d") % (self.nr + 1, len(self.seiten)))
		self["bar"].setValue((self.nr + 1) * 100 // len(self.seiten))
		self.satz = text
		self["status"].setText("")
		self.punkte = list(punkte)
		werte = [wert for wert, _ in punkte]
		jetzt = self.stil if art == "style" else self.wahl.get(art)
		if art == "artwork" and jetzt == "both":  # chosen for the adjustable infobar; here only the backdrop of it exists
			jetzt = "backdrop"
		self.pos = werte.index(jetzt) if jetzt in werte else 0
		if art == "poster":
			self["status"].setText(schluessel_stand())
		if art == "poster":  # the page opens on the first key that is still missing, so that none of the three is overlooked
			offen = [k[0] for k in KEYS() if not schluessel_gesetzt(k[2])]
			self.pos = werte.index(offen[0] if offen else "next")
		self["key_red"].setText(t("Later") if self.nr == 0 else t("Back"))
		self["key_green"].setText(t("Start") if self.nr == 0 else t("Done") if fertig else t("Apply") if art == "summary" else t("Continue"))
		self["hint"].setText(self.uebersicht() if art == "summary" else "")
		self.vorschau()

	def uebersicht(self):
		zeilen = []
		for art, titel, _, punkte in seiten(True, self.wahl["infobar"]):
			if art == "style":
				zeilen.append("%s:  %s" % (titel, dict(punkte)[self.stil]))
				continue
			namen = dict(punkte)
			if art in GEWAEHLT and self.wahl.get(art) in namen:
				zeilen.append("%s:  %s" % (titel, namen[self.wahl[art]]))
		zeilen.append("%s:  %s" % (t("Weather"), ort_gesetzt() or "–"))
		zeilen.append(schluessel_stand())  # one line for all three, so that the list fits its field
		return "\n".join(zeilen)

	def bild(self, art, wert):
		if art in ("infobar", "artwork", "number", "elements"):  # the chosen infobar itself, with the elements chosen for it
			werte = dict(self.wahl, **{art: wert}) if art in ("number", "artwork") else self.wahl
			fertig = (leistenbild if art == "number" else leiste_bild)(wert if art == "infobar" else self.wahl.get("infobar"), werte)
			if fertig:
				return fertig
		if art in MIT_BILD:
			return BILDER + "%s_%s.jpg" % (art, wert)
		if art == "summary":
			return BILDER + "colour_%s.jpg" % self.wahl["colour"]
		return BILDER + OHNE_WAHL.get(art, "")

	def gedimmt(self, datei):
		"""A darkened copy for the neighbours, so that the choice in the middle stands out. Without Pillow the picture as it is."""
		ziel = "/tmp/lumen-assistant/" + os.path.basename(datei)
		try:
			if os.path.isfile(ziel) and os.path.getmtime(ziel) >= os.path.getctime(datei):  # after an update the pictures are new
				return ziel
			from PIL import Image, ImageEnhance
			os.makedirs("/tmp/lumen-assistant", exist_ok=True)
			ImageEnhance.Brightness(Image.open(datei).convert("RGB")).enhance(0.38).save(ziel, quality=80)
			return ziel
		except Exception as fehler:
			print("[Lumen] assistant", type(fehler).__name__)
			return datei

	def vorschau(self):
		"""The marked choice large in the middle, its neighbours small beside it. Pages without pictures of their choices
		show one picture of the skin; the overview shows its list in the place of the picture."""
		try:
			art = self.seiten[self.nr][0]
			wert, name = self.punkte[self.pos]
			self["choice"].setText(name)
			satz = stil_text().get(wert, self.satz) if art == "style" else self.satz
			if art == "poster" and wert != "next":  # say plainly what OK does with this key
				ziel = [k[2] for k in KEYS() if k[0] == wert][0]
				satz = t("A key is set. Type a new one to replace it.") if schluessel_gesetzt(ziel) else t("No key yet. OK opens the keyboard.")
			self["text"].setText(satz)
			schild = sendungsbild(art, wert, self.wahl.get("artwork"))
			for feld, an in (("sign_with", bool(schild and schild[1])), ("sign_without", bool(schild and not schild[1]))):
				self[feld].setText(schild[0] if an else "")
				self[feld].show() if an else self[feld].hide()
			self["count"].setText("%d / %d" % (self.pos + 1, len(self.punkte)) if len(self.punkte) > 1 else "")
			nachbarn = art in MIT_BILD and len(self.punkte) > 2
			for feld, stelle in (("prev", self.pos - 1), ("preview", self.pos), ("next", self.pos + 1)):
				datei = self.bild(art, self.punkte[stelle % len(self.punkte)][0])
				if (feld == "preview" or nachbarn) and art != "summary" and os.path.isfile(datei):
					self[feld].instance.setPixmap(LoadPixmap(datei if feld == "preview" else self.gedimmt(datei)))
					self[feld].show()
				else:
					self[feld].hide()
		except Exception as fehler:
			print("[Lumen] assistant", type(fehler).__name__)

	def weiter(self):
		if self.laeuft:
			return
		art = self.seiten[self.nr][0]
		wert = self.punkte[self.pos][0] if self.punkte else None
		if art == "style":
			self.stil = wert
			if wert in STILE:
				self.wahl.update(STILE[wert])
			self.seiten = seiten(wert == "custom", self.wahl["infobar"])
			self.nr += 1
			self.zeigen()
		elif art == "weather" and wert == "set":
			self.ort_fragen()
		elif art == "poster" and wert != "next":
			_, name, ziel, titel = [k for k in KEYS() if k[0] == wert][0]
			if schluessel_gesetzt(ziel):
				titel = t("A key is set. Type a new one to replace it.")
			self.session.openWithCallback(lambda text: self.schluessel_getippt(text, name, ziel), VirtualKeyBoard, title=titel, text="")
		elif art == "elements" and wert == "open":
			self.session.openWithCallback(self.elemente_fertig, _geladen.LumenElemente, dict(self.wahl), self.wahl["infobar"])
		elif art == "summary":
			self.anwenden()
		else:
			if art in GEWAEHLT and art in self.wahl and wert is not None:
				self.wahl[art] = wert
				if art == "infobar":
					self.seiten = seiten(self.stil == "custom", wert)
				if art in EINZELN:
					self.stil = stil_von(self.wahl) if stil_von(self.wahl) != "custom" else "custom"
			self.nr += 1
			self.zeigen()

	def elemente_fertig(self, werte):
		if werte:
			self.wahl.update({k: v for k, v in werte.items() if k in self.wahl})
			self.pos = len(self.punkte) - 1  # the picture shows the new choice, OK goes on
		self.vorschau()

	def nach_eingabe(self, meldung):
		# the page is built again so that its entries name the new state, then the next page follows
		nr = self.nr
		self.seiten = seiten(self.stil == "custom", self.wahl["infobar"])
		self.nr = nr + 1
		self.zeigen()
		self["status"].setText(meldung)

	def ort_fertig(self, name):
		if name:
			self.nach_eingabe(t("Weather for %s") % name)

	def schluessel_getippt(self, text, name, ziel):
		if text is None or not text.strip():
			return
		if not schluessel_pruefen(text):
			self["status"].setText(t("That does not look like a key. Nothing was saved."))
			return
		try:
			schluessel_speichern(schluessel_pruefen(text), ziel)
		except OSError as fehler:
			print("[Lumen] assistant", type(fehler).__name__)
			return
		# the page stays, so that the next key can follow; its entries now name the new state
		self.seiten = seiten(self.stil == "custom", self.wahl["infobar"])
		self.zeigen()
		self["status"].setText("%s:  %s" % (name, t("set")))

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

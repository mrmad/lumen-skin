# Lumen: setup assistant. Six pages: welcome, colour, infobar, channel list, posters, overview.
# Nothing changes before the last page: only "Apply" writes /etc/enigma2/lumen.json and builds the skin once.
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

from .plugin import BILDER, LUMEN, optionen, t

OHNE_WAHL = {"welcome": "channellist_A.jpg", "poster": "secondinfobar_B.jpg"}


def seiten():
	a = t("Standard")
	return [
		("welcome", t("Welcome"), t("Lumen is installed and runs with its defaults. In a few steps you choose how it should look. Everything can be changed later under Extensions › Lumen."),
			[("start", t("Let's go")), ("skip", t("Continue with the defaults"))]),
		("colour", t("Colour"), t("The accent colour of the selection, the symbols and the bars."),
			[("amber", t("Amber")), ("blue", t("Blue")), ("mint", t("Mint")), ("violet", t("Violet"))]),
		("infobar", t("Infobar"), t("What appears when you switch channels."),
			[("A", a), ("B", t("Compact, one bar")), ("C", t("With poster and short text"))]),
		("channellist", t("Channel list"), t("What stands to the right of the channels."),
			[("A", a), ("B", t("Without poster")), ("C", t("Only the list"))]),
		("poster", t("Posters"), t("Lumen finds posters for series and for the public channels by itself. Films need a free TMDB key. You enter it later under Extensions › Lumen › More."),
			[("next", t("Continue"))]),
		("summary", t("Overview"), t("Lumen is now built once with your choice, that takes about a minute. Then the interface restarts."),
			[("apply", t("Apply and build"))]),
	]


class LumenWizard(Screen):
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

	def __init__(self, session):
		Screen.__init__(self, session)
		self.setTitle(t("Set up Lumen"))
		self.wahl = optionen.lesen()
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

	def zeigen(self):
		art, titel, text, punkte = self.seiten[self.nr]
		self["headline"].setText(titel)
		self["step"].setText("%d / %d" % (self.nr + 1, len(self.seiten)))
		self["text"].setText(text)
		self["status"].setText("")
		self["list"].setList([(name, wert) for wert, name in punkte])
		werte = [wert for wert, _ in punkte]
		self["list"].moveToIndex(werte.index(self.wahl[art]) if self.wahl.get(art) in werte else 0)
		self["key_red"].setText(t("Later") if self.nr == 0 else t("Back"))
		self["key_green"].setText(t("Start") if self.nr == 0 else t("Apply") if art == "summary" else t("Continue"))
		self["hint"].setText(self.uebersicht() if art == "summary" else "")
		self.vorschau()

	def uebersicht(self):
		zeilen = []
		for art, titel, _, punkte in self.seiten:
			namen = dict(punkte)
			if art in self.wahl and self.wahl[art] in namen:
				zeilen.append("%s:  %s" % (titel, namen[self.wahl[art]]))
		return "\n".join(zeilen)

	def vorschau(self):
		"""Picture of the marked choice; the overview shows the chosen colour."""
		try:
			art = self.seiten[self.nr][0]
			jetzt = self["list"].getCurrent()
			datei = ""
			if art in ("colour", "infobar", "channellist") and jetzt:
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
		elif art == "summary":
			self.anwenden()
		else:
			if art in self.wahl and wert is not None:
				self.wahl[art] = wert
			self.nr += 1
			self.zeigen()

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
		if self.wahl == optionen.lesen() and os.path.exists(optionen.DATEI):
			self.close()  # nothing chosen that differs: no build, no restart
			return
		optionen.schreiben(self.wahl)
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
		self.session.openWithCallback(self.neustart, MessageBox, t("Done. Restart the interface now?"), MessageBox.TYPE_YESNO)

	def neustart(self, ja):
		if ja:
			self.session.open(TryQuitMainloop, 3)
		else:
			self.close()

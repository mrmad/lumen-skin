#!/usr/bin/python3
# Lumen: screens for plugins that MetrixHD does not know and that would otherwise show up with their small built-in
# interface. The names of the widgets are given by each plugin, the design is our own.
# Writes screens/skin_lumen_plugins.xml. Called by build.py.
# Not included: plugins with a skin folder of their own (XStreamity, BouquetMakerXtream, JediEPGXtream, E2Piconizer)
# and those that draw themselves (DmxcsaMonitor, PiconManager).
import xml.etree.ElementTree as ET
from restyle import GRUND, TITEL, UHR, karte

FARBEN = {"red": "#00ef4458", "green": "#005ee08a", "yellow": "#00ffd166", "blue": "#005b9dff"}
A, B = "layer-a-background", "layer-b-background"
AUSWAHL = 'backgroundColorSelected="lWhite" foregroundColorSelected="lInk" itemCornerRadiusSelected="16" scrollbarMode="showOnDemand" scrollbarWidth="8" enableWrapAround="1" transparent="1"'

# Dark selection for lists with icons and for plugins that colour their rows themselves (WireGuard, xtraEvent)
dunkel = AUSWAHL.replace("lWhite", "layer-a-selection-background").replace("lInk", "layer-a-selection-foreground")


def text(name, x, y, b, h, gr=40, farbe="lText", grund=A, schrift="LText", quer="left", hoch="top", extra="", quelle=False, wandler=""):
	art = f'source="{name}" render="Label"' if quelle else f'name="{name}"'
	return f'<widget {art} position="{x},{y}" size="{b},{h}" font="{schrift};{gr}" foregroundColor="{farbe}" backgroundColor="{grund}" halign="{quer}" valign="{hoch}" transparent="1" {extra}>{wandler}</widget>'


def liste(name, x, y, b, h, zeile=68, extra='font="LText;40"', auswahl=AUSWAHL):
	return f'<widget name="{name}" position="{x},{y}" size="{b},{h // zeile * zeile}" itemHeight="{zeile}" {extra} foregroundColor="lText" backgroundColor="{A}" {auswahl} />'


def balken(name, x, y, b, h=16):
	return f'<widget name="{name}" position="{x},{y}" size="{b},{h}" foregroundColor="lAccent" backgroundColor="lPanel2" borderWidth="0" cornerRadius="{h // 2}" zPosition="1" />'


def pixel(name, x, y, b, h, extra='scale="1"'):
	return f'<widget name="{name}" position="{x},{y}" size="{b},{h}" alphatest="blend" zPosition="3" {extra} />'


def tasten(farben="red green yellow blue", namen=None, y=1340, x=80, breite=590, quelle=False):
	"""Colour buttons at the bottom. namen: colour -> widget, if the plugin uses label fields of its own instead of key_…."""
	teile = []
	for i, f in enumerate(farben.split()):
		links = x + i * (breite + 13)
		if namen is None:
			art = f'source="key_{f}" objectTypes="key_{f},StaticText"'
			wenn = '<convert type="ConditionalShowHide" />'
			teile.append(f'<widget {art} render="FixedLabel" text=" " position="{links},{y}" size="{breite},64" font="LText;32" backgroundColor="lPanel" cornerRadius="32" zPosition="1">{wenn}</widget>')
			teile.append(f'<widget {art} render="FixedLabel" text=" " position="{links + 28},{y + 22}" size="20,20" font="LText;12" backgroundColor="{FARBEN[f]}" cornerRadius="10" zPosition="2">{wenn}</widget>')
			teile.append(f'<widget {art} render="Label" position="{links + 66},{y + 2}" size="{breite - 90},60" font="LText;34" foregroundColor="lText" backgroundColor="lPanel" halign="left" valign="center" noWrap="1" transparent="1" zPosition="2" />')
		else:
			teile.append(f'<eLabel position="{links},{y}" size="{breite},64" backgroundColor="lPanel" cornerRadius="32" zPosition="1" />')
			teile.append(f'<eLabel position="{links + 28},{y + 22}" size="20,20" backgroundColor="{FARBEN[f]}" cornerRadius="10" zPosition="2" />')
			teile.append(text(namen[f], links + 66, y + 2, breite - 90, 60, 34, grund="lPanel", hoch="center", extra='noWrap="1" zPosition="2"', quelle=quelle))
	return "".join(teile)


def voll(name, titel, inhalt, breite=1500):
	"""Full screen like the other settings: title, clock, card on the left and, if needed, card on the right."""
	rechts = karte(breite + 100, 184, 2380 - breite, 1120, B) if breite < 2400 else ""
	return f'<screen name="{name}" title="{titel}" resolution="2560,1440" position="0,0" size="2560,1440" flags="wfNoBorder" backgroundColor="lBg">{GRUND}{TITEL % 1660}{UHR}{karte(80, 184, breite, 1120, A)}{rechts}{inhalt}</screen>'


def fenster(name, titel, b, h, inhalt, y=None):
	"""Small window above the running picture."""
	x, y = (2560 - b) // 2, (1440 - h) // 2 if y is None else y
	rahmen = f'<eLabel position="0,0" size="{b},{h}" backgroundColor="{A}" cornerRadius="30" borderWidth="2" borderColor="lLine" zPosition="-2" />'
	return f'<screen name="{name}" title="{titel}" resolution="2560,1440" position="{x},{y}" size="{b},{h}" flags="wfNoBorder" backgroundColor="transparent">{rahmen}{inhalt}</screen>'


def kopf(b, gr=48):
	return text("Title", 56, 32, b - 112, 76, gr, schrift="LTitle", hoch="center", extra='noWrap="1"', quelle=True)


def alle():
	s = []
	# CrashReporter
	for name, titel, feld in (("CrashReporter", "OpenATV Crash Reporter", "logs"), ("CrashReporterReports", "My Crash Reports", "reports")):
		s.append(voll(name, titel, liste(feld, 112, 216, 1436, 1056) + text("description", 1648, 232, 784, 1024, grund=B, farbe="lDim") + tasten()))
	qr = pixel("qr", 1740, 264, 600, 600, "") + text("qrStatus", 1648, 904, 784, 340, 34, "lDim", B, quer="center")
	s.append(voll("CrashReporterResult", "Complete Your Crash Report", text("intro", 140, 232, 1380, 130, 44) + text("tracking", 140, 392, 1380, 130, 88, "lAccent", schrift="LTitle", hoch="center") + text("details", 140, 560, 1380, 700, 40, "lDim") + qr + tasten("red")))
	s.append(voll("CrashReporterReport", "Crash Report", text("text", 140, 232, 1380, 1024, 38, extra='scrollbarMode="showOnDemand" scrollbarWidth="8"') + qr + tasten()))
	# SetPicon: channel at the top, below it the choice with the selected logo in the middle
	inhalt = text("name", 140, 224, 1500, 90, 64, schrift="LTitle", hoch="center", extra='noWrap="1"')
	inhalt += text("reference", 140, 324, 1500, 50, 34, "lDim", schrift="LNumber") + text("orbital", 140, 384, 260, 50, 34, "lDim") + text("provider", 420, 384, 1220, 50, 34, "lDim")
	inhalt += text("current", 1700, 272, 320, 60, 34, "lDim", quer="right") + karte(2060, 224, 360, 226, "lPanel2", -5) + pixel("nowpicon", 2080, 238, 320, 198)
	inhalt += '<eLabel position="140,490" size="2280,2" backgroundColor="lLine" />' + text("text", 140, 520, 2280, 70, 40, hoch="center")
	inhalt += karte(1010, 640, 540, 348, "lAccent", -5) + karte(1016, 646, 528, 336, "lPanel2", -4)
	for feld, x, y, b, h in (("picon2l", 124, 720, 320, 192), ("picon1l", 530, 696, 400, 240), ("picon", 1040, 664, 480, 300), ("picon1p", 1630, 696, 400, 240), ("picon2p", 2116, 720, 320, 192)):
		inhalt += pixel(feld, x, y, b, h)
	inhalt += text("search", 140, 1040, 900, 60, 36, "lDim") + text("message", 1060, 1040, 440, 60, 40, "lAccent", quer="center") + text("path", 140, 1200, 2280, 60, 34, "lDim")
	s.append(voll("setPicon", "SetPicon", inhalt + tasten(namen={f: "key_" + f for f in FARBEN}), 2400))
	s.append(voll("setPiconCfg", "SetPicon Setup", liste("config", 112, 216, 1436, 1056) + text("statusbar", 1648, 232, 784, 400, 36, "lDim", B) + tasten(namen={f: "key_" + f for f in FARBEN})))
	# Chocholousek picons: the plugin places the preview itself, centred and with the distance of the list to the lower edge
	def wahltasten(y, felder):
		return "".join(pixel(f, 2420 - (len(felder) - i) * 56, y, 45, 44, "") for i, f in enumerate(felder))
	tx = {f: "txt_" + f for f in FARBEN}
	inhalt = liste("config", 112, 216, 2336, 600) + '<eLabel position="140,840" size="2280,2" backgroundColor="lLine" />' + karte(1000, 894, 560, 360, "lPanel2", -5) + pixel("previewImage", 1030, 924, 500, 300, "")
	inhalt += text("version_txt", 140, 1150, 820, 50, 34, "lDim", extra='noWrap="1"') + text("author_txt", 140, 1200, 820, 50, 30, "lDim", extra='noWrap="1"') + wahltasten(1210, "lrudo")
	s.append(voll("mainConfigScreen", "Chocholousek picons", inhalt + tasten(namen=tx, quelle=True), 2400))
	inhalt = text("txt_title", 56, 32, 800, 76, 48, schrift="LTitle", hoch="center", extra='noWrap="1"') + karte(884, 38, 160, 64, "lPanel2", -1) + text("txt_count", 884, 38, 160, 64, 40, "lAccent", "lPanel2", "LNumber", "center", "center")
	inhalt += liste("config", 40, 140, 1020, 884) + "".join(pixel(f, 824 + i * 56, 1040, 45, 44, "") for i, f in enumerate("lrud"))
	s.append(fenster("satellitesConfigScreen", "Satellite positions", 1100, 1200, inhalt + tasten("red green", tx, y=1104, x=40, breite=503, quelle=True)))
	inhalt = text("txt_title", 140, 224, 2280, 60, 40, "lDim", hoch="center", extra='noWrap="1"') + text("txt_dir", 140, 288, 2280, 70, 46, "lAccent", hoch="center", extra='noWrap="1"')
	s.append(voll("directoryBrowserScreen", "Chocholousek picons", inhalt + '<eLabel position="140,380" size="2280,2" backgroundColor="lLine" />' + liste("config", 112, 404, 2336, 884) + tasten(namen=tx, quelle=True), 2400))
	s.append(voll("piconsUpdateJobScreen", "Chocholousek picons", text("logWindow", 140, 224, 2280, 1040, 36, extra='scrollbarMode="showOnDemand" scrollbarWidth="8"'), 2400))
	# ScreenGrabber
	s.append(voll("sgrabberFilesScreen", "Screenshots", liste("menu", 112, 216, 1436, 1056) + text("info", 1648, 232, 784, 1024, grund=B, farbe="lDim") + tasten("yellow blue", {"yellow": "ButtonYellowtext", "blue": "ButtonBluetext"})))
	s.append(voll("sgrabberScreenGrabberSetup", "ScreenGrabber", liste("config", 112, 216, 1436, 1056) + text("info", 1648, 232, 784, 1024, grund=B, farbe="lDim") + tasten("red green yellow")))
	# ARD Mediathek: list on the left, preview and description on the right. The plugin provides no labels.
	ard = karte(80, 184, 1500, 1120, A) + karte(1600, 184, 880, 1120, B) + text("PluginName", 84, 72, 1660, 100, 72, schrift="LTitle", grund="lBg", hoch="center", extra='noWrap="1"')
	ard += f'''<widget source="movielist" render="Listbox" position="112,216" size="1436,1050" foregroundColor="lText" backgroundColor="{A}" {AUSWAHL}>
		<convert type="TemplatedMultiContent">{{"template": [
			MultiContentEntryText(pos=(24, 0), size=(1180, 70), font=0, flags=RT_HALIGN_LEFT | RT_VALIGN_CENTER | RT_ELLIPSIS, text=1),
			MultiContentEntryText(pos=(1214, 0), size=(190, 70), font=1, flags=RT_HALIGN_RIGHT | RT_VALIGN_CENTER, text=5)],
			"fonts": [gFont("LText", 40), gFont("LNumber", 34)], "itemHeight": 70}}</convert></widget>'''
	ard += pixel("cover", 1648, 232, 784, 441, "") + balken("progress", 1648, 704, 784) + text("DownloadLabel", 1648, 730, 784, 50, 30, "lAccent", B) + text("handlung", 1648, 796, 784, 470, 36, grund=B, extra='scrollbarWidth="8"')
	for i, (f, wort) in enumerate((("red", "Close"), ("green", "Download"), ("blue", "Home"), (None, "MENU  Settings"))):
		x = 80 + i * 603
		ard += f'<eLabel position="{x},1340" size="590,64" backgroundColor="lPanel" cornerRadius="32" zPosition="1" />'
		if f:
			ard += f'<eLabel position="{x + 28},1362" size="20,20" backgroundColor="{FARBEN[f]}" cornerRadius="10" zPosition="2" />'
		ard += f'<widget source="global.CurrentTime" render="Label" position="{x + (66 if f else 32)},1342" size="500,60" font="LText;34" foregroundColor="lText" backgroundColor="lPanel" halign="left" valign="center" transparent="1" zPosition="2"><convert type="LumenText">{wort}</convert></widget>'
	s.append(f'<screen name="ArdMediathek" title="ARD Mediathek" resolution="2560,1440" position="0,0" size="2560,1440" flags="wfNoBorder" backgroundColor="lBg">{GRUND}{UHR}{ard}</screen>')
	# Enhanced Movie Center: playlist and file browser
	pl = 'posFont="LNumber;36" nameFont="LText;40" posWidth="110" nameWidth="2180" posColor="lDim" posColorSel="lInk" nameColor="lText" nameColorSel="lInk"'
	s.append(voll("EMCPlaylist", "EMC Playlist", liste("playlist", 112, 216, 2336, 1056, extra=pl) + tasten(namen={"red": "cancel", "green": "save", "yellow": "delete", "blue": "deleteall"}), 2400))
	s.append(voll("EMCFileBrowser", "EMC", liste("filelist", 112, 216, 2336, 1056, 60, auswahl=dunkel) + tasten("red green", {"red": "cancel", "green": "open"}), 2400))
	# PiconManager: download progress
	s.append(fenster("PiconDownloadScreen", "Picons", 1480, 640, kopf(1480) + text("setname", 56, 124, 1368, 120, 40, "lDim") + balken("progress", 56, 276, 1200, 20) + text("percent", 1276, 250, 148, 70, 40, "lAccent", schrift="LNumber", quer="right", hoch="center") + text("status", 56, 348, 1368, 64, 40) + text("channel", 56, 424, 1368, 64, 36, "lDim") + tasten("red green", y=536, x=56, breite=660)))
	# AutoBouquetsMaker: scan as a card at the top, the picture keeps running
	suche = text("action", 48, 22, 900, 60, 42, schrift="LTitle", hoch="center", extra='noWrap="1"') + text("status", 48, 88, 1500, 56, 36, "lDim", hoch="center", extra='noWrap="1"')
	suche += text("tuner_text", 980, 22, 720, 60, 34, "lDim", quer="right", hoch="center", extra='conditional="tuner_text" noWrap="1"')
	suche += text("Frontend", 1720, 22, 232, 60, 36, schrift="LNumber", quer="right", hoch="center", extra='conditional="Frontend"', quelle=True, wandler='<convert type="FrontendInfo">SNRdB</convert>')
	suche += text("progress_text", 1720, 88, 232, 56, 40, "lAccent", schrift="LNumber", quer="right", hoch="center", extra='conditional="progress_text"', quelle=True, wandler='<convert type="ProgressToText">InPercent</convert>')
	s.append(fenster("AutoBouquetsMaker", "AutoBouquetsMaker", 2000, 196, suche + balken("progress", 48, 160, 1904, 14), 64))
	# xtraEvent
	s.append(voll("xtra", "xtraEvent", liste("config", 112, 216, 1436, 1056, auswahl=dunkel) + text("status", 1648, 232, 784, 60, 40, "lAccent", B) + text("info", 1648, 320, 784, 700, 36, grund=B) + text("help", 1648, 1060, 784, 200, 34, "lDim", B, hoch="bottom", quelle=True) + tasten(namen={f: "key_" + f for f in FARBEN})))
	zahlen = "".join(text(feld, 1390 + (i % 3) * 350, 900 + (i // 3) * 130, 330, 56, 46, "lAccent", B, "LNumber") + f'<widget source="global.CurrentTime" render="Label" position="{1390 + (i % 3) * 350},{956 + (i // 3) * 130}" size="330,44" font="LText;32" foregroundColor="lDim" backgroundColor="{B}" halign="left" valign="top" transparent="1"><convert type="LumenText">{wort}</convert></widget>' for i, (feld, wort) in enumerate((("infoposter", "Posters"), ("infobackdrop", "Backdrops"), ("infobanner", "Banners"), ("infoinfos", "Info"), ("infologo", "Logos"), ("infocasts", "Cast"))))
	s.append(voll("downloads", "Download", text("status2", 140, 224, 1120, 60, 40) + balken("progress", 140, 306, 1120) + text("status", 140, 346, 1120, 170, 38, "lAccent") + text("info", 140, 540, 1120, 60, 38) + text("info2", 140, 620, 1120, 630, 36, "lDim") + pixel("Picture", 1400, 400, 300, 278) + pixel("Picture2", 1760, 264, 664, 440) + zahlen + tasten(namen={f: "key_" + f for f in FARBEN}), 1240))
	s.append(voll("manuelSearch", "Manual Search", text("session.CurrentService", 140, 216, 1120, 80, 48, "lAccent", schrift="LTitle", hoch="center", extra='noWrap="1"', quelle=True, wandler='<convert type="ServiceName">Name</convert>') + liste("config", 112, 320, 1176, 760) + balken("progress", 140, 1120, 1120) + text("status", 140, 1160, 1120, 100, 38) + pixel("Picture", 1450, 550, 300, 278) + pixel("Picture2", 1450, 550, 300, 278) + text("info", 1400, 1020, 1020, 240, 36, "lDim", B, quer="center") + tasten(), 1240))
	s.append(voll("selBouquets", "Bouquets", liste("list", 112, 216, 1436, 1056, auswahl=dunkel) + text("status", 1648, 232, 784, 60, 40, "lAccent", B) + text("info", 1648, 320, 784, 940, 36, grund=B) + tasten(namen={f: "key_" + f for f in FARBEN})))
	# Smaller windows
	s.append(voll("MPHelp", "Help", text("title", 140, 224, 2280, 90, 56, schrift="LTitle", hoch="center", extra='noWrap="1"', quelle=True) + text("detailtext", 140, 344, 2280, 900, 42, extra='scrollbarMode="showOnDemand" scrollbarWidth="8"') + tasten(), 2400))
	s.append(fenster("ONIDTSIDScreen", "ONID/TSID", 1400, 520, kopf(1400) + liste("config", 40, 140, 1320, 204) + text("introduction", 56, 380, 1288, 100, 36, "lDim")))
	s.append(fenster("RotorNimSelection", "Tuner", 1400, 480, kopf(1400) + liste("nimlist", 40, 140, 1320, 272)))
	s.append(fenster("ServiceAppDetectPlayers", "ServiceApp", 1400, 600, kopf(1400) + text("text", 56, 140, 1288, 400, 42, quer="center", hoch="center")))
	# Weather (WeatherPlugin): today in large, the next days below
	w = karte(80, 184, 1190, 560, A) + karte(1290, 184, 1190, 560, B) + text("caption", 84, 72, 1660, 100, 64, schrift="LTitle", grund="lBg", hoch="center", extra='noWrap="1"', quelle=True)
	w += '<widget source="global.CurrentTime" render="Pixmap" pixmaps="graphics/icons/w148_sun.png,graphics/icons/w148_moon.png,graphics/icons/w148_partly.png,graphics/icons/w148_clouds.png,graphics/icons/w148_fog.png,graphics/icons/w148_rain.png,graphics/icons/w148_snow.png,graphics/icons/w148_storm.png" position="148,250" size="148,148" alphatest="blend" zPosition="3"><convert type="LumenWeather">Icon</convert></widget>'
	w += text("currentTemp", 340, 224, 880, 190, 150, schrift="LTitle", hoch="center", extra='noWrap="1"', quelle=True) + text("condition", 148, 440, 1070, 80, 56, "lAccent", quelle=True, extra='noWrap="1"') + text("feelsliketemp", 148, 540, 1070, 60, 42, "lDim", quelle=True)
	for oben, wort, feld in ((224, "Wind", "wind_condition"), (364, "Humidity", "humidity"), (504, "Station", "observationpoint")):
		w += f'<widget source="global.CurrentTime" render="Label" position="1350,{oben}" size="240,60" font="LText;38" foregroundColor="lDim" backgroundColor="{B}" halign="left" valign="top" transparent="1"><convert type="LumenText">{wort}</convert></widget>' + text(feld, 1600, oben, 820, 120, 40, grund=B, quelle=True)
	w += text("observationtime", 1350, 660, 1070, 56, 34, "lDim", B, quelle=True) + pixel("currenticon", 0, 0, 1, 1, "")
	for i in range(5):
		x = 80 + i * 483
		w += karte(x, 774, 468, 530, A) + text(f"weekday{i + 1}", x + 20, 804, 428, 120, 44, quer="center", hoch="center", quelle=True) + pixel(f"weekday{i + 1}_icon", x + 152, 950, 165, 135) + text(f"weekday{i + 1}_temp", x + 20, 1110, 428, 170, 44, "lAccent", schrift="LNumber", quer="center", hoch="center", quelle=True)
	w += text("statustext", 480, 560, 1600, 300, 48, "lAccent", "lBg", quer="center", hoch="center", quelle=True, extra='zPosition="9"')
	s.append(f'<screen name="MSNWeatherPlugin" title="Weather" resolution="2560,1440" position="0,0" size="2560,1440" flags="wfNoBorder" backgroundColor="lBg">{GRUND}{UHR}{w}</screen>')
	# NetSpeedTest
	n = ""
	for i, (feld, wort, farbe) in enumerate((("download", "Download", "lAccent"), ("upload", "Upload", "#005b9dff"), ("ping", "Ping", "lText"))):
		x = 80 + i * 807
		n += karte(x, 184, 786, 360, A) + f'<widget source="global.CurrentTime" render="Label" position="{x + 40},224" size="706,60" font="LText;40" foregroundColor="lDim" backgroundColor="{A}" halign="center" valign="center" transparent="1"><convert type="LumenText">{wort}</convert></widget>' + text(feld, x + 20, 310, 746, 170, 72, farbe, schrift="LNumber", quer="center", hoch="center")
	n += karte(80, 564, 1593, 740, A) + text("data", 140, 604, 1473, 660, 38, "lDim") + karte(1694, 564, 786, 740, B)
	for oben, feld, wort in ((604, "ip", "Your address"), (920, "host", "Test server")):
		n += f'<widget source="global.CurrentTime" render="Label" position="1742,{oben}" size="690,56" font="LText;34" foregroundColor="lDim" backgroundColor="{B}" halign="left" valign="top" transparent="1"><convert type="LumenText">{wort}</convert></widget>' + text(feld, 1742, oben + 64, 690, 220, 42, grund=B)
	s.append(f'<screen name="NetSpeedTestScreen" title="NetSpeedTest" resolution="2560,1440" position="0,0" size="2560,1440" flags="wfNoBorder" backgroundColor="lBg">{GRUND}{TITEL % 1660}{UHR}{n}{tasten("red green", {"red": "key_red", "green": "key_green"})}</screen>')
	return s


def wireguard():
	"""WireGuard VPN: connection, settings, DNS and speed test. Images and texts come from the plugin."""
	s = []
	schloss = "/usr/lib/enigma2/python/Plugins/Extensions/Wireguard/skin/fhd/icons/wireguard_logo.png"
	# The plugin shows title and logo at the same time. The title is enough, the logo only gets one pixel.
	marke = pixel("logo_wireguard", 0, 0, 1, 1, "") + text("Version", 84, 150, 420, 32, 26, "lDim", grund="lBg")
	schluessel = text("CheckKey", 140, 232, 1380, 900, 44, "lDim", quer="center", hoch="center", extra='zPosition="2"')

	def taste(f, x, b, quelle=False):
		art = f'source="key_{f}" objectTypes="key_{f},StaticText"' if quelle else ""
		zeichen = f'<eLabel position="{x},1340" size="{b},64" backgroundColor="lPanel" cornerRadius="32" zPosition="1" /><eLabel position="{x + 28},1362" size="20,20" backgroundColor="{FARBEN[f]}" cornerRadius="10" zPosition="2" />'
		if quelle:
			return tasten(f, x=x, breite=b)
		return zeichen + text("key_" + f, x + 66, 1342, b - 90, 60, 34, grund="lPanel", hoch="center", extra='noWrap="1" zPosition="2"')

	def ziffer(name, x, y):  # number key: the plugin shows image and label only if the key does something
		return pixel(name, x, y, 292, 95, "") + text(name + "_label", x + 90, y, 196, 95, 32, "lText", grund="#00000000", hoch="center", extra='zPosition="4"')

	# Connection
	i = marke + text("updateon", 1010, 72, 740, 100, 32, "lAccent", grund="lBg", quer="center", hoch="center")
	i += liste("list", 112, 216, 1436, 952, extra='font="LText;40"', auswahl=dunkel) + schluessel
	i += text("vpnLoad", 400, 560, 860, 240, 44, "lAccent", quer="center", hoch="center", extra='zPosition="3"')
	i += text("TotServer", 140, 1200, 520, 60, 34, "lDim", hoch="center") + text("Page", 1000, 1200, 520, 60, 34, "lDim", quer="right", hoch="center") + ziffer("reset", 684, 1184)
	i += pixel("logo", 1830, 216, 420, 140, "") + text("info_account", 1648, 366, 784, 50, 32, "lDim", B, quer="center", extra='noWrap="1"')
	i += karte(1632, 436, 816, 226, "lPanel2", -8) + pixel("logogreen", 1840, 436, 401, 10, "")
	i += text("vpnStatus", 1648, 466, 784, 70, 50, grund="lPanel2", schrift="LTitle", quer="center", hoch="center", extra='noWrap="1"') + text("ip", 1648, 540, 784, 50, 36, "lAccent", "lPanel2", "LNumber", "center", "center") + pixel("flags", 2010, 600, 66, 50, "")
	for links, wort in ((1632, "received"), (2048, "send")):
		i += karte(links, 682, 400, 180, "lPanel2", -8) + pixel("logo" + wort, links + 180, 698, 40, 40, "") + text("data" + wort, links + 10, 750, 380, 100, 32, grund="lPanel2", quer="center")
	i += text("vpnInfo", 1648, 880, 784, 92, 36, grund=B, quer="center", hoch="center") + text("provLabel", 1648, 976, 784, 46, 32, "lDim", B, quer="center") + text("ping_text", 1648, 1024, 784, 46, 32, grund=B, quer="center") + text("DateConnected", 1648, 1072, 784, 46, 32, "lDim", B, quer="center")
	for links, oben, unten in ((1632, "menu", "pluginupdate"), (2048, "keyDns", "CheckDns")):
		i += karte(links, 1136, 400, 150, "lPanel2", -8) + text(oben, links + 10, 1146, 380, 50, 34, "lAccent", "lPanel2", quer="center", hoch="center") + text(unten, links + 10, 1196, 380, 80, 30, grund="lPanel2", quer="center", hoch="center")
	i += ziffer("search", 80, 1324) + ziffer("copy", 2188, 1324)
	for n, f in enumerate(FARBEN):
		i += taste(f, 388 + n * 449, 437, f == "red")
	s.append(voll("WireguardScreen", "WireGuard VPN", i))
	# DNS and settings
	zeichen = f'<ePixmap pixmap="{schloss}" position="1913,232" size="254,284" alphatest="blend" zPosition="1" />'
	s.append(voll("WireguardScreenDns", "WireGuard DNS", marke + liste("list", 112, 216, 1436, 1056, auswahl=dunkel) + schluessel + zeichen + pixel("logo", 1830, 600, 420, 140, "") + taste("red", 80, 590) + taste("green", 683, 590)))
	s.append(voll("WireguardConfig", "WireGuard VPN", marke + liste("config", 112, 216, 1436, 1056, auswahl=dunkel) + zeichen + text("description", 1648, 580, 784, 690, 38, "lDim", B) + '<widget name="HelpWindow" position="460,930" size="1,1" transparent="1" />' + tasten()))

	# Speed test: gauge in the same place as in the original, because the plugin draws the needle across the whole screen
	def tempo(name):
		t = '<ePixmap pixmap="graphics/icons/gauge.png" position="895,264" size="769,769" alphatest="blend" zPosition="0" />' + pixel("needle", 0, 0, 2560, 1440)
		t += karte(80, 184, 760, 920, A) + karte(1720, 184, 760, 920, A)
		for art, bild in (("Lan", "lan"), ("Wifi", "wifi")):
			t += f'<widget source="session.CurrentService" render="Pixmap" pixmap="/usr/lib/enigma2/python/Plugins/Extensions/Wireguard/skin/fhd/buttons/{bild}.png" position="128,224" size="160,160" alphatest="blend" zPosition="2"><convert type="WireRouteInfo">{art}</convert><convert type="ConditionalShowHide" /></widget>'
		t += text("session.CurrentService", 128, 396, 160, 56, 40, "lAccent", quer="center", quelle=True, wandler='<convert type="WireRouteInfo">Vpn</convert><convert type="ConditionalShowHide" />')
		t += text("ip", 320, 224, 490, 250, 38) + text("host", 1768, 224, 664, 250, 38, quer="right")
		for x, wort, feld, farbe in ((128, "Download", "download", "lAccent"), (1768, "Upload", "upload", "#005b9dff")):
			t += f'<eLabel position="{x},500" size="664,2" backgroundColor="lLine" /><widget source="global.CurrentTime" render="Label" position="{x},560" size="664,60" font="LText;40" foregroundColor="lDim" backgroundColor="{A}" halign="center" valign="center" transparent="1"><convert type="LumenText">{wort}</convert></widget>'
			t += text(feld, x, 630, 664, 150, 104, farbe, schrift="LNumber", quer="center", hoch="center", extra='noWrap="1"')
		t += karte(1768, 900, 664, 156, "lPanel2", -5) + text("keyList", 1784, 912, 632, 64, 36, "lAccent", "lPanel2", quer="center", hoch="center") + text("favServ", 1784, 980, 632, 64, 34, grund="lPanel2", quer="center", hoch="center")
		t += '<widget source="global.CurrentTime" render="Label" position="1080,930" size="400,50" font="LText;34" foregroundColor="lDim" backgroundColor="lBg" halign="center" valign="center" transparent="1"><convert type="LumenText">Ping</convert></widget>' + text("ping", 1000, 984, 560, 80, 60, schrift="LNumber", grund="lBg", quer="center", hoch="center", extra='noWrap="1" zPosition="4"')
		t += text("data", 80, 1140, 2400, 160, 42, "lDim", "lBg", quer="center", hoch="center") + taste("red", 80, 590)
		for n, (f, bild) in enumerate((("green", "green"), ("yellow", "yellow"), ("blue", "blue"))):
			x = 683 + n * 603
			t += f'<widget name="{f}" pixmap="graphics/icons/button_{bild}.png" position="{x},1340" size="590,64" alphatest="blend" zPosition="1" />' + text("key_" + f, x + 66, 1342, 500, 60, 34, grund="lPanel", hoch="center", extra='noWrap="1" zPosition="2"')
		return f'<screen name="{name}" title="Speed test" resolution="2560,1440" position="0,0" size="2560,1440" flags="wfNoBorder" backgroundColor="lBg">{GRUND}{TITEL % 1660}{UHR}{t}</screen>'
	s.append(tempo("WireguardSpeedtest"))
	s.append(tempo("WireguardSpeedtestListServersFav"))
	kopfzeile = text("introduction", 84, 72, 1660, 100, 60, schrift="LTitle", grund="lBg", hoch="center", extra='noWrap="1"')
	i = karte(80, 184, 2400, 1120, A) + liste("list", 112, 216, 2336, 1056) + text("wait", 140, 600, 2280, 120, 60, "lAccent", quer="center", hoch="center", extra='zPosition="2"') + taste("red", 80, 590) + taste("green", 683, 590)
	s.append(f'<screen name="WireguardSpeedtestListServers" title="Server" resolution="2560,1440" position="0,0" size="2560,1440" flags="wfNoBorder" backgroundColor="lBg">{GRUND}{UHR}{kopfzeile}{i}</screen>')
	s.append(voll("WireguardSpeedtestshowresult", "Result", pixel("image", 630, 398, 1300, 693, "") + taste("red", 80, 590), 2400))
	return s


def schreiben(ziel):
	s = alle() + wireguard()
	baum = ET.ElementTree(ET.fromstring("<skin>" + "".join(s) + "</skin>"))
	baum.write(ziel + "/skin_lumen_plugins.xml", encoding="utf-8", xml_declaration=True)
	return len(s)

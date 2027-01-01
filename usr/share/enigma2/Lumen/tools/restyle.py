#!/usr/bin/python3
# Lumen: restyles all other screens of MetrixHD (settings, timers, software management, plugins ...).
# Reads Lumen/base, writes only to Lumen/screens. MetrixHD stays unchanged.
# Called by build.py.
import os
import re
import xml.etree.ElementTree as ET

TEILE = ("unchecked", "templates", "design", "infobar", "infobarlite", "secondinfobar", "secondinfobarecm", "channelselection", "openatv", "plugins", "movieplayer", "emc")
FLAECHEN = {"layer-a-background", "layer-b-background", "menubackground", "menusymbolbackground", "epg-background", "epg-eventdescription-background", "infobarbackground"}
# Plain text lists: the selection is a light card with dark text. All other lists partly colour their rows themselves,
# there the selection stays dark, otherwise light text would sit on a light background.
HELL = {"config", "menu", "menulist", "menuList", "menu_list", "entries"}

UHR = '''
	<widget source="global.CurrentTime" render="Label" position="1780,64" size="480,100" font="LText;40" foregroundColor="lDim" backgroundColor="lBg" halign="right" valign="center" noWrap="1" transparent="1"><convert type="ClockToText">Format:%a %d.%m.</convert></widget>
	<widget source="global.CurrentTime" render="Label" position="2276,66" size="204,100" font="LTitle;56" foregroundColor="lText" backgroundColor="lBg" halign="right" valign="center" noWrap="1" transparent="1"><convert type="ClockToText">Default</convert></widget>'''
GRUND = ""  # no opaque ground: the cards are glass above the running picture, like the channel list
# Title row and key row get a glass bar of their own. Without it title, date, clock and the coloured keys
# stand directly on the running picture and cannot be read above a bright scene.
LEISTEN = ('<eLabel position="56,56" size="2448,116" backgroundColor="layer-a-background" cornerRadius="36" borderWidth="2" borderColor="lLine" zPosition="-10" />'
	'<eLabel position="56,1264" size="2448,92" backgroundColor="layer-a-background" cornerRadius="36" borderWidth="2" borderColor="lLine" zPosition="-10" />')


def karte(x, y, b, h, farbe, z=-10, zusatz=""):
	rand = 'borderWidth="2" borderColor="lLine" ' if farbe.startswith("layer-") else ""
	return f'<eLabel position="{x},{y}" size="{b},{h}" backgroundColor="{farbe}" cornerRadius="36" {rand}zPosition="{z}" {zusatz}/>'


KONTEXT = '''<eLabel position="56,56" size="1176,1328" backgroundColor="lGlassList" cornerRadius="36" borderWidth="2" borderColor="lLine" zPosition="-2" />
		<widget source="Title" render="Label" position="104,88" size="840,76" font="LTitle;50" foregroundColor="lText" backgroundColor="lGlassList" halign="left" valign="center" noWrap="1" transparent="1" zPosition="3" />
		<widget source="global.CurrentTime" render="Label" position="960,88" size="224,76" font="LTitle;50" foregroundColor="lText" backgroundColor="lGlassList" halign="right" valign="center" noWrap="1" transparent="1" zPosition="3"><convert type="ClockToText">Default</convert></widget>
		'''
TITEL = '<widget source="Title" render="Label" position="84,67" size="%d,100" font="LTitle;72" foregroundColor="lText" backgroundColor="lBg" halign="left" valign="center" noWrap="1" transparent="1" />'
VORLAGEN = {
	"template1_2layer-3s": GRUND + LEISTEN + karte(80, 184, 1500, 1072, "layer-a-background") + karte(1600, 184, 880, 1072, "layer-b-background") + UHR + '<panel name="SKINPART_screens" />',
	"template1_1layer-1": GRUND + LEISTEN + karte(80, 184, 2400, 1072, "layer-a-background") + UHR + '<panel name="SKINPART_screens" />',
	"template1_1layer-2": GRUND + LEISTEN + UHR + '<panel name="SKINPART_screens" />',
	"CLOCKWIDGET_1layer-1": UHR,
	"CLOCKWIDGET_2layer-2": UHR,
	"T_Title": TITEL % 1660,
	"T_Title_L": TITEL % 1860,
	# Screen icon: large in the accent colour, straight on the right card, in the middle of its upper part.
	"T_Img_Logo": '<widget name="Image" position="1930,290" size="220,220" font="MetrixLogos;200" noWrap="1" transparent="1" foregroundColor="lAccent" backgroundColor="lPanel2" valign="center" halign="center" alphatest="blend" scale="1" conditional="Image" />',
	# Context menus (channel list, programme details, EMC, EPGRefresh, cut list): one glass panel like the channel list,
	# title and clock at the top, the entries below, the running picture stays free on the right.
	"CONTEXTMENU_template-1": KONTEXT + '''<widget source="menu" render="Listbox" position="80,188" size="1128,1120" foregroundColor="lText" backgroundColor="lGlassList" backgroundColorSelected="lSelect" foregroundColorSelected="lText" itemGradientSelected="lSelect,lSelectEnd,horizontal" itemCornerRadiusSelected="24" scrollbarMode="showOnDemand" scrollbarWidth="8" enableWrapAround="1" transparent="1" zPosition="1">
			<convert type="TemplatedMultiContent">
				{"template": [ MultiContentEntryText(pos = (40, 0), size = (1040, 80), flags = RT_HALIGN_LEFT | RT_VALIGN_CENTER, text = 0) ],
				"fonts": [gFont("LText", 40)],
				"itemHeight": 80
				}
			</convert>
		</widget>''',
	"CONTEXTMENU2_template-1": KONTEXT + '<widget name="menu" position="80,188" size="1128,1120" font="LText;40" valign="center" itemHeight="80" padding="40,0" foregroundColor="lText" backgroundColor="lGlassList" backgroundColorSelected="lSelect" foregroundColorSelected="lText" itemGradientSelected="lSelect,lSelectEnd,horizontal" itemCornerRadiusSelected="24" scrollbarMode="showOnDemand" scrollbarWidth="8" enableWrapAround="1" transparent="1" zPosition="1" />',
	"T_Img_Logo_305": '<eLabel position="1264,56" size="328,328" backgroundColor="lGlassList" cornerRadius="36" borderWidth="2" borderColor="lLine" zPosition="-2" conditional="Image" /><widget name="Image" position="1308,100" size="240,240" font="MetrixLogos;180" noWrap="1" transparent="1" foregroundColor="lAccent" backgroundColor="lGlassList" valign="center" halign="center" alphatest="blend" scale="1" conditional="Image" />',
	"T_Desc_810": '<widget name="description" position="1648,700" size="784,520" font="LText;40" conditional="description" foregroundColor="lText" backgroundColor="layer-b-background" halign="left" valign="top" transparent="1" />',
}


def zahlen(wert):
	return tuple(int(t) for t in wert.split(",")) if wert and re.fullmatch(r"\s*-?\d+\s*,\s*-?\d+\s*", wert) else None


def listenfarben(e, meldung=False):
	if e.get("backgroundColorSelected") is None and e.get("itemHeight") is None and e.get("render") != "Listbox":
		return
	e.set("itemCornerRadiusSelected", "24")
	if e.get("name") and e.get("name") != "config" and e.get("itemHeight") and e.get("valign") is None and e.get("verticalAlignment") is None:
		e.set("valign", "center")  # plain lists draw their text at the top of the row otherwise
	if not (e.get("backgroundColorSelected") or "").startswith(("layer-", "menu", "lWhite")):
		return
	# selection like the channel list: the colour gradient, light text on it
	e.set("backgroundColorSelected", "lSelect")
	e.set("foregroundColorSelected", "lText")
	e.set("itemGradientSelected", "lSelect,lSelectEnd,horizontal")
	return
	text = "".join(e.itertext())
	nur_text = e.get("render") == "Listbox" and "color" not in text and "backcolor" not in text and "MultiContentEntryPixmap" not in text and not any(k.tag in ("pixmap", "progress", "rectangle") or any("olor" in a for a in k.attrib) for k in e.iter() if k is not e)
	if e.get("name") in HELL or nur_text or (meldung and e.get("name") == "list"):
		e.set("backgroundColorSelected", "lWhite")
		e.set("foregroundColorSelected", "lInk")


def flaeche(e, vollbild):
	lage, mass = zahlen(e.get("position")), zahlen(e.get("size"))
	if not lage or not mass or e.get("backgroundColor") not in FLAECHEN or e.get("transparent") == "1" or e.get("text"):
		return False
	x, y = lage
	b, h = mass
	if e.get("backgroundColor") == "menubackground" and (x, y) == (1290, 102):
		e.set("position", "1254,84")  # card slightly larger than the list in it
		e.set("size", f"{b + 72},1152")
	if e.get("backgroundColor") == "menusymbolbackground" and (b, h) == (680, 640):
		e.set("backgroundColor", "lAccent")  # icon tile of the context menus
	if vollbild and y == 50 and h >= 1290:  # copy of the template with own sizes
		e.set("position", f"{x},184")
		e.set("size", f"{b},1072")
		e.set("cornerRadius", "36")
		return True
	if b >= 200 and h >= 80 and not (b >= 2560 or h >= 1440) and "cornerRadius" not in e.attrib:
		e.set("cornerRadius", "36" if min(b, h) >= 400 else "24" if min(b, h) >= 130 else "16")
	return False


def enthaelt(s, gesucht, vorlagen, tiefe=0):
	for k in s.iter("panel"):
		name = k.get("name") or ""
		if name.startswith(gesucht) or (tiefe < 8 and name in vorlagen and enthaelt(vorlagen[name], gesucht, vorlagen, tiefe + 1)):
			return True
	return False


def hat_kachel(s, vorlagen, tiefe=0):
	"""The large icon tile, also when it comes with a part of the window."""
	return any(k.get("name") == "T_Img_Logo" or (tiefe < 8 and k.get("name") in vorlagen and hat_kachel(vorlagen[k.get("name")], vorlagen, tiefe + 1)) for k in s.iter("panel"))


def e2mdb(s):
	"""Programme details of the e2mdb plugin: title in the title bar, the picture inside the left card."""
	for e in s:
		if e.get("source") == "e2mdb_title":
			e.attrib.update(position="84,67", size="1660,100", font="LTitle;60", valign="center", backgroundColor="lBg")
		elif e.get("source") == "e2mdb_backdrop":
			e.attrib.update(position="80,486", size="1500,770")
		elif e.get("source") == "e2mdb_backdrop_gradient":
			e.attrib.update(position="80,184", size="1500,1072")


def epgkopf(s, vorlagen):
	"""Guides with several channels: name, times and progress stood between title bar and description on the running picture.
	Now one card holds them all: poster at the left, beside it name, progress and description."""
	kasten = next((e for e in s if e.tag == "eLabel" and e.get("backgroundColor") == "epg-eventdescription-background" and (zahlen(e.get("position")) or (0, 0))[1] == 270), None)
	if kasten is None:
		return
	(x, y), (b, h) = zahlen(kasten.get("position")), zahlen(kasten.get("size"))
	oben, hoch = 184, y + h - 184
	kasten.attrib.update(position=f"{x},{oben}", size=f"{b},{hoch}")
	ph = hoch - 36
	pb = ph * 2 // 3
	links, rechts = x + 20 + pb + 24, x + b - 24
	genre = any("GenreList" in ET.tostring(e, encoding="unicode") for e in s if e.get("source") == "Event")
	for e in s:
		lage, text = zahlen(e.get("position")), ET.tostring(e, encoding="unicode")
		if e.get("position") == "1100,72":  # name of the bouquet with its arrows
			e.attrib.update(position="1150,64", size="720,100", valign="center", font="LTitle;52", backgroundColor="lBg")
		elif e.tag == "ePixmap" and lage and lage[1] == 92:
			e.set("position", f"{lage[0]},78")
		if not lage or not 160 <= lage[1] < 270 or e is kasten:
			continue
		if e.tag == "eLabel" and lage[1] == 244:
			e.attrib.update(position=f"{links + 130},277", size=f"{rechts - links - 260},2", zPosition="2")
		if e.get("source") != "Event":
			continue
		if e.get("render") == "Progress":
			e.attrib.update(position=f"{links + 130},273", size=f"{rechts - links - 260},10", zPosition="3")
		elif "GenreList" in text:
			e.attrib.update(position=f"{rechts - 560},200", size="560,50", font="epg_info;34", transparent="1", zPosition="2")
		elif "StartTime" in text:
			e.attrib.update(position=f"{links},256", size="120,44", font="screen_text;34", halign="left", zPosition="2")
		elif "EndTime" in text:
			e.attrib.update(position=f"{rechts - 120},256", size="120,44", font="screen_text;34", halign="right", zPosition="2")
		elif ">Name<" in text:
			e.attrib.update(position=f"{links},192", size=f"{rechts - links - (580 if genre else 0)},62", font="epg_event;46", valign="center", noWrap="1", transparent="1", zPosition="2")
	for panel in s.iter("panel"):
		vorlage = vorlagen.get(panel.get("name") or "")
		if vorlage is None or "description" not in panel.get("name"):
			continue
		for w in vorlage.iter("widget"):
			if "FullDescription" in ET.tostring(w, encoding="unicode"):
				w.attrib.update(position=f"{links},300", size=f"{rechts - links},{(oben + hoch - 304) // 48 * 48}", zPosition="2")  # whole lines only
			elif w.get("render") == "Pixmap":
				w.attrib.update(position=f"{x + 20},{oben + 18}", size=f"{pb},{ph}")


def geraeteliste(s):
	"""Device manager: higher rows, indent for the icon, size instead of text up to the edge."""
	for e in s.iter("widget"):
		if e.get("source") == "devicelist":
			e.attrib.update(position="100,200", size="2360,800")
			for v in e.iter("template"):
				v.set("itemHeight", "80")
			for k in e.iter("text"):
				x, y = k.get("position").split(",")
				k.set("position", f"{int(x) + 32},{int(y) + (4 if k.get('index') == 'PartitionSeparator' else 12)}")
			for k in e.iter("pixmap"):
				k.set("position", "28,10")


def bildschirm(s, vorlagen):
	name = s.get("name")
	if name in VORLAGEN:
		for k in list(s):
			s.remove(k)
		for k in ET.fromstring("<t>" + VORLAGEN[name] + "</t>"):
			s.append(k)
		return
	if s.get("backgroundColor") in FLAECHEN and s.get("size") not in (None, "2560,1440") and "cornerRadius" not in s.attrib:
		s.set("cornerRadius", "36" if int(s.get("size").split(",")[1]) >= 200 else "20")  # messages and other small windows
	vollbild, nachbau = s.get("size") == "2560,1440", False
	karten = enthaelt(s, "template1_", vorlagen)
	if name == "IMDB":  # the plugin draws its rating where the icon tile would stand
		for k in [k for k in s if k.get("name") == "T_Img_Logo"]:
			s.remove(k)
	if name == "OPEN_SOURCE_INFO":  # heading above the icon tile of the window that takes this part in
		for k in s.iter("eLabel"):
			if k.get("position") == "1650,220":
				k.set("position", "1650,704")
		for k in s.iter("widget"):
			if k.get("source") == "Title":  # like the title of every other window
				k.attrib.update(position="84,67", size="1660,100", font="LTitle;72", valign="center", noWrap="1")
	if name == "E2MDBEventView":
		e2mdb(s)
	logo = hat_kachel(s, vorlagen)  # only the large tile on the right
	if vollbild:
		for e in list(s):  # huge title behind the content
			lage, mass = zahlen(e.get("position")), zahlen(e.get("size"))
			if lage and mass and mass[0] >= 2500 and mass[1] >= 350 and lage[1] >= 1050 and (e.get("font") or "").startswith("global_large"):
				s.remove(e)
	if logo and vollbild:  # small texts and images that would now sit on the icon tile move below it
		auf = [(e, zahlen(e.get("position"))) for e in s if e.tag in ("widget", "ePixmap", "eLabel") and zahlen(e.get("position")) and zahlen(e.get("size")) and (zahlen(e.get("size"))[1] <= 120 or (e.get("pixmap") or "").startswith("icons/a"))]
		auf = [(e, p) for e, p in auf if p[0] >= 1600 and 150 <= p[1] < 700]  # icons/a…: traffic light of the software update
		for e, p in auf:
			e.set("position", f"{p[0]},{p[1] + 704 - min(q[1] for _, q in auf)}")
	if name == "ServiceScan":  # the state of the scan may take two lines
		for e in s.iter("widget"):
			if e.get("name") == "scan_state":
				(x, y), (b, h) = zahlen(e.get("position")), zahlen(e.get("size"))
				e.attrib.update(position=f"{x},{y - max(0, 100 - h) // 2}", size=f"{b},{max(h, 100)}", valign="center")
	if name == "HDMICECSetup":  # the two addresses stand between icon tile and description
		for e in s:
			if e.get("source") in ("current_address", "fixed_address"):
				e.set("position", "1650,560" if e.get("source") == "current_address" else "1650,616")
	for e in list(s.iter()):
		if e is s:
			continue
		lage, mass = zahlen(e.get("position")), zahlen(e.get("size"))
		if vollbild and karten and lage and mass and lage[0] >= 1600 and 100 <= lage[1] < 184 < lage[1] + mass[1] and mass[1] <= 400 and e.get("render") in ("Pixmap", "Picon", "MetrixHDXPicon"):
			e.set("position", f"{lage[0]},208")  # channel logo: inside the right card, not across its upper edge
		if vollbild and mass and mass[1] == 60 and lage and lage[1] == 1276 and (e.get("font") or "").startswith("global_button"):
			e.set("position", f"{lage[0]},1280")  # the bar of the keys is 1264..1356
		if vollbild and lage and lage[1] == 1270 and re.search(r"buttons/key_(red|green|yellow|blue)\.png", e.get("pixmap") or ""):
			e.set("position", f"{lage[0]},1274")  # the dot on the middle of its text
		# EPG Import (also the modified builds) reports its last run in two or three lines: they ended below the card
		if s.get("name") == "EPGImportConfig" and e.get("name") == "status":
			e.attrib.update(position="150,1044", size="1400,52", font="LText;34", valign="center")
		if s.get("name") == "EPGImportConfig" and e.get("name") == "statusbar":
			e.attrib.update(position="150,1100", size="1400,136", font="LText;34", valign="top")
		if vollbild and karten and lage and mass and lage[0] >= 1600 and e.tag == "widget" and (e.get("font") or e.get("render") == "Label"):
			if lage[1] < 184 and mass[1] > 400:  # used to reach below the clock
				e.set("position", f"{max(lage[0], 1640)},208")
				e.set("size", f"{min(mass[0], 800)},{min(mass[1], 1024)}")
		for a in ("pixmap", "pixmaps"):
			if "skin_default/icons/lock_" in (e.get(a) or ""):
				e.set(a, e.get(a).replace("skin_default/icons/lock_", "icons/lock_"))
		if e.tag == "eLabel":
			nachbau |= flaeche(e, vollbild)
		elif e.tag in ("widget", "panel"):
			listenfarben(e, name.startswith("MessageBox"))
			lage, mass = zahlen(e.get("position")), zahlen(e.get("size"))
			if vollbild and karten and lage and mass and mass[1] > 160 and lage[1] < 1200 and 1250 < lage[1] + mass[1] <= 1400:
				e.set("size", f"{mass[0]},{1240 - lage[1]}")  # the card ends earlier now
		schrift = e.get("font") or ""
		if e.get("position") == "116,72" and schrift.startswith("global_title"):
			e.set("position", "84,67")
			e.set("valign", "center")
			e.set("backgroundColor", "lBg")
		if e.get("name") == "labelInfo" and (e.get("position") or "").startswith("1620,7"):
			e.attrib.update(position="1648,784", size="784,432", halign="left", valign="top")
		if e.get("name") == "footnote" and e.get("position") == "140,1220":
			# a line of its own below the list, which ends one row earlier; plugins such as EPG Import report their progress here
			e.attrib.update(position="140,1204", size="1400,44", zPosition="3")
			for liste in s.iter("widget"):
				if liste.get("name") == "config" and liste.get("position") == "140,200" and (zahlen(liste.get("size")) or (0, 0))[1] > 960:
					liste.set("size", "%d,960" % zahlen(liste.get("size"))[0])
	if s.get("name") == "DeviceManager":
		geraeteliste(s)
	if nachbau:
		s.insert(0, ET.fromstring(GRUND))


OHNE_E2MDB = "!config.plugins.e2mdb.epgMetaEnabled.value"  # the e2mdb plugin draws its own cover there


def fanart(s, vorlagen):
	"""Graphical EPG: the scene image of the selected programme sits dimmed behind its description,
	its poster stands at the left of the box and the description moves to the right of it."""
	for nr, e in enumerate(list(s)):
		if e.tag == "eLabel" and e.get("backgroundColor") == "epg-eventdescription-background" and zahlen(e.get("size")) and zahlen(e.get("size"))[1] >= 130:
			radius = e.get("cornerRadius") or "24"
			bild = f'<widget source="Event" render="LumenPoster" art="fanart" dim="62" position="{e.get("position")}" size="{e.get("size")}" radius="{radius}" alphatest="blend" transparent="1" zPosition="0"><convert type="EventName">Name</convert></widget>'
			s.insert(nr + 1, ET.fromstring(bild))
			x, y = zahlen(e.get("position"))
			b, h = zahlen(e.get("size"))
			ph = h - 36
			pb = ph * 2 // 3
			poster = f'<widget source="Event" render="LumenPoster" position="{x + 20},{y + 18}" size="{pb},{ph}" radius="14" alphatest="blend" transparent="1" zPosition="1" condition="{OHNE_E2MDB}"><convert type="EventName">Name</convert></widget>'
			s.insert(nr + 2, ET.fromstring(poster))
			for panel in s.iter("panel"):
				vorlage = vorlagen.get(panel.get("name") or "")
				if vorlage is None or "description" not in panel.get("name"):
					continue
				for w in vorlage.iter("widget"):
					wp, wg = zahlen(w.get("position")), zahlen(w.get("size"))
					if not wp or not wg or w.get("condition") not in (None, OHNE_E2MDB) or "FullDescription" not in ET.tostring(w, encoding="unicode"):
						continue
					if x <= wp[0] < x + pb + 20:
						rein = x + 20 + pb + 24 - wp[0]
						w.set("position", f"{wp[0] + rein},{wp[1]}")
						w.set("size", f"{wg[0] - rein},{wg[1]}")
			return


def umbauen(quelle, ziel):
	os.makedirs(ziel, exist_ok=True)
	anzahl = 0
	teile = TEILE + (("resolution_HD",) if os.path.exists(f"{quelle}/skin_resolution_HD.mySkin.xml") else ())  # MetrixHD since 30 December 2026, see upscale.py
	baeume = {teil: ET.parse(f"{quelle}/skin_{teil}.mySkin.xml") for teil in teile}
	vorlagen = {s.get("name"): s for baum in baeume.values() for s in baum.getroot().iter("screen")}
	for teil, baum in baeume.items():
		for s in list(baum.getroot().iter("screen")):
			bildschirm(s, vorlagen)
			if (s.get("name") or "").startswith(("GraphicalEPG", "EPGvertical")):
				epgkopf(s, vorlagen)
				fanart(s, vorlagen)
			if s.get("name") == "SkinSelection":  # preview image in 16:9, as wide as the description below it
				for w in s.iter("widget"):
					if w.get("name") == "preview":
						w.set("position", "1656,250")
						w.set("size", "768,432")
			if s.get("name") == "SoftwareUpdate":  # second line of a row was cut off at the bottom: more room, slightly smaller
				for c in s.iter("convert"):
					if c.text and "pos = (10, 52), size = (1180, 42)" in c.text:
						c.text = c.text.replace("pos = (10, 52), size = (1180, 42)", "pos = (10, 52), size = (1180, 48)").replace('gFont("Regular",32)', 'gFont("Regular",30)')
			anzahl += 1
	# Colour keys in the bottom bar: the label of one key reached under the dot of the next, so a long text
	# such as "Systeminformationen" ran into it. Red, green and yellow end before the next dot now, and a
	# text that is still too long is set smaller instead of being cut.
	for baum in baeume.values():
		for w in baum.getroot().iter("widget"):
			if (w.get("source") or w.get("name") or "") in ("key_red", "key_green", "key_yellow", "key_blue") and w.get("size") == "340,60" and w.get("position") in ("140,1276", "506,1276", "872,1276", "1238,1276"):
				if w.get("position") != "1238,1276":
					w.set("size", "290,60")
				w.set("fontScale", "size;-12")
	# Label and dot of a colour key onto the middle of the bar (1264..1356), also in the shared key rows: the screens
	# themselves have it already, the panels they use did not.
	for baum in baeume.values():
		for w in baum.getroot().iter():
			lage, mass = zahlen(w.get("position")), zahlen(w.get("size"))
			if not lage or not mass:
				continue
			if lage[1] == 1276 and mass[1] == 60 and (w.get("font") or "").startswith("global_button"):
				w.set("position", f"{lage[0]},1280")
			elif lage[1] == 1270 and mass[1] == 80 and re.search(r"buttons/key_(red|green|yellow|blue)\.png", w.get("pixmap") or ""):
				w.set("position", f"{lage[0]},1274")
	for teil, baum in baeume.items():  # written only now: a screen may change a panel of another file
		text = ET.tostring(baum.getroot(), encoding="unicode")
		text = re.sub(r"MetrixHD/(icons|buttons)/", r"Lumen/\1/", text)  # the large images are there, even after an update of MetrixHD
		with open(f"{ziel}/skin_{teil}.xml", "w", encoding="utf-8") as datei:
			datei.write("<?xml version='1.0' encoding='utf-8'?>\n" + text)
	return anzahl


# Fonts: Sora for titles and clock, Hanken Grotesk for the rest. The percentages match the width of the old fonts,
# so that texts fit into their fields.
TITELSCHRIFT = {"global_title": 80, "global_clock": 78, "global_large": 82, "global_large_screen": 82, "global_large_menu": 82, "infobar_event": 82}
TEXTSCHRIFT = {"SetrixHD": 94, "global_button": 86, "global_weather_bold": 100, "global_small": 98, "global_menu": 94, "screen_label": 99, "screen_text": 99, "screen_info": 92, "epg_event": 99, "epg_text": 99, "epg_info": 99, "infobar_text": 99, "Regular": 98, "RegularLight": 98}


def grunddatei(text, ordner):
	for schriften, datei in ((TITELSCHRIFT, "sora.ttf"), (TEXTSCHRIFT, "hanken_grotesk.ttf")):
		for name, prozent in schriften.items():
			text = re.sub(r'<font filename="[^"]+" name="%s" scale="\d+"' % re.escape(name), f'<font filename="{ordner}/fonts/{datei}" name="{name}" scale="{prozent}"', text)
	# Fallback font only for characters missing in Sora and Hanken Grotesk (Cyrillic, Arabic)
	text = re.sub(r'<font filename="[^"]+"([^>]*replacement="1")', r'<font filename="/usr/share/enigma2/MetrixHD/fonts/setrixHD.ttf"\1', text)
	text = re.sub(r'filename="[^"]*/skinfiles/skin_(\w+)\.mySkin\.xml"', lambda m: f'filename="{ordner}/screens/skin_{m.group(1)}.xml"', text)
	# own screens for plugins MetrixHD does not know (plugin_screens.py)
	text = text.replace("</skin>", f'\t<include filename="{ordner}/screens/skin_lumen_plugins.xml" />\n</skin>')
	text = text.replace("MetrixHD/icons/menu_on.png", "Lumen/graphics/icons/menu_on.png").replace("MetrixHD/icons/menu_off.png", "Lumen/graphics/icons/menu_off.png")
	text = re.sub(r"MetrixHD/(icons|buttons)/", r"Lumen/\1/", text)  # the large images are there, even after an update of MetrixHD
	return re.sub(r"MetrixHD/border/(\d+)px/0F0F0F\.png", r"Lumen/graphics/border/\1.png", text)

#!/usr/bin/python3
# Lumen: other views of four screens, chosen in the Lumen settings. A is skin.xml as it is.
# The views are made from the screens of skin.xml, so a change there reaches every view.
#   infobar      B compact, one bar        C with poster and short description
#   eventview    B text only, without images
#   epg          B wide list without image  C portrait poster
#   channellist  B without poster          C only the list, the picture stays free
#   folders      list: a marked folder shows only the list, the right panels make way for the picture
import re
import xml.etree.ElementTree as ET


def lage(e):
	p, s = e.get("position"), e.get("size")
	if not p or not s or "," not in p or "," not in s:
		return None
	try:
		(x, y), (b, h) = (int(t) for t in p.split(",")), (int(t) for t in s.split(","))
	except ValueError:
		return None
	return x, y, b, h


def setzen(e, x=None, y=None, b=None, h=None):
	ax, ay, ab, ah = lage(e)
	e.set("position", f"{ax if x is None else x},{ay if y is None else y}")
	e.set("size", f"{ab if b is None else b},{ah if h is None else h}")


def weg(s, bedingung):
	for e in list(s):
		if bedingung(e):
			s.remove(e)


def neu(s, xml, vor=None):
	e = ET.fromstring(xml)
	if vor is None:
		s.append(e)
	else:
		s.insert(list(s).index(vor), e)
	return e


def wandler(e):
	return [c.text or "" for c in e.iter("convert")]


# ---------- infobar ----------
def infobar_b(s):
	"""One bar: logo, now with progress, next in one line, clock. No reception row, no weather, no tuners."""
	alt = list(s)
	for e in alt:
		s.remove(e)
	finde = lambda f: next(e for e in alt if f(e))
	ist = lambda e, quelle, art: e.get("source") == quelle and art in wandler(e)
	s.append(ET.fromstring('<eLabel position="64,1196" size="2432,180" backgroundColor="lGlass" cornerRadius="30" borderWidth="2" borderColor="lLine" zPosition="-2" />'))
	logo = finde(lambda e: e.get("render") == "Picon")
	setzen(logo, 104, 1216, 230, 138)
	s.append(logo)
	s.append(ET.fromstring('<eLabel position="364,1222" size="2,128" backgroundColor="lLine" />'))
	jetzt = finde(lambda e: "NOW" in wandler(e))
	setzen(jetzt, 396, 1216)
	s.append(jetzt)
	zeiten = [e for e in alt if e.get("source") == "session.Event_Now" and ("StartTime" in wandler(e) or "EndTime" in wandler(e))] + [finde(lambda e: e.get("text") == "–" and lage(e)[1] == 1088)]
	for e in zeiten:
		x, y, b, h = lage(e)
		setzen(e, x - 108, 1216)
		s.append(e)
	for e in alt:  # recording tag
		if e.get("source") == "session.RecordState":
			setzen(e, 820, 1216)
			s.append(e)
	rest = finde(lambda e: ist(e, "session.Event_Now", "Remaining"))
	setzen(rest, 1180, 1216, 380, 44)
	s.append(rest)
	titel = finde(lambda e: ist(e, "session.Event_Now", "Name"))
	setzen(titel, 396, 1266, 1164, 68)
	titel.set("font", "LTitle;50")
	s.append(titel)
	for e in alt:
		if lage(e) and lage(e)[1] == 1236 and lage(e)[0] == 504:  # progress and its track
			setzen(e, 396, 1344, 1164)
			s.append(e)
	s.append(ET.fromstring('<eLabel position="1592,1222" size="2,128" backgroundColor="lLine" />'))
	danach = finde(lambda e: "NEXT" in wandler(e))
	setzen(danach, 1624, 1216)
	s.append(danach)
	zeit = finde(lambda e: ist(e, "session.Event_Next", "StartTime"))
	setzen(zeit, 1798, 1216)
	s.append(zeit)
	name = finde(lambda e: ist(e, "session.Event_Next", "Name"))
	setzen(name, 1624, 1276, 580, 56)  # room for the next title; it was cut after 400
	name.set("font", "LText;36")
	s.append(name)
	uhr = finde(lambda e: e.get("source") == "global.CurrentTime" and "Default" in wandler(e) and e.get("render") == "Label")
	setzen(uhr, 2236, 1232, 220, 96)
	s.append(uhr)


def infobar_c(s):
	"""The bar grows upwards: poster instead of the channel logo, two lines of description under the title."""
	hoch = 72
	for e in list(s):
		l = lage(e)
		if not l:
			continue
		x, y, b, h = l
		if y < 1052:  # reception row
			setzen(e, y=y - hoch)
		elif (x, y, b) == (64, 1052, 2432):
			setzen(e, y=y - hoch, h=h + hoch)
		elif e.get("render") == "Picon" or "Number" in wandler(e):
			s.remove(e)
		elif "NameOnly" in wandler(e):
			setzen(e, y=1294)
		elif "Orbit" in wandler(e):
			setzen(e, y=1332)
		elif x == 456 and b == 2:  # line next to the poster
			setzen(e, y=y - hoch, h=h + hoch)
		elif x >= 504 and x < 2100 and y in (1088, 1144, 1160):  # now row, title and rating move up, the description goes below
			setzen(e, y=y - hoch)
		elif x == 2108 and b == 2:
			setzen(e, y=y - hoch, h=h + hoch)
	neu(s, '<widget source="session.Event_Now" render="LumenPoster" position="178,996" size="200,300" radius="18" alphatest="blend" transparent="1" zPosition="4"><convert type="EventName">Name</convert></widget>')
	neu(s, '<widget source="session.Event_Now" render="Label" position="504,1152" size="1556,76" font="LText;32" foregroundColor="lDim" backgroundColor="lBg" halign="left" valign="top" transparent="1"><convert type="EventName">ShortDescription</convert></widget>')


# ---------- second infobar ----------
def secondinfobar_b(s):
	"""Now and next each with a poster on the left of its column, the texts move to its right."""
	for quelle, links, rechts in (("session.Event_Now", 504, 1444), ("session.Event_Next", 1508, 2448)):
		for e in s:
			l = lage(e)
			if l and links <= l[0] < rechts and l[1] >= 830:
				x, y, b, h = l
				if b > 300:
					setzen(e, x + 224, b=b - 224)
				elif x + 224 + b <= rechts:
					setzen(e, x + 224)
		neu(s, f'<widget source="{quelle}" render="LumenPoster" position="{links},838" size="200,300" radius="18" alphatest="blend" transparent="1" zPosition="4"><convert type="EventName">Name</convert></widget>')


# ---------- programme details ----------
def eventview_b(s):
	"""Only text: no poster, no scene image. The title moves to the top, the description gets the room."""
	weg(s, lambda e: e.get("render") == "LumenPoster")
	for e in s:
		l = lage(e)
		if not l:
			continue
		x, y, b, h = l
		if x == 748 and e.get("source") == "Event" and e.get("render") == "Label":
			setzen(e, y=160, h=150)
		elif x == 748 and y == 764:
			setzen(e, y=336)
		elif e.get("name") == "FullDescription":
			setzen(e, y=380, h=920)


# ---------- EPG of one channel ----------
RECHTS = 1640


def epg_b(s):
	"""The list over the full width, no image and no description."""
	weg(s, lambda e: lage(e) and lage(e)[0] >= RECHTS and lage(e)[1] >= 144 and lage(e)[1] < 1320)
	for e in s:
		l = lage(e)
		if not l:
			continue
		x, y, b, h = l
		if (x, y) == (64, 144):
			setzen(e, b=2432)
		elif x == 96 and y >= 160 and y < 1320:
			setzen(e, b=2368)


def epg_c(s):
	"""Portrait poster instead of the scene image, title and times next to it."""
	for e in s:
		l = lage(e)
		if not l or l[0] < RECHTS or l[1] >= 1320:
			continue
		x, y, b, h = l
		if e.get("render") == "LumenPoster":
			e.attrib.pop("art", None)
			e.attrib.pop("fade", None)
			e.set("radius", "24")
			setzen(e, 1640, 144, 400, 600)
		elif e.get("render") == "Label" and "Name" in wandler(e) and y < 700:
			setzen(e, 2072, 144, 424, 340)
			e.set("valign", "top")
		elif y == 748:
			setzen(e, x=x - 1640 + 2072, y=500)
			if "Remaining" in wandler(e):
				setzen(e, 2072, 568, 424)
		elif y == 816:
			setzen(e, y=776)
		elif "FullDescription" in wandler(e):
			setzen(e, y=800, h=490)


# ---------- channel list ----------
def ohne_poster(s, links, breit):
	"""Removes poster, its tile and the logo on it. Everything to the right of the poster moves to its place."""
	plakat = next((e for e in s if e.get("render") == "LumenPoster"), None)
	if plakat is None:
		return
	px, py, pb, ph = lage(plakat)
	weg(s, lambda e: e is plakat or e.get("render") == "Picon" or e.tag == "eLabel" and lage(e) and lage(e)[:2] == (px, py))
	daneben = [e for e in s if lage(e) and py <= lage(e)[1] < py + ph and lage(e)[0] > px + pb]
	if not daneben:
		return
	anfang = min(lage(e)[0] for e in daneben)
	versatz = anfang - links
	for e in daneben:
		x, y, b, h = lage(e)
		if x >= 2200:  # time left, right-aligned at the edge
			continue
		setzen(e, x - versatz, b=breit if x == anfang and b > 400 else b)


def channellist_b(skin):
	for name, links, breit in (("LumenChannelListDetails", 1304, 1160), ("LumenChannelListLiveTv", 1304, 1160)):
		skin = bearbeiten(skin, name, lambda s: ohne_poster(s, links, breit))
	return skin


def channellist_c(skin):
	"""Only the list: the right panels go, the running picture stays visible. The view with live TV stays as it is."""
	for name in ("ChannelSelectionDefault", "ChannelSelectionFull", "ChannelSelection", "SlimChannelSelection"):
		skin = bearbeiten(skin, name, lambda s: [p.set("name", "LumenChannelListLeft") for p in s.iter("panel") if p.get("name") == "LumenChannelListDetails"])
	return skin


def folders_list(skin):
	"""A marked folder: no content on the right. One invisible field covers both panels, so the running picture shows."""
	def aendern(s):
		for w in list(s.iter("widget")):
			arten = [c.text for c in w.iter("convert") if c.get("type") == "LumenBouquet"]
			if not arten:
				continue
			if arten == ["IsFolder"] and w.get("zPosition") == "10":
				w.set("backgroundColor", "#ff000000")
				for weg in ("cornerRadius", "borderWidth", "borderColor"):
					w.attrib.pop(weg, None)
			else:
				s.remove(w)
	return bearbeiten(skin, "LumenChannelListDetails", aendern)


# ---------- frame ----------
def bearbeiten(skin, name, aenderung):
	m = re.search(r'<screen name="%s"[ >].*?</screen>' % re.escape(name), skin, re.S)
	if not m:
		raise ValueError("screen missing: " + name)
	s = ET.fromstring(m.group(0))
	aenderung(s)
	ET.indent(s, "\t", level=1) if hasattr(ET, "indent") else None
	return skin[:m.start()] + ET.tostring(s, encoding="unicode").strip() + skin[m.end():]


# ---------- glass, channel logos, badges ----------
def glas(skin, staerke):
	import optionen
	a, b = optionen.GLAS[staerke]
	skin = re.sub(r'(name="lGlass" value="#)..', r"\g<1>" + a, skin)
	for name in ("lGlassList", "layer-a-background", "layer-b-background", "menubackground"):
		skin = re.sub(r'(name="%s" value="#)..' % name, r"\g<1>" + b, skin)
	return skin


def kachel(s):
	"""Light tile behind the channel logo, for logo sets with dark or transparent letters."""
	for e in list(s):
		if e.get("render") == "Picon" and lage(e):
			x, y, b, h = lage(e)
			neu(s, f'<eLabel position="{x - 10},{y - 10}" size="{b + 20},{h + 20}" backgroundColor="#00ebebf0" cornerRadius="18" zPosition="{int(e.get("zPosition") or 0) - 1}" />', e)


PLAKETTEN = ("lock", "sd", "hd", "fhd", "uhd", "hd_hdr", "hdr", "hdr10", "hlg", "wide", "audio", "txt", "hbbtv")


def plaketten(skin):
	for name in PLAKETTEN:
		skin = skin.replace(f"graphics/icons/{name}.png", f"graphics/badges/{name}.png")
	return skin


def reihen(skin):
	"""Badge pixmaps become LumenBadge: within a row hidden badges leave no gap, the others move up."""
	muster = re.compile(r'<widget ([^>]*?)render="Pixmap"([^>]*?pixmaps?="graphics/(?:icons|badges)/(%s)\.png[^>]*)>' % "|".join(PLAKETTEN))

	def screen(m):
		name = m.group(1)

		def widget(w):
			y = re.search(r'position="\d+,(\d+)"', w.group(0))
			return '<widget %srender="LumenBadge" row="%s:%s"%s>' % (w.group(1), name, y.group(1) if y else "0", w.group(2))
		return muster.sub(widget, m.group(0))
	return re.sub(r'<screen name="([^"]+)"[ >].*?</screen>', screen, skin, flags=re.S)


def anwenden(skin, wahl):
	skin = glas(skin, wahl.get("glass", "medium"))
	if not wahl.get("rating", True):
		skin = re.sub(r'\s*<widget [^>]*>\s*<convert type="LumenRating">.*?</widget>', "", skin, flags=re.S)
	if wahl.get("badges") == "pills":
		skin = plaketten(skin)
	if wahl.get("picons") == "tile":
		for name in ("InfoBar", "SecondInfoBar", "EventView", "LumenChannelListDetails", "LumenChannelListLiveTv"):
			skin = bearbeiten(skin, name, kachel)
	if wahl["infobar"] == "B":
		skin = bearbeiten(skin, "InfoBar", infobar_b)
	elif wahl["infobar"] == "C":
		skin = bearbeiten(skin, "InfoBar", infobar_c)
	if wahl.get("secondinfobar") == "B":
		skin = bearbeiten(skin, "SecondInfoBar", secondinfobar_b)
	if wahl["eventview"] == "B":
		skin = bearbeiten(skin, "EventView", eventview_b)
	if wahl["epg"] == "B":
		skin = bearbeiten(skin, "EPGSelection", epg_b)
	elif wahl["epg"] == "C":
		skin = bearbeiten(skin, "EPGSelection", epg_c)
	if wahl.get("folders") == "list":
		skin = folders_list(skin)
	if wahl["channellist"] == "B":
		skin = channellist_b(skin)
	elif wahl["channellist"] == "C":
		skin = channellist_c(skin)
	return reihen(skin)

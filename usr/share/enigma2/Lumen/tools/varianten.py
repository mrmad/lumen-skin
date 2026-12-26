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
	"""One bar: logo with channel number, now with progress, next in one line, clock with date. No reception row, no weather, no tuners."""
	alt = list(s)
	for e in alt:
		s.remove(e)
	finde = lambda f: next(e for e in alt if f(e))
	ist = lambda e, quelle, art: e.get("source") == quelle and art in wandler(e)
	s.append(ET.fromstring('<eLabel position="64,1196" size="2432,180" backgroundColor="lGlass" cornerRadius="30" borderWidth="2" borderColor="lLine" zPosition="-2" />'))
	logo = finde(lambda e: e.get("render") == "Picon")
	setzen(logo, 136, 1210, 166, 100)  # 5:3 like every picon, centred in the 230 px of the column; 230x100 stretched it
	s.append(logo)
	nummer = finde(lambda e: ist(e, "session.CurrentService", "Number"))  # channel number under the logo
	setzen(nummer, 104, 1312, 230, 48)
	nummer.set("font", "LTitle;40")
	s.append(nummer)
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
	setzen(name, 1624, 1276, 520, 56)  # room for the next title; it was cut after 400
	name.set("font", "LText;36")
	s.append(name)
	uhr = finde(lambda e: e.get("source") == "global.CurrentTime" and "Default" in wandler(e) and e.get("render") == "Label")
	setzen(uhr, 2176, 1208, 296, 96)  # 220 cut wide digits: "06:00" lost its last zero
	uhr.set("halign", "center")
	s.append(uhr)
	datum = finde(lambda e: e.get("source") == "global.CurrentTime" and any(c.startswith("Format:%a") for c in wandler(e)))  # date under the clock
	setzen(datum, 2176, 1304, 296, 40)
	datum.set("font", "LText;28")
	s.append(datum)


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


BILD = '<widget source="session.Event_Now" render="LumenPoster" art="fanart" side="%d" dim="%d" position="%d,%d" size="%d,%d" radius="%d" alphatest="blend" transparent="1" zPosition="-1"><convert type="EventName">Name</convert></widget>'


def karte(s):
	"""The glass card of an infobar: position, size and corner radius."""
	e = next(e for e in s if e.tag == "eLabel" and e.get("backgroundColor") == "lGlass" and lage(e) and lage(e)[2] > 2000)
	return list(lage(e)) + [int(e.get("cornerRadius") or 0)]


def ohne_trenner(s, ab):
	"""Divider lines that would cross the image go."""
	weg(s, lambda e: e.tag == "eLabel" and lage(e) and lage(e)[2] <= 2 and lage(e)[0] >= ab)


def infobar_d(s):
	"""Standard infobar with backdrop: the wide image of the programme lies behind clock and weather and fades to the left."""
	x, y, b, h, r = karte(s)
	ohne_trenner(s, x + b - 1240 + 300)
	neu(s, BILD % (620, 58, x + b - 1240, y, 1240, h, r))


def infobar_e(s):
	"""Backdrop kept free: the image stands at the right end of the card in its own 16:9, the clock moves under the logo.
	Weather and tuners are left out. Title and next run across the image to the end of the card, so long titles rarely have to scroll;
	the image is dimmed a little for that."""
	x, y, b, h, r = karte(s)
	ende = x + b - 56  # right edge of the texts: the end of the card, across the image
	weg(s, lambda e: e.tag == "eLabel" and lage(e) and lage(e)[2] == 2 and lage(e)[0] > 2000)  # the divider before the clock
	for e in list(s):
		l = lage(e)
		if not l:
			continue
		l = list(l)
		art = wandler(e)
		if e.get("render") == "Picon":
			setzen(e, 162, 1066, 200, 120)  # extras.py knows this place and builds the column around it
		elif e.tag == "eLabel" and l == [152, 1064, 220, 140]:
			setzen(e, y=1056)  # the light tile of the picons
		elif e.get("source") == "global.CurrentTime" and "Default" in art and l[0] > 2000:
			setzen(e, 102, 1244, 316, 76)
			e.set("font", "LTitle;62")
		elif e.get("source") == "global.CurrentTime" and any(a.startswith("Format:") for a in art) and l[0] > 2000:
			setzen(e, 102, 1320, 316, 36)
			e.set("font", "LText;26")
		elif l[0] >= 2140 and l[1] >= 1210:
			s.remove(e)  # weather and tuners: nothing stands on the image
		elif "Remaining" in art:
			setzen(e, ende - 190, 1088, 190, 44)
		elif "Rating" in art:
			setzen(e, x=ende - 240, y=1284)  # rating and age rating stand at the end of the line for next: the title gets the whole width
		elif "Age" in art:
			setzen(e, x=ende - 108, y=1284)
		elif e.get("source") == "session.RecordState":
			setzen(e, x=910)  # the recording mark moves before the badges, they move up a little
		elif l[1] == 1088 and 1000 <= l[0] <= 1430 and e.get("render") == "Pixmap":
			setzen(e, x=l[0] + 22)
		elif l[0] == 504 and l[2] > 1200:  # title and both layers of the bar
			setzen(e, b=ende - 504)
		elif e.get("source") == "session.Event_Next" and "Name" in art:
			setzen(e, b=ende - 264 - l[0])
	neu(s, BILD % (460, 35, x + b - 936, y, 936, h, r))


def _kopf(s, x, y, nummer):
	"""Channel logo with the number as a pill."""
	neu(s, f'<widget source="session.CurrentService" render="Picon" position="{x},{y}" size="200,120" alphatest="blend" transparent="1" zPosition="4"><convert type="ServiceName">Reference</convert></widget>')
	nx, ny = nummer
	neu(s, f'<widget source="session.CurrentService" render="Label" position="{nx},{ny}" size="112,54" font="LTitle;36" foregroundColor="lInk" backgroundColor="lAccent" cornerRadius="27" halign="center" valign="center" noWrap="1" zPosition="4"><convert type="ServiceName">Number</convert></widget>')


def _zeit(s, quelle, x, y, farbe="lDim", groesse=34):
	for art, dx in (("StartTime", 0), ("EndTime", 122)):
		neu(s, f'<widget source="{quelle}" render="Label" position="{x + dx},{y}" size="130,44" font="LNumber;{groesse}" foregroundColor="{farbe}" backgroundColor="lBg" halign="left" valign="center" noWrap="1" transparent="1" zPosition="3"><convert type="EventTime">{art}</convert><convert type="ClockToText">Default</convert></widget>')
	neu(s, f'<eLabel text="–" position="{x + 88},{y}" size="30,44" font="LNumber;{groesse}" foregroundColor="{farbe}" backgroundColor="lBg" halign="center" valign="center" transparent="1" zPosition="3" />')


def _danach(s, x, y, breite):
	neu(s, f'<widget source="session.Event_Next" render="Label" position="{x},{y}" size="120,44" font="LNumber;32" foregroundColor="lDim" backgroundColor="lBg" halign="left" valign="center" noWrap="1" transparent="1" zPosition="3"><convert type="EventTime">StartTime</convert><convert type="ClockToText">Default</convert></widget>')
	neu(s, f'<widget source="session.Event_Next" render="Label" position="{x + 124},{y}" size="{breite - 124},44" font="LText;34" foregroundColor="lText" backgroundColor="lBg" halign="left" valign="center" noWrap="1" transparent="1" zPosition="3"><convert type="EventName">Name</convert></widget>')


def infobar_h(s, wetter=True):
	"""Corner card: a small card at the bottom left with logo, number, title, times, what follows and the ring of minutes left.
	To its right, on the middle line of the card, a chain of small tiles like stepping stones: weather, date, clock (the clock alone
	in the corner looked lost)."""
	jetzt, name = "session.Event_Now", '<convert type="EventName">Name</convert>'
	weg(s, lambda e: True)
	neu(s, '<eLabel position="80,1114" size="1640,262" backgroundColor="lGlass" cornerRadius="40" borderWidth="2" borderColor="lLine" zPosition="-2" />')
	_kopf(s, 122, 1136, (166, 1296))
	neu(s, '<eLabel position="364,1150" size="2,190" backgroundColor="lLine" />')
	neu(s, f'<widget source="{jetzt}" render="Label" position="404,1136" size="1070,78" font="LTitle;56" foregroundColor="lText" backgroundColor="lBg" halign="left" valign="center" noWrap="1" transparent="1" zPosition="3">{name}</widget>')
	_zeit(s, jetzt, 406, 1222)
	_danach(s, 406, 1288, 1070)
	neu(s, f'<widget source="{jetzt}" render="LumenRing" width="13" position="1514,1160" size="170,170" alphatest="blend" transparent="1" zPosition="2"><convert type="EventTime">Progress</convert></widget>')
	neu(s, f'<widget source="{jetzt}" render="Label" position="1514,1200" size="170,66" font="LTitle;56" foregroundColor="lText" backgroundColor="lBg" halign="center" valign="center" noWrap="1" transparent="1" zPosition="3"><convert type="LumenGuide">Left</convert></widget>')
	neu(s, '<eLabel text="min" position="1514,1264" size="170,32" font="LText;25" foregroundColor="lDim" backgroundColor="lBg" halign="center" valign="center" transparent="1" zPosition="3" />')
	y, h = 1114 + (262 - 108) // 2, 108
	stein = lambda x, b: neu(s, f'<eLabel position="{x},{y}" size="{b},{h}" backgroundColor="lGlass" cornerRadius="34" borderWidth="2" borderColor="lLine" zPosition="-2" />')
	stein(2230, 250)
	neu(s, f'<widget source="global.CurrentTime" render="Label" position="2230,{y}" size="250,{h}" font="LTitle;58" foregroundColor="lText" backgroundColor="lBg" halign="center" valign="center" noWrap="1" transparent="1" zPosition="3"><convert type="ClockToText">Default</convert></widget>')
	stein(1948, 258)
	neu(s, f'<widget source="global.CurrentTime" render="Label" position="1948,{y}" size="258,{h}" font="LText;34" foregroundColor="lDim" backgroundColor="lBg" halign="center" valign="center" noWrap="1" transparent="1" zPosition="3"><convert type="ClockToText">Format:%a, %-d. %b</convert></widget>')
	if wetter:
		stein(1744, 180)
		bilder = ",".join("graphics/icons/w44_%s.png" % n for n in ("sun", "moon", "partly", "clouds", "fog", "rain", "snow", "storm"))
		neu(s, f'<widget source="global.CurrentTime" render="Pixmap" pixmaps="{bilder}" position="1768,{y + 32}" size="44,44" alphatest="blend" zPosition="3"><convert type="LumenWeather">Icon</convert></widget>')
		neu(s, f'<widget source="global.CurrentTime" render="Label" position="1822,{y}" size="96,{h}" font="LNumber;36" foregroundColor="lText" backgroundColor="lBg" halign="left" valign="center" noWrap="1" transparent="1" zPosition="3"><convert type="LumenWeather">Temp</convert></widget>')


def ohne_laufschrift(s):
	"""A running text over the image: drawn the plain way it leaves a hole in the image and the live picture shows through.
	OpenATV has a second way for exactly this, the text is drawn once and laid over what is under it (mode=cached)."""
	bilder = [lage(e) for e in s if e.get("render") == "LumenPoster" and lage(e)]
	for e in s:
		l = lage(e)
		if l and e.get("scrollText") and "mode=" not in e.get("scrollText") and any(l[0] < x + b and x < l[0] + l[2] and l[1] < y + h and y < l[1] + l[3] for x, y, b, h in bilder):
			e.set("scrollText", e.get("scrollText") + ",mode=cached")


def bild_oben(s):
	for e in [e for e in s if e.get("render") == "LumenPoster"]:
		s.remove(e)
		s.append(e)


def infobar_f(s):
	"""Compact bar with backdrop: the image fills the right part of the bar behind next and the clock."""
	x, y, b, h, r = karte(s)
	neu(s, BILD % (560, 45, x + b - 1100, y, 1100, h, r))


def fortschritt_nur_flaeche(s):
	"""The area without the thin bar: the whole card is the scale."""
	fortschritt_flaeche(s)
	balken = next(e for e in s if e.get("render") == "Progress" and e.get("source") == "session.Event_Now")
	ort = lage(balken)
	weg(s, lambda e: lage(e) == ort and e.tag == "eLabel")
	s.remove(balken)
	flaeche = next(e for e in s if e.get("render") == "LumenFill")
	flaeche.set("start", "0")
	flaeche.set("spur", flaeche.get("size").split(",")[0])


def pillow():
	try:
		import PIL  # noqa: F401
		return True
	except ImportError:
		return False


def fortschritt_flaeche(s):
	"""Progress as a tinted area behind the thin bar: the block of the running programme fills from the left.
	Works on all three infobars: the area runs over the whole card."""
	karte = max((e for e in s if e.tag == "eLabel" and e.get("backgroundColor") == "lGlass" and lage(e)), key=lambda e: lage(e)[3])
	kx, ky, kb, kh = lage(karte)
	linien = sorted(lage(e)[0] for e in s if e.tag == "eLabel" and e.get("backgroundColor") == "lLine" and lage(e) and lage(e)[2] == 2 and ky <= lage(e)[1] < ky + kh)
	rechts = kx + kb  # the whole card is the scale: with the area ending before the right column, 92 % read like 75 %
	links = kx  # from the left edge of the card, logo field included (starting after the logo looked worse)
	# the thin bar stays: its track is the scale, the area alone has no visible start and end. The edge of the area follows the end of the bar
	bx, _, bb, _ = lage(next(e for e in s if e.get("render") == "Progress" and e.get("source") == "session.Event_Now"))
	neu(s, f'<widget source="session.Event_Now" render="LumenFill" position="{links},{ky}" size="{rechts - links},{kh}" radius="{karte.get("cornerRadius", "30")}" start="{bx - links}" spur="{bb}" alphatest="blend" transparent="1" zPosition="-1"><convert type="EventTime">Progress</convert></widget>')
	neu(s, f'<ePixmap pixmap="fill/grain.png" position="{links},{ky}" size="{rechts - links},{kh}" alphatest="blend" transparent="1" zPosition="-1" />')  # grain against banding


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


def secondinfobar_c(s):
	"""Backdrop: the wide image of the running programme fills the right part of the card and fades into it to the left.
	Next shrinks to one line below the description, the posters are not needed."""
	for e in list(s):
		l = lage(e)
		if l and l[0] >= 1474 and l[1] >= 830:
			s.remove(e)
	for e in s:
		if e.get("source") == "session.Event_Now" and lage(e) and lage(e)[3] > 300:
			setzen(e, h=250)  # five full lines, the description ends above the line for next
	neu(s, '<widget source="session.Event_Now" render="LumenPoster" art="fanart" side="640" position="1463,794" size="1031,580" radius="28" alphatest="blend" transparent="1" zPosition="-1"><convert type="EventName">Name</convert></widget>')
	neu(s, '<widget source="global.CurrentTime" render="Label" position="504,1290" size="150,44" font="LTitle;26" foregroundColor="lText" backgroundColor="lPanel2" cornerRadius="12" halign="center" valign="center"><convert type="LumenText">NEXT</convert></widget>')
	neu(s, '<widget source="session.Event_Next" render="Label" position="678,1290" size="100,44" font="LNumber;34" foregroundColor="lDim" backgroundColor="lBg" halign="left" valign="center" noWrap="1" transparent="1"><convert type="EventTime">StartTime</convert><convert type="ClockToText">Default</convert></widget>')
	neu(s, '<widget source="session.Event_Next" render="Label" position="790,1290" size="654,44" font="LText;36" foregroundColor="lText" backgroundColor="lBg" halign="left" valign="center" noWrap="1" transparent="1"><convert type="EventName">Name</convert></widget>')


def secondinfobar_d(s, klein=False):
	"""The tall view: almost two thirds of the screen for the running programme. Left the channel and a ring with what
	is left of the programme. In the middle the title with a second line, a row of chips and the story. Right the
	backdrop with the logo of the title and two tiles: what comes next, and the services that stream the programme."""
	oben, hoch = 440, 936  # the card; the plain view starts at 792
	for e in list(s):
		l = lage(e)
		if not l:
			continue
		x, y, b, h = l
		wer = wandler(e)
		if x >= 1474 and y >= 830:
			s.remove(e)  # next moves below the image
		elif (x, y, b) == (64, 792, 2432):
			setzen(e, y=oben, h=hoch)
		elif (x, y, b) == (456, 836, 2):
			setzen(e, y=oben + 44, h=hoch - 88)
		elif x < 456 and y < 1160:
			setzen(e, y=y - 352)  # logo, number, name; clock and date stay at the bottom
		elif 504 <= x < 1474:
			if "Remaining" in wer or "FullDescription" in wer:
				s.remove(e)  # what is left stands in the tile on the left, the story gets its own widget
			elif y == 836:
				setzen(e, y=484)
			elif y == 888:
				setzen(e, y=530, h=84)
				e.set("font", "LTitle;62")
			elif y == 964:
				setzen(e, y=672, h=10)
				e.set("cornerRadius", "5")
	jetzt, naechste = "session.Event_Now", "session.Event_Next"
	name = '<convert type="EventName">Name</convert>'
	text = 'backgroundColor="lBg" halign="left" valign="center" noWrap="1" transparent="1"'
	# glass, not a block: a breath of white over the card and a fine light line around it (colours are #AARRGGBB, AA = how see-through)
	# outline only. A see-through fill does not blend with the card here, it cuts a hole down to the TV picture (seen on the box,
	# 26.12.), so the fill is the card's own colour and only the line shows
	kachel = 'backgroundColor="lGlass" cornerRadius="24" borderWidth="2" borderColor="#003c3e47" zPosition="1"'
	zeile = 'font="LText;32" backgroundColor="lPanel2" halign="left" valign="center" noWrap="1" transparent="1" zPosition="2"'
	# middle: second line, chips, the story down to the bottom
	neu(s, f'<widget source="{jetzt}" render="LumenExtraText" art="second" position="504,614" size="940,44" font="LText;32" foregroundColor="lDim" {text}>{name}</widget>')
	neu(s, f'<widget source="{jetzt}" render="LumenExtra" art="chips" position="504,700" size="940,50" alphatest="blend" transparent="1" zPosition="2">{name}</widget>')
	neu(s, f'<widget source="{jetzt}" render="Label" position="504,768" size="940,{530 if klein else 548}" font="LText;38" foregroundColor="lDim" backgroundColor="lBg" halign="left" valign="top" transparent="1" scrollText="direction=top,startDelay=8000,stepDelay=60,stepSize=1,endDelay=5000,repeat=-1"><convert type="LumenGuide">Story</convert></widget>')
	# every tile speaks the same way: an icon and its content, no headings
	# left: a ring for what is left of the programme, the minutes in it, below it when it ends
	neu(s, f'<eLabel position="88,822" size="348,318" {kachel} />')
	neu(s, f'<widget source="{jetzt}" render="LumenRing" width="14" position="162,842" size="200,200" alphatest="blend" transparent="1" zPosition="2"><convert type="EventTime">Progress</convert></widget>')
	neu(s, f'<widget source="{jetzt}" render="Label" position="162,892" size="200,76" font="LTitle;66" foregroundColor="lText" backgroundColor="lPanel2" halign="center" valign="center" noWrap="1" transparent="1" zPosition="3"><convert type="LumenGuide">Left</convert></widget>')
	neu(s, '<eLabel text="min" position="162,966" size="200,36" font="LText;27" foregroundColor="lDim" backgroundColor="lPanel2" halign="center" valign="center" transparent="1" zPosition="3" />')
	neu(s, '<ePixmap pixmap="graphics/icons/i_time.png" position="184,1070" size="40,40" alphatest="blend" zPosition="2" />')
	neu(s, f'<widget source="{jetzt}" render="Label" position="236,1064" size="160,52" font="LNumber;36" foregroundColor="lText" backgroundColor="lPanel2" halign="left" valign="center" noWrap="1" transparent="1" zPosition="2"><convert type="EventTime">EndTime</convert><convert type="ClockToText">Default</convert></widget>')
	# right: the image, below it what comes next and where the programme can be streamed
	neu(s, f'<widget source="{jetzt}" render="LumenPoster" art="fanart" side="560" fade="170" position="1463,442" size="1031,580" radius="28" alphatest="blend" transparent="1" zPosition="-1">{name}</widget>')
	neu(s, f'<widget source="{jetzt}" render="LumenExtra" art="logo" position="1900,482" size="556,210" alphatest="blend" transparent="1" zPosition="3">{name}</widget>')
	neu(s, f'<eLabel position="1508,1036" size="952,204" {kachel} />')
	neu(s, '<ePixmap pixmap="graphics/icons/i_time.png" position="1536,1118" size="40,40" alphatest="blend" zPosition="2" />')
	for nr in (1, 2, 3):
		y = 1050 + (nr - 1) * 60
		if nr > 1:
			neu(s, f'<eLabel position="1612,{y - 4}" size="826,2" backgroundColor="lLine" zPosition="2" />')
		neu(s, f'<widget source="{jetzt}" render="Label" position="1612,{y}" size="116,52" foregroundColor="lAccent" {zeile.replace("LText;32", "LText;36")}><convert type="LumenGuide">NextTime{nr}</convert></widget>')
		neu(s, f'<widget source="{jetzt}" render="Label" position="1734,{y}" size="704,52" foregroundColor="lText" {zeile.replace("LText;32", "LText;36")}><convert type="LumenGuide">NextTitle{nr}</convert></widget>')
	neu(s, f'<widget source="{jetzt}" render="LumenExtra" art="stream" position="1508,1252" size="952,104" alphatest="blend" transparent="1" zPosition="1">{name}</widget>')


def secondinfobar_e(s, klein=False):
	"""Poster page: one column at the right edge over the whole height. Poster, clock and channel at the top, then title, progress,
	chips and the description, at the bottom the next three programmes. Two thirds of the picture stay free."""
	jetzt, name = "session.Event_Now", '<convert type="EventName">Name</convert>'
	weg(s, lambda e: True)
	x, b = 1920, 588
	text = 'backgroundColor="lBg" valign="center" noWrap="1" transparent="1" zPosition="3"'
	neu(s, '<eLabel position="1866,0" size="694,1440" backgroundColor="lGlass" zPosition="-2" />')
	neu(s, '<eLabel position="1866,0" size="2,1440" backgroundColor="lLine" zPosition="-1" />')
	neu(s, f'<widget source="{jetzt}" render="LumenPoster" position="{x},56" size="320,480" radius="22" alphatest="blend" transparent="1" zPosition="4">{name}</widget>')
	rx, rb = x + 320 + 36, b - 320 - 36
	neu(s, f'<widget source="global.CurrentTime" render="Label" position="{rx},60" size="{rb},76" font="LTitle;62" foregroundColor="lText" halign="left" {text}><convert type="ClockToText">Default</convert></widget>')
	neu(s, f'<widget source="session.CurrentService" render="Picon" position="{rx},164" size="200,120" alphatest="blend" transparent="1" zPosition="4"><convert type="ServiceName">Reference</convert></widget>')
	neu(s, f'<widget source="session.CurrentService" render="Label" position="{rx},300" size="{rb},52" font="LTitle;40" foregroundColor="lAccent" halign="left" {text}><convert type="ServiceName">Number</convert></widget>')
	neu(s, f'<widget source="{jetzt}" render="Label" position="{rx},412" size="76,56" font="LTitle;46" foregroundColor="lAccent" halign="left" {text}><convert type="LumenGuide">Left</convert></widget>')
	neu(s, f'<eLabel text="min" position="{rx + 78},418" size="100,48" font="LText;32" foregroundColor="lAccent" halign="left" {text} />')
	neu(s, f'<widget source="{jetzt}" render="Label" position="{rx},478" size="130,44" font="LNumber;32" foregroundColor="lDim" halign="left" {text}><convert type="EventTime">EndTime</convert><convert type="ClockToText">Default</convert></widget>')
	neu(s, f'<widget source="{jetzt}" render="Label" position="{x},572" size="{b},76" font="LTitle;52" foregroundColor="lText" halign="left" {text}>{name}</widget>')
	neu(s, f'<widget source="{jetzt}" render="Progress" position="{x},664" size="{b},8" foregroundColor="lAccent" backgroundColor="lPanel2" cornerRadius="4" transparent="1" zPosition="3"><convert type="EventTime">Progress</convert></widget>')
	neu(s, f'<widget source="{jetzt}" render="LumenExtra" art="chips" position="{x},696" size="{b},44" alphatest="blend" transparent="1" zPosition="3">{name}</widget>')
	neu(s, f'<widget source="{jetzt}" render="Label" position="{x},768" size="{b},{416 if klein else 434}" font="LText;33" foregroundColor="lDim" backgroundColor="lBg" halign="left" valign="top" transparent="1" zPosition="3" scrollText="direction=top,startDelay=8000,stepDelay=60,stepSize=1,endDelay=5000,repeat=-1"><convert type="LumenGuide">Story</convert></widget>')
	neu(s, f'<eLabel position="{x},1224" size="{b},2" backgroundColor="lLine" />')
	for nr in (1, 2, 3):
		y = 1244 + (nr - 1) * 58
		neu(s, f'<widget source="{jetzt}" render="Label" position="{x},{y}" size="116,50" font="LText;34" foregroundColor="lAccent" halign="left" {text}><convert type="LumenGuide">NextTime{nr}</convert></widget>')
		neu(s, f'<widget source="{jetzt}" render="Label" position="{x + 122},{y}" size="{b - 122},50" font="LText;34" foregroundColor="lText" halign="left" {text}><convert type="LumenGuide">NextTitle{nr}</convert></widget>')


def ohne_wetter(s):
	weg(s, lambda e: any(w in ("Icon", "Temp", "Text", "Today", "Place") for w in wandler(e)) and any(c.get("type") == "LumenWeather" for c in e.iter("convert")))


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


def eventview_c(s):
	"""Backdrop: the wide image of the programme fills the screen and runs into the dark to the left and to the bottom.
	Channel, title, time and description stand on it in one column, the card on the left and the small poster go."""
	weg(s, lambda e: e.get("render") == "LumenPoster")
	weg(s, lambda e: e.tag == "eLabel" and e.get("position") in ("64,144", "112,500"))
	for e in s:
		l = lage(e)
		if not l:
			continue
		x, y, b, h = l
		if e.get("render") == "Picon":
			setzen(e, 128, 292, 220, 132)
		elif e.get("name") == "channel":
			setzen(e, 376, 326, 1100, 64)
			e.set("halign", "left")
			e.set("foregroundColor", "lAccent")
		elif x == 748 and e.get("source") == "Event" and e.get("render") == "Label":
			setzen(e, 128, 440, 1560, 124)
			e.set("font", "LTitle;92")
			e.set("noWrap", "1")
			e.set("scrollText", LAUF)
		elif e.get("pixmap", "").endswith("i_calendar.png"):
			setzen(e, 128, 600)
		elif e.get("name") == "datetime":
			setzen(e, 184, 592, 520)
		elif e.get("pixmap", "").endswith("i_time.png"):
			setzen(e, 724, 600)
		elif e.get("name") == "duration":
			setzen(e, 780, 592, 300)
		elif y == 700 and e.get("render") == "Pixmap":
			setzen(e, y=680)
		elif (x, y) == (748, 764):
			setzen(e, 128, 760, 1200)
		elif e.get("name") == "FullDescription":
			setzen(e, 128, 800, 1560, 468)
		elif (x, y) == (96, 1240):
			setzen(e, 1940, 1276)
			e.set("halign", "right")
	neu(s, '<widget source="Event" render="LumenPoster" art="fanart" half="1" side="2400" fade="640" dim="25" position="0,0" size="2560,1440" radius="0" alphatest="blend" transparent="1" zPosition="-3"><convert type="EventName">Name</convert></widget>')


LAUF = "direction=left,startDelay=3000,stepDelay=12,stepSize=2,endDelay=3000,repeat=1"
TITEL_OHNE_LAUF = re.compile(r'<widget (?=[^>]*render="Label")(?=[^>]*noWrap="1")(?![^>]*scrollText)([^>]*?)>(\s*<convert type="(?:EventName">Name|LumenGuide">NextTitle[1-3])</convert>\s*</widget>)')  # the next programmes too: they were cut off without scrolling


def laufschrift(skin):
	"""Every one-line programme title scrolls if it does not fit, in every view. Titles that fit stand still."""
	return TITEL_OHNE_LAUF.sub(lambda m: '<widget %s scrollText="%s">%s' % (m.group(1), LAUF, m.group(2)), skin)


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


def epg_d(s):
	"""Backdrop: the image of the marked programme fills the screen and runs into the dark to the left, where the list
	stands on it, and to the bottom, where title and description stand. The card of the list and the small image go."""
	weg(s, lambda e: e.tag == "eLabel" and e.get("position") == "64,144")
	for e in s:
		l = lage(e)
		if e.get("name") == "list":
			e.set("transparent", "1")
		if not l or l[0] < RECHTS or l[1] >= 1320:
			continue
		x, y, b, h = l
		if e.get("render") == "LumenPoster":
			for name, wert in (("half", "1"), ("side", "3000"), ("fade", "900"), ("dim", "25"), ("radius", "0"), ("zPosition", "-3")):
				e.set(name, wert)
			setzen(e, 0, 0, 2560, 1440)
		elif e.get("render") == "Label" and "Name" in wandler(e) and y < 700:
			setzen(e, 1640, 846, 856, 80)
			e.set("font", "LTitle;50")
			e.set("noWrap", "1")
			e.set("scrollText", LAUF)
		elif y == 748:
			setzen(e, y=786)
		elif y == 816:
			setzen(e, y=942)
		elif "FullDescription" in wandler(e):
			setzen(e, y=966, h=300)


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


def marke():
	"""Brand of the receiver from OpenATV's /usr/lib/enigma.info, e.g. vuplus or dreambox. LUMEN_BRAND overrides it for tests."""
	import os
	if os.environ.get("LUMEN_BRAND"):
		return os.environ["LUMEN_BRAND"]
	try:
		for zeile in open(os.environ.get("LUMEN_INFO", "/usr/lib/enigma.info"), encoding="utf-8", errors="replace"):
			if zeile.startswith("brand="):
				return zeile.split("=", 1)[1].strip().strip("'\"").lower()
	except OSError:
		pass
	return ""


# Small windows that open above other screens: (name, radius of the window on Vu+)
KLEINE_FENSTER = (("SubservicesQuickzap", 36), ("UnhandledKey", 14), ("Processing", 36))


def kleine_fenster(skin):
	"""Two solutions for the corners of small windows, by receiver.
	Vu+ draws a rounded window cleanly, with whatever lies below in its corners: the window itself is the rounded card,
	as in Lumen 1.4. Other receivers (seen on the Dreambox One) show the TV picture or garbage in those corners, so
	there the window stays a plain rectangle and the card is a panel inside. That is how skin.xml is written."""
	if marke() != "vuplus":
		return skin
	for name, radius in KLEINE_FENSTER:
		def runde(s, radius=radius):
			for tafel in s.findall("eLabel"):
				if tafel.get("position") == "0,0" and tafel.get("zPosition") == "-5" and tafel.get("cornerRadius"):
					s.set("backgroundColor", tafel.get("backgroundColor"))
					s.set("cornerRadius", str(radius))
					s.remove(tafel)
					if s.get("name") == "UnhandledKey":
						# Vu+: no sign for a key without function. A window cannot show the menu below it, so every
						# variant was a dark block on the menu. Moved off the screen, OpenATV still opens it, unseen.
						s.set("position", "-400,-400")
					return
		skin = bearbeiten(skin, name, runde)
	return bearbeiten(skin, "PackageAction", paketliste_vu)


def paketliste_vu(s):
	"""Vu+ keeps the package list as it was up to Lumen 1.4.1: a fixed card and a list with its own background.
	The card that appears with the list, and the transparent list, were made for the Dreambox and are tested there only."""
	for w in s.findall("widget"):
		if w.get("render") == "LumenWait":  # a Vu+ shows the running picture while loading by itself
			s.remove(w)
		elif w.get("render") == "LumenCard":
			w.tag = "eLabel"
			del w.attrib["source"], w.attrib["render"]
		elif w.get("render") == "Listbox" and w.get("source") == "plugins":
			w.attrib.pop("transparent", None)


def anwenden(skin, wahl):
	# 1920x1080 rounds the fonts down, so a line is a little lower there than three quarters of the drawn one. A text field of many
	# lines gets its height per resolution, else its last line stands cut in half in one of the two
	klein = wahl.get("resolution") == "1080"
	skin = kleine_fenster(skin)
	skin = glas(skin, wahl.get("glass", "medium"))
	if not wahl.get("rating", True):
		skin = re.sub(r'\s*<widget [^>]*>\s*<convert type="LumenRating">.*?</widget>', "", skin, flags=re.S)
	if wahl.get("badges") == "pills":
		skin = plaketten(skin)
	if wahl.get("picons") == "tile":
		for name in ("InfoBar", "SecondInfoBar", "EventView", "LumenChannelListDetails", "LumenChannelListLiveTv"):
			skin = bearbeiten(skin, name, kachel)
	if wahl["infobar"] in "DEF":  # trial views with the backdrop of the programme
		if wahl["infobar"] == "F":
			skin = bearbeiten(skin, "InfoBar", infobar_b)
		skin = bearbeiten(skin, "InfoBar", {"D": infobar_d, "E": infobar_e, "F": infobar_f}[wahl["infobar"]])
	elif wahl["infobar"] == "B":
		skin = bearbeiten(skin, "InfoBar", infobar_b)
	elif wahl["infobar"] == "C":
		skin = bearbeiten(skin, "InfoBar", infobar_c)
	if wahl["infobar"] == "H":  # the corner card is built from nothing, so no step below reaches into it
		skin = bearbeiten(skin, "InfoBar", lambda s: infobar_h(s, wahl.get("weather", True)))
	elif wahl.get("progress") in ("area", "both") and pillow():  # the area needs prepared images; without Pillow the bar stays
		skin = bearbeiten(skin, "InfoBar", fortschritt_flaeche if wahl["progress"] == "both" else fortschritt_nur_flaeche)
	if wahl["infobar"] == "E":  # the free image lies above the tinted area, not under it
		skin = bearbeiten(skin, "InfoBar", bild_oben)
	if wahl.get("secondinfobar") == "C":
		skin = bearbeiten(skin, "SecondInfoBar", secondinfobar_c)
	if wahl.get("secondinfobar") == "D":
		skin = bearbeiten(skin, "SecondInfoBar", lambda s: secondinfobar_d(s, klein))
	if wahl.get("secondinfobar") == "E":
		skin = bearbeiten(skin, "SecondInfoBar", lambda s: secondinfobar_e(s, klein))
	if not wahl.get("weather", True):
		for name in ("InfoBar", "SecondInfoBar"):
			skin = bearbeiten(skin, name, ohne_wetter)
	if wahl.get("secondinfobar") == "B":
		skin = bearbeiten(skin, "SecondInfoBar", secondinfobar_b)
	if wahl["eventview"] == "C":
		skin = bearbeiten(skin, "EventView", eventview_c)
	if wahl["eventview"] == "B":
		skin = bearbeiten(skin, "EventView", eventview_b)
	if wahl["epg"] == "B":
		skin = bearbeiten(skin, "EPGSelection", epg_b)
	elif wahl["epg"] == "C":
		skin = bearbeiten(skin, "EPGSelection", epg_c)
	elif wahl["epg"] == "D":
		skin = bearbeiten(skin, "EPGSelection", epg_d)
	if wahl.get("folders") == "list":
		skin = folders_list(skin)
	if wahl["channellist"] == "B":
		skin = channellist_b(skin)
	elif wahl["channellist"] == "C":
		skin = channellist_c(skin)
	skin = laufschrift(skin)
	if wahl["infobar"] in "DEF":  # after laufschrift(): it gives every title a running text
		skin = bearbeiten(skin, "InfoBar", ohne_laufschrift)
	return reihen(skin)

#!/usr/bin/python3
# Lumen: other views of four screens, chosen in the Lumen settings. A is skin.xml as it is.
# The views are made from the screens of skin.xml, so a change there reaches every view.
#   infobar      B compact, one bar        C with poster and short description
#   eventview    B text only, without images
#   epg          B wide list without image  C portrait poster
#   channellist  B without poster          C only the list, the picture stays free
#   folders      list: a marked folder shows only the list, the right panels make way for the picture
import copy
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


def _aufnahme(s, x, y):
	"""The red REC tag of the standard infobar, only while the receiver records."""
	zeigen = '<convert type="ConditionalShowHide" />'
	neu(s, f'<widget source="session.RecordState" render="FixedLabel" text=" " position="{x},{y}" size="104,44" font="LTitle;12" backgroundColor="#00ef4458" cornerRadius="12" zPosition="3">{zeigen}</widget>')
	neu(s, f'<widget source="session.RecordState" render="FixedLabel" text="REC" position="{x},{y}" size="104,44" font="LTitle;26" foregroundColor="lWhite" backgroundColor="#00ef4458" halign="center" valign="center" transparent="1" zPosition="4">{zeigen}</widget>')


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
	_aufnahme(s, 690, 1222)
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


def infobar_i(s, danach="picture", hintergrund=False):
	"""The adjustable infobar with the clock in the bar. The standard infobar without the reception row above it: what matters of that row stands in the
	line under the bar, in four blocks: picture, sound, encryption, network. What follows moves into its own card above the bar,
	with the minutes left in a ring. The tuner letters go, the signal is one bar with its value. The temperature
	is left out. The idea of the next card and of its ring follows the skin Obsidian FHD / Flare by dali44g; drawn anew in
	the shapes of Lumen."""
	jetzt, dienst = "session.Event_Now", "session.CurrentService"
	if hintergrund:  # the backdrop lies between title and clock: date, weather and signal keep their calm ground
		neu(s, f'<widget source="{jetzt}" render="LumenPoster" art="fanart" side="700" dim="58" position="1000,1052" size="1108,324" radius="0" alphatest="blend" transparent="1" zPosition="-1" fade="170"><convert type="EventName">Name</convert></widget>')
		for e in s:  # the minutes left stand on the picture now
			if e.get("source") == jetzt and "Remaining" in wandler(e):
				e.set("foregroundColor", "lText")
	# the reception row goes, with its card
	weg(s, lambda e: lage(e) and 940 <= lage(e)[1] <= 1030)
	# what follows leaves the bar
	weg(s, lambda e: lage(e) and lage(e)[1] == 1284 and lage(e)[0] < 2100)
	# tuner letters, signal number and signal bar leave the right column; the bit rate of a stream stays
	weg(s, lambda e: lage(e) and lage(e)[0] >= 2140 and lage(e)[1] >= 1284 and "Rate" not in wandler(e))
	text = 'backgroundColor="lBg" valign="center" noWrap="1" transparent="1" zPosition="3"'
	# the signal as a thin bar like the progress, the value above its end; a stream has no tuner, then all of it goes
	zeigen = '<convert type="LumenEcm">Tuner</convert><convert type="ConditionalShowHide" />'
	neu(s, f'<widget source="{dienst}" render="FixedLabel" text="SNR" position="2140,1284" size="100,34" font="LText;24" foregroundColor="lDim" halign="left" {text}>{zeigen}</widget>')
	neu(s, f'<widget source="session.FrontendStatus" render="Label" position="2256,1284" size="200,34" font="LNumber;28" foregroundColor="lText" halign="right" {text}><convert type="FrontendInfo">SNRdB</convert><convert type="LumenSignal">Empty</convert></widget>')
	neu(s, f'<widget source="{dienst}" render="FixedLabel" text="" position="2140,1328" size="316,8" font="LText;8" backgroundColor="#4a4d58" cornerRadius="4" zPosition="2">{zeigen}</widget>')
	neu(s, '<widget source="session.FrontendStatus" render="Progress" position="2140,1328" size="316,8" foregroundColor="lAccent" cornerRadius="4" transparent="1" zPosition="3"><convert type="FrontendInfo">SNR</convert><convert type="LumenSignal">Bar</convert></widget>')
	# the card of what follows, right above the bar: with a picture on the right, or flat with everything in one row
	flach = danach == "line"
	kx, ky, kb, kh = (1536, 948, 960, 88) if flach else (1536, 906, 960, 130)
	rx, ry, rg, rs = (kx + 16, ky + 10, 68, 26) if flach else (kx + 28, ky + 21, 88, 34)  # ring
	mx, zx, zy = (kx + 108, kx + 272, ky + 24) if flach else (kx + 144, kx + 312, ky + 18)  # mark, time
	tx, ty, tb = (kx + 384, ky + 18, 552) if flach else (kx + 144, ky + 64, kb - 400)  # title
	neu(s, f'<eLabel position="{kx},{ky}" size="{kb},{kh}" backgroundColor="lGlass" cornerRadius="30" borderWidth="2" borderColor="lLine" zPosition="-2" />')
	neu(s, f'<widget source="{jetzt}" render="LumenRing" width="7" position="{rx},{ry}" size="{rg},{rg}" alphatest="blend" transparent="1" zPosition="2"><convert type="EventTime">Progress</convert></widget>')
	neu(s, f'<widget source="{jetzt}" render="Label" position="{rx},{ry}" size="{rg},{rg}" font="LTitle;{rs}" foregroundColor="lText" halign="center" {text}><convert type="LumenGuide">Left</convert></widget>')
	neu(s, f'<widget source="global.CurrentTime" render="Label" position="{mx},{zy}" size="150,40" font="LTitle;24" foregroundColor="lText" backgroundColor="lPanel2" cornerRadius="12" halign="center" valign="center" zPosition="3"><convert type="LumenText">NEXT</convert></widget>')
	neu(s, f'<widget source="session.Event_Next" render="Label" position="{zx},{zy}" size="{100 if flach else 130},40" font="LNumber;32" foregroundColor="lDim" halign="left" {text}><convert type="EventTime">StartTime</convert><convert type="ClockToText">Default</convert></widget>')
	neu(s, f'<widget source="session.Event_Next" render="Label" position="{tx},{ty}" size="{tb},52" font="LText;40" foregroundColor="lText" halign="left" {text} scrollText="direction=left,startDelay=3000,stepDelay=12,stepSize=2,endDelay=3000,repeat=1"><convert type="EventName">Name</convert></widget>')
	if not flach:
		neu(s, f'<widget source="session.Event_Next" render="LumenPoster" art="fanart" position="{kx + kb - 232},{ky + 12}" size="216,106" radius="20" alphatest="blend" transparent="1" zPosition="3"><convert type="EventName">Name</convert></widget>')


SCHARF = ' scale="1"'


def fakten(s, karte=False, zeile=False):
	"""The technical facts of the adjustable infobar: picture, sound, encryption, network. "karte": the clock stands in its own card, so
	the row has the whole width behind the signal. "zeile": one row with large symbols, else four columns of two lines each."""
	dienst = "session.CurrentService"
	titel = [lage(e)[0] for e in s if e.get("source") == "session.Event_Now" and "Name" in wandler(e) and lage(e) and lage(e)[3] >= 70 and e.get("render") != "LumenPoster"]
	links = min(titel) if titel else 504  # the logo may stand in the bar, then the text begins beside it
	feld = lambda x, y, b, h, schrift, farbe, quelle, art, wie="left", z=3: neu(s, f'<widget source="{dienst}" render="Label" position="{x},{y}" size="{b},{h}" font="{schrift}" foregroundColor="{farbe}" halign="{wie}" backgroundColor="lBg" valign="center" noWrap="1" transparent="1" zPosition="{z}"><convert type="{quelle}">{art}</convert></widget>')
	schloss = lambda x, y, g, art: neu(s, f'<widget source="{dienst}" render="Pixmap" pixmaps="graphics/icons/{art}_locked.png,graphics/icons/{art}_free.png" position="{x},{y}" size="{g},{g}" alphatest="blend"{SCHARF if art == "j" else ""} zPosition="3"><convert type="LumenEcm">Icon1</convert></widget>')
	if zeile:
		y = 1292
		bild = lambda x, name: neu(s, f'<ePixmap pixmap="graphics/icons/j_{name}.png" position="{x},{y + 6}" size="48,48" alphatest="blend"{SCHARF} zPosition="3" />')
		wert = lambda x, b, quelle, art, farbe="lText", wie="left", z=3: feld(x, y + 8, b, 44, "LNumber;30", farbe, quelle, art, wie, z)
		# symbols of picture, sound, lock, network; widths of: format, codec, sound, system, time, provider; the address ends at "rechts"
		if karte:
			bi, to, sc, ne, rechts = 384, 906, 1262, 1704, 2460
			format_, codec, ton, system, zeit = 196, 236, 270, 256, 96
		elif links < 400:
			bi, to, sc, ne, rechts = 104, 626, 982, 1424, 2060
			format_, codec, ton, system, zeit = 196, 236, 270, 256, 96
		else:  # beside the logo there is no room for the codec
			bi, to, sc, ne, rechts = 500, 782, 1138, 1470, 2060
			format_, codec, ton, system, zeit = 196, 0, 270, 256, 0
		ip = 284 if karte else 256
		bild(bi, "video")
		wert(bi + 62, format_, "LumenEcm", "Lines")
		if codec:
			wert(bi + 262, codec, "LumenGuide", "VideoTech", "lDim")
		bild(to, "audio")
		wert(to + 62, ton, "LumenGuide", "Track")
		schloss(sc, y + 6, 48, "j")
		wert(sc + 62, system, "LumenEcm", "System")
		wert(sc + 62, system, "LumenEcm", "NoticeShort", z=4)  # beside an open lock no word is needed
		if zeit:
			wert(sc + 322, zeit, "LumenEcm", "Time", "lDim")
		bild(ne, "net")
		wert(ne + 62, rechts - ip - ne - 72, "LumenNetwork", "VPN")  # the provider and the place need room; they ran into the address before
		wert(rechts - ip, ip, "LumenNetwork", "IP", "lDim", "right")
		return
	erste, weite, y = (400, 519, 1286) if karte else (links, 495 if links < 400 else 396, 1276)
	b = weite - 84
	for i, name in enumerate(("video", "audio", "", "vpn")):
		x = erste + weite * i
		if i or karte:
			neu(s, f'<eLabel position="{x - 20},{y + 8}" size="2,56" backgroundColor="lLine" />')
		if name:
			neu(s, f'<ePixmap pixmap="graphics/icons/i_{name}.png" position="{x},{y + 16}" size="40,40" alphatest="blend" zPosition="3" />')
		else:
			schloss(x, y + 16, 40, "i")
	oben = lambda i, quelle, art, wie="left", ab=0, breit=0: feld(erste + weite * i + 56 + ab, y, breit or b, 30, "LText;24", "lDim", quelle, art, wie)
	unten = lambda i, quelle, art: feld(erste + weite * i + 56, y + 30, b, 40, "LNumber;30", "lText", quelle, art)
	oben(0, "LumenGuide", "VideoTech")
	unten(0, "LumenEcm", "VideoAll")
	oben(1, "LumenGuide", "AudioCount")
	unten(1, "LumenGuide", "Track")
	oben(2, "LumenEcm", "Reader", breit=b - 112)  # the server, with the time it took on the right
	oben(2, "LumenEcm", "Time", "right", b - 112, 112)
	unten(2, "LumenEcm", "System")
	# free channels: the open lock says it all. What else can stand here instead of the system is one line, on the height of the lock
	feld(erste + weite * 2 + 56, y + 16, b, 40, "LNumber;30", "lText", "LumenEcm", "NoticeShort")
	oben(3, "LumenNetwork", "VPN")
	unten(3, "LumenNetwork", "IP")


def poster_statt_logo(s):
	"""The adjustable infobar with the clock in the bar: the poster of the programme in the place of the logo."""
	weg(s, lambda e: e.get("render") in ("LumenPicon", "LumenNoPicon", "Picon") and lage(e) and lage(e)[0] < 440 and lage(e)[1] > 1000)
	neu(s, '<widget source="session.Event_Now" render="LumenPoster" position="170,1080" size="180,270" radius="16" alphatest="blend" transparent="1" zPosition="4"><convert type="EventName">Name</convert></widget>')


def infobar_j(s, wetter=True, bilder="backdrop", bewertung=True):
	"""The adjustable infobar with the clock in its own card, built from nothing: one card without a single dividing line. Logo on a light tile, the title, under it the channel
	with its number and its satellite, the progress with its knob. Below that the facts as pairs, each a small label pill and its
	value, the way "NEXT 14:30" is written: signal (a bar), picture, sound, access, network. Only space separates them. The
	backdrop of the programme lies behind the right half, fades to the left and runs out towards the bottom, so the facts stand on
	calm ground. Above the card, to the right: what follows as a picture card with the ring of minutes left, and the clock with date
	and weather. The idea of a row of reception facts under the programme and of a next card above the bar follows the skin
	Obsidian FHD / Flare by dali44g; the card without lines, the pill pairs and the fading picture are Lumen's own."""
	jetzt, danach, dienst, uhr = "session.Event_Now", "session.Event_Next", "session.CurrentService", "global.CurrentTime"
	zeichen = ("IsCrypted", "IsWidescreen", "IsMultichannel", "HasTeletext", "HasHBBTV")
	marken = sorted((e for e in s if lage(e) and any(z in wandler(e) for z in zeichen)), key=lambda e: lage(e)[0])
	weg(s, lambda e: True)
	text = 'backgroundColor="lBg" valign="center" noWrap="1" transparent="1" zPosition="3"'
	Y = 1012
	neu(s, f'<eLabel position="64,{Y}" size="2432,364" backgroundColor="lGlass" cornerRadius="30" borderWidth="2" borderColor="lLine" zPosition="-2" />')
	if bilder in ("backdrop", "both"):
		e = neu(s, BILD % (620, 58, 2496 - 1240, Y, 1240, 364, 30))
		e.set("fade", "170")
	if bilder in ("poster", "both"):  # the poster of the programme takes the place of the logo; the channel stands in the line under the title anyway
		neu(s, f'<widget source="{jetzt}" render="LumenPoster" position="171,{Y + 12}" size="168,252" radius="16" alphatest="blend" transparent="1" zPosition="4"><convert type="EventName">Name</convert></widget>')
	else:
		neu(s, f'<widget source="{dienst}" render="Picon" position="141,{Y + 53}" size="220,132" alphatest="blend" transparent="1" zPosition="4"><convert type="ServiceName">Reference</convert></widget>')
	# now: pill, times, badges
	neu(s, f'<widget source="{uhr}" render="Label" position="444,{Y + 32}" size="138,44" font="LTitle;26" foregroundColor="lInk" backgroundColor="lAccent" cornerRadius="12" halign="center" valign="center" zPosition="3"><convert type="LumenText">NOW</convert></widget>')
	_zeit(s, jetzt, 592, Y + 32, "lDim", 32)
	x = 880
	for e in marken:
		b = lage(e)[2]
		e.set("position", "%d,%d" % (x, Y + 32))
		if e.get("row"):
			e.set("row", "InfoBar:%d" % (Y + 32))
		s.append(e)
		x += b + 12
	_aufnahme(s, 2352, Y + 32)
	if bewertung:  # at the right end of the title, like in the other plan
		zeigen = '<convert type="ConditionalShowHide" />'
		for x, b, art, schrift, grund, farbe in ((2216, 120, "Rating", 26, "lAccent", "lInk"), (2348, 108, "Age", 24, "lPanel2", "lText")):
			neu(s, f'<widget source="{jetzt}" render="FixedLabel" text=" " position="{x},{Y + 98}" size="{b},44" font="LTitle;12" backgroundColor="{grund}" cornerRadius="12" zPosition="2"><convert type="LumenRating">{art}</convert>{zeigen}</widget>')
			neu(s, f'<widget source="{jetzt}" render="Label" position="{x},{Y + 98}" size="{b},44" font="LTitle;{schrift}" foregroundColor="{farbe}" backgroundColor="{grund}" halign="center" valign="center" noWrap="1" transparent="1" zPosition="3"><convert type="LumenRating">{art}</convert></widget>')
	# title, channel line with number and satellite
	neu(s, f'<widget source="{jetzt}" render="Label" position="444,{Y + 80}" size="1760,80" font="LTitle;58" foregroundColor="lText" halign="left" {text} scrollText="direction=left,startDelay=3000,stepDelay=12,stepSize=2,endDelay=3000,repeat=1"><convert type="EventName">Name</convert></widget>')
	neu(s, f'<widget source="{dienst}" render="Label" position="444,{Y + 166}" size="84,42" font="LTitle;26" foregroundColor="lInk" backgroundColor="lAccent" cornerRadius="12" halign="center" valign="center" noWrap="1" zPosition="3"><convert type="ServiceName">Number</convert></widget>')
	neu(s, f'<widget source="{dienst}" render="Label" position="546,{Y + 164}" size="1100,46" font="LText;34" foregroundColor="lDim" halign="left" {text}><convert type="LumenEcm">NameOrbit</convert></widget>')
	# progress, the minutes left at its end
	neu(s, f'<widget source="{jetzt}" render="Progress" position="444,{Y + 236}" size="1812,8" foregroundColor="lAccent" backgroundColor="lPanel2" cornerRadius="4" transparent="1" zPosition="2"><convert type="EventTime">Progress</convert></widget>')
	neu(s, f'<widget source="{jetzt}" render="LumenKnob" position="430,{Y + 226}" size="1840,28" alphatest="blend" transparent="1" zPosition="5"><convert type="EventTime">Progress</convert></widget>')
	neu(s, f'<widget source="{jetzt}" render="Label" position="2276,{Y + 218}" size="100,44" font="LNumber;32" foregroundColor="lText" halign="right" {text}><convert type="LumenGuide">Left</convert></widget>')
	neu(s, f'<eLabel text="min" position="2386,{Y + 218}" size="74,44" font="LText;28" foregroundColor="lDim" backgroundColor="lBg" halign="left" valign="center" transparent="1" zPosition="3" />')
	# the facts follow in fakten(), the signal stands before them
	F = Y + 280
	# the signal as a thin bar like the progress, as in the view "I"; a stream has no tuner, then its bit rate stands here
	zeigen = '<convert type="LumenEcm">Tuner</convert><convert type="ConditionalShowHide" />'
	neu(s, f'<widget source="{dienst}" render="FixedLabel" text="SNR" position="108,{F + 6}" size="90,34" font="LText;24" foregroundColor="lDim" halign="left" {text}>{zeigen}</widget>')
	neu(s, f'<widget source="session.FrontendStatus" render="Label" position="198,{F + 6}" size="142,34" font="LNumber;28" foregroundColor="lText" halign="right" {text}><convert type="FrontendInfo">SNRdB</convert><convert type="LumenSignal">Empty</convert></widget>')
	neu(s, f'<widget source="{dienst}" render="FixedLabel" text="" position="108,{F + 48}" size="232,8" font="LText;8" backgroundColor="#4a4d58" cornerRadius="4" zPosition="2">{zeigen}</widget>')
	neu(s, f'<widget source="session.FrontendStatus" render="Progress" position="108,{F + 48}" size="232,8" foregroundColor="lAccent" cornerRadius="4" transparent="1" zPosition="3"><convert type="FrontendInfo">SNR</convert><convert type="LumenSignal">Bar</convert></widget>')
	neu(s, f'<widget source="{dienst}" render="Label" position="108,{F + 8}" size="250,44" font="LNumber;30" foregroundColor="lText" halign="left" {text}><convert type="LumenEcm">Rate</convert></widget>')
	# above the card: what follows as a picture card, and the clock
	K, kh = Y - 132, 116
	stein = lambda x, b: neu(s, f'<eLabel position="{x},{K}" size="{b},{kh}" backgroundColor="lGlass" cornerRadius="30" borderWidth="2" borderColor="lLine" zPosition="-2" />')
	stein(1300, 780)
	neu(s, f'<widget source="{danach}" render="LumenPoster" art="fanart" side="0" dim="0" position="1314,{K + 14}" size="156,88" radius="18" alphatest="blend" transparent="1" zPosition="2"><convert type="EventName">Name</convert></widget>')
	neu(s, f'<widget source="{uhr}" render="Label" position="1492,{K + 14}" size="150,38" font="LTitle;24" foregroundColor="lText" backgroundColor="lPanel2" cornerRadius="12" halign="center" valign="center" zPosition="3"><convert type="LumenText">NEXT</convert></widget>')
	neu(s, f'<widget source="{danach}" render="Label" position="1658,{K + 14}" size="130,38" font="LNumber;30" foregroundColor="lDim" halign="left" {text}><convert type="EventTime">StartTime</convert><convert type="ClockToText">Default</convert></widget>')
	neu(s, f'<widget source="{danach}" render="Label" position="1492,{K + 58}" size="476,48" font="LText;36" foregroundColor="lText" halign="left" {text} scrollText="direction=left,startDelay=3000,stepDelay=12,stepSize=2,endDelay=3000,repeat=1"><convert type="EventName">Name</convert></widget>')
	neu(s, f'<widget source="{jetzt}" render="LumenRing" width="6" position="1988,{K + 20}" size="76,76" alphatest="blend" transparent="1" zPosition="2"><convert type="EventTime">Progress</convert></widget>')
	neu(s, f'<widget source="{jetzt}" render="Label" position="1988,{K + 20}" size="76,76" font="LTitle;22" foregroundColor="lText" halign="center" {text}><convert type="LumenGuide">Left</convert></widget>')
	stein(2096, 400)
	neu(s, f'<widget source="{uhr}" render="Label" position="2120,{K + 8}" size="216,66" font="LTitle;54" foregroundColor="lText" halign="left" {text}><convert type="ClockToText">Default</convert></widget>')
	neu(s, f'<widget source="{uhr}" render="Label" position="2122,{K + 72}" size="240,34" font="LText;26" foregroundColor="lDim" halign="left" {text}><convert type="ClockToText">Format:%a, %-d. %b</convert></widget>')
	if wetter:
		bilder_w = ",".join("graphics/icons/w44_%s.png" % n for n in ("sun", "moon", "partly", "clouds", "fog", "rain", "snow", "storm"))
		neu(s, f'<widget source="{uhr}" render="Pixmap" pixmaps="{bilder_w}" position="2424,{K + 16}" size="44,44" alphatest="blend" zPosition="3"><convert type="LumenWeather">Icon</convert></widget>')
		neu(s, f'<widget source="{uhr}" render="Label" position="2372,{K + 66}" size="100,40" font="LNumber;32" foregroundColor="lText" halign="right" {text}><convert type="LumenWeather">Temp</convert></widget>')


def marker(s):
	"""A round marker on every progress bar of a programme or a recording: it shows where the bar ends even on a bright image.
	Short bars in list rows and the signal bar stay plain."""
	for e in list(s):
		l = lage(e)
		if e.get("render") != "Progress" or not l or l[2] < 400 or l[3] > 10 or e.get("source") == "session.FrontendStatus":
			continue
		if any(f.get("render") == "LumenKnob" and f.get("position") == f"{l[0] - 14},{l[1] + l[3] // 2 - 14}" for f in s):
			continue  # the view has set its own marker on this bar
		k = ET.fromstring(f'<widget source="{e.get("source")}" render="LumenKnob" position="{l[0] - 14},{l[1] + l[3] // 2 - 14}" size="{l[2] + 28},28" alphatest="blend" transparent="1" zPosition="{int(e.get("zPosition") or 0) + 3}" />')
		for c in e.findall("convert"):
			k.append(ET.fromstring(ET.tostring(c, encoding="unicode")))
		s.insert(list(s).index(e) + 1, k)


def ohne_spur(s):
	"""The bar of the running programme without its track: only the part that has run is drawn, up to the marker. With half a
	programme gone the dark track read like a long groove in the card, most of all over a backdrop. The track is a label under
	the bar and, where the bar has a background colour, the bar itself draws one too."""
	for e in [e for e in s if e.get("render") == "Progress" and e.get("source") != "session.FrontendStatus" and lage(e) and lage(e)[3] <= 10]:
		ort = lage(e)
		weg(s, lambda f: f.tag == "eLabel" and lage(f) == ort)
		e.attrib.pop("backgroundColor", None)


def alle_marker(skin):
	if not pillow():  # the marker is drawn by Pillow
		return skin
	for name in re.findall(r'<screen name="([^"]+)"', skin):
		m = re.search(r'<screen name="%s"[ >].*?</screen>' % re.escape(name), skin, re.S)
		if m and 'render="Progress"' in m.group(0):
			skin = bearbeiten(skin, name, marker)
	return skin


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


# ---------- elements of the infobar: switched off or moved for every view at once ----------
# These run last (build.py, after extras.py has built the logo column), on the infobar as it will be shown.
def _nummer(s):
	"""The number widget of the logo column and what stands above it: (widget, its place, shift that centres the logo), or None."""
	nummern = [e for e in s if "Number" in wandler(e) and any(c.get("type") == "ServiceName" for c in e.iter("convert")) and lage(e)]
	if not nummern:
		return None
	n = lage(nummern[0])
	logos = [lage(e) for e in s if e.get("render") in ("LumenPicon", "LumenNoPicon", "Picon") and lage(e)]
	oben = [l for l in logos if l[1] + l[3] <= n[1] + 4 and l[0] < n[0] + n[2] and l[0] + l[2] > n[0]]
	if not oben:
		return None
	feld = (min(l[0] for l in oben), min(l[1] for l in oben), max(l[0] + l[2] for l in oben), max(l[1] + l[3] for l in oben))
	return nummern[0], n, feld, (n[1] + n[3] - feld[3]) // 2


def _logo_mittig(s, nummer, feld, schub):
	for e in s:
		l = lage(e)
		if e is not nummer and l and l[0] >= feld[0] - 30 and l[0] + l[2] <= feld[2] + 30 and l[1] >= feld[1] - 16 and l[1] + l[3] <= feld[3] + 16:
			e.set("position", "%d,%d" % (l[0], l[1] + schub))


def ohne_nummer(s):
	"""No channel number. The logo, its tile and the name that takes its place move down by half of what the number took."""
	fund = _nummer(s)
	if fund:
		nummer, _, feld, schub = fund
		s.remove(nummer)
		_logo_mittig(s, nummer, feld, schub)


def nummer_leiste(s):
	"""Trial: the number is the first entry of the bar with encryption, picture and network. A view without that bar keeps the pill."""
	fund = _nummer(s)
	alle = [(e, lage(e)) for e in s if lage(e)]
	netz = [l for e, l in alle if any(c.get("type") == "LumenNetwork" for c in e.iter("convert"))]
	if not fund or not netz or len({l[1] for l in netz}) != 1:
		return
	nummer, _, feld, schub = fund
	y = netz[0][1]
	leiste = sorted([(e, l) for e, l in alle if y - 24 <= l[1] <= y + 24 and l[3] <= 90 and l[2] < 1000], key=lambda x: x[1][0])
	if not leiste:
		return
	erste = leiste[0][1][0]
	grenze = min([l[0] for _, l in leiste if l[0] > erste + 300] or [erste + 370])  # where the second entry of the bar begins
	for e, l in leiste:
		if l[0] < grenze:  # the first entry makes room: it moves right and its text gets as much narrower
			e.set("position", "%d,%d" % (l[0] + 88, l[1]))
			if l[2] > 100:
				e.set("size", "%d,%d" % (l[2] - 88, l[3]))
	s.remove(nummer)
	_logo_mittig(s, nummer, feld, schub)
	nummer.set("position", "%d,%d" % (erste - 6, y + 6))
	nummer.set("size", "76,44")
	nummer.set("font", re.sub(r";\d+$", ";28", nummer.get("font", "LTitle;44")))
	nummer.set("cornerRadius", "13")
	nummer.set("zPosition", "4")
	s.append(nummer)


def nummer_ecke(s, art="card", logo="top", ecke="right"):
	"""The number of trials 1 and 2, drawn for the top right corner and then moved: "left" to the top left, "below" to the left right above the bar."""
	vorher = list(s)
	_nummer_ecke(s, art, logo, ecke)
	dazu = [e for e in s if e not in vorher and lage(e)]
	if ecke == "right" or not dazu:
		return
	links = min(lage(e)[0] for e in dazu)
	unten = max(lage(e)[1] + lage(e)[3] for e in dazu)
	leiste = min(lage(e)[1] for e in s if e.tag == "eLabel" and e.get("backgroundColor") == "lGlass" and lage(e) and lage(e)[2] > 2000 and lage(e)[1] > 900)
	for e in dazu:
		x, y = lage(e)[:2]
		e.set("position", "%d,%d" % (x - links + (64 if art == "card" else 72), y + (leiste - 14 - unten if ecke == "below" else 0)))


def _nummer_ecke(s, art, logo, ecke):
	"""Views I and J: the number stands in the top right corner of the screen, the small one goes. "card": in a card, with the logo
	of the channel ("top") or alone, then the logo stays in the bar ("bottom"); "line": large with a line in the accent colour below; "off": not at all."""
	nummern = [e for e in s if e.get("render") in ("Label", "LumenLabel", "LumenNumber") and "Number" in wandler(e) and any(c.get("type") == "ServiceName" for c in e.iter("convert")) and lage(e)]
	if not nummern:
		return
	nummer, n = nummern[0], lage(nummern[0])
	fund = _nummer(s)
	if fund and fund[0] is nummer and n[0] < 440 and n[3] > 50:  # below the logo: the logo takes the middle
		_logo_mittig(s, nummer, fund[2], fund[3])
	else:  # in a row of text: what follows moves up to the left edge of the pill
		reihe = [(e, lage(e)) for e in s if e is not nummer and lage(e) and n[0] + n[2] <= lage(e)[0] < n[0] + 700 and abs(lage(e)[1] + lage(e)[3] / 2 - n[1] - n[3] / 2) < 16]
		if reihe:
			schub = min(l[0] for _, l in reihe) - n[0]
			for e, l in reihe:
				e.set("position", "%d,%d" % (l[0] - schub, l[1]))
	s.remove(nummer)
	if art == "off":
		return
	feld = lambda lage_, schrift, farbe, mehr="", wo="right": neu(s, f'<widget source="session.CurrentService" render="LumenNumber" {lage_} font="LTitle;{schrift}" foregroundColor="{farbe}" halign="{wo}" valign="center" noWrap="1" transparent="1" zPosition="3" {mehr}><convert type="ServiceName">Number</convert></widget>')
	if art == "line":
		seite = "right" if ecke == "right" else "left"
		feld('position="1888,48" size="600,160"', 148, "lText", 'backgroundColor="#ff000000"', seite)
		neu(s, f'<widget source="session.CurrentService" render="LumenNumberLine" seite="{seite}" position="1888,214" size="600,8" font="LTitle;148" backgroundColor="lAccent" cornerRadius="4" zPosition="3"><convert type="ServiceName">Number</convert></widget>')
		return
	karte = lambda x, b: neu(s, f'<eLabel position="{x},56" size="{b},136" backgroundColor="lGlass" cornerRadius="30" borderWidth="2" borderColor="lLine" zPosition="1" />')
	ziffern = lambda x, b: feld(f'position="{x},76" size="{b},96"', 66, "lAccent", 'backgroundColor="lBg"', "center")
	if logo != "top":  # the logo stays in the bar: the card holds the number alone
		karte(2200, 296)
		ziffern(2224, 248)
		return
	karte(1960, 536)
	for render, groesse in (("LumenPicon", None), ("LumenNoPicon", 32)):
		vorbild = next((e for e in s if e.get("render") == render and e.get("source") == "session.CurrentService"), None)
		if vorbild is not None:
			oben = copy.deepcopy(vorbild)
			oben.set("position", "1990,74")
			oben.set("size", "204,100")
			oben.set("zPosition", "3")
			if groesse:
				oben.set("font", "LTitle;%d" % groesse)
			s.append(oben)
		elif render == "LumenPicon":  # the poster stands in the place of the logo
			neu(s, '<widget source="session.CurrentService" render="LumenPicon" position="1990,74" size="204,100" alphatest="blend" transparent="1" zPosition="3"><convert type="ServiceName">Reference</convert></widget>')
	neu(s, '<eLabel position="2222,88" size="2,72" backgroundColor="lLine" zPosition="2" />')
	ziffern(2236, 248)
	logo_unten_weg(s)


def logo_unten_weg(s):
	"""The logo stands in the card at the top: the one in the bar goes, and what stood beside it starts at the left edge.
	A poster in the place of the logo stays, then nothing moves."""
	if s.get("poster"):
		return
	logos = [e for e in s if e.get("render") in ("LumenPicon", "LumenNoPicon", "Picon") and lage(e) and lage(e)[0] < 440 and lage(e)[1] > 1000]
	if not logos:
		return
	for e in logos:
		s.remove(e)
	reihe = any(e.tag == "eLabel" and lage(e) and 440 <= lage(e)[0] <= 490 and lage(e)[2] <= 3 and lage(e)[1] > 1000 for e in s)  # view I: dividing line beside the logo
	weg(s, lambda e: e.tag == "eLabel" and lage(e) and 440 <= lage(e)[0] <= 490 and lage(e)[2] <= 3 and lage(e)[1] > 1000)
	alt, links = (504 if reihe else 444), 108
	for e in s:
		l = lage(e)
		if not l or l[1] < 1000 or not alt - 24 <= l[0] < 2100:
			continue
		if reihe and e.get("art") == "fanart":  # the backdrop of view I keeps its place and its cut
			continue
		x, y, b, h = l
		if y >= 1270:  # the last row: fakten() fills it afterwards, by the new left edge
			continue
		if b > 1000:
			x, b = links + x - alt, b + alt - links
		elif e.get("halign") != "right" and x < 1700:  # rating and age stand at the right end of the title and stay there
			x -= alt - links
		e.set("position", "%d,%d" % (x, y))
		e.set("size", "%d,%d" % (b, h))

def empfangsleiste(s, wo):
	"""The narrow bar with encryption, picture, sound and network: below the infobar instead of above it, or not at all.
	Only where it stands free above everything else; a view without such a bar stays as it is."""
	alle = [(e, lage(e)) for e in s if lage(e)]
	netz = [l for e, l in alle if any(c.get("type") == "LumenNetwork" for c in e.iter("convert"))]
	if not netz or len({l[1] for l in netz}) != 1:
		return
	y = netz[0][1]
	leiste = [(e, l) for e, l in alle if y - 24 <= l[1] <= y + 24 and l[3] <= 90]
	rest = [(e, l) for e, l in alle if not any(e is x for x, _ in leiste)]
	l_oben, l_unten = min(l[1] for _, l in leiste), max(l[1] + l[3] for _, l in leiste)
	if not rest or min(l[1] for _, l in rest) < l_unten:
		return
	if wo == "off":
		weg(s, lambda e: any(e is x for x, _ in leiste))
		return
	r_oben, r_unten = min(l[1] for _, l in rest), max(l[1] + l[3] for _, l in rest)
	for e, l in rest:
		e.set("position", "%d,%d" % (l[0], l[1] - (r_oben - l_oben)))
	for e, l in leiste:
		e.set("position", "%d,%d" % (l[0], l[1] + (r_unten - l_unten)))


def lange_nummer(s):
	"""The number pill is drawn by LumenNumber: a number of five digits and more gets a smaller font instead of being cut."""
	for e in s:
		if e.get("render") in ("Label", "LumenLabel") and "Number" in wandler(e) and any(c.get("type") == "ServiceName" for c in e.iter("convert")):
			e.set("render", "LumenNumber")


def ohne_epg(s):
	"""Views I and J on a channel without a guide: the name of the channel stands in the place of the title, and what only makes
	sense with a programme goes with it: the dash between the times, "min", and the card of the next programme."""
	zeigen = ET.fromstring('<convert type="ConditionalShowHide" />')

	def bedingt(e):
		e.tag = "widget"
		e.set("source", "session.Event_Now")
		e.set("render", "FixedLabel")
		e.set("text", e.get("text", ""))
		e.append(ET.fromstring('<convert type="LumenGuide">Event</convert>'))
		e.append(copy.deepcopy(zeigen))

	for e in list(s):
		l = lage(e)
		if not l:
			continue
		if e.tag == "eLabel" and (e.get("text") in ("–", "min") or (860 <= l[1] < 1000 and l[2] >= 700)):
			bedingt(e)
		elif "NEXT" in wandler(e) and e.get("source") == "global.CurrentTime":
			for c in list(e):
				e.remove(c)
			e.set("source", "session.Event_Now")
			e.append(ET.fromstring('<convert type="LumenGuide">Word:NEXT</convert>'))
			e.append(copy.deepcopy(zeigen))
		elif e.get("source") == "session.Event_Now" and e.get("render") in ("Label", "LumenLabel", "RunningText") and "Name" in wandler(e) and l[3] >= 60:
			for c in e.iter("convert"):
				if c.get("type") == "EventName":
					c.set("type", "LumenGuide")
					c.text = "Title"


def plan(wahl):
	"""The adjustable infobar has two plans, by the place of its clock: "I" with the clock in the bar, "J" with a card for it. Only in here they are two.
	The standard and the compact infobar with the backdrop switched on are the plans "D" and "F"."""
	if wahl.get("infobar") in ("A", "B") and wahl.get("artwork") in ("backdrop", "both"):
		return dict(wahl, infobar={"A": "D", "B": "F"}[wahl["infobar"]])
	return dict(wahl, infobar="J") if wahl.get("infobar") == "I" and wahl.get("clock") == "card" else wahl


def bewertung_am_rand(s):
	"""Without an age rating the star rating takes its place at the right end, instead of leaving a gap there."""
	import copy
	def art(e):
		return next((c for c in e.findall("convert") if c.get("type") == "LumenRating"), None)
	felder = [e for e in s.iter("widget") if art(e) is not None]
	rand = [int(e.get("position").split(",")[0]) + int(e.get("size").split(",")[0]) for e in felder if art(e).text.strip() == "Age"]
	if not rand:
		return
	for e in [e for e in felder if art(e).text.strip() == "Rating"]:
		allein = copy.deepcopy(e)
		art(e).text, art(allein).text = "RatingBeside", "RatingAlone"
		allein.set("position", "%d,%s" % (max(rand) - int(e.get("size").split(",")[0]), e.get("position").split(",")[1]))
		s.insert(list(s).index(e) + 1, allein)


def elemente(ordner, wahl):
	"""Last step on the finished infobar: the long channel number, and the switches of the list "Elements of the infobar"."""
	datei = ordner + "skin.xml"
	skin = open(datei, encoding="utf-8").read()
	neu = skin
	wahl = plan(wahl)
	if wahl.get("infobar") not in ("H", "J"):
		if wahl.get("ecmbar", "top") != "top":
			neu = bearbeiten(neu, "InfoBar", lambda s: empfangsleiste(s, wahl["ecmbar"]))
	for name in ("InfoBar", "SecondInfoBar"):
		neu = bearbeiten(neu, name, lange_nummer)
	platz = {"off": ohne_nummer, "bar": nummer_leiste}.get(wahl.get("number", "pill"))
	if platz and wahl.get("infobar") not in ("H", "I", "J"):
		neu = bearbeiten(neu, "InfoBar", platz)
	if wahl.get("infobar") in ("I", "J"):
		def ecke(s):
			poster = wahl["infobar"] == "I" and wahl.get("artwork") in ("poster", "both")
			if poster:
				s.set("poster", "1")
			nummer_ecke(s, wahl.get("number") if wahl.get("number") in ("line", "off") else "card", wahl.get("logo", "top"), wahl.get("corner", "right"))
			if poster:
				del s.attrib["poster"]
				poster_statt_logo(s)
			fakten(s, wahl["infobar"] == "J", wahl.get("facts") == "line")
		neu = bearbeiten(neu, "InfoBar", ecke)
		neu = bearbeiten(neu, "InfoBar", ohne_epg)
	neu = bearbeiten(neu, "InfoBar", bewertung_am_rand)
	if neu != skin:
		open(datei, "w", encoding="utf-8").write(neu)
	return int(neu != skin)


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
	stands on it, and to the bottom, where title and description stand. The card of the list and the small image go.
	The logo of the title stands above the written title."""
	weg(s, lambda e: e.tag == "eLabel" and e.get("position") == "64,144")
	bild = next((e for e in s if e.get("render") == "LumenPoster" and (lage(e) or (0,))[0] >= RECHTS), None)
	if bild is not None:  # the title as its logo above the written title, where the artwork has one
		neu(s, f'<widget source="{bild.get("source")}" render="LumenExtra" art="logo" position="1640,596" size="556,170" alphatest="blend" transparent="1" zPosition="3"><convert type="EventName">Name</convert></widget>')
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
	wahl = plan(wahl)
	skin = kleine_fenster(skin)
	skin = glas(skin, wahl.get("glass", "medium"))
	if not wahl.get("rating", True):
		skin = re.sub(r'\s*<widget [^>]*>\s*<convert type="LumenRating">.*?</widget>', "", skin, flags=re.S)
	if wahl.get("badges") == "pills":
		skin = plaketten(skin)
	if wahl["infobar"] in "DEF":  # trial views with the backdrop of the programme
		if wahl["infobar"] == "F":
			skin = bearbeiten(skin, "InfoBar", infobar_b)
		skin = bearbeiten(skin, "InfoBar", {"D": infobar_d, "E": infobar_e, "F": infobar_f}[wahl["infobar"]])
	elif wahl["infobar"] == "B":
		skin = bearbeiten(skin, "InfoBar", infobar_b)
	elif wahl["infobar"] == "C":
		skin = bearbeiten(skin, "InfoBar", infobar_c)
	if wahl["infobar"] == "I":
		skin = bearbeiten(skin, "InfoBar", lambda s: infobar_i(s, wahl.get("nextcard", "picture"), wahl.get("artwork") in ("backdrop", "both")))
	if wahl["infobar"] in ("H", "J"):  # built from nothing, so no step below reaches into them
		skin = bearbeiten(skin, "InfoBar", lambda s: infobar_h(s, wahl.get("weather", True)) if wahl["infobar"] == "H" else infobar_j(s, wahl.get("weather", True), wahl.get("artwork", "off"), wahl.get("rating", True)))
		if wahl["infobar"] == "J" and wahl.get("progress") in ("area", "both") and pillow():
			# trial 2 is laid out around its bar (times, minutes left), so the bar stays with either choice and the area comes on top
			skin = bearbeiten(skin, "InfoBar", fortschritt_flaeche)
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
	for name in ("InfoBar", "SecondInfoBar"):
		skin = bearbeiten(skin, name, ohne_spur)
	skin = alle_marker(skin)
	skin = laufschrift(skin)
	if wahl["infobar"] in "DEF":  # after laufschrift(): it gives every title a running text
		skin = bearbeiten(skin, "InfoBar", ohne_laufschrift)
	return reihen(skin)

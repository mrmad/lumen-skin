# Lumen: posters and scene images for a programme. Searches TMDB if there is a key in /etc/enigma2/lumen_tmdb.txt,
# otherwise TVmaze (no account, series only), and the ARD programme guide (loaded once per day: Das Erste, regional channels, arte, 3sat,
# KiKA, phoenix, ZDFneo, ZDFinfo). At most the programme title is sent. A found image is only used if the title matches,
# otherwise the receiver draws a title card in the colour of the genre. Skin attributes: art="fanart" (wide scene image), radius, fade (pixels
# over which the image fades out at the bottom), dim (percent) and files="1" (list of recordings: folders get no poster).
# Images are always shown from memory. With a hard disk or USB stick, found images are also stored there
# and survive a reboot. Only the search thread touches the drive, so a sleeping disk never blocks the interface.
# If the selection in the channel list rests, the same thread fetches the images of the channels next to it. A selected programme
# always comes first. What a search found, or did not find, is remembered, on the drive as well.
import json
import os
import re
from datetime import datetime
from html import unescape
from hashlib import md5
from shutil import copyfile
from threading import Thread
from time import sleep, time
from unicodedata import combining, normalize
from urllib.parse import quote
from urllib.request import Request, urlopen

try:
	from enigma import ePixmap, eServiceCenter, eTimer
	from Components.Renderer.Renderer import Renderer
	from Tools.LoadPixmap import LoadPixmap
	from Components.Converter.LumenText import language as sprache, t as _t
except ImportError:  # test on a computer
	ePixmap = eServiceCenter = eTimer = LoadPixmap = None
	Renderer = object

	def sprache():
		return "de"

	def _t(wort):
		return wort

SCHLUESSEL = "/etc/enigma2/lumen_tmdb.txt"
ORDNER = "/tmp/lumen-posters/"
SKINS = "/usr/share/enigma2/"
ARD = "https://programm-api.ard.de/program/api/program?day="
BILDER = "https://image.tmdb.org/t/p/"
SPRACHEN = ("de", "en", "it", "fr", "es", "ru", "ar", "da", "sv", "no", "nl")
KURZ = {"German": "de", "English": "en", "Italian": "it", "French": "fr", "Spanish": "es", "Danish": "da", "Swedish": "sv", "Norwegian": "no", "Dutch": "nl", "Russian": "ru", "Arabic": "ar"}
PLATZ = 24 * 1024 * 1024  # maximum size of all images in memory
ABLAGE = "/lumen-skin/images/"  # folder on the hard disk or USB stick
ABLAGE_PLATZ = 500 * 1024 * 1024  # maximum size of all images there
ABLAGE_FREI = 1024 * 1024 * 1024  # this much must stay free on the drive
ABLAGE_INTERN = "/home/root"  # the box's own flash, for boxes without a drive: smaller store, less free space asked
ABLAGE_PLATZ_INTERN = 100 * 1024 * 1024
ABLAGE_FREI_INTERN = 300 * 1024 * 1024
ABLAGE_TAGE = 60  # after that the search starts again
NOCHMAL = 600  # seconds until the next try after a network error
GEMERKT = "found.json"  # next to the images on the drive: search results
TREFFER_TAGE, FEHL_TAGE = 30, 3  # how long a search with and without result is remembered
NACHBARN = (1, -1, 2, -2, 3, -3, 4)  # channels around the selected one whose images are fetched in advance
ROH_PLATZ = 6 * 1024 * 1024  # downloaded images kept in memory, so that other sizes need no second download
# wunsch: widget -> job, voraus: jobs for the neighbours, nebenbei: target file of the neighbour being worked on
stand = {"wunsch": {}, "laeuft": False, "abgelegt": 0, "voraus": [], "nebenbei": "", "pause": 0, "geladen": False, "neu": False, "gesichert": 0}
programm = {}  # day -> [(start, title, title with subtitle, image)]
gemerkt = {}  # source|language|title -> [(poster, scene image), the same for series whose title starts like it, time]
roh = {}  # address -> downloaded image
ohne = {}  # target file -> time from which a new search is allowed
wertungen = {}  # simplified title -> rating out of 10 (TMDB or TVmaze), saved next to the search results
WERTUNGEN = "ratings.json"


class Vorrang(BaseException):
	"""Stops the work for a neighbour as soon as a selected programme is waiting. Not an Exception, so nobody catches it by accident."""


def abruf(adresse, kopf=None):
	if stand["nebenbei"] and any(w[4] != stand["nebenbei"] for w in list(stand["wunsch"].values())):
		raise Vorrang
	with urlopen(Request(adresse, headers={"User-Agent": "LumenSkin/1.0 (Enigma2)", **(kopf or {})}), timeout=8) as antwort:
		return antwort.read()


def bild_laden(adresse):
	if adresse.startswith("/"):  # picture that xtraEvent already saved
		with open(adresse, "rb") as datei:
			return datei.read()
	daten = roh.pop(adresse, None) or abruf(adresse)
	if len(daten) <= ROH_PLATZ // 4:
		roh[adresse] = daten  # the last one used is at the end
		while sum(len(d) for d in roh.values()) > ROH_PLATZ:
			del roh[next(iter(roh))]
	return daten


platte = {"zeit": 0, "wahl": "auto"}


def ablage_wahl():
	"""Where the user wants the poster store (Lumen settings): "auto", "off", "internal" or a mount point. Read again every minute."""
	if time() - platte["zeit"] > 60:
		platte["zeit"] = time()
		try:
			with open("/etc/enigma2/lumen.json", encoding="utf-8") as datei:
				wert = json.load(datei).get("posters", "auto")
			platte["wahl"] = wert if isinstance(wert, str) and (wert in ("auto", "off", "internal", "/data") or wert.startswith("/media/")) else "auto"
		except (OSError, ValueError):
			platte["wahl"] = "auto"
	return platte["wahl"]


def dreht(geraet):
	"""True for a drive with spinning platters. Asked from /sys, which does not wake the drive. Unknown counts as spinning."""
	name = os.path.basename(os.path.realpath(geraet)) if geraet.startswith("/dev/") else ""
	stamm = re.sub(r"p?\d+$", "", name) if re.match(r"(nvme|mmcblk)", name) else name.rstrip("0123456789")
	try:
		with open("/sys/block/%s/queue/rotational" % stamm) as datei:
			return datei.read().strip() != "0"
	except OSError:
		return not name.startswith(("mmcblk", "nvme"))


def laufwerk(pfad):
	"""Device and mount point a path lies on, from /proc/mounts (longest mount point that fits). Reads no drive."""
	bestes = ("", "")
	try:
		with open("/proc/mounts", encoding="utf-8") as datei:
			for zeile in datei:
				geraet, ort = zeile.split()[:2]
				ort = ort.replace("\\040", " ")
				if (pfad == ort or pfad.startswith(ort.rstrip("/") + "/")) and len(ort) > len(bestes[1]):
					bestes = (geraet, ort)
	except OSError:
		pass
	return bestes


def ablage():
	"""Image folder for the poster store. Automatic: the first writable drive below /media that does not spin (stick, card,
	SSD); looking at a spinning hard disk would wake it. The user can name a drive instead, or switch the store off."""
	wahl = ablage_wahl()
	if wahl == "off":
		return ""
	if wahl == "internal":
		platz = os.statvfs(ABLAGE_INTERN)
		return ABLAGE_INTERN + ABLAGE if platz.f_bavail * platz.f_frsize > ABLAGE_FREI_INTERN else ""
	orte = []
	with open("/proc/mounts", encoding="utf-8") as datei:
		for zeile in datei:
			geraet, ort, art, rechte = zeile.split()[:4]
			ort = ort.replace("\\040", " ")
			if geraet.startswith("/dev/") and (ort.startswith("/media/") or ort == "/data") and art not in ("iso9660", "udf", "squashfs") and "rw" in rechte.split(","):
				if ort == wahl or wahl == "auto" and not dreht(geraet):
					orte.append(ort)
	for ort in sorted(orte, key=lambda o: (o != "/media/hdd", not o.startswith("/media/usb"), o)):
		platz = os.statvfs(ort)
		if platz.f_bavail * platz.f_frsize > ABLAGE_FREI:
			return ort + ABLAGE
	return ""


def aus_ablage(ziel):
	try:
		ordner = ablage()
		datei = ordner + os.path.basename(ziel)
		if not ordner or not os.path.exists(datei) or os.path.getmtime(datei) < time() - ABLAGE_TAGE * 86400:
			return False
		os.makedirs(ORDNER, exist_ok=True)
		copyfile(datei, ziel + ".new")
		os.replace(ziel + ".new", ziel)
		return True
	except Exception as fehler:
		print(f"[LumenPoster] storage {type(fehler).__name__}")
		return False


def in_ablage(ziel):
	try:
		ordner = ablage()
		if not ordner:
			return
		os.makedirs(ordner, exist_ok=True)
		if stand["abgelegt"] % 50 == 0:  # do not read the whole folder for every image
			alte = sorted((os.path.getmtime(ordner + n), os.path.getsize(ordner + n), ordner + n) for n in os.listdir(ordner) if n.endswith((".png", ".new")))
			belegt = sum(a[1] for a in alte)
			while alte and (belegt > (ABLAGE_PLATZ_INTERN if ordner.startswith(ABLAGE_INTERN) else ABLAGE_PLATZ) or alte[0][0] < time() - ABLAGE_TAGE * 86400):
				belegt -= alte[0][1]
				os.remove(alte.pop(0)[2])
		stand["abgelegt"] += 1
		datei = ordner + os.path.basename(ziel)
		copyfile(ziel, datei + ".new")
		os.replace(datei + ".new", datei)
	except Exception as fehler:
		print(f"[LumenPoster] storage {type(fehler).__name__}")


def frisch(eintrag):
	return time() - eintrag[2] < 86400 * (TREFFER_TAGE if all(eintrag[0]) else FEHL_TAGE)


def gemerkt_laden():
	if stand["geladen"]:
		return
	try:
		ordner = ablage()
		if not ordner:
			return
		stand["geladen"] = True
		if os.path.exists(ordner + WERTUNGEN):
			with open(ordner + WERTUNGEN, encoding="utf-8") as datei:
				for name, wert in json.load(datei).items():
					wertungen.setdefault(name, wert)
		if os.path.exists(ordner + GEMERKT):
			with open(ordner + GEMERKT, encoding="utf-8") as datei:
				for name, (gleich, anfang, zeit) in json.load(datei).items():
					if name not in gemerkt and zeit <= time() + 86400 and frisch((gleich, anfang, zeit)):
						gemerkt[name] = (tuple(gleich), tuple(anfang), zeit)
	except Exception as fehler:
		print(f"[LumenPoster] storage {type(fehler).__name__}")


def gemerkt_sichern():
	if not stand["neu"] or abs(time() - stand["gesichert"]) < 60:
		return
	try:
		ordner = ablage()
		if not ordner:
			return
		stand["gesichert"] = time()
		for name in sorted(gemerkt, key=lambda n: gemerkt[n][2])[:-3000]:
			del gemerkt[name]
		os.makedirs(ordner, exist_ok=True)
		with open(ordner + GEMERKT + ".new", "w", encoding="utf-8") as datei:
			json.dump(gemerkt, datei, ensure_ascii=False)
		os.replace(ordner + GEMERKT + ".new", ordner + GEMERKT)
		with open(ordner + WERTUNGEN + ".new", "w", encoding="utf-8") as datei:
			json.dump(dict(list(wertungen.items())[-5000:]), datei)
		os.replace(ordner + WERTUNGEN + ".new", ordner + WERTUNGEN)
		stand["neu"] = False
	except Exception as fehler:
		print(f"[LumenPoster] storage {type(fehler).__name__}")


def wertung(titel):
	"""Rating of a programme out of 10, or None. Only what the poster search has already brought."""
	gemerkt_laden()
	for t in titel_varianten(titel or ""):
		if nur(t) in wertungen:
			return wertungen[nur(t)]
	return None


def vergessen():
	"""For the Lumen settings: searches without result count as never made, title cards in memory go.
	Found images stay. Returns how many searches were forgotten."""
	gemerkt_laden()
	weg = [name for name, eintrag in gemerkt.items() if not all(eintrag[0])]
	for name in weg:
		del gemerkt[name]
	ohne.clear()
	stand["pause"] = 0
	try:
		for name in os.listdir(ORDNER):
			os.remove(ORDNER + name)
	except OSError:
		pass
	stand["neu"], stand["gesichert"] = True, 0
	gemerkt_sichern()
	return len(weg)


def nachsehen_oder_suchen(t, k):
	name = f"{'tmdb' if k else 'tvmaze'}|{sprache()}|{t}"
	if name not in gemerkt or not frisch(gemerkt[name]):
		gleich, anfang = nachschlagen(t, k)
		gemerkt[name] = (tuple(x or "" for x in gleich), tuple(x or "" for x in anfang), time())
		stand["neu"] = True
	return gemerkt[name][:2]


def nur(text):
	text = "".join(z for z in normalize("NFKD", (text or "").lower()) if not combining(z))
	return re.sub(r"[\W_]+", "", re.sub(r"\b(und|and)\b", "", text))


def titel_varianten(titel):
	titel = re.sub(r"^\s*(live|neu|new|film|spielfilm|serie)\s*:\s*", "", unescape(titel), flags=re.I)
	titel = re.sub(r"\s*[(\[][^)\]]*[)\]]\s*", " ", titel)
	titel = re.sub(r"\s*[,:-]?\s*(folge|episode|teil|staffel|stagione|puntata|ep\.?|st\.?)\s*\d+.*$", "", titel, flags=re.I).strip()
	liste = [titel]
	for trenner, laenge in ((" - ", 4), (" – ", 4), (": ", 9), (". ", 9)):  # no short beginnings, they match the wrong show
		teil = titel.split(trenner)[0].strip()
		if len(nur(teil)) >= laenge and teil not in liste:
			liste.append(teil)
	ohne_zusatz = re.sub(r"\s+(am (sonntag|samstag|wochenende)|weekend|kids|spe[zc]ial|extra|xxl)$", "", titel, flags=re.I)
	for teil in (ohne_zusatz, "Tatort" if titel.startswith("Tatort") else titel, "Polizeiruf 110" if titel.startswith("Polizeiruf") else titel):
		if teil not in liste:
			liste.append(teil)
	return [t for t in liste if nur(t)]


def schluessel():
	try:
		with open(SCHLUESSEL, encoding="utf-8") as datei:
			return datei.read().strip()
	except OSError:
		return ""


def waehlen(treffer, alle=False):
	# treffer: (language, poster, scene image). The language of the receiver comes first, then the usual origin of programmes on local channels.
	# If a show of this name exists in the own language without an image, it stays at that: otherwise "Galileo" would get the poster of a Japanese series.
	eigene = sprache()
	for s in (eigene,) + tuple(x for x in SPRACHEN if x != eigene):
		gleiche = [x for x in treffer if x[0] == s]
		if gleiche:
			return tuple(next((x[nr] for x in gleiche if x[nr]), "") for nr in (1, 2))
	return tuple(next((x[nr] for x in treffer if alle and x[nr]), "") for nr in (1, 2))  # other languages only for long, unmistakable titles


def szene_tvmaze(nr):
	try:
		bilder = json.loads(abruf(f"https://api.tvmaze.com/shows/{int(nr)}/images"))
		return next((b["resolutions"]["original"]["url"] for b in bilder if b.get("type") == "background"), "")
	except Exception:
		return ""


def tmdb(t, k, land):
	adresse = "https://api.themoviedb.org/3/search/multi?language=" + land + "&query=" + quote(t)
	kopf = {"Authorization": "Bearer " + k} if len(k) > 40 else None
	liste = json.loads(abruf(adresse if kopf else adresse + "&api_key=" + quote(k), kopf)).get("results", [])
	liste = [x for x in liste if x.get("media_type") != "person"]

	def bilder(x):
		return x.get("original_language"), x.get("poster_path") and BILDER + "w500" + x["poster_path"], x.get("backdrop_path") and BILDER + "w1280" + x["backdrop_path"]
	namen = [(x, [nur(x.get(n)) for n in ("title", "name", "original_title", "original_name")]) for x in liste]
	gleich = [bilder(x) for x, n in namen if nur(t) in n]
	for x, n in namen:
		if nur(t) in n and (x.get("vote_count") or 0) >= 20 and x.get("vote_average"):
			wertungen.setdefault(nur(t), round(float(x["vote_average"]), 1))
			break
	# "Amici di Maria" is listed as "Amici di Maria De Filippi": a long title may also be the beginning of a series title
	anfang = [bilder(x) for x, n in namen if len(nur(t)) >= 12 and x.get("media_type") == "tv" and any(v.startswith(nur(t)) for v in n)]
	return liste, gleich, anfang


def nachschlagen(t, k):
	"""Images for exactly this title and, as second choice, for series whose title starts like it."""
	if not k:
		gleich = [x["show"] for x in json.loads(abruf("https://api.tvmaze.com/search/shows?q=" + quote(t))) if nur(x["show"].get("name")) == nur(t)]
		wert = next(((x.get("rating") or {}).get("average") for x in gleich if (x.get("rating") or {}).get("average")), None)
		if wert:
			wertungen.setdefault(nur(t), round(float(wert), 1))
		bild = waehlen([(KURZ.get(x.get("language")), (x.get("image") or {}).get("original"), x.get("id")) for x in gleich])
		return (bild[0], bild[1] and szene_tvmaze(bild[1])), ("", "")
	zweite = []
	# The title may be in the language of the channel. Hits without a matching name mean: look again in another language.
	for land in [sprache()] + [x for x in ("it", "en", "de", "fr", "es") if x != sprache()]:
		liste, gleich, anfang = tmdb(t, k, land)
		zweite = zweite or anfang
		if gleich or not liste:
			break
	return waehlen(gleich, len(nur(t)) >= 10), waehlen(zweite)


def ard(titel, beginn):
	"""ARD image: same start time and matching title, otherwise exactly the same title on the same day."""
	if not beginn:
		return ""
	tag = datetime.fromtimestamp(beginn - 19800).strftime("%Y-%m-%d")  # the programme day starts at 5:30 there
	if programm.get(tag) is None:
		if programm.get("pause " + tag, 0) > time():
			return ""
		try:
			daten = json.loads(abruf(ARD + tag))
			sendungen = []
			for x in (x for kanal in daten["channels"] for block in kanal["timeSlots"] for x in block):
				bild = ((x.get("images") or {}).get("aspect16x9") or {}).get("src")
				if bild:
					start = int(datetime.fromisoformat(x["broadcastedOn"]).timestamp())
					namen = nur(x.get("coreTitle") or x.get("title")), nur(x.get("title")), nur((x.get("coreTitle") or x.get("title") or "") + (x.get("coreSubline") or x.get("subline") or ""))
					sendungen.append((start, namen, re.sub(r"imwidth=\d+", "imwidth=1280", bild).replace("{width}", "1280")))
		except Exception as fehler:
			programm["pause " + tag] = time() + NOCHMAL
			print(f"[LumenPoster] guide {type(fehler).__name__}")
			return ""
		if len(programm) > 6:
			programm.clear()
		programm[tag] = sendungen
	gesucht = nur(titel_varianten(titel)[0]) if titel_varianten(titel) else ""
	zeitgleich = [x for x in programm[tag] if abs(x[0] - beginn) <= 600]
	for passt in (lambda n: gesucht in n, lambda n: any(min(len(gesucht), len(v)) >= 5 and (v in gesucht or gesucht in v) for v in n)):
		for x in zeitgleich:
			if passt(x[1]):
				return x[2]
	return next((x[2] for x in programm[tag] if gesucht in x[1][:2]), "")


STANDBILD_DECKUNG = 150  # of 255: how solid the blurred lower part of a poster made from a wide image is
XTRA_ORDNER = {"poster": 0, "backdrop": 1}
xtra = {"zeit": 0, "bilder": ({}, {})}


def xtra_bilder():
	"""Pictures xtraEvent has saved, by simplified title: (posters, backdrops). Read again every ten minutes."""
	if time() - xtra["zeit"] < 600:
		return xtra["bilder"]
	xtra["zeit"] = time()
	ort = "/media/hdd/"
	try:
		with open("/etc/enigma2/settings", encoding="utf-8", errors="replace") as datei:
			for zeile in datei:
				if zeile.startswith("config.plugins.xtraEvent.loc="):
					ort = zeile.split("=", 1)[1].strip()
	except OSError:
		pass
	bilder = ({}, {})
	geraet, punkt = laufwerk(ort.rstrip("/") or "/")
	if geraet.startswith("/dev/") and dreht(geraet) and ablage_wahl() != punkt:
		xtra["bilder"] = bilder  # on a spinning disk: reading the folder would wake it
		return bilder
	for wurzel in (ort.rstrip("/") + "/xtraEvent/", ort.rstrip("/") + "/"):
		for ordner, nr in XTRA_ORDNER.items():
			try:
				for name in os.listdir(wurzel + ordner):
					if name.lower().endswith((".jpg", ".jpeg", ".png")):
						bilder[nr].setdefault(nur(name.rsplit(".", 1)[0]), wurzel + ordner + "/" + name)
			except OSError:
				continue
	xtra["bilder"] = bilder
	return bilder


def aus_xtra(titel):
	posters, szenen = xtra_bilder()
	poster = szene = ""
	for t in titel_varianten(titel):
		poster, szene = poster or posters.get(nur(t), ""), szene or szenen.get(nur(t), "")
	return poster, szene


def suchen(titel, beginn=0):
	k, fehler = schluessel(), None
	sender = ard(titel, beginn)
	vorhanden = aus_xtra(titel)
	poster, szene, zweite = vorhanden[0], sender or vorhanden[1], []
	for nr, t in enumerate(titel_varianten(titel)):
		if poster and szene:
			break
		try:
			gleich, anfang = nachsehen_oder_suchen(t, k)
		except Exception as e:
			fehler = e
			continue
		zweite.append(anfang)
		poster, szene = poster or gleich[0], szene or gleich[1]
		if nr == 0:  # the image of this very broadcast comes before the image of the series
			poster = poster or sender
	for anfang in zweite:
		poster, szene = poster or anfang[0], szene or anfang[1]
	poster, szene = poster or szene, szene or poster
	if not poster and fehler:
		raise fehler  # network error: try again later
	return poster, szene


SPARTEN = (  # name, words in the title, sky top and bottom, hills, light
	("News", r"nachricht|tagesschau|tagesthemen|heute\b|aktuell|news(?!ome)|journal|wetter|meteo|telegiornal|\btg\s?\d|\btg[a-z]?\b|notizi|\bpresse|politi|новост", ((16, 32, 72), (70, 128, 190)), (28, 54, 96), (150, 190, 230)),
	("Sport", r"\bsport(?!ell)|sport\b|fu(ß|ss)ball|football|bundesliga|weltcup|world cup|champions|calcio|\bserie a\b|\bsci\b|\bski\b|\bski(spr|renn|flie)|biathlon|handball|hockey|\b(nhl|nfl|nba|mlb|ufc|wwe|dfb|uefa|fifa)\b|tennis|formel 1|formula 1|\bf1\b|motogp|basket|(?<!t)rennen|\bolymp|\bcoppa|\bboxen\b|спорт", ((10, 48, 44), (92, 176, 122)), (16, 70, 62), (226, 240, 160)),
	("Kids", r"\bkinder|zeichentrick|cartoon|cartoni|märchen|bambini|animation|\bkids|мульт", ((58, 44, 120), (250, 150, 150)), (96, 66, 150), (255, 220, 130)),
	("Music", r"musik|konzert|\blieder|\bmusica|\bmusic\b|\bcharts|\boper\b|\bsongs?\b|\bconcert|музык", ((58, 16, 74), (222, 84, 140)), (92, 30, 98), (255, 170, 190)),
	("Cooking", r"\bkoch|koch(en|t)?\b|küche|\bcucina|\bkitchen|rezept(?!frei)|\bbaked?\b|\bbaking|\bback(en|t|stube|huhn)\b|bäcker|chef\b|\bricett", ((74, 32, 20), (238, 140, 70)), (112, 48, 30), (255, 210, 140)),
	("Documentary", r"doku|reportage|\bnatur|\btier(e|en|isch\w*|welt|park|heim|reich|arzt\w*|ärzt\w*)?\b|\bwissen|\bterra\b|\bgeschichte\b|documentar|\breise|reisen?\b(?<!preise)(?<!kreise)(?<!preisen)(?<!kreisen)(?<!silbereisen)|\bplanet|abenteuer|univers(e|um|o)|документ", ((18, 40, 66), (124, 170, 184)), (38, 78, 92), (240, 190, 120)),
	("Series", r"serie\b(?! a\b)|\bfolge \d|\bstaffel|\bepisode|\bsoap\b|sitcom|\bs\d+\s?e\d+|сериал", ((44, 26, 84), (214, 110, 110)), (74, 44, 98), (255, 190, 130)),
	("Film", r"film|\bmovie|thriller|\bdrama\b|\bkrimi\b|komödie|commedia|\bwestern\b|фильм", ((30, 22, 54), (190, 92, 70)), (60, 34, 62), (255, 180, 110)),
	("Show", r"show|\bquiz|\btalk|\bcasting|hochzeit|reality|magazin|\bgewinn", ((70, 24, 62), (244, 130, 92)), (104, 42, 78), (255, 206, 140)),
	("", r"", ((28, 30, 52), (170, 110, 90)), (48, 46, 72), (255, 190, 130)),
)


# In the description only real genre names count. "Heute", "Preise" or "kontaktiert" in the story say nothing about the programme.
GATTUNG = {
	"News": r"\bnachrichten(sendung|magazin)?\b|\btelegiornale\b|\bnotiziario\b|\bnewscast\b|\bwetterbericht|^\s*notizie\b|\blatest news\b|новости",
	"Sport": r"\bsport(magazin|sendung|übertragung|show|talk)?\b|\b(motor|winter|rad)sport\b|\bfu(ß|ss)ball(-|\b)|\b(eishockey|handball|basketball|biathlon|skispringen|calcio)\b",
	"Kids": r"\bzeichentrick|\bcartoni animati\b|\bcartoon\b|\banimations?(film|serie|-)|\banimation\b|\btrickfilm|\bkinder(film|serie|magazin|sendung|programm)|\bmärchen(film)?\b|\bper bambini\b|мульт",
	"Music": r"\b(live|wunsch|weihnachts)?konzert\b|\bconcert\b|\bmusik(sendung|show|magazin|video)|\bmusical\b|\bmusicale\b",
	"Cooking": r"\bkoch(show|sendung|magazin|doku)|\bkochen\b|\brezepte?\b|\bricette\b|\bcooking\b",
	"Documentary": r"\b\w*doku(mentation|mentarfilm|mentarreihe|tainment|soap|reihe|serie)?\b|\bdokument|\bdocumentar|\b\w*reportage\b|\b(wissens|wissenschafts|natur|tier|reise)(magazin|film|sendung)|документ",
	"Series": r"\b\w*serie\b(?! a\b)|\b\w*sitcom\b|\bsoap\b|\btelenovela\b|\btelefilm\b|\bcomedy,|\b(drama|crime|comedy|tv|television) series\b|\bs\d+\s?(e|ep)\s?\d+|\b(folge|staffel|episode) \d|сериал",
	"Film": r"\b\w*film\b(?! (von|di|by)\b)|\bmovie\b|\b\w*thriller\b|\b\w*komödie\b|\b\w*drama\b|\bcommedia\b|\bdrammatico\b|\bwestern\b|\bkrimi\b|фильм",
	"Show": r"\b\w*show\b|\b\w*quiz\b|\btalksendung|\breality\b|\binfotainment\b|\bintrattenimento\b",
}


def schrift(groesse, text):
	from PIL import ImageFont
	for datei in ("Lumen/fonts/sora.ttf", "MetrixHD/fonts/setrixHD.ttf"):
		if datei.startswith("L") and re.search(r"[\u0400-\u06ff]", text):
			continue
		try:
			return ImageFont.truetype(SKINS + datei, groesse)
		except OSError:
			pass
	return None


def beschriften(bild, titel, name):
	from PIL import ImageDraw
	breite, hoehe = bild.size
	stift = ImageDraw.Draw(bild)
	if re.search(r"[\u0600-\u06ff]", titel):  # the image library of the receiver cannot join Arabic letters
		return
	rand, groesse = breite // 11, breite // 8
	while True:
		art = schrift(groesse, titel)
		if not art:
			return
		zeilen = [""]
		for wort in titel.split():
			neu = (zeilen[-1] + " " + wort).strip()
			if stift.textlength(neu, font=art) <= breite - 2 * rand:
				zeilen[-1] = neu
			else:
				zeilen.append(wort)
		zeilen = [z for z in zeilen if z]
		if groesse <= breite // 18 or (len(zeilen) <= 5 and all(stift.textlength(z, font=art) <= breite - 2 * rand for z in zeilen)):
			break
		groesse -= 2
	hoch = int(groesse * 1.22)
	unten = hoehe - rand - (int(breite * 0.1) if name else 0)
	for nr, zeile in enumerate(zeilen[-6:] if len(zeilen) > 6 else zeilen):
		stift.text((rand, unten - hoch * (min(len(zeilen), 6) - nr)), zeile, font=art, fill=(251, 243, 230))
	if name:
		stift.text((rand, hoehe - rand - int(breite * 0.06)), _t(name), font=schrift(breite // 17, _t(name)), fill=(255, 181, 107))


def sparte(titel, text):
	for s in SPARTEN:
		if s[1] and re.search(s[1], titel, re.I):
			return s
	# the genre is usually given right at the start, so the first one named wins ("Doku-Serie", "Krimi-Show")
	funde = [(f.start(), nr) for nr, s in enumerate(SPARTEN) if s[0] for f in [re.search(GATTUNG[s[0]], text, re.I)] if f]
	return SPARTEN[min(funde)[1]] if funde else SPARTEN[-1]


def platzhalter(titel, text, masse):
	"""Bundled image of the genre while the search is running or if python3-pillow is missing."""
	return f"{SKINS}Lumen/graphics/placeholders/{masse[0]}x{masse[1]}-{SPARTEN.index(sparte(titel, text))}.png"


def karte(titel, text, breite, hoehe, mit_titel):
	"""Title card if there is no image: a landscape in the colour of the genre, different for every title."""
	from math import sin
	from random import Random
	from PIL import Image, ImageChops, ImageDraw, ImageFilter
	name, _, himmel, berg, licht = sparte(titel, text)
	zufall = Random(titel)
	b, h = breite // 2, hoehe // 2
	saeule = Image.new("RGB", (1, h))
	saeule.putdata([tuple(int(o + (u - o) * y / h) for o, u in zip(*himmel)) for y in range(h)])
	bild = saeule.resize((b, h))
	x, y, r = int(b * zufall.uniform(0.55, 0.85)), int(h * zufall.uniform(0.2, 0.36)), min(b, h) // 3
	schein = Image.new("RGB", (b // 4, h // 4))
	ImageDraw.Draw(schein).ellipse([(v - w) // 4 for v, w in ((x, r), (y, r), (x, -r), (y, -r))], fill=tuple(v * 2 // 3 for v in licht))
	bild = ImageChops.screen(bild, schein.filter(ImageFilter.GaussianBlur(r // 8)).resize((b, h), Image.BICUBIC)).resize((breite, hoehe), Image.BICUBIC)
	stift = ImageDraw.Draw(bild)
	x, y, r = x * 2, y * 2, r // 2
	stift.ellipse((x - r, y - r, x + r, y + r), fill=tuple((v + 255) // 2 for v in licht))
	for lage in range(4):
		wellen = [(zufall.uniform(0, 6), (1.5 + i * 2.1) * breite / max(breite, hoehe) * 1.6, hoehe * 0.07 / (i + 1)) for i in range(4)]
		kamm = [(s, hoehe * (0.5 + lage * 0.12) - sum(g * sin(s / breite * w + p) for p, w, g in wellen)) for s in range(0, breite + 8, 8)]
		stift.polygon(kamm + [(breite, hoehe), (0, hoehe)], fill=tuple(int(v * (1 - lage * 0.22)) for v in berg))
	if mit_titel:
		beschriften(bild, titel, name)
	return bild


def standbild(daten, titel, breite, hoehe):
	"""Turns a wide image into a poster: image in full width, the same one blurred behind it, the title below.
	The blurred part is a little see-through, so the glass panel behind the poster shows."""
	from io import BytesIO
	from PIL import Image, ImageChops, ImageEnhance, ImageFilter, ImageOps
	quelle = Image.open(BytesIO(daten)).convert("RGB")
	if quelle.width <= quelle.height * 1.1:
		return quelle
	bild = ImageOps.fit(quelle, (breite // 8, hoehe // 8), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)).resize((breite, hoehe), Image.BICUBIC)
	bild = ImageEnhance.Brightness(bild).enhance(0.42)
	hoch = breite * 3 // 5  # almost the whole image, so that lettering is not cut off
	oben = ImageOps.fit(quelle, (breite, hoch), Image.LANCZOS)
	saeule = Image.new("L", (1, hoch))
	saeule.putdata([255 if y < hoch * 3 // 4 else int(255 * (hoch - 1 - y) / (hoch / 4)) for y in range(hoch)])
	bild.paste(oben, (0, 0), saeule.resize((breite, hoch)))
	ohne = bild.copy()
	beschriften(bild, titel, "")
	schrift = ImageChops.difference(bild, ohne).convert("L").point(lambda p: 255 if p > 20 else 0)  # the title stays solid
	durch = Image.new("L", (1, hoehe))
	durch.putdata([255 if y < hoch * 3 // 4 else max(STANDBILD_DECKUNG, 255 - int((255 - STANDBILD_DECKUNG) * (y - hoch * 3 // 4) / (hoch / 4))) for y in range(hoehe)])
	bild.putalpha(ImageChops.lighter(durch.resize((breite, hoehe)), schrift))
	return bild


def ablegen(daten, ziel, breite, hoehe, radius, verlauf=0, dunkel=0):
	from io import BytesIO
	from PIL import Image, ImageChops, ImageDraw, ImageOps
	bild = ImageOps.fit((Image.open(BytesIO(daten)).convert("RGB") if isinstance(daten, bytes) else daten), (breite, hoehe), Image.LANCZOS, centering=(0.5, 0.3))  # faces tend to be in the upper part
	maske = Image.new("L", (breite * 4, hoehe * 4), 0)
	ImageDraw.Draw(maske).rounded_rectangle((0, 0, breite * 4 - 1, hoehe * 4 - 1), radius * 4, fill=255)
	maske = maske.resize((breite, hoehe), Image.LANCZOS)
	if bild.mode == "RGBA":  # a poster made from a wide image brings its own see-through part
		maske = ImageChops.multiply(maske, bild.getchannel("A"))
		bild = bild.convert("RGB")
	if verlauf or dunkel:
		hell = 255 * (100 - dunkel) // 100
		saeule = Image.new("L", (1, hoehe))
		saeule.putdata([hell if y < hoehe - verlauf else int(hell * ((hoehe - 1 - y) / verlauf) ** 1.4) for y in range(hoehe)])
		maske = ImageChops.multiply(maske, saeule.resize((breite, hoehe)))
	bild.putalpha(maske)
	os.makedirs(ORDNER, exist_ok=True)
	alte = sorted((ORDNER + n for n in os.listdir(ORDNER) if n.endswith(".png")), key=os.path.getmtime)
	belegt = sum(os.path.getsize(n) for n in alte)
	while alte and belegt > PLATZ:
		belegt -= os.path.getsize(alte[0])
		os.remove(alte.pop(0))
	bild.save(ziel + ".new", "PNG", compress_level=1)
	os.replace(ziel + ".new", ziel)


def erledigen(auftrag):
	titel, text, beginn, nr, ziel, masse = auftrag
	if os.path.exists(ziel) or aus_ablage(ziel):
		return
	adresse = suchen(titel, beginn)[nr]
	bild = bild_laden(adresse) if adresse else karte(titel, text, masse[0], masse[1], nr == 0)
	if adresse and masse[1] > masse[0]:
		bild = standbild(bild, titel, masse[0], masse[1])
	ablegen(bild, ziel, *masse)
	if adresse and "ard.de" not in adresse and not adresse.startswith("/"):  # ARD images belong to exactly one broadcast, xtraEvent keeps its own
		in_ablage(ziel)


def nachbar():
	"""One image in advance. Errors leave no trace: if the programme is selected later, it is searched as usual."""
	try:
		auftrag = stand["voraus"].pop(0)
	except IndexError:  # the list has just been emptied
		return
	if stand["pause"] > time() or ohne.get(auftrag[4], 0) > time() or os.path.exists(auftrag[4]):
		return
	stand["nebenbei"] = auftrag[4]
	try:
		erledigen(auftrag)
		for _ in range(3 if schluessel() else 15):  # TVmaze allows only 20 requests in 10 seconds
			if stand["wunsch"]:
				break
			sleep(0.1)
	except Vorrang:
		pass
	except Exception as fehler:
		stand["pause"] = time() + 60
		print(f"[LumenPoster] ahead {type(fehler).__name__}")
	finally:
		stand["nebenbei"] = ""


def arbeiten():
	# One thread for everything: while scrolling fast only the last selected programme per widget counts
	try:
		gemerkt_laden()
		while stand["wunsch"] or stand["voraus"]:
			if not stand["wunsch"]:
				nachbar()
				continue
			sleep(0.4)
			for feld, auftrag in list(stand["wunsch"].items()):
				if stand["wunsch"].get(feld) is not auftrag:
					continue
				titel, text, _, nr, ziel, masse = auftrag
				try:
					erledigen(auftrag)
				except Exception as fehler:
					ohne[ziel] = time() + NOCHMAL
					print(f"[LumenPoster] {type(fehler).__name__}")  # without the address, it would contain the key
					try:  # without network the title card remains
						ablegen(karte(titel, text, masse[0], masse[1], nr == 0), ziel[:-4] + "-card.png", *masse)
					except Exception:
						pass
				if stand["wunsch"].get(feld) is auftrag:
					stand["wunsch"].pop(feld, None)
		gemerkt_sichern()
	finally:
		stand["laeuft"] = False


def anstossen():
	if (stand["wunsch"] or stand["voraus"]) and not stand["laeuft"]:
		stand["laeuft"] = True
		Thread(target=arbeiten, daemon=True).start()


def zielname(titel, art, masse):
	return f"{ORDNER}{md5(titel.encode()).hexdigest()}-{art}2-{'x'.join(map(str, masse))}.png" if titel else ""


def beschreibung(ereignis):
	return f"{ereignis.getShortDescription()} {ereignis.getExtendedDescription()[:300]}"


FILME = (".ts", ".mkv", ".mp4", ".avi", ".m2ts", ".mts", ".mpg", ".mpeg", ".mov", ".m4v", ".wmv", ".flv", ".webm", ".vob", ".iso", ".trp", ".stream", ".divx")


class LumenPoster(Renderer):
	GUI_WIDGET = ePixmap

	def __init__(self):
		Renderer.__init__(self)
		self.ziel, self.breite, self.hoehe, self.ersatz, self.warten = "", 0, 0, "", 0
		self.wahl = {"radius": "24", "art": "poster", "fade": "0", "dim": "0", "files": "0"}
		self.uhr = eTimer()
		self.uhr.callback.append(self.nachsehen)
		self.ruhe = eTimer()
		self.ruhe.callback.append(self.vorausladen)

	def applySkin(self, desktop, parent):
		rest = []
		for name, wert in self.skinAttributes:
			if name in self.wahl:
				self.wahl[name] = wert
			else:
				if name == "size":
					self.breite, self.hoehe = (int(z) for z in wert.split(","))
				rest.append((name, wert))
		self.skinAttributes = rest
		fertig = Renderer.applySkin(self, desktop, parent)
		self.changed((self.CHANGED_DEFAULT,))
		return fertig

	def changed(self, what):
		if not self.instance or not self.breite:
			return
		titel = "" if what[0] == self.CHANGED_CLEAR else (getattr(self.source, "text", "") or "").strip()
		if titel and self.wahl["files"] == "1" and not self.datei():
			titel = ""  # a folder in a list of recordings has no poster
		masse = self.masse()
		ziel = zielname(titel, self.wahl["art"], masse)
		self.umgebung()
		if ziel and ziel == self.ziel:
			return
		self.uhr.stop()
		self.ziel = ziel
		if ziel and os.path.exists(ziel):
			self.zeigen(ziel)
			return
		self.ohne_bild()
		if ziel and ohne.get(ziel, 0) < time():
			text, beginn = self.sendung()
			self.ersatz, self.warten = platzhalter(titel, text, masse), 0
			stand["wunsch"][id(self)] = (titel, text, beginn, 1 if self.wahl["art"] == "fanart" else 0, ziel, masse)
			anstossen()
			self.uhr.start(300)
		elif ziel:
			fertig = ziel[:-4] + "-card.png"
			self.zeigen(fertig if os.path.exists(fertig) else platzhalter(titel, self.sendung()[0], masse))

	def datei(self):
		"""files="1": is the marked entry a recording? Judged by its name only, the drive may be asleep."""
		try:
			quelle = self.source  # the renderer hangs on a converter, the service is one step further back
			while quelle is not None and not hasattr(quelle, "service"):
				quelle = getattr(quelle, "source", None)
			pfad = quelle.service.getPath().lower()
		except Exception:
			return True
		return pfad.endswith(FILME)

	def masse(self):
		return self.breite, self.hoehe, int(self.wahl["radius"]), int(self.wahl["fade"]), int(self.wahl["dim"])

	def umgebung(self):
		"""Starts the wait for a resting selection. What was planned around the previous one is dropped."""
		if self.kanalliste():
			stand["voraus"] = []
			self.ruhe.start(800, True)

	def kanalliste(self):
		"""The channel list if this widget belongs to it, otherwise None."""
		try:
			from Screens.ChannelSelection import ChannelSelection
			quelle = self.source
			while getattr(quelle, "source", None):
				quelle = quelle.source
			schirm = ChannelSelection.instance
			return schirm if schirm and schirm["ServiceEvent"] is quelle else None
		except Exception:
			return None

	def vorausladen(self):
		try:
			schirm = self.kanalliste()
			if not schirm or not schirm.shown or not self.instance:
				return
			liste, stelle = schirm.servicelist.getList(), schirm.servicelist.getCurrentIndex()
			masse, nr, plan = self.masse(), 1 if self.wahl["art"] == "fanart" else 0, []
			for schritt in NACHBARN:
				if not 0 <= stelle + schritt < len(liste):
					continue
				sender = liste[stelle + schritt]
				info = None if sender.flags & 65 else eServiceCenter.getInstance().info(sender)  # 65: folder or marker
				ereignis = info and info.getEvent(sender)
				titel = ((ereignis and ereignis.getEventName()) or "").strip()
				ziel = zielname(titel, self.wahl["art"], masse)
				if ziel and not os.path.exists(ziel) and all(ziel != p[4] for p in plan):
					plan.append((titel, beschreibung(ereignis), ereignis.getBeginTime(), nr, ziel, masse))
			stand["voraus"] = plan
			anstossen()
		except Exception as fehler:
			print(f"[LumenPoster] neighbours {type(fehler).__name__}")

	def onShow(self):
		Renderer.onShow(self)
		self.umgebung()

	def onHide(self):
		Renderer.onHide(self)
		self.ruhe.stop()
		if self.kanalliste():
			stand["voraus"] = []

	def nachsehen(self):
		if os.path.exists(self.ziel):
			self.uhr.stop()
			self.zeigen(self.ziel)
		elif ohne.get(self.ziel, 0) > time():
			self.uhr.stop()
			if os.path.exists(self.ziel[:-4] + "-card.png"):
				self.zeigen(self.ziel[:-4] + "-card.png")
			else:
				self.zeigen(self.ersatz)
		else:
			self.warten += 1
			if self.warten == 3:  # only after almost a second, so that nothing flickers on fast hits
				self.zeigen(self.ersatz)
			anstossen()  # in case the search finished at this very moment

	def sendung(self):
		ereignis = getattr(getattr(self.source, "source", None), "event", None)
		if not ereignis:
			return "", 0
		return beschreibung(ereignis), ereignis.getBeginTime()

	def ohne_bild(self):
		self.instance.hide()

	def zeigen(self, datei):
		bild = os.path.exists(datei) and LoadPixmap(datei)
		if bild and self.instance:
			self.instance.setPixmap(bild)
			self.instance.show()

	def preWidgetRemove(self, instance):
		self.uhr.stop()
		self.ruhe.stop()
		stand["wunsch"].pop(id(self), None)
		self.ziel = ""

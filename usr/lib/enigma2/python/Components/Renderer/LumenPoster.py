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
SCHLUESSEL_TVDB = "/etc/enigma2/lumen_tvdb.txt"
SCHLUESSEL_FANART = "/etc/enigma2/lumen_fanart.txt"  # optional: fanart.tv has textless backdrops and posters in more languages
FANART = "https://webservice.fanart.tv/v3/"
ORDNER = "/tmp/lumen-posters/"
SKINS = "/usr/share/enigma2/"
ARD = "https://programm-api.ard.de/program/api/program?day="
BILDER = "https://image.tmdb.org/t/p/"
SPRACHEN = ("de", "en", "it", "fr", "es", "ru", "ar", "da", "sv", "no", "nl")
KURZ = {"German": "de", "English": "en", "Italian": "it", "French": "fr", "Spanish": "es", "Danish": "da", "Swedish": "sv", "Norwegian": "no", "Dutch": "nl", "Russian": "ru", "Arabic": "ar"}
PLATZ = 24 * 1024 * 1024  # maximum size of all images in memory
ABLAGE = "/lumen-skin/images/"  # folder on the hard disk or USB stick
ABLAGE_PLATZ = 10 * 1024 * 1024 * 1024  # maximum size of all images on a drive, and never more than half of it; loading ahead fills more than 1 GB a day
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
stand = {"wunsch": {}, "laeuft": False, "abgelegt": 0, "voraus": [], "nebenbei": "", "pause": 0, "geladen": False, "neu": False, "gesichert": 0,
	"vorab": [], "vorab_gesamt": 0, "vorab_fertig": 0}
programm = {}  # day -> [(start, title, title with subtitle, image)]
gemerkt = {}  # source|language|title -> [(poster, scene image), the same for series whose title starts like it, time]
roh = {}  # address -> downloaded image
ohne = {}  # target file -> time from which a new search is allowed
wertungen = {}  # simplified title -> rating out of 10 (TMDB or TVmaze), saved next to the search results
WERTUNGEN = "ratings.json"


class Vorrang(BaseException):
	"""Stops the work for a neighbour as soon as a selected programme is waiting. Not an Exception, so nobody catches it by accident."""


def abruf(adresse, kopf=None, senden=None):
	if stand["nebenbei"] and any(w[4] != stand["nebenbei"] for w in list(stand["wunsch"].values())):
		raise Vorrang
	with urlopen(Request(adresse, data=senden, headers={"User-Agent": "LumenSkin/1.0 (Enigma2)", **(kopf or {})}), timeout=8) as antwort:
		return antwort.read()


def bild_laden(adresse):
	if adresse.startswith("/"):  # picture that xtraEvent already saved
		with open(adresse, "rb") as datei:
			return datei.read()
	adresse = adresse.split("#")[0]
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


def xtra_erlaubt():
	"""Lumen settings: also use what xtraEvent collected. Off by default, its picture search takes any image for sport and shows."""
	if time() - xtra["gefragt"] > 60:
		xtra["gefragt"] = time()
		try:
			with open("/etc/enigma2/lumen.json", encoding="utf-8") as datei:
				xtra["erlaubt"] = json.load(datei).get("xtra") is True
		except (OSError, ValueError):
			xtra["erlaubt"] = False
	return xtra["erlaubt"]


def dreht(geraet):
	"""True for a drive with spinning platters. Asked from /sys, which does not wake the drive. Unknown counts as spinning."""
	name = os.path.basename(os.path.realpath(geraet)) if geraet.startswith("/dev/") else ""
	stamm = re.sub(r"p?\d+$", "", name) if re.match(r"(nvme|mmcblk)", name) else name.rstrip("0123456789")
	try:
		with open("/sys/block/%s/removable" % stamm) as datei:
			if datei.read().strip() == "1":
				return False  # a stick or card. Many sticks claim to spin; a USB hard disk is not "removable"
	except OSError:
		pass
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


def ablage_grenze(ordner):
	"""How much the store may hold. The large limit is for hard disks, SSDs and sticks only: the flash of the box
	(/home/root, and /data on a Dreambox) always keeps the small one, however much room it reports."""
	if ordner.startswith(ABLAGE_INTERN) or ordner.startswith("/data/"):
		return ABLAGE_PLATZ_INTERN
	try:
		platz = os.statvfs(ordner)
		return min(ABLAGE_PLATZ, platz.f_blocks * platz.f_frsize // 2)
	except OSError:
		return ABLAGE_PLATZ_INTERN


def in_ablage(ziel):
	try:
		ordner = ablage()
		if not ordner:
			return
		os.makedirs(ordner, exist_ok=True)
		if stand["abgelegt"] % 50 == 0:  # do not read the whole folder for every image
			alte = sorted((os.path.getmtime(ordner + n), os.path.getsize(ordner + n), ordner + n) for n in os.listdir(ordner) if n.endswith((".png", ".new")))
			belegt = sum(a[1] for a in alte)
			grenze = ablage_grenze(ordner)
			while alte and (belegt > grenze or alte[0][0] < time() - ABLAGE_TAGE * 86400):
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


nachsuche = {"laeuft": False, "gesamt": 0, "fertig": 0, "gefunden": 0, "ende": 0}


def neu_suchen():
	"""For the Lumen settings: forgets the searches without result and makes them again right away, in the background.
	nachsuche tells how far it is and how many titles have an image now. Returns how many titles are searched."""
	if nachsuche["laeuft"]:
		return nachsuche["gesamt"]
	gemerkt_laden()
	k = schluessel()
	# One search per title: with a key everything goes to TMDB, also what an earlier search without key left as "tvmaze"
	namen = sorted({name.split("|", 2)[2] for name, eintrag in gemerkt.items()
		if not all(eintrag[0]) and name.split("|")[0] in ("tmdb", "tvmaze") and name.count("|") >= 2})
	vergessen()
	nachsuche.update(laeuft=True, gesamt=len(namen), fertig=0, gefunden=0, ende=0)

	def lauf():
		try:
			for titel in namen:
				for versuch in range(5):
					try:
						gleich, anfang = nachsehen_oder_suchen(titel, k)
						if any(gleich) or any(anfang):
							nachsuche["gefunden"] += 1
						break
					except Vorrang:  # a selected programme goes first
						sleep(2)
					except Exception as fehler:
						print(f"[LumenPoster] search again {type(fehler).__name__}")
						break
				nachsuche["fertig"] += 1
		finally:
			stand["neu"], stand["gesichert"] = True, 0
			gemerkt_sichern()
			nachsuche.update(laeuft=False, ende=time())

	Thread(target=lauf, daemon=True).start()
	return len(namen)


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


def schluessel_fanart():
	try:
		with open(SCHLUESSEL_FANART, encoding="utf-8") as datei:
			return datei.read().strip()
	except OSError:
		return ""


def fanart(x, bild, k, land):
	"""fanart.tv knows no titles, only numbers: the TMDB number of a film, the TheTVDB number of a series. So it can
	only improve a hit of TMDB. Its backdrop without lettering comes first; its poster only in the wanted language."""
	fk = schluessel_fanart()
	if not fk or x.get("media_type") not in ("movie", "tv") or not x.get("id"):
		return bild
	try:
		if x["media_type"] == "movie":
			nr, pfad, plakat, hinten = x["id"], "movies/", "movieposter", "moviebackground"
		else:
			adresse = "https://api.themoviedb.org/3/tv/%d/external_ids" % int(x["id"])
			kopf = {"Authorization": "Bearer " + k} if len(k) > 40 else None
			nr = json.loads(abruf(adresse if kopf else adresse + "?api_key=" + quote(k), kopf)).get("tvdb_id")
			pfad, plakat, hinten = "tv/", "tvposter", "showbackground"
		if not nr:
			return bild
		daten = json.loads(abruf(FANART + pfad + str(int(nr)) + "?api_key=" + quote(fk)))

		def bestes(liste, sprachen):
			gut = [b for b in liste or [] if b.get("url") and (b.get("lang") or "") in sprachen]
			gut.sort(key=lambda b: (sprachen.index(b.get("lang") or ""), -int(b.get("likes") or 0)))
			return gut[0]["url"].replace("http://", "https://") if gut else ""
		return bild[0], bestes(daten.get(plakat), (land,)) or bild[1], bestes(daten.get(hinten), ("", "00", land, "en")) or bild[2]
	except Vorrang:
		raise
	except Exception as fehler:  # an unknown number answers 404: the TMDB images stay
		if "404" not in str(fehler):
			print(f"[LumenPoster] fanart.tv {type(fehler).__name__}")
		return bild


def tmdb(t, k, land):
	adresse = "https://api.themoviedb.org/3/search/multi?language=" + land + "&query=" + quote(t)
	kopf = {"Authorization": "Bearer " + k} if len(k) > 40 else None
	liste = json.loads(abruf(adresse if kopf else adresse + "&api_key=" + quote(k), kopf)).get("results", [])
	liste = [x for x in liste if x.get("media_type") != "person"]

	def bilder(x):
		return x.get("original_language"), x.get("poster_path") and BILDER + "w500" + x["poster_path"], x.get("backdrop_path") and BILDER + "w1280" + x["backdrop_path"]
	namen = [(x, [nur(x.get(n)) for n in ("title", "name", "original_title", "original_name")]) for x in liste]
	genau = [x for x, n in namen if nur(t) in n]
	# "Titanic": the film everybody means has 28,000 votes, the German one of 1943 has 100. The language of the receiver
	# decides between equals only; a hit that towers over the ones in the own language is the one that is on.
	stimmen = lambda x: x.get("vote_count") or 0
	gross = max(genau, key=stimmen, default=None)
	if gross and stimmen(gross) >= 1000 and stimmen(gross) >= 10 * max([stimmen(x) for x in genau if x is not gross and x.get("original_language") == land] or [0]):
		genau = [gross] if gross.get("original_language") != land else genau
	gleich = [fanart(x, bilder(x), k, land) for x in genau]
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


XTRA_ORDNER = {"poster": 0, "backdrop": 1}
xtra = {"zeit": 0, "bilder": ({}, {}), "gefragt": 0, "erlaubt": False}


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


MEDIATHEK = "https://api.ardmediathek.de/page-gateway/widgets/ard/search/grouping?pageSize=8&searchString="


def mediathek(t):
	"""Image of a series or programme from the search of the ARD Mediathek, which also lists ZDF, arte, 3sat and the regional
	channels. Only a title that is exactly the same counts. The film databases know few German magazines and daily shows."""
	name = f"ard|{t}"
	if name not in gemerkt or not frisch(gemerkt[name]):
		bild = zweite = ""
		for x in json.loads(abruf(MEDIATHEK + quote(t))).get("teasers") or []:
			quelle = ((x.get("images") or {}).get("aspect16x9") or {}).get("src")
			namen = [nur(x.get(n)) for n in ("shortTitle", "mediumTitle", "longTitle")]
			if quelle and nur(t) in namen:
				bild = quelle.replace("{width}", "1280")
				break
			# "Bares für Rares" is listed as "Bares für Rares - die tägliche Sendung": a long title may be the beginning
			if quelle and not zweite and len(nur(t)) >= 10 and any(n.startswith(nur(t)) for n in namen):
				zweite = quelle.replace("{width}", "1280")
		bild = bild or zweite
		gemerkt[name] = (("", bild), ("", ""), time())
		stand["neu"] = True
	return gemerkt[name][0][1]


def aus_mediathek(titel):
	for t in titel_varianten(titel):
		if len(nur(t)) < 5:
			continue  # "Re:" or "nano" would match anything
		try:
			bild = mediathek(t)
		except Exception:
			continue
		if bild:
			return bild
	return ""


# --- pictures of the channels' own shows, country by country ------------------------------------------------------------
# The film databases know series and films. Magazines, news, court and game shows are productions of one channel and are
# only listed where that country lists its television: the media libraries of the public broadcasters and, for German
# television, fernsehserien.de. Every source is asked for exactly this title and nothing else is sent. A source returns
# (poster, wide image); a wide image marked "#card" carries the logo of the show and is never cut to a poster.
KARTE = "#card"
SPRACHWORT = {
	"de": " der die das und ist mit von für nicht ein eine auf dem den im sich wird auch nach bei ",
	"it": " il lo gli che di un una per con non del della nel sono alla dei più anche ",
	"en": " the and of to in is with for on that his her from this their are ",
	"fr": " le les des et une du est pour dans que qui sur avec au son ses ",
	"es": " el los las y una por con del se su para como más sus al ",
}


def textsprache(text):
	"""Language of a description by its commonest words: it says which country's television the programme is from."""
	woerter = re.findall(r"[^\W\d_]+", (text or "").lower())[:150]
	punkte = {s: sum(1 for w in woerter if f" {w} " in liste) for s, liste in SPRACHWORT.items()}
	beste = max(punkte, key=punkte.get)
	return beste if punkte[beste] >= 4 else sprache()


def gleich_genannt(t, *namen):
	return any(nur(unescape(n)) == nur(t) for n in namen if n)


def q_fernsehserien(t):
	"""German, Austrian and Swiss television: the page of the show by its title, else the search with exactly this title."""
	def wahl(adressen):
		for art, marke in (("/sendung/hr2/", KARTE), ("/sendung/hr/", KARTE), ("/gfx/bv/", KARTE)):
			for a in adressen:
				if art in a:
					return a + marke
		return ""
	kuerzel = t.lower()
	for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), ("&", "und")):
		kuerzel = kuerzel.replace(a, b)
	kuerzel = re.sub(r"[^a-z0-9]+", "-", "".join(z for z in normalize("NFKD", kuerzel) if not combining(z))).strip("-")
	try:
		seite = abruf("https://www.fernsehserien.de/" + kuerzel).decode("utf-8", "replace")
	except Vorrang:
		raise
	except Exception as fehler:
		if getattr(fehler, "code", 0) != 404:
			raise
		seite = ""
	kopf = seite[:seite.find("</head>")]
	name = re.search(r'property="og:title" content="([^"]+)"', kopf)
	if name and gleich_genannt(t, name.group(1), re.sub(r"\s*\([^)]*\)$", "", unescape(name.group(1)))):
		eigene = re.findall(r'(?:itemprop="image" content|rel="image_src" href|property="og:image" content)="(https://bilder\.fernsehserien\.de/[^"]+)"', kopf)
		eigene += re.findall(r'https://bilder\.fernsehserien\.de/sendung/hr2?/%s_[^"\' )]+' % re.escape(kuerzel), seite)
		return "", wahl(eigene)
	seite = abruf("https://www.fernsehserien.de/suche/" + quote(t)).decode("utf-8", "replace")
	for fund in re.finditer(r'<a [^>]*title="([^"]+)" href="/[a-z0-9-]+">.{0,900}?data-src="(https://bilder\.fernsehserien\.de/sendung/hr2?/[^"]+)".{0,300}?<dl>(.{0,300}?)</dl>', seite, re.S):
		if gleich_genannt(t, fund.group(1), *re.findall(r"<d[td]>([^<]+)</d[td]>", fund.group(3))[:2]):
			return "", fund.group(2) + KARTE  # "Zeit im Bild" is listed as "ZIB"
	return "", ""


def q_srg(sender):
	def frage(t):
		for x in json.loads(abruf(f"https://il.srgssr.ch/integrationlayer/2.0/{sender}/searchResultShowList?pageSize=6&q=" + quote(t))).get("searchResultShowList") or []:
			if x.get("imageUrl") and gleich_genannt(t, x.get("title")):
				return "", x["imageUrl"] + KARTE
		return "", ""
	return frage


def q_bbc(t):
	for x in (json.loads(abruf("https://ibl.api.bbci.co.uk/ibl/v1/new-search?rights=web&q=" + quote(t))).get("new_search") or {}).get("results") or []:
		bild = (x.get("images") or {}).get("promotional_with_logo") or (x.get("images") or {}).get("standard")
		if bild and gleich_genannt(t, x.get("title")):
			return "", bild.replace("{recipe}", "1280x720") + KARTE
	return "", ""


def q_rtve(t):
	for x in (json.loads(abruf("https://www.rtve.es/api/search/programs?size=6&search=" + quote(t))).get("page") or {}).get("items") or []:
		if gleich_genannt(t, x.get("name"), x.get("title")):
			return x.get("imgPoster") or "", (x.get("imgPortada") or x.get("imgBackground") or "") and (x.get("imgPortada") or x.get("imgBackground")) + KARTE
	return "", ""


def q_rai(t):
	kuerzel = re.sub(r"[^a-z0-9]+", "", "".join(z for z in normalize("NFKD", t.lower()) if not combining(z)))
	try:
		seite = json.loads(abruf(f"https://www.raiplay.it/programmi/{kuerzel}.json"))
	except Vorrang:
		raise
	except Exception as fehler:
		if getattr(fehler, "code", 0) in (403, 404):
			return "", ""
		raise
	bilder = (seite.get("program_info") or {}).get("images") or seite.get("images") or {}
	if not gleich_genannt(t, seite.get("name")) or not isinstance(bilder, dict):
		return "", ""
	voll = lambda a: a and ("https://www.raiplay.it" + a if a.startswith("/") else a)
	return voll(bilder.get("portrait") or bilder.get("portrait_logo") or ""), (voll(bilder.get("landscape") or "") or "") and voll(bilder.get("landscape")) + KARTE


def q_mediaset(t):
	for x in json.loads(abruf("https://feed.entertainment.tv.theplatform.eu/f/PR1GhC/mediaset-prod-all-series-v2?range=1-5&form=json&q=" + quote(t))).get("entries") or []:
		if gleich_genannt(t, x.get("title"), x.get("plprogram$shortTitle")):
			bilder = x.get("plprogram$thumbnails") or {}
			hol = lambda *namen: next(((bilder[n] or {}).get("plprogram$url") or "" for n in namen if n in bilder), "")
			breit = hol("image_keyframe_poster-1280x720", "img_s_master_16_9-1920x1080", "image_keyframe_poster-652x367", "image_horizontal_cover-704x396")
			return hol("img_s_master_boxart-1080x1440", "image_vertical-264x396"), breit and breit + KARTE
	return "", ""


LAENDER = {"de": (q_fernsehserien, q_srg("srf")), "it": (q_rai, q_mediaset, q_srg("rsi")), "en": (q_bbc,), "fr": (q_srg("rts"),), "es": (q_rtve,)}


def landesquelle(t, land):
	name = f"land|{land}|{t}"
	if name not in gemerkt or not frisch(gemerkt[name]):
		fund, fehler = ("", ""), None
		for quelle in LAENDER.get(land, ()):
			try:
				fund = quelle(t)
			except Exception as e:  # one source down: the next one may still know the show
				fehler = e
				continue
			if fund[0] or fund[1]:
				break
		if not (fund[0] or fund[1]) and fehler:
			raise fehler  # not remembered: ask again later
		gemerkt[name] = (tuple(fund), ("", ""), time())
		stand["neu"] = True
	return gemerkt[name][0]


def aus_land(titel, text):
	land = textsprache(text)
	for t in titel_varianten(titel):
		if len(nur(t)) >= 4:
			fund = landesquelle(t, land)
			if fund[0] or fund[1]:
				return fund
	return "", ""


TVDB = "https://api4.thetvdb.com/v4/"
tvdb_marke = {"wert": "", "zeit": 0, "schluessel": ""}


def tvdb_frage(pfad):
	"""thetvdb.com with the user's own key: a login gives a token for a month, kept in memory only."""
	eigen = ""
	try:
		with open(SCHLUESSEL_TVDB, encoding="utf-8") as datei:
			eigen = datei.read().strip()
	except OSError:
		pass
	if not eigen:
		return None
	if tvdb_marke["schluessel"] != eigen or time() - tvdb_marke["zeit"] > 20 * 86400:
		antwort = json.loads(abruf(TVDB + "login", {"Content-Type": "application/json"}, json.dumps({"apikey": eigen}).encode()))
		tvdb_marke.update(wert=(antwort.get("data") or {}).get("token") or "", zeit=time(), schluessel=eigen)
	if not tvdb_marke["wert"]:
		return None
	return json.loads(abruf(TVDB + pfad, {"Authorization": "Bearer " + tvdb_marke["wert"]})).get("data")


def tvdb(t):
	"""Poster and background of the series with exactly this name, in any of its languages. ("", "") without a key."""
	name = f"tvdb|{t}"
	if name not in gemerkt or not frisch(gemerkt[name]):
		liste = tvdb_frage("search?type=series&limit=8&query=" + quote(t))
		if liste is None:
			return "", ""
		poster = szene = ""
		for x in liste:
			namen = [x.get("name")] + list((x.get("translations") or {}).values()) + list(x.get("aliases") or [])
			if not gleich_genannt(t, *[n for n in namen if isinstance(n, str)]):
				continue
			poster = x.get("image_url") or x.get("thumbnail") or ""
			if "/banners/images/missing/" in poster:
				poster = ""
			try:
				bilder = (tvdb_frage(f"series/{x.get('tvdb_id')}/artworks?type=3") or {}).get("artworks") or []
				szene = next((b.get("image") for b in bilder if b.get("image")), "")
			except Vorrang:
				raise
			except Exception:
				pass
			if szene and not poster:
				szene += KARTE  # a show without a poster there usually has its logo as background: never cut that
			if poster or szene:
				break
		gemerkt[name] = ((poster, szene), ("", ""), time())
		stand["neu"] = True
	return gemerkt[name][0]


def aus_tvdb(titel):
	for t in titel_varianten(titel):
		if len(nur(t)) >= 4:
			fund = tvdb(t)
			if fund[0] or fund[1]:
				return fund
	return "", ""


def auf_karte(daten, titel, text, breite, hoehe, mit_titel):
	"""A picture of a show with its logo: whole on top of the title card, never cut. In a wide field an image of about
	16:9 fills the field by itself."""
	from io import BytesIO
	from PIL import Image
	quelle = Image.open(BytesIO(daten)).convert("RGB")
	if hoehe <= breite and quelle.width <= quelle.height * 2.4:
		return quelle
	if hoehe > breite and quelle.width <= quelle.height * 1.1:
		return quelle
	bild = karte(titel, text, breite, hoehe, mit_titel and hoehe > breite)
	oben = quelle.resize((breite, max(1, breite * quelle.height // quelle.width)), Image.LANCZOS)
	if quelle.width > quelle.height * 3:  # the banners end in a white fade that belongs to the web page
		oben = oben.crop((0, 0, oben.width, int(oben.height * 0.84)))
	ab = int(oben.height * 0.78)
	saeule = Image.new("L", (1, oben.height))
	saeule.putdata([255 if y < ab else int(255 * (1 - (y - ab) / (oben.height - ab)) ** 1.3) for y in range(oben.height)])
	bild.paste(oben, (0, 0), saeule.resize(oben.size))
	return bild


def sport_live(titel, text):
	"""Sport by its title, unless the description calls it a film or a series ("Champions", "Hockey Girls")."""
	muster = next(s[1] for s in SPARTEN if s[0] == "Sport")
	return bool(re.search(muster, titel, re.I)) and not any(re.search(GATTUNG[n], text or "", re.I) for n in ("Film", "Series"))


def suchen(titel, beginn=0, text=""):
	k, fehler = schluessel(), None
	sender = ard(titel, beginn)
	if sport_live(titel, text):
		# A match or a race has no poster. What the film databases return for "Supercoppa" or "Bundesliga" is a film of
		# that name at best. Only the image of this very broadcast counts, otherwise the title card of the genre.
		sender = sender or aus_mediathek(titel)  # "Sportschau" has its own picture there
		return sender, sender
	vorhanden = aus_xtra(titel) if xtra_erlaubt() else ("", "")
	poster, szene, zweite = "", sender, []  # what Lumen finds itself comes first, xtraEvent only fills gaps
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
	for quelle in (aus_tvdb, lambda x: aus_land(x, text)):  # exact title at thetvdb.com (own key), then the show as its own
		if poster and szene:                                 # country lists it: both before a title that only starts alike
			break
		try:
			eigen = quelle(titel)
			poster, szene = poster or eigen[0], szene or eigen[1]
		except Exception as e:
			fehler = fehler or e
	for anfang in zweite:
		poster, szene = poster or anfang[0], szene or anfang[1]
	if not poster and not szene:
		szene = aus_mediathek(titel)
	poster, szene = poster or vorhanden[0], szene or vorhanden[1]
	poster, szene = poster or szene, szene or poster
	if not poster and fehler:
		raise fehler  # network error: try again later
	return poster, szene


SPARTEN = (  # name, words in the title, sky top and bottom, hills, light
	("News", r"nachricht|tagesschau|tagesthemen|heute\b|aktuell|news(?!ome)|journal|wetter|meteo|telegiornal|\btg\s?\d|\btg[a-z]?\b|notizi|\bpresse|politi|новост", ((16, 32, 72), (70, 128, 190)), (28, 54, 96), (150, 190, 230)),
	("Sport", r"\bsport(?!ell)|sport\b|\b(super)?coppa\b|\bpokal|pokal\b|\bsupercup\b|\w-cup\b|\bdarts?\b|snooker|rugby|volleyball|leichtathletik|\bla ?liga\b|\bligue 1\b|premier league|\bformel ?[1-3e]\b|\bformula ?[1-3e]\b|motogp|grand prix|gran premio|tour de france|\bgiro d|\bem[- ]quali|\bwm[- ]quali|fu(ß|ss)ball|football|bundesliga|weltcup|world cup|champions|calcio|\bserie a\b|\bsci\b|\bski\b|\bski(spr|renn|flie)|biathlon|handball|hockey|\b(nhl|nfl|nba|mlb|ufc|wwe|dfb|uefa|fifa)\b|tennis|formel 1|formula 1|\bf1\b|motogp|basket|\brennen\b|(auto|ski|rad|pferde|motorrad|stra(ß|ss)en|sprint|wagen)rennen|\bolympi(a|sch|c|ad)|\bcoppa|\bboxen\b|спорт", ((10, 48, 44), (92, 176, 122)), (16, 70, 62), (226, 240, 160)),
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
	"""Turns a wide image into a poster: cut to the format so that it fills the whole poster, the title on a dark fade below.
	The sides are lost. Putting the whole wide image on top with a blurred copy below looked broken."""
	from io import BytesIO
	from PIL import Image, ImageOps
	quelle = Image.open(BytesIO(daten)).convert("RGB")
	if quelle.width <= quelle.height * 1.1:
		return quelle
	bild = ImageOps.fit(quelle, (breite, hoehe), Image.LANCZOS, centering=(0.5, 0.4))
	ab = hoehe // 2
	saeule = Image.new("L", (1, hoehe))
	saeule.putdata([0 if y < ab else int(215 * ((y - ab) / (hoehe - ab)) ** 1.2) for y in range(hoehe)])
	bild.paste(Image.new("RGB", (breite, hoehe), (12, 13, 18)), (0, 0), saeule.resize((breite, hoehe)))
	beschriften(bild, titel, "")
	return bild


def ablegen(daten, ziel, breite, hoehe, radius, verlauf=0, dunkel=0, seite=0):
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
	if seite:  # side="…": the image fades out to the left over this many pixels, for a backdrop that runs into its card
		zeile = Image.new("L", (breite, 1))
		zeile.putdata([255 if x >= seite else int(255 * (x / seite) ** 1.6) for x in range(breite)])
		maske = ImageChops.multiply(maske, zeile.resize((breite, hoehe)))
		if hoehe >= 700:  # a backdrop behind a whole screen: darker at the top too, title and clock stand there
			rand = hoehe // 7
			oben = Image.new("L", (1, hoehe))
			oben.putdata([255 if y >= rand else int(255 * (0.4 + 0.6 * y / rand)) for y in range(hoehe)])
			maske = ImageChops.multiply(maske, oben.resize((breite, hoehe)))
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
	fund = suchen(titel, beginn, text)
	if nr == 2:  # art="own": the poster only if it is a picture of its own, not the scene image of the same screen once more.
		nr = 0   # Otherwise the title card of the genre fills the place
		if fund[0] == fund[1]:
			fund = ("", fund[1])
	adresse = fund[nr]
	bild = bild_laden(adresse) if adresse else karte(titel, text, masse[0], masse[1], nr == 0)
	if adresse.endswith(KARTE):
		bild = auf_karte(bild, titel, text, masse[0], masse[1], nr == 0)
	elif adresse and masse[1] > masse[0]:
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


FORMATE = "/etc/enigma2/lumen_formats.json"  # the image formats the screens of this box have asked for
VORAB_FLAECHE = 500000  # larger images (backdrops of a whole screen) are not made ahead: too large for the store
formate = set()


def format_merken(art, nr, masse):
	"""Remembers which formats the skin as set up here really shows, so that loading ahead makes exactly these."""
	if not formate:
		try:
			with open(FORMATE, encoding="utf-8") as datei:
				formate.update((a, n, tuple(m)) for a, n, m in json.load(datei))
		except (OSError, ValueError, TypeError):
			pass
	if (art, nr, masse) in formate:
		return
	formate.add((art, nr, masse))
	try:
		with open(FORMATE + ".new", "w", encoding="utf-8") as datei:
			json.dump(sorted(formate), datei)
		os.replace(FORMATE + ".new", FORMATE)
	except OSError:
		pass


def vorab_moeglich():
	"""Loading ahead writes hundreds of images. That is only allowed on a hard disk, SSD, stick or card, never on the
	box's own flash: it is small and wears out."""
	platte["zeit"] = 0  # the choice of the store may just have changed
	ordner = ablage()
	return bool(ordner) and not ordner.startswith(ABLAGE_INTERN) and not ordner.startswith("/data/")  # /data is flash of the box too


def vorab_planen(sendungen):
	"""Loading ahead: sendungen = [(title, description, start)]. Each title is searched once, its small images are made in
	the formats this box uses and put into the store. A request from the screen always comes first.
	Returns the number of titles. Without a store nothing is planned: the images would be gone at once."""
	if not formate:  # nothing shown yet since the start: take what earlier sessions noted
		try:
			with open(FORMATE, encoding="utf-8") as datei:
				formate.update((a, n, tuple(m)) for a, n, m in json.load(datei))
		except (OSError, ValueError, TypeError):
			pass
	klein = [f for f in formate if f[2] and f[2][0] * f[2][1] <= VORAB_FLAECHE]
	if not vorab_moeglich() or not klein:
		return 0
	plan, gesehen = [], set()
	for titel, text, beginn in sendungen:
		titel = (titel or "").strip()
		if not titel or titel in gesehen:
			continue
		gesehen.add(titel)
		for art, nr, masse in klein:
			plan.append((titel, text or "", beginn, nr, zielname(titel, art, masse), masse))
	stand["vorab"], stand["vorab_gesamt"], stand["vorab_fertig"] = plan, len(plan), 0
	anstossen()
	return len(gesehen)


def vorab_schritt():
	"""One image ahead. It lands in the store only; the memory folder keeps its room for what is on screen."""
	try:
		auftrag = stand["vorab"].pop(0)
	except IndexError:
		return
	stand["vorab_fertig"] += 1
	ziel = auftrag[4]
	try:
		ordner = ablage()
		if not ordner or ordner.startswith(ABLAGE_INTERN):
			stand["vorab"] = []
			return
		if ohne.get(ziel, 0) > time() or os.path.exists(ziel) or os.path.exists(ordner + os.path.basename(ziel)):
			return
		stand["nebenbei"] = ziel
		erledigen(auftrag)
		if stand["vorab_fertig"] % 40 == 0:
			gemerkt_sichern()
		for _ in range(3 if schluessel() else 15):  # TVmaze allows only 20 requests in 10 seconds
			if stand["wunsch"]:
				break
			sleep(0.1)
	except Vorrang:
		stand["vorab"].insert(0, auftrag)
		stand["vorab_fertig"] -= 1
	except Exception as fehler:
		ohne[ziel] = time() + NOCHMAL
		print(f"[LumenPoster] in advance {type(fehler).__name__}")
		sleep(2)
	finally:
		stand["nebenbei"] = ""


def arbeiten():
	# One thread for everything: while scrolling fast only the last selected programme per widget counts
	try:
		gemerkt_laden()
		while stand["wunsch"] or stand["voraus"] or stand["vorab"]:
			if not stand["wunsch"]:
				nachbar() if stand["voraus"] else vorab_schritt()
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
						ablegen(karte(titel, text, masse[0], masse[1], nr != 1), ziel[:-4] + "-card.png", *masse)
					except Exception:
						pass
				if stand["wunsch"].get(feld) is auftrag:
					stand["wunsch"].pop(feld, None)
		gemerkt_sichern()
	finally:
		stand["laeuft"] = False


def anstossen():
	if (stand["wunsch"] or stand["voraus"] or stand["vorab"]) and not stand["laeuft"]:
		stand["laeuft"] = True
		Thread(target=arbeiten, daemon=True).start()


def zielname(titel, art, masse):
	return f"{ORDNER}{md5(titel.encode()).hexdigest()}-{art}5-{'x'.join(map(str, masse))}.png" if titel else ""


def beschreibung(ereignis):
	return f"{ereignis.getShortDescription()} {ereignis.getExtendedDescription()[:300]}"


FILME = (".ts", ".mkv", ".mp4", ".avi", ".m2ts", ".mts", ".mpg", ".mpeg", ".mov", ".m4v", ".wmv", ".flv", ".webm", ".vob", ".iso", ".trp", ".stream", ".divx")


class LumenPoster(Renderer):
	GUI_WIDGET = ePixmap

	def __init__(self):
		Renderer.__init__(self)
		self.ziel, self.breite, self.hoehe, self.ersatz, self.warten = "", 0, 0, "", 0
		self.wahl = {"radius": "24", "art": "poster", "fade": "0", "dim": "0", "files": "0", "side": "0", "half": "0"}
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
		if self.wahl["half"] == "1":  # half="1": the image is made at half the size and stretched, for a backdrop of a whole screen
			rest.append(("scale", "1"))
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
		format_merken(self.wahl["art"], self.nummer(), masse)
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
			self.ersatz, self.warten = "" if self.eigen() else platzhalter(titel, text, masse), 0
			stand["wunsch"][id(self)] = (titel, text, beginn, self.nummer(), ziel, masse)
			anstossen()
			self.uhr.start(300)
		elif ziel and not self.eigen():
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

	def nummer(self):
		return {"fanart": 1, "own": 2}.get(self.wahl["art"], 0)

	def eigen(self):
		"""A backdrop that fades into its card (side="…") stays empty while it loads: the ready-made placeholder has no fade."""
		return self.wahl["side"] != "0"

	def masse(self):
		teiler = 2 if self.wahl["half"] == "1" else 1
		return self.breite // teiler, self.hoehe // teiler, int(self.wahl["radius"]) // teiler, int(self.wahl["fade"]) // teiler, int(self.wahl["dim"]), int(self.wahl["side"]) // teiler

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
			masse, nr, plan = self.masse(), self.nummer(), []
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
			if self.eigen():
				self.ohne_bild()
			elif os.path.exists(self.ziel[:-4] + "-card.png"):
				self.zeigen(self.ziel[:-4] + "-card.png")
			else:
				self.zeigen(self.ersatz)
		else:
			self.warten += 1
			if self.warten == 3 and self.ersatz:  # only after almost a second, so that nothing flickers on fast hits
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

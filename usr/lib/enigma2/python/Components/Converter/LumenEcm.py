# Lumen: reads /tmp/ecm.info (OSCam in all its ecminfo types, CCcam, mgcamd and similar) and returns single values or one line.
# Types: Tuner (yes/no: from a tuner, not a stream), Rate (bit rate of a stream), Line, System, Provider, Reader, Source, Protocol, Hops, Time, Transponder, Orbit (satellite position or IPTV)
# On free channels Notice, Video, Audio and Icon1 to Icon7 replace the ECM values with resolution and sound.
# Short1 to Short3 are the same values for the narrow tiles of the channel list.
import os
import re
from time import monotonic, time

from enigma import eServiceCenter, eServiceReference, eTimer, iServiceInformation

from Components.Converter.Converter import Converter
from Components.Converter.Poll import Poll
from Components.Converter.LumenText import t as _t
from Components.Element import cached
from Tools.Transponder import ConvertToHumanReadable

DATEI = "/tmp/ecm.info"
SYSTEME = (
	(0x0100, 0x01FF, "Seca"), (0x0500, 0x05FF, "Viaccess"), (0x0600, 0x06FF, "Irdeto"),
	(0x0900, 0x09FF, "NDS"), (0x0B00, 0x0BFF, "Conax"), (0x0D00, 0x0DFF, "CryptoWorks"),
	(0x0E00, 0x0EFF, "PowerVU"), (0x1700, 0x17FF, "Betacrypt"), (0x1800, 0x18FF, "Nagra"),
	(0x2600, 0x2600, "BISS")
)
PAKETE = {  # only card systems that belong to exactly one provider
	"HD+": (0x1830, 0x1843, 0x1860, 0x186A, 0x186D), "Sky": (0x098C, 0x098D, 0x09F0), "Sky Italia": (0x0919, 0x093B, 0x09CD),
	"Tivùsat": (0x183D, 0x183E), "ORF": (0x0648, 0x0650, 0x0D95, 0x0D98)
}


CAID = re.compile(r"caid:?\s*(?:0x)?([0-9a-f]{3,4})\b", re.I)
NETZ = re.compile(r"\(\s*(\S+)\s+at\s+([^)\s]+)")
MSEC = re.compile(r"(\d+)\s*msec", re.I)
GEDULD = 10  # seconds until "Descrambling" turns into "Not descrambled"
SPRACHEN = {"deu": "German", "ger": "German", "de": "German", "ita": "Italian", "it": "Italian", "eng": "English", "en": "English", "fra": "French", "fre": "French", "fr": "French", "spa": "Spanish", "rus": "Russian", "ara": "Arabic", "tur": "Turkish", "mis": "", "und": "", "mul": "Multilingual", "qaa": "Original"}
lage = {"ref": "", "seit": 0.0, "alt": None, "stempel": None, "werte": {}, "gesperrt": False}
gemerkt = {}  # last values per channel, so that they are there right after zapping
je_paar = {}  # last values per (CAID, ECM PID), read along all the time
wache = {"uhr": None, "stempel": None}


def mitlesen():
	"""With FCC the softcam descrambles the neighbours too, and all of them write the one file in turn. The info bar is only on
	screen for seconds and met the file of its own channel by chance, so "Descrambled" stood there for a long time. This reads the
	file once per second, on screen or not, and keeps the values under their CAID and ECM PID: a channel that was a neighbour before
	has its values the moment it is zapped to."""
	try:
		stempel = os.stat(DATEI).st_mtime_ns
		if stempel == wache["stempel"]:
			return
		wache["stempel"] = stempel
		werte = {}
		with open(DATEI, encoding="utf-8", errors="replace") as datei:
			roh = datei.read()
		for zeile in roh.splitlines():
			name, trenner, wert = zeile.partition(":")
			if trenner:
				werte[name.strip().lower()] = wert.strip()
		angleichen(werte, roh)
		paar = (int(werte["caid"], 16), int(werte.get("pid", "0"), 16))
		if paar[1]:
			if len(je_paar) > 300:
				je_paar.clear()
			je_paar[paar] = dict(werte)  # with the time of the last key: it stays until the next one of this channel is measured
	except (OSError, KeyError, ValueError):
		pass


def wachen():
	if wache["uhr"] is None:
		try:
			wache["uhr"] = eTimer()
			wache["uhr"].callback.append(mitlesen)
			wache["uhr"].start(1000)
		except Exception:
			wache["uhr"] = False


def vom_paar(eigene):
	return next((je_paar[p] for p in (eigene or ()) if p in je_paar), {})


def notiz(*teile):
	"""Diagnosis, only while the file /tmp/lumen-ecm-debug exists: what the converter saw, one line each. Streams are never written."""
	try:
		if os.path.exists("/tmp/lumen-ecm-debug"):
			with open("/tmp/lumen-ecm.log", "a", encoding="utf-8") as datei:
				datei.write("%.1f %s\n" % (monotonic(), " | ".join(str(x) for x in teile)))
	except OSError:
		pass


MODUL = {"stand": -99.0, "caids": frozenset()}


def modul_caids():
	"""The card systems of the CI modules that are plugged in and ready, asked again every ten seconds."""
	if monotonic() - MODUL["stand"] > 10:
		caids = set()
		try:
			from enigma import eDVBCI_UI, eDVBCIInterfaces
			schaechte = eDVBCIInterfaces.getInstance()
			for schacht in range(schaechte.getNumOfSlots()):
				if eDVBCI_UI.getInstance().getState(schacht) == 2:
					caids.update(int(c) for c in schaechte.readCICaIds(schacht))
		except Exception as fehler:  # a receiver without a slot
			notiz("ci", type(fehler).__name__)
		MODUL.update(stand=monotonic(), caids=frozenset(caids))
	return MODUL["caids"]


def vom_modul(eigene):
	"""A CI module descrambles without the softcam, so there is no file with values. The module itself says which systems it knows.
	Only asked when the softcam has nothing for this channel and a picture is there."""
	caid = next((c for c in sorted({p[0] for p in eigene or ()}) if c in modul_caids()), None)
	if caid is None:
		return {}
	paket = next((name for name, caids in PAKETE.items() if caid in caids), "")
	return {"caid": "%04X" % caid, "reader": "CI  ·  " + paket if paket else "CI", "from": _t("CI module"), "protocol": "CI"}


def abgleichen(ref):
	# New channel: the file still belongs to the old one and only counts again once it has been rewritten
	if ref == lage["ref"]:
		return
	if not ist_stream(ref):
		notiz("new ref", ref[:60], "before", "" if ist_stream(lage["ref"]) else lage["ref"][:60], "waited %.1f" % (monotonic() - lage["seit"]))
	lage.update(ref=ref, seit=monotonic(), alt=lage["stempel"], gesperrt=False)
	try:
		eintrag = eServiceReference(ref)
		info = eServiceCenter.getInstance().info(eintrag)
		lage["gesperrt"] = bool(info and info.isCrypted(eintrag))
	except Exception:
		try:
			lage["gesperrt"] = bool(info and info.isCrypted())
		except Exception:
			pass


def angleichen(werte, roh):
	"""Other softcams and other ecminfo types of OSCam (CCcam, mgcamd, wicardd, camd3, gbox) name the same values differently."""
	if not werte.get("caid"):
		treffer = CAID.search(roh)
		if treffer:
			werte["caid"] = treffer.group(1)
	if not werte.get("prov"):
		werte["prov"] = werte.get("provider") or werte.get("provid") or ""
	quelle = werte.get("source", "")  # mgcamd: "net (newcamd at host:port)" or "emu"
	netz = NETZ.search(quelle)
	if not werte.get("protocol"):
		werte["protocol"] = werte.get("using") or (netz.group(1) if netz else quelle.split(" ")[0]) or werte.get("decode", "").split(" ")[0]
	if not werte.get("from"):
		werte["from"] = werte.get("address") or (netz.group(2) if netz else "") or ""
	if werte["protocol"].lower() in ("sci", "internal", "local", "card", "smartreader", "mouse") or werte["from"].startswith("/dev/"):
		werte["from"] = "local"
	if not werte.get("reader"):
		werte["reader"] = werte["protocol"]  # these formats do not name the reader: at least say how it is decoded
	if not werte.get("ecm time"):
		treffer = MSEC.search(roh)
		werte["ecm time"] = werte.get("response") or (treffer.group(1) if treffer else "")


def lesen(eigene=None):
	"""eigene: the (CAID, ECM PID) pairs of the channel on screen. With FCC the softcam descrambles the neighbours too, and all of
	them write the same file in turn: a file with the PID of another channel is not this channel's and is passed over."""
	werte = {}
	try:
		stempel = os.stat(DATEI).st_mtime_ns
		if stempel == lage["alt"]:
			return {}
		if stempel == lage["stempel"]:
			return lage["werte"]
		with open(DATEI, encoding="utf-8", errors="replace") as datei:
			roh = datei.read()
		for zeile in roh.splitlines():
			name, trenner, wert = zeile.partition(":")
			if trenner:
				werte[name.strip().lower()] = wert.strip()
		angleichen(werte, roh)
	except OSError:
		return {}
	if not werte.get("caid"):
		return {}  # half written, try again next time
	if eigene:
		try:
			paar = (int(werte["caid"], 16), int(werte.get("pid", "0"), 16))
		except ValueError:
			paar = (0, 0)
		if paar[1] and paar not in eigene:
			return gemerkt.get(lage["ref"], {})  # written for a neighbour
	lage.update(stempel=stempel, werte=werte)
	if len(gemerkt) > 300:
		gemerkt.clear()
	gemerkt[lage["ref"]] = dict(werte)  # with the time of the last key: it stays until the next one of this channel is measured
	return werte


FRISCH = 20  # seconds: OSCam writes the file with every key change, so a file this young is from now


def passend(info):
	"""Right after zapping the file was not rewritten yet, although picture and sound are there: with FCC the channel was descrambled
	before, and the softcam writes again only at the next key change. The file counts at once when it is young and its CAID and ECM
	PID are among those of this channel. Otherwise empty, and the wait goes on as before."""
	try:
		if time() - os.stat(DATEI).st_mtime > FRISCH:
			return {}
		werte = {}
		with open(DATEI, encoding="utf-8", errors="replace") as datei:
			roh = datei.read()
		for zeile in roh.splitlines():
			name, trenner, wert = zeile.partition(":")
			if trenner:
				werte[name.strip().lower()] = wert.strip()
		angleichen(werte, roh)
		caid = int(werte.get("caid", ""), 16)
		try:
			pid = int(werte.get("pid", "0"), 16)
		except ValueError:
			pid = 0
		paare = info.getInfoObject(iServiceInformation.sCAIDPIDs) or []
		if not pid or not paare:  # without the PID the CAID alone would also fit the neighbour on the same platform
			return {}
		return werte if any(p[0] == caid and p[1] == pid for p in paare) else {}
	except Exception:
		return {}


def verschluesselt(info):
	if info.getInfo(iServiceInformation.sIsCrypted) == 1:
		return True
	if info.getInfo(iServiceInformation.sVideoPID) > 0:
		return False  # the programme table is there and lists no encryption
	return lage["gesperrt"]  # right after zapping: what the channel list knows


def ist_stream(ref):
	return "//" in ref or "%3a//" in ref.lower()


VERKEHR = {"proben": [], "rate": None, "stand": 0, "ref": ""}


def datenrate(ref=""):
	"""What the box receives over the network, in Mbit/s. For a stream that is its bit rate. Many streams arrive in bursts with
	seconds of silence between them, so the rate is the mean of the last ten seconds, and a value stays for a quarter of a minute
	when a reading fails. A new channel starts a new measurement."""
	jetzt = monotonic()
	proben = VERKEHR["proben"]
	if ref != VERKEHR["ref"]:
		VERKEHR.update(ref=ref, rate=None, stand=0)
		del proben[:]
	if not proben or jetzt - proben[-1][0] >= 2:
		try:
			summe = 0
			with open("/proc/net/dev") as datei:
				for zeile in datei.readlines()[2:]:
					name, _, rest = zeile.partition(":")
					if not name.strip().startswith(("lo", "tun", "wg", "tap", "ppp", "sit", "ip6")):  # a tunnel would count twice
						summe += int(rest.split()[0])
			if proben and jetzt - proben[-1][0] > 12:  # the infobar was closed: old samples say nothing about now
				del proben[:]
			proben.append((jetzt, summe))
			while len(proben) > 2 and jetzt - proben[0][0] > 10:
				proben.pop(0)
			if len(proben) > 1 and proben[-1][0] - proben[0][0] >= 2:
				rate = (proben[-1][1] - proben[0][1]) * 8 / (proben[-1][0] - proben[0][0]) / 1e6
				if rate >= 0.1:
					VERKEHR.update(rate=rate, stand=jetzt)
		except (OSError, ValueError, IndexError):
			pass
	return VERKEHR["rate"] if jetzt - VERKEHR["stand"] < 15 else None


def bildformat(info):
	breit, hoch = info.getInfo(iServiceInformation.sVideoWidth), info.getInfo(iServiceInformation.sVideoHeight)
	if not (0 < breit < 20000 and 0 < hoch < 20000):
		return ""
	return f"{breit} × {hoch}{'p' if info.getInfo(iServiceInformation.sProgressive) == 1 else 'i'}"


def tonspur(service):
	try:
		spuren = service.audioTracks()
		spur = spuren.getTrackInfo(spuren.getCurrentTrack())
		art, sprache = spur.getDescription() or "", (spur.getLanguage() or "").split("/")[0].strip().lower()
	except Exception:
		return ""
	gross = art.upper()
	if "AC3+" in gross or "E-AC" in gross or "EAC3" in gross:
		art = "Dolby+"
	elif "AC3" in gross or "AC-3" in gross:
		art = "Dolby"
	elif "MPEG" in gross or "MP2" in gross:
		art = "Stereo"
	return "  ·  ".join(t for t in (art, _t(SPRACHEN.get(sprache, ""))) if t)


def system(werte):
	try:
		caid = int(werte.get("caid", ""), 16)
	except ValueError:
		return ""
	name = next((n for von, bis, n in SYSTEME if von <= caid <= bis), "")
	return f"{name} {caid:04X}".strip()


def lokal(werte):
	return werte.get("from", "").lower().startswith("local")


def server(werte):
	"""Address of another receiver or a card server, never shown on the screen."""
	wert = werte.get("from", "")
	return bool(wert) and not lokal(werte) and ("." in wert or ":" in wert or werte.get("protocol", "").lower().startswith(("cccam", "newcamd", "camd", "cs357", "cs378", "gbox", "mgcamd")))


def quelle(werte):
	"""Next to the name of the card or share: the own card, otherwise the package. The address would only repeat the name."""
	if lokal(werte):
		return _t("local card")
	if not server(werte):
		return werte.get("from", "")
	try:
		caid = int(werte.get("caid", ""), 16)
	except ValueError:
		caid = 0
	return next((paket for paket, caids in PAKETE.items() if caid in caids), _t("Server"))


def zeit(werte):
	# Depending on its settings OSCam writes milliseconds (312) or seconds (0.312)
	wert = werte.get("ecm time", "").split(" ")[0].replace(",", ".")
	try:
		return f"{round(float(wert) * 1000)} ms" if "." in wert else f"{int(wert)} ms"
	except ValueError:
		return ""


def text(art, werte):
	hops = werte.get("hops", "")
	if art == "Line":
		teile = (system(werte), werte.get("reader", ""), quelle(werte), f"Hops {hops}" if hops else "", zeit(werte))
		return "  ·  ".join(t for t in teile if t)
	return {
		"System": system(werte), "Provider": werte.get("prov", "").replace("0x", ""), "Reader": werte.get("reader", ""),
		"Source": quelle(werte), "Protocol": werte.get("protocol", ""), "Hops": hops, "Time": zeit(werte)
	}.get(art, "")


def zahl(wert, teiler):
	# Depending on the image, frequency and symbol rate come in kHz/symbols or already shortened
	try:
		wert = int(wert)
	except (TypeError, ValueError):
		return ""
	return str(round(wert / teiler)) if wert >= 100000 else str(wert)


def transponder(roh):
	if not roh:
		return ""
	daten = ConvertToHumanReadable(roh)
	teile = [daten.get("system") or roh.get("tuner_type") or ""]
	if "DVB-T" in str(roh.get("tuner_type")):
		teile.append(f"{zahl(roh.get('frequency'), 1000000)} MHz")
	else:
		teile.append(f"{zahl(roh.get('frequency'), 1000)} {daten.get('polarization_abbreviation') or ''}".strip())
		teile += [zahl(roh.get("symbol_rate"), 1000), str(daten.get("fec_inner") or ""), str(daten.get("modulation") or "")]
	pos = roh.get("orbital_position")
	if pos:
		teile.append(f"{(3600 - pos) / 10:.1f}° {_t('W')}" if pos > 1800 else f"{pos / 10:.1f}° {_t('E')}")
	return "  ·  ".join(t for t in teile if t).replace(".", ",")


def orbit(roh):
	"""Short form for the line below the channel name: 19.2° E, otherwise the kind of reception."""
	if not roh:
		return ""
	pos = roh.get("orbital_position")
	if pos:
		return (f"{(3600 - pos) / 10:.1f}° {_t('W')}" if pos > 1800 else f"{pos / 10:.1f}° {_t('E')}").replace(".", ",")
	return str(roh.get("tuner_type") or "")


def feld(art, werte, frei, stream, bild, ton):
	"""Returns text or an image number. Empty fields stay empty."""
	# a channel marked as scrambled that plays anyway: after the wait it gets picture and sound like a free one
	offen = frei or (not werte and monotonic() - lage["seit"] >= GEDULD)
	if art.startswith("Icon"):
		nr = int(art[4:])
		if nr == 1:
			return "1" if frei else "0"
		if nr in (8, 9):  # resolution and sound stand in the bar on every channel: 0 = icon, 1 = empty
			return "0" if (bild if nr == 8 else ton) else "1"
		ecm = text({2: "Reader", 3: "Source", 4: "Time", 5: "Hops", 6: "Protocol", 7: "Reader"}[nr], werte)
		if nr in (3, 4, 7):  # 0 = ECM icon, 1 = icon for free channels, 2 = empty
			return ("1" if (ton if nr == 4 else bild) else "2") if offen else ("0" if ecm else "2")
		return "0" if ecm and not frei else "1"
	if art == "NoticeShort" and frei and not stream:  # beside an open lock no word is needed
		return ""
	if art in ("Notice", "NoticeShort"):
		if frei:
			return _t("IPTV stream" if stream else "Free to air")
		if werte:
			return ""
		if bild:  # the decoder shows a picture, so the keys are there; only the softcam has not written its file yet
			return _t("Descrambled")
		return _t("Descrambling …" if monotonic() - lage["seit"] < GEDULD else "Not descrambled")
	if art in ("VideoAll", "AudioAll"):
		return bild if art == "VideoAll" else ton
	if art == "Lines":  # "1080i  ›  FHD": the lines of the picture and what they are called
		fund = re.search(r"(\d+)([pi])$", bild or "")
		if not fund:
			return ""
		hoch = int(fund.group(1))
		return "%s%s  ›  %s" % (hoch, fund.group(2), "UHD" if hoch >= 2000 else "FHD" if hoch >= 1000 else "HD" if hoch >= 700 else "SD")
	if art == "Video":
		return bild if offen else ""
	if art == "Audio":
		return ton if offen else ""
	if art == "Short1":
		return _t("Stream" if stream else "Free") if frei else system(werte) or (_t("Descrambled") if bild else _t("Wait …" if monotonic() - lage["seit"] < GEDULD else "Locked"))
	if art == "Short2":
		return bild if frei else text("Reader", werte)
	if art == "Short3":
		return ton if frei else text("Time", werte)
	return "" if frei else text(art, werte)


class LumenEcm(Poll, Converter):
	def __init__(self, token):
		Converter.__init__(self, token)
		Poll.__init__(self)
		self.type = token
		self.zuletzt = -10.0
		self.poll_interval = 300
		self.poll_enabled = True
		wachen()

	def poll(self):
		# Three times per second until the first values arrive, then once is enough.
		# Pixmap renderers only react to CHANGED_DEFAULT, not to CHANGED_POLL.
		jetzt = monotonic()
		if jetzt - lage["seit"] > 5 and jetzt - self.zuletzt < 1:
			return
		self.zuletzt = jetzt
		self.changed((self.CHANGED_DEFAULT,))

	@cached
	def getBoolean(self):
		# "Tuner": the channel comes from a tuner, not from a stream
		service = self.source.service
		info = service and service.info()
		stream = bool(info) and ist_stream(info.getInfoString(iServiceInformation.sServiceref) or "")
		return not stream if self.type == "Tuner" else stream

	boolean = property(getBoolean)

	@cached
	def getText(self):
		service = self.source.service
		info = service and service.info()
		if not info:
			return {"Icon1": "0", "Icon3": "2", "Icon4": "2", "Icon7": "2", "Icon8": "1", "Icon9": "1"}.get(self.type, "1") if self.type.startswith("Icon") else ""
		if self.type == "Transponder":
			return transponder(info.getInfoObject(iServiceInformation.sTransponderData))
		ref = info.getInfoString(iServiceInformation.sServiceref) or ""
		if self.type == "NameOrbit":  # "Das Erste HD  ·  19,2° E": the channel and where it comes from, in one line
			wo = "IPTV" if ist_stream(ref) else orbit(info.getInfoObject(iServiceInformation.sTransponderData))
			name = (info.getName() or "").replace("\xc2\x86", "").replace("\xc2\x87", "").replace("\x86", "").replace("\x87", "").strip()
			return "  ·  ".join(x for x in (name, wo) if x)
		if self.type == "Orbit":
			return "IPTV" if ist_stream(ref) else orbit(info.getInfoObject(iServiceInformation.sTransponderData))
		if self.type == "Rate":  # a stream has no tuner: its bit rate stands in the place of the tuner letters
			rate = datenrate(ref) if ist_stream(ref) else None
			return ("%.1f" % rate).replace(".", "." if _t("OFF") == "OFF" else ",") + " Mbit/s" if rate and rate >= 0.1 else ""
		abgleichen(ref)
		stream = ist_stream(ref)
		frei = stream or not verschluesselt(info)
		try:
			eigene = {(p[0], p[1]) for p in (info.getInfoObject(iServiceInformation.sCAIDPIDs) or [])}
		except Exception:
			eigene = None
		werte = {} if frei else lesen(eigene) or gemerkt.get(ref, {}) or passend(info) or vom_paar(eigene)
		if not frei and not werte and monotonic() - lage["seit"] >= 3 and bildformat(info):  # the softcam gets three seconds to write its file
			werte = vom_modul(eigene)
		if not frei and not werte and self.type in ("Notice", "NoticeShort", "System", "Short1"):
			try:
				paare = [("%04X" % p[0], "%04X" % p[1]) for p in (info.getInfoObject(iServiceInformation.sCAIDPIDs) or [])]
			except Exception as fehler:
				paare = type(fehler).__name__
			notiz("empty", self.type, "since %.1f" % (monotonic() - lage["seit"]), "stamp=alt" if lage["stempel"] == lage["alt"] else "stamp new", "pairs", paare)
		if self.type == "Line":
			return _t("Free to air") if frei else text("Line", werte) or _t("Scrambled, no ECM data")
		immer = self.type in ("VideoAll", "AudioAll", "Lines", "Icon8", "Icon9")  # these stand next to the ECM values, not in their place
		return feld(self.type, werte, frei, stream, bildformat(info) if immer or not werte else "", tonspur(service) if immer or not werte else "")

	text = property(getText)

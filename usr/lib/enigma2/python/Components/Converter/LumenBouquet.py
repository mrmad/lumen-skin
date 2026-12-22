# Lumen: what is inside the folder marked in the channel list. A bouquet, a provider or a satellite has no
# programme of its own, so the right side shows its channels and what is on there right now.
# In the skin: <convert type="LumenBouquet">Name</convert>, Count, Heading, More, Channel,3  Title,3  Progress,3
# As a condition: IsFolder, Row,3 (the row exists). The folder is read once and kept for a short while,
# as some forty widgets ask for the same data.
from time import time

try:
	from enigma import eEPGCache, eServiceCenter, eServiceReference
	from Components.Converter.Converter import Converter
	from Components.Element import cached
	from Components.Converter.LumenText import t
except ImportError:  # test on a computer
	Converter, cached, t = object, (lambda f: f), (lambda wort, kurz=None: wort)
	eEPGCache = eServiceCenter = eServiceReference = None

ZEILEN = 10
DAUER = 20  # seconds a folder stays in memory
IS_DIRECTORY, IS_MARKER, IS_INVISIBLE = 1, 64, 512
_merker = {"ref": None, "zeit": 0, "daten": None}


def sauber(name):
	return (name or "").replace("\xc2\x86", "").replace("\xc2\x87", "").replace("\x86", "").replace("\x87", "").strip()


def merkmale(ref):
	try:
		return int(ref.split(":")[1])
	except (IndexError, ValueError):
		return 0


def sendung(ref, jetzt):
	"""Title and progress in percent of what is on, or an empty title."""
	try:
		ereignis = eEPGCache.getInstance().lookupEventTime(eServiceReference(ref), -1)
		if ereignis is None:
			return "", 0
		dauer = ereignis.getDuration()
		teil = int((jetzt - ereignis.getBeginTime()) * 100 / dauer) if dauer > 0 else 0
		return ereignis.getEventName() or "", max(0, min(100, teil))
	except Exception:
		return "", 0


def ordnen(name, inhalt, jetzt, programm=sendung):
	"""inhalt: (reference, name) of every entry. Channels count; a folder that only holds folders lists those."""
	sender = [(r, sauber(n)) for r, n in inhalt if not merkmale(r) & (IS_DIRECTORY | IS_MARKER | IS_INVISIBLE)]
	if sender:
		zeilen = [(n,) + tuple(programm(r, jetzt)) for r, n in sender[:ZEILEN]]
		anzahl, art = len(sender), "Channels"
	else:
		ordner = [sauber(n) for r, n in inhalt if merkmale(r) & IS_DIRECTORY and not merkmale(r) & IS_INVISIBLE]
		zeilen = [(n, "", 0) for n in ordner[:ZEILEN] if n]
		anzahl, art = len(ordner), "Folders"
	return {"name": sauber(name), "anzahl": anzahl, "art": art, "zeilen": zeilen, "mehr": max(0, anzahl - len(zeilen)),
		"laeuft": any(z[1] for z in zeilen)}


def lesen(ref):
	"""Data of the folder behind this reference, None for a channel."""
	if ref is None or not ref.flags & eServiceReference.isDirectory:
		return None
	schluessel, jetzt = ref.toString(), time()
	if _merker["ref"] == schluessel and jetzt - _merker["zeit"] < DAUER:
		return _merker["daten"]
	try:
		zentrale = eServiceCenter.getInstance()
		info = zentrale.info(ref)
		liste = zentrale.list(ref)
		inhalt = liste.getContent("SN", True) if liste else []
		daten = ordnen(info.getName(ref) if info else "", inhalt or [], jetzt)
	except Exception as fehler:
		print("[Lumen] folder", type(fehler).__name__)
		daten = None
	_merker.update(ref=schluessel, zeit=jetzt, daten=daten)
	return daten


class LumenBouquet(Converter):
	def __init__(self, token):
		Converter.__init__(self, token)
		teile = [x.strip() for x in (token or "").split(",")]
		self.art = teile[0]
		self.zeile = int(teile[1]) - 1 if len(teile) > 1 and teile[1].isdigit() else 0

	def daten(self):
		return lesen(getattr(self.source, "service", None))

	def reihe(self, d):
		return d["zeilen"][self.zeile] if d and 0 <= self.zeile < len(d["zeilen"]) else None

	@cached
	def getText(self):
		d = self.daten()
		if not d:
			return ""
		if self.art == "Name":
			return d["name"]
		if self.art == "Count":
			return "%d %s" % (d["anzahl"], t(d["art"]))
		if self.art == "Heading":
			return t("ON NOW") if d["laeuft"] else t(d["art"]).upper()
		if self.art == "More":
			return "+ %d" % d["mehr"] if d["mehr"] else ""
		reihe = self.reihe(d)
		if reihe and self.art == "Channel":
			return reihe[0]
		if reihe and self.art == "Title":
			return reihe[1]
		return ""

	text = property(getText)

	@cached
	def getBoolean(self):
		d = self.daten()
		if self.art == "IsFolder":
			return d is not None
		if self.art in ("Row", "Progress"):  # the bar with its track: only where a programme is known
			reihe = self.reihe(d)
			return bool(reihe and reihe[1])
		return False

	boolean = property(getBoolean)

	@cached
	def getValue(self):
		reihe = self.reihe(self.daten())
		return reihe[2] if reihe else 0

	value = property(getValue)
	range = 100

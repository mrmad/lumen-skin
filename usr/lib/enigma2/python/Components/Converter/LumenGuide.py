# Lumen: more of the programme guide for the infobars, read from the EPG of the box.
# In the skin: <convert type="LumenGuide">After</convert>   the programme after next: "22:15  Title"
#              <convert type="LumenGuide">Evening</convert> five more programmes of this channel after those two, one per line
#              <convert type="LumenGuide">AlsoOn</convert>  where the running programme is on as well, or again today
#              NextTimes and NextTitles (three lines each), PrimeLabel, PrimeTime, PrimeTitle (20:15 today or tomorrow),
#              Length, Audio, Recording, Left (minutes), Ends, Again, NextTime1..3, NextTitle1..3,
#              Story (source session.Event_Now: the description without genre, year, age rating in front)
# The source is session.CurrentService or session.Event_Now; the channel is the one that is playing.
import re
from time import localtime, mktime, strftime, time

try:
	from enigma import eEPGCache
	import NavigationInstance
	from Components.Converter.Converter import Converter
	from Components.Converter.Poll import Poll
	from Components.Element import cached
	from Components.Converter.LumenText import t
except ImportError:  # test on a computer
	Converter, cached, t = object, (lambda f: f), (lambda wort, kurz=None: wort)
	Poll = type("Poll", (), {})
	eEPGCache = NavigationInstance = None

DAUER = 20  # seconds an answer is kept: several widgets ask, and the search through the whole EPG costs time
_merker = {}
LIVE = ("Audio", "VideoTech", "AudioCount", "Track", "Recording")


def uhr(sekunden):
	return strftime("%H:%M", localtime(sekunden))


def kommend(ref, jetzt):
	"""[(begin, title)] of this channel from now on, the running programme first."""
	liste = eEPGCache.getInstance().lookupEvent(["BT", (ref, 0, jetzt, 600)]) or []
	return [(beginn, titel) for beginn, titel in liste if titel]


def auch_auf(ref, titel, jetzt):
	"""Other channels that show a programme with exactly this title now or later today. Streams are left out:
	they carry the same channels a second time."""
	if len(titel) < 4:
		return ""
	epg = eEPGCache.getInstance()
	treffer = epg.search(("RBN", 60, eEPGCache.EXAKT_TITLE_SEARCH, titel, eEPGCache.NO_CASE_CHECK)) or []
	eigen = ":".join(ref.split(":")[:10])
	try:  # "SAT.1 HD Austria" next to "SAT.1 HD" is the same channel once more
		from ServiceReference import ServiceReference
		stamm = re.sub(r"\b(u?hd|sd)\b.*$", "", ServiceReference(ref).getServiceName().lower()).strip()
	except Exception:
		stamm = ""
	morgen = jetzt + 36 * 3600
	gesehen, teile = set(), []
	for anderer, beginn, name in sorted(treffer, key=lambda x: x[1]):
		kurz = ":".join(anderer.split(":")[:10])
		name = (name or "").replace("\xc2\x86", "").replace("\xc2\x87", "").replace("\x86", "").replace("\x87", "").strip()
		if kurz == eigen and beginn <= jetzt + 60 or "%3a" in anderer.lower() or "://" in anderer or not name or "SID 0x" in name or (stamm and kurz != eigen and name.lower().startswith(stamm)):
			continue  # the running programme itself, streams, channels without a real name
		if beginn > morgen or (kurz, beginn) in gesehen or name in [n for n, _ in teile] and kurz != eigen:
			continue
		gesehen.add((kurz, beginn))
		wann = uhr(beginn) if localtime(beginn)[:3] == localtime(jetzt)[:3] else strftime("%a %H:%M", localtime(beginn))
		teile.append((name if kurz != eigen else t("again"), wann if beginn > jetzt else t("now")))
		if len(teile) == 3:
			break
	return "  ·  ".join("%s %s" % teil for teil in teile)


def hauptabend(ref, jetzt):
	"""(word, line) for 20:15: today while it is still ahead, otherwise tomorrow."""
	tag = list(localtime(jetzt))
	tag[3:6] = 20, 15, 0
	ziel = int(mktime(tuple(tag)))
	morgen = ziel <= jetzt + 60
	if morgen:
		ziel += 86400
	fund = eEPGCache.getInstance().lookupEvent(["BT", (ref, 0, ziel + 120, 0)]) or []
	if not fund or not fund[0][1]:
		return "", "", ""
	return t("TOMORROW" if morgen else "TONIGHT"), uhr(fund[0][0]), fund[0][1]


def tonspuren():
	"""All sound tracks of the channel: "German (Dolby)  ·  English (Stereo)"."""
	from Components.Converter.LumenEcm import SPRACHEN
	spuren = NavigationInstance.instance.getCurrentService().audioTracks()
	teile = []
	for nr in range(min(spuren.getNumberOfTracks(), 4)):
		spur = spuren.getTrackInfo(nr)
		art, sprache = (spur.getDescription() or "").upper(), (spur.getLanguage() or "").split("/")[0].strip().lower()
		art = "Dolby+" if "AC3+" in art or "E-AC" in art or "EAC3" in art else "Dolby" if "AC3" in art or "AC-3" in art else "Stereo" if "MPEG" in art or "MP2" in art else ""
		name = t(SPRACHEN.get(sprache, "")) or sprache.upper()
		teile.append(("%s (%s)" % (name, art)) if name and art else name or art)
	return "  ·  ".join(x for x in teile if x)


CODECS = {0: "MPEG-2", 1: "H.264", 2: "H.263", 3: "VC-1", 4: "MPEG-4", 5: "VC-1 SM", 6: "MPEG-1", 7: "H.265", 8: "VP8", 9: "VP9", 10: "XviD", 16: "AVS", 17: "VP6", 20: "Spark", 40: "AVS2"}


def bildtechnik():
	"""Codec and frame rate of the picture: "H.264 · 50 fps"."""
	from enigma import iServiceInformation
	info = NavigationInstance.instance.getCurrentService().info()
	art, rate = info.getInfo(iServiceInformation.sVideoType), info.getInfo(iServiceInformation.sFrameRate)
	teile = [CODECS.get(art, "")]
	if 1000 < rate < 240000:
		teile.append("%d fps" % ((rate + 500) // 1000))
	return "  ·  ".join(x for x in teile if x)


def tonzaehler():
	"""Which sound track plays: "1 / 2". Empty with a single track."""
	spuren = NavigationInstance.instance.getCurrentService().audioTracks()
	anzahl = spuren.getNumberOfTracks()
	return "Audio  %d / %d" % (spuren.getCurrentTrack() + 1, anzahl) if anzahl > 1 else "Audio"


def aufnahmen():
	"""What the receiver records right now: "Channel  ·  Programme"."""
	teile = []
	for timer in NavigationInstance.instance.RecordTimer.timer_list:
		if timer.isRunning() and not timer.justplay:
			teile.append("  ·  ".join(x for x in (timer.service_ref.getServiceName(), timer.name) if x))
	return "   |   ".join(teile[:2])


VORSPANN = re.compile(r"^(altersfreigabe|fsk|freigegeben)\b|^\(?(wh|wdh|wiederholung)\b|^[^.!?]{3,60}\b(19|20)\d\d\)?\.?$|^\d+ min\.?$", re.I)


NACHSPANN = re.compile(r"^(regie|drehbuch|buch|kamera|musik|produktion|produzent|schnitt|director|regia)\s*:", re.I)


def geschichte(ereignis):
	"""The description without what the broadcaster puts in front of it: genre, country and year, age rating, the
	note about a repeat. Those stand in the chips; here the story starts with its first sentence."""
	kurz, lang = (ereignis.getShortDescription() or "").strip(), (ereignis.getExtendedDescription() or "").strip()
	zeilen = [z.strip() for z in ((kurz + "\n" + lang) if kurz and kurz not in lang else lang or kurz).split("\n")]
	titel = (ereignis.getEventName() or "").strip().lower()
	kopf = 0
	while kopf < min(len(zeilen) - 1, 5) and (not zeilen[kopf] or zeilen[kopf].lower() == titel or VORSPANN.search(zeilen[kopf])):
		kopf += 1
	rest = [z for z in zeilen[kopf:] if not NACHSPANN.search(z)]  # the crew list at the end is not part of the story
	return "\n".join(rest).strip()


def wieder(ref, titel, jetzt):
	"""When this channel shows the running programme again within the next days: "again Sa 22:40"."""
	if len(titel) < 4:
		return ""
	eigen = ":".join(ref.split(":")[:10])
	treffer = eEPGCache.getInstance().search(("RB", 40, eEPGCache.EXAKT_TITLE_SEARCH, titel, eEPGCache.NO_CASE_CHECK)) or []
	zeiten = sorted(beginn for anderer, beginn in treffer if ":".join(anderer.split(":")[:10]) == eigen and beginn > jetzt + 60)
	if not zeiten:
		return ""
	beginn = zeiten[0]
	return t("again") + "  " + (uhr(beginn) if localtime(beginn)[:3] == localtime(jetzt)[:3] else strftime("%a %H:%M", localtime(beginn)))


def text(art, ref):
	jetzt = int(time())
	if art in ("Left", "Ends", "Again"):
		fund = eEPGCache.getInstance().lookupEvent(["BDT", (ref, 0, jetzt, 0)]) or []
		if not fund or not fund[0][1]:
			return ""
		beginn, dauer, titel = fund[0]
		if art == "Left":
			return str(max(0, (beginn + dauer - jetzt + 59) // 60))
		return "%s  %s" % (t("ends"), uhr(beginn + dauer)) if art == "Ends" else wieder(ref, titel or "", jetzt)
	if art[:8] in ("NextTime", "NextTitl") and art[-1].isdigit():  # NextTime1 to 3, NextTitle1 to 3: one line each
		liste, nr = kommend(ref, jetzt), int(art[-1])
		return (uhr(liste[nr][0]) if art.startswith("NextTime") else liste[nr][1]) if len(liste) > nr else ""
	if art == "Audio":
		return tonspuren()
	if art == "VideoTech":
		return bildtechnik()
	if art == "AudioCount":
		return tonzaehler()
	if art == "Track":  # the track that plays: "Dolby  ·  German"
		from Components.Converter.LumenEcm import tonspur
		return tonspur(NavigationInstance.instance.getCurrentService())
	if art == "Recording":
		return aufnahmen()
	if art in ("PrimeLabel", "PrimeTime", "PrimeTitle"):
		return hauptabend(ref, jetzt)[("PrimeLabel", "PrimeTime", "PrimeTitle").index(art)]
	if art == "Length":  # "+67 Min. of 155": what is left of the running programme and how long it is
		fund = eEPGCache.getInstance().lookupEvent(["BD", (ref, 0, jetzt, 0)]) or []
		if not fund or not fund[0][1]:
			return ""
		beginn, dauer = fund[0]
		return "+%d Min. %s %d" % (max(0, (beginn + dauer - jetzt + 59) // 60), t("of"), dauer // 60)
	liste = kommend(ref, jetzt)
	if art == "NextTimes":  # times and titles as two blocks of three lines, so that the titles stand in one column
		return "\n".join(uhr(beginn) for beginn, titel in liste[1:4])
	if art == "NextTitles":
		return "\n".join(titel for beginn, titel in liste[1:4])
	if art == "After":
		return "%s  %s" % (uhr(liste[2][0]), liste[2][1]) if len(liste) > 2 else ""
	if art == "Evening":
		return "\n".join("%s   %s" % (uhr(beginn), titel) for beginn, titel in liste[3:8])  # next and the one after stand in their own lines
	if art == "AlsoOn":
		return auch_auf(ref, liste[0][1], jetzt) if liste and liste[0][0] <= jetzt else ""
	return ""


def laufende_sendung(quelle):
	"""The event of the source this converter hangs on, through other converters."""
	while quelle is not None and not hasattr(quelle, "event"):
		quelle = getattr(quelle, "source", None)
	return getattr(quelle, "event", None)


class LumenGuide(Poll, Converter):
	def __init__(self, type):
		Converter.__init__(self, type)
		Poll.__init__(self)
		self.type = type
		if type == "Left":  # counts down: asked again when the bar appears and while it stands
			self.poll_interval = 15000
			self.poll_enabled = True

	def poll(self):
		if self.type == "Left":
			self.changed((self.CHANGED_DEFAULT,))

	@cached
	def getBoolean(self):
		"""Whether there is a programme at all: a channel without a guide shows no empty marks."""
		return laufende_sendung(self.source) is not None

	boolean = property(getBoolean)

	@cached
	def getText(self):
		try:
			if self.type.startswith("Word:"):  # a word of the skin that goes together with the programme
				from Components.Converter.LumenText import t as wort
				return wort(self.type[5:])
			if self.type == "Title":  # without a guide the name of the channel stands in the place of the title
				ereignis = laufende_sendung(self.source)
				titel = ereignis and ereignis.getEventName()
				if not titel:
					info = NavigationInstance.instance.getCurrentService()
					info = info and info.info()
					titel = info and info.getName()
				return titel or ""
			if self.type == "Story":
				ereignis = getattr(self.source, "event", None)
				return geschichte(ereignis) if ereignis else ""
			if self.type == "Left":  # the running programme itself knows its end, also before the EPG holds the channel
				ereignis = getattr(self.source, "event", None)
				if ereignis and ereignis.getBeginTime() and ereignis.getDuration():
					return str(max(0, int(ereignis.getBeginTime() + ereignis.getDuration() - time() + 59) // 60))
			ref = NavigationInstance.instance.getCurrentlyPlayingServiceReference()
			ref = ref and ref.toString()
			if not ref:
				return ""
			if self.type in LIVE:  # what the receiver plays right now: asked every time, an answer from the moment of zapping would be the old channel's
				return text(self.type, ref)
			schluessel, jetzt = (self.type, ref), time()
			if schluessel not in _merker or jetzt - _merker[schluessel][0] > DAUER:
				if len(_merker) > 40:
					_merker.clear()
				antwort = text(self.type, ref)
				if not antwort:  # right after zapping the EPG may not hold the channel yet: ask again next time
					return antwort
				_merker[schluessel] = (jetzt, antwort)
			return _merker[schluessel][1]
		except Exception as fehler:
			print("[LumenGuide]", self.type, type(fehler).__name__)
			return ""

	text = property(getText)

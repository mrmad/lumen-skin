# Lumen: shows how the receiver reaches the internet. VPN names the active tunnel (wg0, tun0 ...), IP the address in the home network.
# If a local status service runs on port 8011, provider, place and public address come from there and nothing else is asked.
# Without it the public address, its provider and its place are asked from ipinfo.io, in the background and at most every ten minutes.
# That also shows a VPN that runs on the router, which the receiver itself cannot see.
# Types: VPN, IP
import json
import os
import socket
from threading import Thread
from time import time
from urllib.request import Request, urlopen

from Components.Converter.Converter import Converter
from Components.Converter.Poll import Poll
from Components.Converter.LumenText import t as _t
from Components.Element import cached

ADRESSE = "http://127.0.0.1:8011/status"
HALTBAR = 60
AUSKUNFT = "https://ipinfo.io/json"
AUSSEN = ("https://api.ipify.org", "https://icanhazip.com")
AUSSEN_HALTBAR = 600
GRUEN, ROT = r"\c005EE08A", r"\c00EF4458"
stand = {"zeit": 0, "laeuft": False, "daten": None, "aussen": "", "aussen_netz": "", "aussen_zeit": 0, "aussen_tunnel": None}


def holen():
	# Runs in the background so that the interface never waits for the network
	try:
		with urlopen(ADRESSE, timeout=8) as antwort:
			stand["daten"] = json.load(antwort)
	except Exception:
		stand["daten"] = {}
		aussen()
	stand["zeit"] = time()
	stand["laeuft"] = False


PLATZ = 22  # characters the field in the infobar holds at its font size


def kurz(name, ort):
	# Provider first. The place only if both fit the field; a cut-off place helps nobody.
	name, ort = str(name or "").strip(), str(ort or "").strip()
	lang = "  ·  ".join(x for x in (name, ort) if x)
	return lang if len(lang) <= PLATZ else (name or ort)[:PLATZ]


def aktiv(name):
	# Some kernels always carry idle devices such as tunl0. Only a device that is switched on counts.
	try:
		with open(f"/sys/class/net/{name}/flags") as datei:
			return bool(int(datei.read().strip(), 16) & 1)
	except (OSError, ValueError):
		return False


def auskunft(adresse_alt):
	"""Provider and place of the public address. A VPN exit is shared by many, so one service alone is often over its free
	limit there: three are asked in turn, the first answer counts."""
	def ipinfo(d):
		org = str(d.get("org", ""))
		return d.get("ip"), org.partition(" ")[2] if org.startswith("AS") else org, d.get("city")

	def ipwho(d):
		return d.get("ip"), (d.get("connection") or {}).get("isp") or (d.get("connection") or {}).get("org"), d.get("city")

	def ipapi(d):
		return d.get("ip"), d.get("org"), d.get("city")

	for ziel, lesen in ((AUSKUNFT, ipinfo), ("https://ipwho.is/", ipwho), ("https://ipapi.co/json/", ipapi)):
		try:
			with urlopen(Request(ziel, headers={"User-Agent": "LumenSkin/1.0 (Enigma2)"}), timeout=6) as antwort:
				adresse, name, ort = lesen(json.load(antwort))
			socket.inet_aton(str(adresse))
			if name:
				return adresse, kurz(name, ort)
		except Exception:
			continue
	return "", ""


def aussen():
	# Only without the local status service. Asked again when the tunnel changes, otherwise every ten minutes.
	jetzt = tunnel()
	if stand["aussen_tunnel"] == jetzt and time() - stand["aussen_zeit"] < AUSSEN_HALTBAR:
		return
	adresse, netz = auskunft(stand["aussen"])
	for ziel in () if adresse else AUSSEN:
		try:
			with urlopen(ziel, timeout=6) as antwort:
				text = antwort.read(64).decode("ascii", "ignore").strip()
			socket.inet_aton(text)
			adresse = text
			break
		except Exception:
			continue
	if not netz and adresse and adresse == stand["aussen"]:
		netz = stand["aussen_netz"]  # same address as before: what was known about it still holds
	stand["aussen"], stand["aussen_netz"], stand["aussen_zeit"], stand["aussen_tunnel"] = adresse, netz, time(), jetzt
	if adresse and not netz:
		stand["aussen_zeit"] = time() - AUSSEN_HALTBAR + 60  # nobody answered: ask again in a minute, not in ten


def tunnel():
	try:
		return next((n for n in sorted(os.listdir("/sys/class/net")) if n.startswith(("wg", "tun", "tap", "ppp")) and n != "tunl0" and aktiv(n)), "")
	except OSError:
		return ""


def heimadresse():
	# Only looks up the local route, nothing is sent
	try:
		with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
			s.connect(("192.0.2.1", 9))
			return s.getsockname()[0]
	except OSError:
		return ""


def anstossen():
	if not stand["laeuft"] and time() - stand["zeit"] > HALTBAR:
		stand["laeuft"] = True
		Thread(target=holen, daemon=True).start()


def anzeige(art, daten):
	if daten is None:
		return _t("checking")
	aus = daten.get("ausgang") or {}
	if not daten:  # no status service
		if art == "IP":
			return stand["aussen"] or heimadresse() or _t("unknown")
		if tunnel():
			return f"{GRUEN}{stand['aussen_netz'] or tunnel()}"
		# no tunnel on the receiver: a VPN on the router is still possible, so the provider of the public address is named plainly
		# Without an answer about the address nothing is known: that is not "off", so it is not shown in red
		return stand["aussen_netz"] or (_t("unknown") if stand["aussen"] else f"{ROT}{_t('OFF')}")
	if not aus.get("ip"):
		return _t("unknown")
	if art == "IP":
		return aus["ip"]
	if not daten.get("tunnel"):
		return f"{ROT}{_t('OFF')}"
	name = aus.get("org", "").partition(" ")[2] or aus.get("org", "")
	return f"{GRUEN}" + kurz(name, aus.get("ort", ""))


class LumenNetwork(Poll, Converter):
	def __init__(self, token):
		Converter.__init__(self, token)
		Poll.__init__(self)
		self.type = token
		self.poll_interval = 2000
		self.poll_enabled = True

	@cached
	def getText(self):
		anstossen()
		return anzeige(self.type, stand["daten"])

	text = property(getText)

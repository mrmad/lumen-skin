# Lumen: shows how the receiver reaches the internet. VPN names the active tunnel (wg0, tun0 ...), IP the address in the home network.
# No outside service is asked. If a local status service runs on port 8011, provider, place and public address come from there.
# Types: VPN, IP
import json
import os
import socket
from threading import Thread
from time import time
from urllib.request import urlopen

from Components.Converter.Converter import Converter
from Components.Converter.Poll import Poll
from Components.Converter.LumenText import t as _t
from Components.Element import cached

ADRESSE = "http://127.0.0.1:8011/status"
HALTBAR = 60
GRUEN, ROT = r"\c005EE08A", r"\c00EF4458"
stand = {"zeit": 0, "laeuft": False, "daten": None}


def holen():
	# Runs in the background so that the interface never waits for the network
	try:
		with urlopen(ADRESSE, timeout=8) as antwort:
			stand["daten"] = json.load(antwort)
	except Exception:
		stand["daten"] = {}
	stand["zeit"] = time()
	stand["laeuft"] = False


def tunnel():
	try:
		return next((n for n in sorted(os.listdir("/sys/class/net")) if n.startswith(("wg", "tun", "tap", "ppp"))), "")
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
			return heimadresse() or _t("unknown")
		return f"{GRUEN}{tunnel()}" if tunnel() else f"{ROT}{_t('OFF')}"
	if not aus.get("ip"):
		return _t("unknown")
	if art == "IP":
		return aus["ip"]
	if not daten.get("tunnel"):
		return f"{ROT}{_t('OFF')}"
	name = aus.get("org", "").partition(" ")[2] or aus.get("org", "")
	return f"{GRUEN}" + "  ·  ".join(t for t in (name, aus.get("ort", "")) if t)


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

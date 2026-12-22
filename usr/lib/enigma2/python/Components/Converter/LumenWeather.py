# Lumen: weather from Open-Meteo (no account, no key) for the place set on the receiver.
# Types: Place, Temp, Text, Icon, Today, and Day1-3, Icon1-3, Temp1-3 for the next days.
# Icon returns a number for the pixmaps attribute of the skin: sun, moon, partly, clouds, fog, rain, snow, storm.
import json
import re
from datetime import date
from threading import Thread
from time import time
from urllib.request import urlopen

from Components.Converter.Converter import Converter
from Components.Converter.Poll import Poll
from Components.Converter.LumenText import t as _t
from Components.Element import cached

EINSTELLUNGEN = "/etc/enigma2/settings"
ORT = "/etc/enigma2/lumen_place.json"
HALTBAR, NOCHMAL = 1800, 120
OHNE_BILD = "99"
TAGE = "Mon,Tue,Wed,Thu,Fri,Sat,Sun"
stand = {"naechste": 0, "laeuft": False, "daten": None, "ort": ""}


def eigener_ort():
	# The place chosen in Lumen (setup assistant or settings) comes first
	try:
		with open(ORT, encoding="utf-8") as datei:
			o = json.load(datei)
		return str(o["name"]), float(o["lon"]), float(o["lat"])
	except (OSError, ValueError, KeyError, TypeError):
		return None


def ort_lesen(zeilen):
	# Line: config.plugins.OAWeather.weatherlocation=('place, country', longitude, latitude)
	for zeile in zeilen:
		t = re.match(r"config\.plugins\.OAWeather\.weatherlocation=\((['\"])(.*?)\1,\s*(-?[\d.]+),\s*(-?[\d.]+)\)", zeile)
		if t:
			return t.group(2).split(",")[0], float(t.group(3)), float(t.group(4))
	return None


def holen():
	# Runs in the background so that the interface never waits for the network
	warten = NOCHMAL
	try:
		ort = eigener_ort()
		if not ort:
			with open(EINSTELLUNGEN, encoding="utf-8", errors="replace") as datei:
				ort = ort_lesen(datei)
		if ort:
			# Rounded to one decimal: good enough for the weather and gives no address away
			adresse = (f"https://api.open-meteo.com/v1/forecast?latitude={ort[2]:.1f}&longitude={ort[1]:.1f}"
				"&current=temperature_2m,weather_code,is_day&daily=weather_code,temperature_2m_max,temperature_2m_min"
				"&timezone=auto&forecast_days=4")
			with urlopen(adresse, timeout=10) as antwort:
				stand["daten"] = json.load(antwort)
			stand["ort"] = ort[0]
			warten = HALTBAR
	except Exception as fehler:
		print(f"[LumenWeather] {fehler}")
	stand["naechste"] = time() + warten
	stand["laeuft"] = False


def anstossen():
	if not stand["laeuft"] and time() > stand["naechste"]:
		stand["laeuft"] = True
		Thread(target=holen, daemon=True).start()


def deuten(code, tag=True):
	# WMO weather code -> (icon number, text)
	if code <= 1:
		return (0 if tag else 1), ("Sunny" if tag else "Clear")
	if code == 2:
		return (2 if tag else 3), "Mostly sunny" if tag else "Cloudy"
	if code == 3:
		return 3, "Overcast"
	if code in (45, 48):
		return 4, "Fog"
	if code in (56, 57, 66, 67):
		return 5, "Freezing rain"
	if code in (71, 73, 75, 77, 85, 86):
		return 6, "Snow"
	if code >= 95:
		return 7, "Thunderstorm"
	return 5, "Drizzle" if code < 60 else "Showers" if code in (80, 81, 82) else "Rain"


def grad(wert):
	return f"{int(round(wert)) or 0}°C"


def anzeige(art, daten, ort=""):
	bild = art.startswith("Icon")
	try:
		if art == "Place":
			return ort
		jetzt, tage = daten["current"], daten["daily"]
		nr = int(art[-1]) if art[-1].isdigit() else 0
		if nr:
			if art.startswith("Day"):
				return _t(TAGE).split(",")[date.fromisoformat(tage["time"][nr]).weekday()]
			if bild:
				return str(deuten(tage["weather_code"][nr])[0])
			return f"{grad(tage['temperature_2m_max'][nr])} / {grad(tage['temperature_2m_min'][nr])}"
		if art == "Today":
			return f"{grad(tage['temperature_2m_max'][0])} / {grad(tage['temperature_2m_min'][0])}"
		if art == "Temp":
			return grad(jetzt["temperature_2m"])
		symbol, text = deuten(jetzt["weather_code"], bool(jetzt["is_day"]))
		return str(symbol) if bild else _t(text)
	except (KeyError, IndexError, TypeError, ValueError):
		return OHNE_BILD if bild else ""


class LumenWeather(Poll, Converter):
	def __init__(self, token):
		Converter.__init__(self, token)
		Poll.__init__(self)
		self.type = token
		self.poll_interval = 5000
		self.poll_enabled = True

	def poll(self):  # pixmap renderers only react to CHANGED_DEFAULT, not to CHANGED_POLL
		self.changed((self.CHANGED_DEFAULT,))

	@cached
	def getText(self):
		anstossen()
		return anzeige(self.type, stand["daten"], stand["ort"])

	text = property(getText)

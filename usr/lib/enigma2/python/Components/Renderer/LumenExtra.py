# Lumen: more about the running programme than its poster: the logo of the title, the cast with portraits and
# a line of facts (year, country, genre, rating). Asked once per title at TMDB (and fanart.tv for the logo, if a
# key is set), kept on the drive next to the posters.
# In the skin: <widget source="session.Event_Now" render="LumenExtra" art="logo" …>   <convert type="EventName">Name</convert>
#              render="LumenExtra" art="chips"   age rating, year, country, genres, rating and length as one row of chips
#              render="LumenExtra" art="stream"  the logos of the services that stream it
#              render="LumenExtraText" art="facts" / "second" / "with" / "stream"   the texts to them
import json
import os
from hashlib import md5
from threading import Thread
from time import time
from urllib.parse import quote
from urllib.request import Request, urlopen

try:
	from enigma import ePixmap, eTimer
	from Components.Renderer.Renderer import Renderer
	from Tools.LoadPixmap import LoadPixmap
except ImportError:  # test on a computer
	Renderer, ePixmap, eTimer, LoadPixmap = object, None, None, None

STAND = 4  # raised when more is asked: older answers are fetched again
STAAT = {"de": "DE", "it": "IT", "en": "GB", "fr": "FR", "es": "ES", "ru": "RU", "nl": "NL", "da": "DK", "sv": "SE", "no": "NO"}
TAGE, TAGE_OHNE, NOCHMAL = 30, 3, 600  # days a hit and a miss are kept, seconds until the next try after an error
LOGOS = {"movie": ("movies/", ("hdmovielogo", "movielogo")), "tv": ("tv/", ("hdtvlogo", "clearlogo"))}
fertig, offen, zustand = {}, [], {"laeuft": False}


def wort(text):
	try:
		from Components.Converter.LumenText import t
		return t(text)
	except Exception:
		return text


def P():
	from Components.Renderer import LumenPoster
	return LumenPoster


def ordner():
	"""Next to the poster store on the drive; without a drive in memory, gone after a restart."""
	try:
		bilder = P().ablage()
	except Exception:
		bilder = ""
	ziel = (bilder[:-len("images/")] + "extras/") if bilder.endswith("images/") else "/tmp/lumen-extras/"
	os.makedirs(ziel, exist_ok=True)
	return ziel


def name(titel):
	return md5(titel.encode()).hexdigest()


def hole(adresse, kopf=None):
	with urlopen(Request(adresse, headers={"User-Agent": "LumenSkin/1.0 (Enigma2)", **(kopf or {})}), timeout=8) as antwort:
		return antwort.read()


def tmdb(pfad, k, **werte):
	adresse = "https://api.themoviedb.org/3/" + pfad + "?" + "&".join("%s=%s" % (n, quote(str(w))) for n, w in werte.items())
	kopf = {"Authorization": "Bearer " + k} if len(k) > 40 else None
	return json.loads(hole(adresse if kopf else adresse + "&api_key=" + quote(k), kopf))


def bestes(liste, sprachen, feld="lang"):
	gut = [b for b in liste or [] if (b.get(feld) or "") in sprachen]
	gut.sort(key=lambda b: (sprachen.index(b.get(feld) or ""), -int(b.get("likes") or 0)))
	return gut[0] if gut else None


def suchen(titel):
	"""{} if nothing is known about the title, otherwise facts, names and the saved images."""
	p = P()
	k, land = p.schluessel(), p.sprache()
	if not k:
		return {}
	treffer = None
	for t in p.titel_varianten(titel)[:2]:
		for sprache in (land, "en") if land != "en" else ("en",):
			liste = [x for x in tmdb("search/multi", k, language=sprache, query=t).get("results", []) if x.get("media_type") in ("movie", "tv")]
			genau = [x for x in liste if p.nur(t) in [p.nur(x.get(n)) for n in ("title", "name", "original_title", "original_name")]]
			if genau:
				treffer = max(genau, key=lambda x: x.get("vote_count") or 0)
				break
		if treffer:
			break
	if not treffer:
		return {}
	art, nr = treffer["media_type"], int(treffer["id"])
	staat = STAAT.get(land, "US")
	d = tmdb("%s/%d" % (art, nr), k, language=land, append_to_response="credits,external_ids,images,watch/providers," + ("release_dates" if art == "movie" else "content_ratings"), include_image_language=land + ",en,null")
	jahr = (d.get("release_date") or d.get("first_air_date") or "")[:4]
	herkunft = [x.get("iso_3166_1") for x in d.get("production_countries") or []] or d.get("origin_country") or []
	teile = [jahr, " / ".join(herkunft[:2]), ", ".join(x.get("name", "") for x in (d.get("genres") or [])[:2])]
	if (d.get("vote_count") or 0) >= 20 and d.get("vote_average"):
		teile.append("★ " + ("%.1f" % d["vote_average"]).replace(".", "," if land not in ("en",) else "."))
	minuten = d.get("runtime") or next(iter(d.get("episode_run_time") or []), 0)
	if minuten:
		teile.append("%d Min." % minuten)
	# the age rating of the country of the receiver's language: "FSK 16" in Germany, the plain rating elsewhere
	alter = ""
	if art == "movie":
		for eintrag in (d.get("release_dates") or {}).get("results") or []:
			if eintrag.get("iso_3166_1") == staat:
				alter = next((x.get("certification") for x in eintrag.get("release_dates") or [] if x.get("certification")), "")
	else:
		alter = next((x.get("rating") or "" for x in (d.get("content_ratings") or {}).get("results") or [] if x.get("iso_3166_1") == staat), "")
	if alter:
		teile.insert(0, ("FSK " if staat == "DE" and alter.isdigit() else "") + alter)
	hier = treffer.get("title") or treffer.get("name") or ""
	original = d.get("original_title") or d.get("original_name") or ""
	zweite = [original if p.nur(original) not in (p.nur(hier), p.nur(titel)) else "", ("„%s“" % d["tagline"]) if d.get("tagline") else ""]
	if art == "tv" and d.get("number_of_seasons"):
		zweite.append("%d %s" % (d["number_of_seasons"], wort("seasons" if d["number_of_seasons"] > 1 else "season")))
	leute = [x.get("name") for x in (d.get("credits") or {}).get("cast") or [] if x.get("name")][:3]
	anbieter = [x for x in (((d.get("watch/providers") or {}).get("results") or {}).get(staat) or {}).get("flatrate") or [] if x.get("logo_path") and "with Ads" not in (x.get("provider_name") or "") and "channel" not in (x.get("provider_name") or "").lower()][:5]
	marken = [("FSK " if staat == "DE" and alter.isdigit() else "") + alter if alter else "", jahr, " / ".join(herkunft[:2])] + [x.get("name", "") for x in (d.get("genres") or [])[:2]]
	if (d.get("vote_count") or 0) >= 20 and d.get("vote_average"):
		marken.append("★" + ("%.1f" % d["vote_average"]).replace(".", "," if land not in ("en",) else "."))
	if minuten:
		marken.append("%d Min." % minuten)
	dienste = [x.get("provider_name") for x in (((d.get("watch/providers") or {}).get("results") or {}).get(staat) or {}).get("flatrate") or [] if x.get("provider_name") and "with Ads" not in x["provider_name"] and "channel" not in x["provider_name"].lower()][:3]
	daten = {"v": STAND, "zeit": time(), "fakten": "  ·  ".join(t for t in teile if t), "zweite": "  ·  ".join(t for t in zweite if t),
		"mit": (wort("With") + "  " + ", ".join(leute)) if leute else "", "stream": ("Streaming:  " + "  ·  ".join(dienste)) if dienste else "", "namen": [], "logo": False,
		"marken": [m for m in marken if m], "dienste": 0}
	basis = ordner() + name(titel)
	# the logo: fanart.tv draws them by hand, TMDB has some as well
	adresse = ""
	fk = p.schluessel_fanart()
	if fk:
		try:
			ziel = nr if art == "movie" else (d.get("external_ids") or {}).get("tvdb_id")
			if ziel:
				f = json.loads(hole(p.FANART + LOGOS[art][0] + str(int(ziel)) + "?api_key=" + quote(fk)))
				wahl = next((b for b in (bestes(f.get(n), (land, "en", "", "00")) for n in LOGOS[art][1]) if b), None)
				adresse = wahl["url"].replace("http://", "https://") if wahl else ""
		except Exception as fehler:
			if "404" not in str(fehler):
				print("[LumenExtra] fanart.tv", type(fehler).__name__)
	if not adresse:
		wahl = bestes([b for b in (d.get("images") or {}).get("logos") or [] if (b.get("file_path") or "").endswith(".png")], (land, "en", ""), "iso_639_1")
		adresse = p.BILDER + "w500" + wahl["file_path"] if wahl else ""
	if adresse:
		with open(basis + "-logo.png", "wb") as datei:
			datei.write(hole(adresse))
		daten["logo"] = True
		try:  # some "logos" are a filled box (seen on arte): they do not count, the name stands as text instead
			from PIL import Image
			maske = Image.open(basis + "-logo.png").convert("RGBA").getchannel("A")
			maske = maske.crop(maske.getbbox() or (0, 0) + maske.size)
			daten["logo"] = sum(maske.histogram()[200:]) <= 0.8 * maske.width * maske.height
		except Exception:
			pass
	for eintrag in anbieter:  # the logos of the streaming services, as TMDB has them
		try:
			with open("%s-p%d.jpg" % (basis, daten["dienste"] + 1), "wb") as datei:
				datei.write(hole(p.BILDER + "w92" + eintrag["logo_path"]))
			daten["dienste"] += 1
		except Exception as fehler:
			print("[LumenExtra] provider", type(fehler).__name__)
	return daten


farbe = {"zeit": 0, "werte": {}}


def farben():
	"""The colours of the skin as it is built right now: the chips are drawn in them."""
	if time() - farbe["zeit"] > 60:
		farbe["zeit"] = time()
		try:
			import re
			with open(P().SKINS + "Lumen/skin.xml", encoding="utf-8") as datei:
				kopf = datei.read(20000)
			farbe["werte"] = {n: tuple(int(w[-6:][i:i + 2], 16) for i in (0, 2, 4)) for n, w in re.findall(r'<color name="(l\w+)" value="#([0-9a-fA-F]{6,8})"', kopf)}
		except Exception:
			pass
	return farbe["werte"]


def marken_bild(marken, breite, hoehe, ziel):
	"""One row of chips: outlined, the rating filled in the accent colour. Drawn twice as large and scaled down."""
	from PIL import Image, ImageDraw, ImageFont
	f = farben()
	text, rand, akzent, tinte = f.get("lText", (236, 236, 240)), f.get("lDim", (168, 172, 186)), f.get("lAccent", (96, 165, 250)), f.get("lInk", (14, 18, 28))
	z, h = 2, hoehe * 2
	schrift = ImageFont.truetype(P().SKINS + "Lumen/fonts/sora.ttf", int(h * 0.48))
	bild = Image.new("RGBA", (breite * z, h), (0, 0, 0, 0))
	stift = ImageDraw.Draw(bild)
	x, innen, luecke, strich = 0, int(h * 0.30), int(h * 0.20), max(2, h // 25)
	for marke in marken:
		stern = marke.startswith("★")
		wort_ = marke[1:] if stern else marke
		b = int(stift.textlength(wort_, font=schrift)) + innen * 2 + (int(h * 0.50) if stern else 0)
		if x + b > breite * z:
			break
		if stern:
			stift.rounded_rectangle((x, strich, x + b, h - strich), int(h * 0.26), fill=akzent + (255,))
			from math import cos, pi, sin
			mx, my, r = x + innen + h * 0.16, h / 2, h * 0.20
			stift.polygon([(mx + (r if i % 2 == 0 else r * 0.45) * sin(i * pi / 5), my - (r if i % 2 == 0 else r * 0.45) * cos(i * pi / 5)) for i in range(10)], fill=tinte + (255,))
			stift.text((x + innen + int(h * 0.50), h / 2), wort_, font=schrift, fill=tinte + (255,), anchor="lm")
		else:
			stift.rounded_rectangle((x, strich, x + b, h - strich), int(h * 0.26), outline=rand + (255,), width=strich)
			stift.text((x + innen, h / 2), wort_, font=schrift, fill=text + (255,), anchor="lm")
		x += b + luecke
	bild.resize((breite, hoehe), Image.LANCZOS).save(ziel + ".neu", "PNG")
	os.replace(ziel + ".neu", ziel)


def dienste_bild(basis, anzahl, breite, hoehe, ziel):
	"""A whole tile: the icon for streaming at the left, then the logos of the services, each a rounded square.
	Tile, icon and logos are one image, so that nothing of it stands there when no service has the programme."""
	from PIL import Image, ImageDraw
	z = 2
	bild = Image.new("RGBA", (breite * z, hoehe * z), (0, 0, 0, 0))
	stift = ImageDraw.Draw(bild)
	stift.rounded_rectangle((0, 0, breite * z - 1, hoehe * z - 1), int(hoehe * z * 0.23), fill=(0, 0, 0, 0), outline=(60, 62, 71, 255), width=2 * z)  # the same glass as the tiles in the skin
	seite, rand = int(hoehe * z * 0.66), int(hoehe * z * 0.17)
	try:
		symbol = Image.open(P().SKINS + "Lumen/graphics/icons/i_video.png").convert("RGBA").resize((int(hoehe * z * 0.38),) * 2, Image.LANCZOS)
		bild.paste(symbol, (int(hoehe * z * 0.27), (hoehe * z - symbol.height) // 2), symbol)
	except Exception:
		pass
	x = int(hoehe * z * 1.0)
	for nr in range(1, anzahl + 1):
		if x + seite > breite * z - rand:
			break
		logo = Image.open("%s-p%d.jpg" % (basis, nr)).convert("RGB").resize((seite, seite), Image.LANCZOS)
		maske = Image.new("L", logo.size, 0)
		ImageDraw.Draw(maske).rounded_rectangle((0, 0, seite - 1, seite - 1), seite // 4, fill=255)
		bild.paste(logo, (x, rand), maske)
		x += seite + seite // 4
	bild.resize((breite, hoehe), Image.LANCZOS).save(ziel + ".neu", "PNG")
	os.replace(ziel + ".neu", ziel)


def stand(titel):
	"""None: not known yet. False or {}: nothing to show. Otherwise the data."""
	if titel in fertig:
		wert = fertig[titel]
		if isinstance(wert, float):  # the time of an error
			if time() - wert < NOCHMAL:
				return False
			del fertig[titel]
			return None
		return wert
	try:
		with open(ordner() + name(titel) + ".json", encoding="utf-8") as datei:
			daten = json.load(datei)
		if daten.get("v") == STAND and time() - daten.get("zeit", 0) < 86400 * (TAGE if daten.get("fakten") else TAGE_OHNE):
			fertig[titel] = daten
			return daten
	except (OSError, ValueError):
		pass
	return None


def arbeiten():
	try:
		while offen:
			titel = offen[-1]  # the newest wish first: the user has zapped on
			try:
				daten = suchen(titel) or {"v": STAND, "zeit": time()}
				with open(ordner() + name(titel) + ".json", "w", encoding="utf-8") as datei:
					json.dump(daten, datei)
				fertig[titel] = daten
			except Exception as fehler:
				print("[LumenExtra]", type(fehler).__name__)
				fertig[titel] = time()
			if titel in offen:
				offen.remove(titel)
			if len(fertig) > 300:
				for alt in list(fertig)[:100]:
					del fertig[alt]
	finally:
		zustand["laeuft"] = False


def anfragen(titel):
	if titel and titel not in offen:
		offen.append(titel)
		del offen[:-4]
	if offen and not zustand["laeuft"]:
		zustand["laeuft"] = True
		Thread(target=arbeiten, daemon=True).start()


def bild(titel, art, nr, breite, hoehe, daten=None):
	"""The image in the size of its widget, made once from the downloaded one. "" if there is none."""
	basis = ordner() + name(titel)
	if art in ("chips", "stream"):
		kennung = "".join("%02x" % w for w in farben().get("lAccent", (0, 0, 0))) + ("" if art == "chips" else "r")
		ziel = "%s-%s%s-%dx%d.png" % (basis, art, kennung, breite, hoehe)
		try:
			if not os.path.exists(ziel):
				if art == "chips":
					marken_bild(daten.get("marken") or [], breite, hoehe, ziel)
				else:
					dienste_bild(basis, daten.get("dienste") or 0, breite, hoehe, ziel)
			return ziel
		except Exception as fehler:
			print("[LumenExtra] row", type(fehler).__name__)
			return ""
	quelle = basis + ("-logo.png" if art == "logo" else "-c%d.jpg" % nr)
	ziel = "%s-%s%d-%dx%d.png" % (basis, art, nr, breite, hoehe)
	if os.path.exists(ziel):
		return ziel
	if not os.path.exists(quelle):
		return ""
	try:
		from PIL import Image, ImageDraw
		roh = Image.open(quelle)
		if art == "logo":  # as large as fits, standing at the top right of its field
			roh = roh.convert("RGBA")
			roh = roh.crop(roh.getbbox() or (0, 0) + roh.size)
			roh.thumbnail((breite, hoehe), Image.LANCZOS)
			fertig_bild = Image.new("RGBA", (breite, hoehe), (0, 0, 0, 0))
			fertig_bild.paste(roh, (breite - roh.width, 0))
		else:  # a round portrait: the square from the top of the photo, where the face is
			roh = roh.convert("RGB")
			seite = min(roh.size)
			oben = min(int(roh.height * 0.04), roh.height - seite)
			roh = roh.crop(((roh.width - seite) // 2, oben, (roh.width - seite) // 2 + seite, oben + seite)).resize((breite * 2, breite * 2), Image.LANCZOS)
			maske = Image.new("L", roh.size, 0)
			ImageDraw.Draw(maske).ellipse((0, 0, roh.width - 1, roh.height - 1), fill=255)
			roh.putalpha(maske)
			fertig_bild = roh.resize((breite, breite), Image.LANCZOS)
		fertig_bild.save(ziel + ".neu", "PNG")
		os.replace(ziel + ".neu", ziel)
		return ziel
	except Exception as fehler:
		print("[LumenExtra] image", type(fehler).__name__)
		return ""


class Wartend:
	"""What both widgets share: read the options, ask for the title, look again until the answer is there."""

	def einrichten(self):
		self.art, self.nr, self.breite, self.hoehe, self.titel, self.runden = "logo", 1, 0, 0, "", 0
		self.uhr = eTimer()
		self.uhr.callback.append(self.nachsehen)

	def optionen(self):
		rest = []
		for attribut, wert in self.skinAttributes:
			if attribut == "art":
				self.art = wert
			elif attribut == "index":
				self.nr = int(wert)
			else:
				if attribut == "size":
					self.breite, self.hoehe = (int(z) for z in wert.split(","))
				rest.append((attribut, wert))
		self.skinAttributes = rest

	def changed(self, what):
		if not self.instance:
			return
		self.uhr.stop()
		self.titel = "" if what[0] == self.CHANGED_CLEAR else (getattr(self.source, "text", "") or "").strip()
		self.runden = 0
		self.nachsehen()

	def nachsehen(self):
		daten = stand(self.titel) if self.titel else False
		if daten is None:
			self.leer()
			anfragen(self.titel)
			self.runden += 1
			if self.runden < 40:
				self.uhr.start(500, True)
		elif daten:
			self.zeigen(daten)
		else:
			self.leer()

	def preWidgetRemove(self, instance):
		self.uhr.stop()


class LumenExtra(Wartend, Renderer):
	GUI_WIDGET = ePixmap

	def __init__(self):
		Renderer.__init__(self)
		self.einrichten()

	def applySkin(self, desktop, parent):
		self.optionen()
		erledigt = Renderer.applySkin(self, desktop, parent)
		self.changed((self.CHANGED_DEFAULT,))
		return erledigt

	def leer(self):
		self.instance.hide()

	def zeigen(self, daten):
		da = {"logo": daten.get("logo"), "chips": daten.get("marken"), "stream": daten.get("dienste")}.get(self.art, self.nr <= len(daten.get("namen", [])))
		datei = bild(self.titel, self.art, self.nr, self.breite, self.hoehe, daten) if da else ""
		pixel = datei and LoadPixmap(datei, cached=False)  # not into enigma's picture cache: every poster and backdrop ever shown stayed in memory there
		if pixel:
			self.instance.setPixmap(pixel)
			self.instance.show()
		else:
			self.instance.hide()

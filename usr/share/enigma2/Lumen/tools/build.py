import re
#!/usr/bin/python3
# Lumen: builds the base file of the skin on the receiver from the installed MetrixHD.
# Only the values of the colours listed under <colors> in skin.xml are replaced, so that windows, lists
# and all other screens get the Lumen colours too. Usage: python3 build.py
import glob, os, re, sys
sys.dont_write_bytecode = True
from restyle import grunddatei, umbauen
import optionen
import plugin_screens
import upscale
import extras
import varianten
import aufloesung
ORT = "/usr/share/enigma2"
S = os.environ.get("LUMEN_SKINS", ORT)  # another folder, only for tests
# Converted to 2560x1440 from the MetrixHD on the box (upscale.py), the skin contains no file of MetrixHD
GRUNDLAGE = S + "/Lumen/base"
# Lumen settings (Extensions > Lumen): colour and views, always starting from the original files of the skin
WAHL = optionen.anwenden(S + "/Lumen/")
print("Files converted:", upscale.schreiben(S + "/MetrixHD/skinfiles", GRUNDLAGE))
print("Screens restyled:", umbauen(GRUNDLAGE, S + "/Lumen/screens"))
print("Plugin screens:", plugin_screens.schreiben(S + "/Lumen/screens"))
src = open(GRUNDLAGE + "/skin_base.MySkin.xml", encoding="utf-8").read()
mine = open(S + "/Lumen/skin.xml", encoding="utf-8").read()
farben = dict(re.findall(r'<color name="([^"]+)" value="([^"]+)"', mine))
n = 0
def ers(m):
	global n
	name = m.group(1)
	if name in farben:
		n += 1
		return '<color name="%s" value="%s"' % (name, farben[name])
	return m.group(0)
out = re.sub(r'<color name="([^"]+)" value="[^"]+"', ers, src)
open(S + "/Lumen/skin_base.lumen.xml", "w", encoding="utf-8").write(grunddatei(out, ORT + "/Lumen"))
print("skin_base.lumen.xml written, %d colours replaced" % n)


# Row templates of the channel list: based on the MetrixHD file, its three list styles get the Lumen row
Z = S + "/Lumen/"
quelle = open(S + "/MetrixHD/WQHD/skinTemplates.xml", encoding="utf-8").read()
zeilen = open(Z + "channellist.xml", encoding="utf-8").read()
kopf = 'fonts="LTitle;34,LText;28,LNumber;32,LNumber;27"'
n = 0
for name in ("Single-line list", "Picture list with remaining time", "Picture list with percentage"):
    m = re.search(r'(<template component="serviceList" name="%s"[^>]*?)fonts="[^"]*"([^>]*>).*?(\n\t</template>)' % re.escape(name), quelle, re.S)
    if m:
        quelle = quelle[:m.start()] + m.group(1) + kopf + m.group(2) + "\n" + zeilen.rstrip("\n") + m.group(3) + quelle[m.end():]
        n += 1
ziel = Z + "skinTemplates.xml"
if os.path.islink(ziel):
    os.remove(ziel)
open(ziel, "w", encoding="utf-8").write(quelle)
print("List templates replaced:", n)


# Graphics: own images come first, then the large ones from MetrixHD/WQHD, then the normal ones from MetrixHD.
# An update of MetrixHD resets its main folder to the small images, MetrixHD/WQHD stays the same.
def inhalt(ordner):
    return set(os.listdir(ordner)) if os.path.isdir(ordner) else set()


def verknuepfen(ordner, eigene=()):  # eigene: file name -> own image of the skin
    ziel = Z + ordner
    if os.path.islink(ziel):
        os.remove(ziel)
    os.makedirs(ziel, exist_ok=True)
    gross, normal = S + "/MetrixHD/WQHD/" + ordner + "/", S + "/MetrixHD/" + ordner + "/"
    soll = inhalt(gross) | inhalt(normal) | set(eigene)
    for datei in inhalt(ziel) - soll:
        if os.path.islink(ziel + "/" + datei) and not os.path.exists(ziel + "/" + datei):
            os.remove(ziel + "/" + datei)  # broken link
    for datei in soll:
        weg = ziel + "/" + datei
        if datei not in eigene and (os.path.isdir(gross + datei) and os.path.isdir(normal + datei) or os.path.isdir(weg) and not os.path.islink(weg)):
            verknuepfen(ordner + "/" + datei)
            continue
        if os.path.lexists(weg):
            os.remove(weg)
        os.symlink(Z + eigene[datei] if datei in eigene else (gross if os.path.exists(gross + datei) else normal) + datei, weg)


def bilder(ordner):
    return {d: ordner + "/" + d for d in os.listdir(Z + ordner) if d.endswith(".png") and not d.startswith(".")}


schalter = {d: "graphics/icons/" + d for d in ("icon_crypt.png", "record.png", "menu_on.png", "menu_off.png")}
NICHT = ("skin.xml", "skin.MySkin.xml", "prev.png", "skinTemplates.xml", "WQHD", "FHD")
for name in sorted((inhalt(S + "/MetrixHD") | inhalt(S + "/MetrixHD/WQHD")) - set(NICHT)):
    gross, normal, weg = S + "/MetrixHD/WQHD/" + name, S + "/MetrixHD/" + name, Z + name
    if name in ("icons", "buttons") or os.path.lexists(weg) and not os.path.islink(weg) and not os.path.isdir(weg):
        continue
    if os.path.isdir(gross):
        verknuepfen(name)
    elif not os.path.isdir(weg) or os.path.islink(weg):
        if os.path.lexists(weg):
            os.remove(weg)
        os.symlink(gross if os.path.exists(gross) else normal, weg)
verknuepfen("icons", {**bilder("graphics/lists"), **schalter})
verknuepfen("icons/message", bilder("graphics/lists/message"))
verknuepfen("buttons", bilder("graphics/keys"))
# Weather plugin (MSN): its icon server no longer answers, the plugin looks into <skin>/weather_icons/ first
WETTER = {"storm": (0, 1, 2, 3, 4, 17, 35, 37, 38, 39, 45, 47), "snow": (5, 6, 7, 13, 14, 15, 16, 18, 41, 42, 43, 46), "rain": (8, 9, 10, 11, 12, 40),
    "fog": (19, 20, 21, 22), "clouds": (23, 24, 25, 26, 27, 28), "partly": (29, 30, 44), "moon": (31, 33), "sun": (32, 34, 36)}
os.makedirs(Z + "weather_icons", exist_ok=True)
for art, codes in WETTER.items():
    for code in codes:
        weg = Z + "weather_icons/%d.png" % code
        if os.path.lexists(weg):
            os.remove(weg)
        os.symlink("../graphics/icons/w148_%s.png" % art, weg)
# Boot logo: the large MPEG-1 file is fine on Vu+, other chips (Dreambox, Octagon ...) show it distorted.
# They get the standard MPEG-2 version in 1920x1080 instead.
if not os.path.exists("/proc/stb/info/vumodel") and os.path.isfile(Z + "bootlogo_hd.mvi"):
    import shutil
    shutil.copyfile(Z + "bootlogo_hd.mvi", Z + "bootlogo.mvi")
def menuesymbole(ordner):
	"""All menus use Lumen's own symbol font: a fine line, in lists and in the large tile. Every menu key gets a character, also keys a newer MetrixHD adds."""
	import glob
	eigene = dict(re.findall(r'<menu key="([^"]*)" image="([^"]*)"', open(ordner + "skin.xml", encoding="utf-8").read()))
	standard = eigene.get("default", "")
	for datei in glob.glob(ordner + "*.xml") + glob.glob(ordner + "screens/*.xml"):
		text = open(datei, encoding="utf-8").read()
		neu = text
		if not datei.endswith("/skin.xml"):
			neu = re.sub(r'(<menu key=")([^"]*)(" image=")[^"]*(")', lambda m: m.group(1) + m.group(2) + m.group(3) + eigene.get(m.group(2), standard) + m.group(4), neu)
			# MetrixHD also names several keys in one tag: these get the default here, skin.xml names each of them
			neu = re.sub(r'(<menu keys="[^"]*" image=")[^"]*(")', lambda m: m.group(1) + standard + m.group(2), neu)
		neu = re.sub(r'(<widget name="traffic_[a-z]+"[^>]*alphatest=")on(")', r"\1blend\2", neu)  # feed status light: soft edges and glow
		neu = re.sub(r"\n[ \t]*MultiContentEntryPixmap\w*\([^\n]*# index \d+ is the div pixmap[^\n]*", "", neu)  # MetrixHD's bluish divider under each row
		neu = re.sub(r'(<widget name="menuimage"[^>]*font=")MetrixLogos;', r"\1LumenIcons;", neu)
		neu = re.sub(r'(<template [^>]*fonts="[^"]*)MetrixLogos;', r"\1LumenIcons;", neu)
		if neu != text:
			open(datei, "w", encoding="utf-8").write(neu)


menuesymbole(Z)
optionen.nachziehen(Z, WAHL)
extras.anwenden(Z)
print("Elements of the infobar changed:", varianten.elemente(Z, WAHL))
print("Resolution:", WAHL.get("resolution", "1440"), "screens marked:", aufloesung.anwenden(Z, WAHL))
if optionen.laufschrift_anstossen():  # before OpenATV 8.1: running texts get the label that starts them again at every showing
	anzahl = 0
	for datei in sorted(set(glob.glob(Z + "screens/*.xml") + glob.glob(Z + "*.xml"))):
		text = open(datei, encoding="utf-8").read()
		neu, n = re.subn(r'(<widget\b(?=[^>]*\bscrollText=)[^>]*?\brender=")Label(")', r"\1LumenLabel\2", text)
		if n:
			anzahl += n
			open(datei, "w", encoding="utf-8").write(neu)
	print("Running texts restarted at every showing:", anzahl)
tot = [w + "/" + d for w, ds, fs in os.walk(S + "/Lumen") for d in ds + fs if not os.path.exists(w + "/" + d)]
print("Broken links:", len(tot), *tot[:5])
# Loading ahead makes the image formats the views have asked for. When other views are chosen, the old list goes:
# the receiver then notes anew what the views in use show (Components/Renderer/LumenPoster.py, format_merken).
ansichten = "|".join(str(WAHL.get(k, "")) for k in ("infobar", "secondinfobar", "channellist", "epg", "eventview", "resolution", "artwork", "number"))
try:
	alt = open(optionen.ETC + "/lumen_formats.views", encoding="utf-8").read()
except OSError:
	alt = ""
if alt != ansichten:
	try:
		os.remove(optionen.ETC + "/lumen_formats.json")
	except OSError:
		pass
	try:
		open(optionen.ETC + "/lumen_formats.views", "w", encoding="utf-8").write(ansichten)
		print("Views changed: image formats for loading ahead are noted anew")
	except OSError:
		pass

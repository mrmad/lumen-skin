#!/usr/bin/python3
# Lumen: builds the base file of the skin on the receiver from the installed MetrixHD.
# Only the values of the colours listed under <colors> in skin.xml are replaced, so that windows, lists
# and all other screens get the Lumen colours too. Usage: python3 build.py
import os, re, sys
sys.dont_write_bytecode = True
from restyle import grunddatei, umbauen
import plugin_screens
import upscale
ORT = "/usr/share/enigma2"
S = os.environ.get("LUMEN_SKINS", ORT)  # another folder, only for tests
# Converted to 2560x1440 from the MetrixHD on the box (upscale.py), the skin contains no file of MetrixHD
GRUNDLAGE = S + "/Lumen/base"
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
tot = [w + "/" + d for w, ds, fs in os.walk(S + "/Lumen") for d in ds + fs if not os.path.exists(w + "/" + d)]
print("Broken links:", len(tot), *tot[:5])

# The logo column of the infobars and of the second infobar, applied to the built skin:
#   - channel logos are scaled by Lumen itself, smoothed (Components/Renderer/LumenPicon.py)
#   - the logo is larger; under it stands only the channel number, as a pill in the accent colour
#   - a channel without a picon shows its name in the place of the logo (Components/Renderer/LumenNoPicon.py)
# The infobar with poster has no logo and stays as it is.
import glob
import re
import xml.etree.ElementTree as ET

def lage(e):
	try:
		return [int(v) for v in (e.get("position") + "," + e.get("size")).split(",")]
	except (AttributeError, TypeError, ValueError):
		return None


def setzen(e, x, y, b, h):
	e.set("position", "%d,%d" % (x, y))
	e.set("size", "%d,%d" % (b, h))


# screen -> (logo field as it comes, new logo field, pill for the number, its font size, field for the name, its font size)
FELDER = {
	"InfoBar": (
		((162, 1074, 200, 120), (140, 1099, 240, 144), (195, 1267, 130, 62), 44, (90, 1099, 340, 144), 52),  # standard and with poster
		((136, 1210, 166, 100), (136, 1206, 166, 100), (169, 1318, 100, 44), 32, (104, 1206, 220, 100), 38),  # compact
	),
	"SecondInfoBar": (
		((137, 852, 250, 150), (140, 852, 240, 144), (195, 1024, 130, 62), 44, (90, 852, 340, 144), 52),
	),
}
NAMENSFELD = ('<widget source="session.CurrentService" render="LumenNoPicon" position="%d,%d" size="%d,%d" font="LTitle;%d" foregroundColor="lText" backgroundColor="lBg" '
	'halign="center" valign="center" transparent="1" zPosition="5"><convert type="ServiceName">Reference</convert></widget>')


def wandler(e):
	return [c.text for c in e.findall("convert")]


def pille(s, e, feld, schrift):
	# The channel number as a pill in the accent colour, like the one for "now"
	setzen(e, *feld)
	vorbild = next((p for p in s if "NOW" in wandler(p)), None)
	e.set("foregroundColor", vorbild.get("foregroundColor") if vorbild is not None else "lInk")
	e.set("backgroundColor", vorbild.get("backgroundColor") if vorbild is not None else "lAccent")
	e.set("cornerRadius", str(feld[3] * 3 // 10))
	e.attrib.pop("transparent", None)
	e.set("font", re.sub(r";\d+$", ";%d" % schrift, e.get("font", "LTitle;44")))
	e.set("halign", "center")
	e.set("valign", "center")


def spalte(s, alt, logo_feld, pillen_feld, schrift, namens_feld, namens_schrift):
	logo = next((e for e in s if e.get("render") == "Picon" and lage(e) == list(alt)), None)
	if logo is None:
		return False
	trenner = min([l[0] for l in map(lage, s) if l and l[2] == 2] or [456])  # the logo column ends at the first divider
	oben, unten = alt[1] - 40, alt[1] + alt[3] + 150  # number, name and satellite sit right under the logo
	for e in list(s):
		l = lage(e)
		if not l or l[0] >= trenner or not oben <= l[1] <= unten:
			continue
		if "Orbit" in wandler(e) or "NameOnly" in wandler(e):
			s.remove(e)
		elif "Number" in wandler(e):
			pille(s, e, pillen_feld, schrift)
	# The light tile of the option "picons on a tile" lies 10 pixels around the logo: it moves along
	tafel = next((e for e in s if e.tag == "eLabel" and lage(e) == [alt[0] - 10, alt[1] - 10, alt[2] + 20, alt[3] + 20]), None)
	setzen(logo, *logo_feld)
	logo.set("ohneLogo", "hide")  # no placeholder picture: the channel name stands here then
	name = ET.fromstring(NAMENSFELD % (namens_feld + (namens_schrift,)))
	if tafel is not None:
		setzen(tafel, logo_feld[0] - 10, logo_feld[1] - 10, logo_feld[2] + 20, logo_feld[3] + 20)
		name.set("foregroundColor", "#00101018")  # the name stands on the light tile then
		setzen(name, *logo_feld)
	s.insert(list(s).index(logo) + 1, name)
	return True


def grosses_logo(ordner):
	datei = ordner + "skin.xml"
	text = open(datei, encoding="utf-8").read()
	for name, faelle in FELDER.items():
		block = re.search(r'[ \t]*<screen name="%s"[^>]*>.*?</screen>' % name, text, re.S)
		if not block:
			continue
		s = ET.fromstring(block.group(0).strip())
		if not any([spalte(s, *fall) for fall in faelle]):
			continue  # a view without a logo: leave it alone
		ET.indent(s, "\t", 1)
		text = text.replace(block.group(0), "\t" + ET.tostring(s, encoding="unicode"))
	open(datei, "w", encoding="utf-8").write(text)


def logos(ordner):
	for datei in glob.glob(ordner + "*.xml") + glob.glob(ordner + "screens/*.xml"):
		text = open(datei, encoding="utf-8").read()
		neu = text.replace('render="Picon"', 'render="LumenPicon"')
		if neu != text:
			open(datei, "w", encoding="utf-8").write(neu)


def anwenden(ordner):
	grosses_logo(ordner)
	logos(ordner)

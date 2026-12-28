# Lumen: the pictures of the graphical guides (cells, selection, line of the present time) in the colours of the skin.
# The receiver stretches a cell picture over the whole programme, so these are plain areas and one horizontal gradient.
# Drawn in amber they lie in graphics/epg; with Pillow every build draws them anew in the chosen colour.
import os
import re

FLAECHEN = {"232630": ("OtherEvent",), "2f3340": ("CurrentEvent",), "803038": ("RecordEvent", "RecordingEvent"), "346a50": ("ZapEvent",),
	"b03a44": ("SelectedRecordEvent",), "438a68": ("SelectedZapEvent",),
	"lPanel": ("OtherService", "CurrentService", "TimeLineDate", "TimeLineTime") + tuple(a + "Border" + b for a in ("", "Selected") for b in ("Top", "Bottom", "Left", "Right"))}
JETZT = (("lumen-now", 732), ("lumen-now_s", 196))


def zeichnen(ordner, farben):
	"""ordner: where the pictures go; farben: colours of the skin by name, "#00rrggbb". Returns the number of pictures, 0 without Pillow."""
	try:
		from PIL import Image, ImageDraw
	except ImportError:
		return 0
	rgb = lambda f: tuple(int(farben.get(f, "#00" + f)[-6:][i:i + 2], 16) for i in (0, 2, 4))
	fertig = {}
	for farbe, namen in FLAECHEN.items():
		for name in namen:
			fertig[name] = Image.new("RGB", (64, 64), rgb(farbe))
	a, b = rgb("lSelect"), rgb("lSelectEnd")
	verlauf = Image.new("RGB", (512, 64))
	stift = ImageDraw.Draw(verlauf)
	for x in range(512):
		stift.line((x, 0, x, 63), fill=tuple(round(a[i] + (b[i] - a[i]) * x / 511) for i in range(3)))
	fertig["SelectedEvent"] = fertig["SelectedCurrentEvent"] = verlauf
	for name, hoch in JETZT:
		bild = Image.new("RGBA", (128, hoch * 4), rgb("lAccent") + (0,))
		stift = ImageDraw.Draw(bild)
		stift.ellipse((40, 0, 88, 48), fill=rgb("lAccent") + (255,))
		stift.rectangle((57, 24, 71, hoch * 4), fill=rgb("lAccent") + (255,))
		fertig[name] = bild.resize((32, hoch), Image.LANCZOS)
	os.makedirs(ordner, exist_ok=True)
	for name, bild in fertig.items():
		weg = os.path.join(ordner, name + ".png")
		if os.path.lexists(weg):
			os.remove(weg)  # a link: never write through it into the original picture
		bild.save(weg)
	return len(fertig)


def anwenden(ordner):
	text = open(ordner + "skin.xml", encoding="utf-8").read()
	return zeichnen(ordner + "epg", dict(re.findall(r'<color name="([^"]+)" value="(#[0-9a-fA-F]{8})"', text)))

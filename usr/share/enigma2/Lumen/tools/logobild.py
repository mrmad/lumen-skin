# Lumen: the logo for the main menu, its light in the chosen accent colour. The masks (red: horizon, green: glow, blue: word,
# alpha: rounded tile) lie in logo_masken.png; with Pillow every build colours them anew, without it the amber picture stays.
import os
import re


def anwenden(ordner):
	try:
		from PIL import Image
	except ImportError:
		return 0
	hier = os.path.dirname(os.path.abspath(__file__))
	farbe = re.search(r'<color name="lAccent" value="#([0-9a-fA-F]{8})"', open(ordner + "skin.xml", encoding="utf-8").read())
	if not farbe or not os.path.isfile(hier + "/logo_masken.png"):
		return 0
	akzent = tuple(int(farbe.group(1)[2:][i:i + 2], 16) for i in (0, 2, 4))
	horizont, schein, wort, ecke = Image.open(hier + "/logo_masken.png").split()
	bild = Image.new("RGB", ecke.size, (15, 16, 21))
	bild.paste(akzent, (0, 0), schein)
	bild.paste(tuple(round(z + (255 - z) * 0.65) for z in akzent), (0, 0), horizont)
	bild.paste((248, 242, 230), (0, 0), wort)
	bild.putalpha(ecke)
	ziel = ordner + "graphics/menu_logo.png"
	if os.path.lexists(ziel):
		os.remove(ziel)  # a link: never write through it into the original picture
	bild.save(ziel)
	return 1

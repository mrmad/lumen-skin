"""Lumen symbols for the quick launch menu, drawn in the accent colour on a dark tile."""
import math, os
from PIL import Image, ImageDraw

K = 4          # supersampling
G = 80         # final size (2560 skin)

def neu():
	return Image.new("RGBA", (G*K, G*K), (0, 0, 0, 0))

def S(v):
	return int(v*K)

def zeichne(name, farbe, kachel):
	im = neu(); d = ImageDraw.Draw(im)
	d.rounded_rectangle((0, 0, G*K-1, G*K-1), radius=S(22), fill=kachel)
	c = farbe; w = S(5)
	def linie(pts, breite=w):
		d.line([(S(x), S(y)) for x, y in pts], fill=c, width=breite, joint="curve")
		for x, y in (pts[0], pts[-1]):
			d.ellipse((S(x)-breite//2, S(y)-breite//2, S(x)+breite//2, S(y)+breite//2), fill=c)
	def kreis(x, y, r, voll=False, breite=w):
		box = (S(x-r), S(y-r), S(x+r), S(y+r))
		d.ellipse(box, fill=c) if voll else d.ellipse(box, outline=c, width=breite)
	def rahmen(x0, y0, x1, y1, r=6, voll=False):
		box = (S(x0), S(y0), S(x1), S(y1))
		d.rounded_rectangle(box, radius=S(r), fill=c) if voll else d.rounded_rectangle(box, radius=S(r), outline=c, width=w)
	if name == "Software_Manager":      # download into tray
		linie([(40, 20), (40, 46)]); linie([(29, 36), (40, 47), (51, 36)])
		linie([(22, 46), (22, 58), (58, 58), (58, 46)])
	elif name == "SoftCam":             # key
		kreis(30, 40, 10); linie([(40, 40), (60, 40)]); linie([(53, 40), (53, 49)]); linie([(60, 40), (60, 47)])
	elif name == "System":              # gear
		for i in range(8):
			a = i*math.pi/4
			linie([(40+15*math.cos(a), 40+15*math.sin(a)), (40+22*math.cos(a), 40+22*math.sin(a))], S(7))
		kreis(40, 40, 15); kreis(40, 40, 5, True)
	elif name == "Mounts":              # folder + link
		linie([(20, 28), (20, 50), (60, 50), (60, 32), (40, 32), (35, 26), (22, 26)])
		linie([(40, 50), (40, 60)]); linie([(26, 60), (54, 60)])
	elif name == "Network":             # three nodes
		rahmen(33, 18, 47, 30, 3); rahmen(16, 50, 30, 62, 3); rahmen(50, 50, 64, 62, 3)
		linie([(40, 30), (40, 40)]); linie([(23, 50), (23, 40), (57, 40), (57, 50)])
	elif name == "AV_Setup":            # screen
		rahmen(16, 20, 64, 52, 6); linie([(32, 60), (48, 60)]); linie([(40, 52), (40, 60)])
	elif name == "Tuner_Setup":         # dish
		d.arc((S(14), S(14), S(58), S(58)), 45, 225, fill=c, width=w)
		linie([(21, 51), (51, 21)]); linie([(36, 36), (50, 50)]); kreis(52, 52, 4, True)
		linie([(30, 64), (44, 64)])
	elif name == "Plugins":             # 2x2 tiles
		for x, y in ((20, 20), (43, 20), (20, 43)):
			rahmen(x, y, x+17, y+17, 4)
		rahmen(43, 43, 60, 60, 4, True)
	elif name == "Harddisk":            # drive
		rahmen(16, 26, 64, 54, 6); kreis(54, 40, 3, True); linie([(24, 40), (40, 40)])
	elif name in ("Support", "default"):  # question in circle
		kreis(40, 40, 22)
		d.arc((S(32), S(25), S(48), S(41)), 180, 90, fill=c, width=w)
		linie([(40, 41), (40, 46)]); kreis(40, 54, 3, True)
	elif name == "InfoPanel":           # i in circle
		kreis(40, 40, 22); linie([(40, 38), (40, 53)]); kreis(40, 29, 3, True)
	return im.resize((G, G), Image.LANCZOS)

NAMEN = ["Software_Manager", "SoftCam", "System", "Mounts", "Network", "AV_Setup", "Tuner_Setup", "Plugins", "Harddisk", "Support", "InfoPanel", "default"]


def schreiben(ordner, akzent, kachel="23262f"):
	h = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
	for n in NAMEN:
		ziel = ordner + n + ".png"
		if os.path.islink(ziel):
			os.remove(ziel)
		zeichne(n, h(akzent), h(kachel)).save(ziel + ".neu.png")
		os.replace(ziel + ".neu.png", ziel)

# Lumen: how far the running programme is, as a ring. Drawn once per percent in the colours of the skin and kept in memory.
# In the skin: <widget source="session.Event_Now" render="LumenRing" position="…" size="200,200" width="14" …>
#                  <convert type="EventTime">Progress</convert></widget>
import os

from Components.Renderer.Renderer import Renderer
from enigma import ePixmap
from Tools.LoadPixmap import LoadPixmap

ORDNER = "/tmp/lumen-ring/"


def ring(prozent, seite, breite):
	from Components.Renderer.LumenExtra import farben
	f = farben()
	voll, leer = f.get("lAccent", (96, 165, 250)), f.get("lBg", (16, 19, 28))
	ziel = "%s%02x%02x%02x-%d-%d-%d.png" % ((ORDNER,) + tuple(voll) + (seite, breite, prozent))
	if not os.path.exists(ziel):
		from PIL import Image, ImageDraw
		os.makedirs(ORDNER, exist_ok=True)
		z = 4
		bild = Image.new("RGBA", (seite * z, seite * z), (0, 0, 0, 0))
		stift = ImageDraw.Draw(bild)
		rand = (breite * z // 2, breite * z // 2, seite * z - breite * z // 2 - 1, seite * z - breite * z // 2 - 1)
		stift.arc(rand, 0, 360, fill=leer + (255,), width=breite * z)
		if prozent > 0:
			stift.arc(rand, -90, -90 + 360 * prozent / 100, fill=voll + (255,), width=breite * z)
		bild.resize((seite, seite), Image.LANCZOS).save(ziel + ".neu", "PNG")
		os.replace(ziel + ".neu", ziel)
	return ziel


class LumenRing(Renderer):
	GUI_WIDGET = ePixmap

	def __init__(self):
		Renderer.__init__(self)
		self.seite, self.breite, self.prozent, self.nur_tuner = 0, 14, -1, False

	def applySkin(self, desktop, parent):
		rest = []
		for name, wert in self.skinAttributes:
			if name == "width":
				self.breite = int(wert)
			elif name == "tunerOnly":  # signal rings: a stream has no tuner, the ring goes
				self.nur_tuner = wert == "1"
			else:
				if name == "size":
					self.seite = min(int(z) for z in wert.split(","))
				rest.append((name, wert))
		self.skinAttributes = rest
		fertig = Renderer.applySkin(self, desktop, parent)
		self.changed((self.CHANGED_DEFAULT,))
		return fertig

	def changed(self, what):
		if not self.instance or not self.seite:
			return
		try:
			if self.nur_tuner:
				from Components.Converter.LumenTuned import stream_laeuft
				if stream_laeuft():
					self.prozent = -1
					self.instance.hide()
					return
			quelle = self.source
			while quelle is not None and not hasattr(quelle, "event"):
				quelle = getattr(quelle, "source", None)
			if quelle is not None and quelle.event is None:  # no programme known: nothing to show
				self.prozent = -1
				self.instance.hide()
				return
			wert, bereich = (0, 100) if what[0] == self.CHANGED_CLEAR else (self.source.value or 0, self.source.range or 100)
			prozent = max(0, min(100, int(wert * 100 // bereich)))
			if prozent != self.prozent:
				self.prozent = prozent
				bild = LoadPixmap(ring(prozent, self.seite, self.breite))
				if bild:
					self.instance.setPixmap(bild)
					self.instance.show()
		except Exception as fehler:
			print("[LumenRing]", type(fehler).__name__)

# Lumen: the round marker on a progress bar. It travels along the track with the running programme.
# In the skin: <widget source="session.Event_Now" render="LumenKnob" position="x,y" size="track+height,height" …>
#                  <convert type="EventTime">Progress</convert></widget>
# The widget is as wide as the track plus one marker; the marker is as high as the widget.
import os

from Components.Renderer.Renderer import Renderer
from enigma import ePixmap, ePoint, eSize
from Tools.LoadPixmap import LoadPixmap

ORDNER = "/tmp/lumen-ring/"


def punkt(seite):
	from Components.Renderer.LumenExtra import farben
	f = farben()
	hell, rand = f.get("lText", (240, 242, 246)), f.get("lAccent", (96, 165, 250))
	ziel = "%sknob-%02x%02x%02x-%d.png" % ((ORDNER,) + tuple(rand) + (seite,))
	if not os.path.exists(ziel):
		from PIL import Image, ImageDraw
		os.makedirs(ORDNER, exist_ok=True)
		z = 4
		bild = Image.new("RGBA", (seite * z, seite * z), (0, 0, 0, 0))
		stift = ImageDraw.Draw(bild)
		stift.ellipse((0, 0, seite * z - 1, seite * z - 1), fill=tuple(rand) + (255,))
		d = seite * z // 5
		stift.ellipse((d, d, seite * z - 1 - d, seite * z - 1 - d), fill=tuple(hell) + (255,))
		bild.resize((seite, seite), Image.LANCZOS).save(ziel + ".neu", "PNG")
		os.replace(ziel + ".neu", ziel)
	return ziel


class LumenKnob(Renderer):
	GUI_WIDGET = ePixmap

	def __init__(self):
		Renderer.__init__(self)
		self.x = self.y = self.spur = self.seite = 0
		self.prozent, self.bild = -1, None

	def applySkin(self, desktop, parent):
		for name, wert in self.skinAttributes:
			try:
				if name == "position":
					self.x, self.y = (int(z) for z in wert.split(","))
				elif name == "size":
					breit, self.seite = (int(z) for z in wert.split(","))
					self.spur = breit - self.seite
			except ValueError:
				pass
		fertig = Renderer.applySkin(self, desktop, parent)
		if self.instance and self.seite:
			self.instance.resize(eSize(self.seite, self.seite))
		self.changed((self.CHANGED_DEFAULT,))
		return fertig

	def changed(self, what):
		if not self.instance or not self.seite:
			return
		try:
			if what[0] == self.CHANGED_CLEAR or not self.source.range:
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
			prozent = max(0.0, min(1.0, float(self.source.value or 0) / self.source.range))
			if self.bild is None:
				self.bild = LoadPixmap(punkt(self.seite))
				if self.bild:
					self.instance.setPixmap(self.bild)
			if prozent != self.prozent:
				self.prozent = prozent
				self.instance.move(ePoint(self.x + int(self.spur * prozent), self.y))
			self.instance.show()
		except Exception as fehler:
			print("[LumenKnob]", type(fehler).__name__)

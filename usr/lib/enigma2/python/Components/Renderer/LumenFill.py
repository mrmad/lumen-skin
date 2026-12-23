# Lumen: progress as a tinted area. Shows one of 101 prepared images, one per percent, each as wide as its
# share of the area and fading out at the progress point. The plain slider cannot fade at the filled end.
from enigma import ePixmap
from Components.Renderer.Renderer import Renderer
from Tools.LoadPixmap import LoadPixmap

ORDNER = "/usr/share/enigma2/Lumen/fill/"


class LumenFill(Renderer):
	GUI_WIDGET = ePixmap

	def __init__(self):
		Renderer.__init__(self)
		self.bilder = {}
		self.stand = None

	def applySkin(self, desktop, parent):
		self.skinAttributes = [(n, w) for n, w in (self.skinAttributes or []) if n not in ("radius", "start", "spur")]  # read by the build, not by the widget
		return Renderer.applySkin(self, desktop, parent)

	def postWidgetCreate(self, instance):
		self.changed((self.CHANGED_DEFAULT,))

	def changed(self, what):
		if self.instance is None:
			return
		try:
			wert, bereich = self.source.value, self.source.range
			prozent = max(0, min(100, int(round(wert * 100.0 / bereich)))) if wert is not None and bereich else 0
		except Exception:
			prozent = 0
		if prozent == self.stand:
			return
		self.stand = prozent
		if not prozent:
			self.instance.hide()
			return
		if prozent not in self.bilder:
			self.bilder[prozent] = LoadPixmap(ORDNER + "%03d.png" % prozent)
		bild = self.bilder[prozent]
		if bild is None:
			self.instance.hide()
			return
		self.instance.setPixmap(bild)
		self.instance.show()

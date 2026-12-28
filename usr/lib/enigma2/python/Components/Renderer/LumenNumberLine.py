# Lumen: the line below the large channel number, exactly as wide as the number itself.
# The widget covers the width the number may take, right aligned like it; "font" is the font of the number, "stellen" as in LumenNumber.
from enigma import eLabel, ePoint, eSize, gFont
from Components.Renderer.Renderer import Renderer
from skin import parseFont


class LumenNumberLine(Renderer):
	GUI_WIDGET = eLabel

	def __init__(self):
		Renderer.__init__(self)
		self.schrift, self.feld, self.stellen, self.zuletzt = None, None, 4, None
		self.seite = "right"

	def applySkin(self, desktop, parent):
		bleibt = []
		for name, wert in self.skinAttributes or []:
			if name == "font":
				self.schrift = parseFont(wert, parent.scale)
			elif name == "stellen":
				self.stellen = int(wert)
			elif name == "seite":  # the side the number stands on
				self.seite = wert
			else:
				bleibt.append((name, wert))
		self.skinAttributes = bleibt
		ergebnis = Renderer.applySkin(self, desktop, parent)
		ort, mass = self.instance.position(), self.instance.size()
		self.feld = (ort.x(), ort.y(), mass.width(), mass.height())
		self.anpassen()
		return ergebnis

	def connect(self, source):
		Renderer.connect(self, source)
		self.changed((self.CHANGED_DEFAULT,))

	def changed(self, what):
		self.anpassen()

	def anpassen(self):
		if not self.instance or not self.feld or self.schrift is None or self.source is None:
			return
		text = (self.source.text or "").strip()
		if text == self.zuletzt:
			return
		self.zuletzt = text
		if not text:
			self.instance.hide()
			return
		x, y, breit, hoch = self.feld
		gross = self.schrift.pointSize if len(text) <= self.stellen else int(self.schrift.pointSize * (self.stellen - 0.25) / len(text))  # as LumenNumber
		try:
			lang = min(breit, eLabel.calculateTextSize(gFont(self.schrift.family, max(12, gross)), text, eSize(4000, 400), True).width())
		except Exception as fehler:
			print("[LumenNumberLine]", type(fehler).__name__)
			lang = breit // 4
		links, rechts = int(gross * 0.08), int(gross * 0.055)  # the empty edge of the digits: the line ends where they do
		self.instance.resize(eSize(max(hoch, lang - links - rechts), hoch))
		self.instance.move(ePoint((x if self.seite == "left" else x + breit - lang) + links, y))
		self.instance.show()

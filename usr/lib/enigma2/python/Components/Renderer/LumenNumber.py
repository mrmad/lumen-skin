# Lumen: the channel number in its pill. Up to four digits it is drawn in the font of the skin. A longer number, as IPTV lists
# have them, gets a smaller font so that it fits the same pill; the pill does not grow for everyone.
from enigma import eLabel, gFont
from Components.Renderer.Renderer import Renderer
from Components.VariableText import VariableText
from skin import parseFont


class LumenNumber(VariableText, Renderer):
	GUI_WIDGET = eLabel
	STELLEN = 4  # what fits at full size

	def __init__(self):
		Renderer.__init__(self)
		VariableText.__init__(self)
		self.schrift = None
		self.faktor = None

	def applySkin(self, desktop, parent):
		bleibt = []
		for name, wert in self.skinAttributes or []:
			if name == "stellen":  # own attribute: the number of digits that fit at full size
				try:
					self.STELLEN = int(wert)
				except ValueError:
					pass
				continue
			if name == "font":
				try:
					self.schrift = parseFont(wert, parent.scale)
				except Exception as fehler:
					print("[LumenNumber]", type(fehler).__name__)
			bleibt.append((name, wert))
		self.skinAttributes = bleibt
		ergebnis = Renderer.applySkin(self, desktop, parent)
		self.anpassen()
		return ergebnis

	def connect(self, source):
		Renderer.connect(self, source)
		self.changed((self.CHANGED_DEFAULT,))

	def changed(self, what):
		self.text = "" if what[0] == self.CHANGED_CLEAR else (self.source.text or "")
		self.anpassen()

	def anpassen(self):
		if not self.instance or self.schrift is None:
			return
		stellen = len((self.text or "").strip())
		faktor = 1.0 if stellen <= self.STELLEN else (self.STELLEN - 0.25) / stellen  # keeps the margin a four-digit number has
		if faktor != self.faktor:
			try:
				self.instance.setFont(gFont(self.schrift.family, max(12, int(self.schrift.pointSize * faktor))))
				self.faktor = faktor
			except Exception as fehler:
				print("[LumenNumber]", type(fehler).__name__)

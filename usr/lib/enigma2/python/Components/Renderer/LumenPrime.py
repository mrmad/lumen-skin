# What the marked channel shows at 20:15: today while that is still ahead, tomorrow afterwards. For the channel lists,
# where the source is the marked channel (ServiceEvent). part="label" gives the heading ("TONIGHT" or "TOMORROW"),
# without it the line "20:15  Title". The renderer of MetrixHD that stood here only knew today and wrote "n/a" after 20:15.
from time import time

from enigma import eLabel

from Components.Converter.LumenGuide import hauptabend, t
from Components.Renderer.Renderer import Renderer
from Components.VariableText import VariableText


class LumenPrime(VariableText, Renderer):
	GUI_WIDGET = eLabel

	def __init__(self):
		Renderer.__init__(self)
		VariableText.__init__(self)
		self.teil = "text"

	def applySkin(self, desktop, parent):
		rest = []
		for name, wert in self.skinAttributes:
			if name == "part":
				self.teil = wert
			else:
				rest.append((name, wert))
		self.skinAttributes = rest
		return Renderer.applySkin(self, desktop, parent)

	def changed(self, what):
		wort, zeit, titel = "", "", ""
		if what[0] != self.CHANGED_CLEAR:
			try:
				dienst = getattr(self.source, "service", None)
				ref = dienst.toString() if dienst else ""
				if ref:
					wort, zeit, titel = hauptabend(ref, time())
			except Exception as fehler:
				print("[LumenPrime]", type(fehler).__name__)
		if self.teil == "label":
			self.text = wort or t("TONIGHT")
		else:
			self.text = "%s  %s" % (zeit, titel) if titel else ""

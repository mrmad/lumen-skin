# Lumen: shows a picture while the marked entry of a menu has the key given in the skin ("key"). The menu itself can only draw signs of
# a symbol font in its tile; the logo of Lumen has its light in several shades.
from enigma import ePixmap
from Components.Renderer.Renderer import Renderer


class LumenMenuLogo(Renderer):
	GUI_WIDGET = ePixmap

	def __init__(self):
		Renderer.__init__(self)
		self.eintrag = "lumen"
		self.index = 0

	def applySkin(self, desktop, parent):
		self.eintrag = dict(self.skinAttributes or []).get("key", self.eintrag)
		self.skinAttributes = [(n, w) for n, w in self.skinAttributes or [] if n != "key"]
		return Renderer.applySkin(self, desktop, parent)

	def postWidgetCreate(self, instance):
		if self.source is not None and self.pruefen not in self.source.onSelectionChanged:
			self.source.onSelectionChanged.append(self.pruefen)
		self.pruefen()

	def preWidgetRemove(self, instance):
		if self.source is not None and self.pruefen in self.source.onSelectionChanged:
			self.source.onSelectionChanged.remove(self.pruefen)

	def changed(self, what):
		self.pruefen()

	def pruefen(self):
		if not self.instance:
			return
		try:
			zeile = self.source.getCurrent()
			da = any(isinstance(teil, str) and teil == self.eintrag for teil in zeile or ())  # the place of the key in the entry differs between images
		except Exception as fehler:
			print("[LumenMenuLogo]", type(fehler).__name__)
			da = False
		self.instance.show() if da else self.instance.hide()

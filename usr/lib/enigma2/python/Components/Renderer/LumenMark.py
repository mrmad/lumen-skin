# The marks "now" and "next" as lettering images, for the two-colour themes (tools/extras.py builds them into marks/).
# The image is chosen by the language of the box when the screen opens, English if there is none for it.
from os.path import dirname, exists

from enigma import ePixmap

from Components.config import config
from Components.Renderer.Renderer import Renderer
from Tools.Directories import SCOPE_SKINS, resolveFilename


class LumenMark(Renderer):
	GUI_WIDGET = ePixmap

	def applySkin(self, desktop, parent):
		self.mark = next((w for a, w in self.skinAttributes or () if a == "mark"), "")
		self.skinAttributes = [(a, w) for a, w in self.skinAttributes or () if a != "mark"]
		ergebnis = Renderer.applySkin(self, desktop, parent)
		try:
			ordner = resolveFilename(SCOPE_SKINS, dirname(config.skin.primary_skin.value) + "/marks/")
			for sprache in (str(config.misc.locale.value)[:2].lower(), "en"):
				datei = "%s%s_%s.png" % (ordner, sprache, self.mark)
				if exists(datei):
					self.instance.setPixmapFromFile(datei)
					break
		except Exception as fehler:
			print("[LumenMark]", type(fehler).__name__, fehler)
		return ergebnis

	def changed(self, what):
		pass

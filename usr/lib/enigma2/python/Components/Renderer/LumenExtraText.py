# Lumen: the texts to LumenExtra: art="facts" (age rating, year, country, genre, rating, length), "second" (original
# title, tagline, seasons), "with" (the first of the cast), "stream" (where it can be streamed).
from Components.Renderer.Renderer import Renderer
from Components.Renderer.LumenExtra import Wartend
from enigma import eLabel


class LumenExtraText(Wartend, Renderer):
	GUI_WIDGET = eLabel

	def __init__(self):
		Renderer.__init__(self)
		self.einrichten()
		self.art = "facts"

	def applySkin(self, desktop, parent):
		self.optionen()
		erledigt = Renderer.applySkin(self, desktop, parent)
		self.changed((self.CHANGED_DEFAULT,))
		return erledigt

	def leer(self):
		self.instance.setText("")

	def zeigen(self, daten):
		if self.art == "streamlabel":  # the heading only stands where logos follow
			self.instance.setText("STREAMING" if daten.get("dienste") else "")
		else:
			self.instance.setText(daten.get({"facts": "fakten", "second": "zweite", "with": "mit", "stream": "stream"}.get(self.art, ""), ""))

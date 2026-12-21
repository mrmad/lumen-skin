# Lumen: rating and age rating of a programme. Types: Rating ("★ 7,8"), Age ("FSK 12", in other languages "12+").
# The rating comes from the poster search (TMDB or TVmaze), the age from the programme guide of the channel. Empty when unknown.
from Components.Converter.Converter import Converter
from Components.Element import cached
from Components.Converter.LumenText import language


class LumenRating(Converter):
	def __init__(self, token):
		Converter.__init__(self, token)
		self.art = token.strip() or "Rating"

	def ereignis(self):
		try:
			return self.source.event
		except AttributeError:
			return None

	@cached
	def getText(self):
		e = self.ereignis()
		if e is None:
			return ""
		try:
			if self.art == "Age":
				daten = e.getParentalData()
				alter = daten.getRating() if daten else 0
				if not alter or alter > 0x0F:
					return ""
				alter += 3  # DVB: the value is the age minus three
				return f"FSK {alter}" if language() == "de" else f"{alter}+"
			from Components.Renderer import LumenPoster
			wert = LumenPoster.wertung(e.getEventName())
			if not wert:
				return ""
			zahl = f"{wert:.1f}"
			return "★ " + (zahl if language() == "en" else zahl.replace(".", ","))
		except Exception:
			return ""

	text = property(getText)

	@cached
	def getBoolean(self):
		return bool(self.getText())

	boolean = property(getBoolean)

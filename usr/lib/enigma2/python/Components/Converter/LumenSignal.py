# Signal quality of the tuner, chained behind FrontendInfo. A stream has no tuner, and "N/A" in that place
# reads like a fault: it shows the word given in the skin (IPTV) instead.
import NavigationInstance
from Components.Converter.Converter import Converter
from Components.Converter.LumenEcm import ist_stream
from Components.Element import cached


class LumenSignal(Converter):
	def __init__(self, token):
		Converter.__init__(self, token)
		self.ersatz = token or "IPTV"

	@cached
	def getText(self):
		try:
			ref = NavigationInstance.instance.getCurrentlyPlayingServiceReference()
			if ref and ist_stream(ref.toString()):
				return "" if self.ersatz in ("Digits", "Empty") else self.ersatz
		except Exception as fehler:
			print("[LumenSignal]", fehler)
		wert = self.source.text
		if self.ersatz == "Digits":  # "99 %" inside a ring: the number alone
			return "".join(z for z in (wert or "") if z.isdigit())
		return wert

	text = property(getText)

	# "Bar": the strength for a progress bar, nothing on a stream
	@cached
	def getValue(self):
		try:
			ref = NavigationInstance.instance.getCurrentlyPlayingServiceReference()
			if ref and ist_stream(ref.toString()):
				return 0
		except Exception as fehler:
			print("[LumenSignal]", fehler)
		return getattr(self.source, "value", 0) or 0

	value = property(getValue)

	@property
	def range(self):
		return getattr(self.source, "range", 65536)

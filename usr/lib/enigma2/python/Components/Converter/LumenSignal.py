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
				return self.ersatz
		except Exception as fehler:
			print("[LumenSignal]", fehler)
		return self.source.text

	text = property(getText)

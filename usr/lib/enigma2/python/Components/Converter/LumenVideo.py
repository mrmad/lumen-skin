# Lumen: video badge like MetrixHDServiceInfo2 "VideoInfo", with one more step: 1080 lines are Full HD (index 7).
from enigma import iServiceInformation
from Components.Converter.MetrixHDServiceInfo2 import MetrixHDServiceInfo2


class LumenVideo(MetrixHDServiceInfo2):
	def hoehe(self):
		try:
			service = self.source.service
			info = service and service.info()
			h = info.getInfo(iServiceInformation.sVideoHeight) if info else -1
			if h is None or h <= 0:
				from enigma import eAVControl
				h = eAVControl.getInstance().getResolutionY(0)
			return int(h)
		except Exception:
			return -1

	def getText(self):
		wert = MetrixHDServiceInfo2.getText(self)
		if wert == "1" and self.hoehe() >= 1080:
			return "7"
		return wert

	text = property(getText)

# Channel name in the place of the logo, only for a channel without a picon (see tools/extras.py, lumen-biglogo)
from enigma import eLabel

from Components.Renderer.Picon import getPiconName
from Components.Renderer.Renderer import Renderer
from ServiceReference import ServiceReference


class LumenNoPicon(Renderer):
	GUI_WIDGET = eLabel

	def changed(self, what):
		if not self.instance:
			return
		text = ""
		try:
			ref = self.source.text if what[0] in (1, 3) else ""
			if ref and not getPiconName(ref):
				text = ServiceReference(ref).getServiceName().replace("\x86", "").replace("\x87", "")
		except Exception as fehler:
			print("[LumenNoPicon]", fehler)
		self.instance.setText(text)

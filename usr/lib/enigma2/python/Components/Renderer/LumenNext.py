# Lumen: the programmes that follow on the marked channel, one per line with their start time.
# The skin used a renderer of MetrixHD for this; current MetrixHD packages no longer ship it, so the list stayed empty.
from time import localtime

from enigma import eEPGCache, eLabel

from Components.Renderer.Renderer import Renderer
from Components.VariableText import VariableText

LINES = 9  # more than any place in the skin shows; the widget cuts off what does not fit


class LumenNext(Renderer, VariableText):
	GUI_WIDGET = eLabel

	def __init__(self):
		Renderer.__init__(self)
		VariableText.__init__(self)

	def changed(self, what):
		self.text = "" if what[0] == self.CHANGED_CLEAR else self.following()

	def following(self):
		service, event = getattr(self.source, "service", None), getattr(self.source, "event", None)
		if service is None or event is None:
			return ""
		try:  # B = begin, T = title; from now on, the running programme first
			found = eEPGCache.getInstance().lookupEvent(["BT", (service.toString(), 0, -1, 1440)]) or []
		except Exception:
			return ""
		lines = []
		for begin, title in found[1:LINES + 1]:
			t = localtime(begin)
			lines.append("%02d:%02d %s" % (t.tm_hour, t.tm_min, title or "n/a"))
		return "\n".join(lines)

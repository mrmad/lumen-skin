# Lumen: the card behind a list, shown only while the list has rows.
# A plain eLabel stays on screen as an empty block while the list is still being loaded (plugin download).
from Components.Renderer.Renderer import Renderer
from enigma import eLabel


class LumenCard(Renderer):
	GUI_WIDGET = eLabel

	def changed(self, what):
		self.zeigen()

	def postWidgetCreate(self, instance):
		self.zeigen()

	def zeigen(self):
		if self.instance is None:
			return
		try:
			voll = len(self.source.list) > 0
		except Exception:
			voll = True  # unknown source: rather the card than a list without one
		self.instance.show() if voll else self.instance.hide()

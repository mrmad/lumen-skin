# Lumen: redraws a screen once, shortly after it opens and after every new list.
# In the package view OpenATV shows the waiting window before the view itself is visible, so its first drawing gets lost.
# This is an empty, transparent widget across the whole screen. Hiding and showing it redraws everything below.
from Components.Renderer.Renderer import Renderer
from enigma import eLabel, eTimer


class LumenRefresh(Renderer):
	GUI_WIDGET = eLabel

	def __init__(self):
		Renderer.__init__(self)
		self.uhr = eTimer()
		self.uhr.callback.append(self.auffrischen)

	def changed(self, what):
		if self.instance and what[0] == self.CHANGED_ALL:
			self.uhr.start(100, True)

	def entry_changed(self, index):  # the list calls this on every connected widget
		pass

	def onShow(self):
		Renderer.onShow(self)
		self.uhr.start(100, True)

	def auffrischen(self):
		if self.instance and not self.suspended:
			self.instance.hide()
			self.instance.show()

	def preWidgetRemove(self, instance):
		self.uhr.stop()

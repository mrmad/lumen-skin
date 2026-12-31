# Lumen: the volume as a number, for the volume window. Asked a few times a second while the window is shown,
# because the volume changes without the source of the widget noticing.
from enigma import eDVBVolumecontrol, eLabel, eTimer

from Components.Renderer.Renderer import Renderer
from Components.VariableText import VariableText


class LumenVolume(Renderer, VariableText):
	GUI_WIDGET = eLabel

	def __init__(self):
		Renderer.__init__(self)
		VariableText.__init__(self)
		self.timer = eTimer()
		self.timer.callback.append(self.read)

	def read(self):
		self.text = str(eDVBVolumecontrol.getInstance().getVolume())

	def changed(self, what):
		self.read()

	def onShow(self):
		self.read()
		self.timer.start(200)

	def onHide(self):
		self.timer.stop()

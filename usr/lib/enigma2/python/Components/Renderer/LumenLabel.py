# Lumen: a label whose running text starts again every time its window is shown.
# Only used on images before OpenATV 8.1 (tools/build.py puts it in): there a running text is stopped when the window hides
# and not started again when it comes back, so a long title in the infobar stood cut off from the second showing on.
# From 8.1 on the image does this itself and the plain Label stays.
from enigma import eTimer

from Components.Renderer.Label import Label


class LumenLabel(Label):
	def __init__(self):
		Label.__init__(self)
		self.anstoss = eTimer()
		self.anstoss.callback.append(self.neu_setzen)

	def onShow(self):
		Label.onShow(self)
		self.anstoss.start(250, True)  # a moment later: at this point the window is not on screen yet and the label would not start (tried on 8.0.1)

	def onHide(self):
		self.anstoss.stop()
		Label.onHide(self)

	def neu_setzen(self):
		text = self.text or ""
		if self.instance and text:  # the same text again would be ignored: empty first, then the text, and the label measures and starts anew
			self.instance.setText("")
			self.instance.setText(text)

	def preWidgetRemove(self, instance):
		self.anstoss.stop()

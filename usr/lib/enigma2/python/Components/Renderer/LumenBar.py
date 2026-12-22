# Lumen: a progress bar that disappears with its track when there is nothing to show.
# The plain Progress renderer always draws its track, even for a row without a programme.
# The source says through "boolean" whether the bar belongs on screen.
from Components.Renderer.Progress import Progress


class LumenBar(Progress):
	def changed(self, what):
		Progress.changed(self, what)
		self.zeigen()

	def postWidgetCreate(self, instance):
		Progress.postWidgetCreate(self, instance)
		self.zeigen()

	def zeigen(self):
		if self.instance is None:
			return
		try:
			da = bool(self.source.boolean)
		except Exception:
			da = False
		self.instance.show() if da else self.instance.hide()

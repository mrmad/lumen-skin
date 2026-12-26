# -*- coding: utf-8 -*-
# Lumen: passes a yes/no on only while the channel comes from a tuner.
# For the tuner letters of the infobar: a tuner that is busy in the background
# (recording, fast channel change, EPG refresh) must not show through the bit
# rate that stands in their place while a stream plays.
from Components.Converter.Converter import Converter
from Components.Converter.Poll import Poll
from Components.Element import cached


def stream_laeuft():
	try:
		import NavigationInstance
		ref = NavigationInstance.instance.getCurrentlyPlayingServiceReference()
		text = ref.toString() if ref else ""
	except Exception:
		return False
	return "//" in text or "%3a//" in text.lower()


class LumenTuned(Poll, Converter):
	def __init__(self, token):
		Converter.__init__(self, token)
		Poll.__init__(self)
		self.poll_interval = 1000
		self.poll_enabled = True
		self.stream = None

	def poll(self):
		# The upstream value only changes with the tuners; a change of channel is seen here
		stream = stream_laeuft()
		if stream != self.stream:
			self.stream = stream
			self.changed((self.CHANGED_DEFAULT,))

	@cached
	def getBoolean(self):
		return bool(self.source.boolean) and not stream_laeuft()

	boolean = property(getBoolean)

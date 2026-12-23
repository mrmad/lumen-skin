# Lumen: keeps a page off the screen while its list is still being loaded.
# A Vu+ shows the running picture with the progress window until the package list is there; other receivers
# (seen on the Dreambox One) draw the empty page at once. This widget hides the page until the list has rows,
# so both look the same. Only the window is hidden: the screen stays the active one and EXIT works as always.
from enigma import eLabel, eTimer

from Components.Renderer.Renderer import Renderer


class LumenWait(Renderer):
	GUI_WIDGET = eLabel
	SPAETESTENS = 20000  # ms. A list that never fills (no network) must not leave the page hidden

	def __init__(self):
		Renderer.__init__(self)
		self.schirm = None
		self.versteckt = False  # False: not yet decided, True: hidden, None: done for this page
		self.uhr = eTimer()
		self.uhr.callback.append(self.zeigen)

	def applySkin(self, desktop, parent):
		self.schirm = parent
		try:
			if self.verstecken not in parent.onShown:
				parent.onShown.append(self.verstecken)
				parent.onClose.append(self.aufraeumen)
		except Exception as fehler:
			print("[LumenWait]", type(fehler).__name__)
		return Renderer.applySkin(self, desktop, parent)

	def leer(self):
		try:
			return len(self.source.list) == 0
		except Exception:
			return False

	def verstecken(self):  # runs right after the page was shown, before it is drawn
		if self.versteckt is not False:
			return
		if self.leer() and self.schirm is not None and self.schirm.instance:
			self.schirm.instance.hide()
			self.versteckt = True
			self.fortschritt(True)
			self.uhr.start(self.SPAETESTENS, True)
		else:
			self.versteckt = None

	def changed(self, what):
		if self.versteckt and not self.leer():
			self.zeigen()

	def zeigen(self):
		self.uhr.stop()
		if self.versteckt:
			self.fortschritt(False)
			if self.schirm is not None and self.schirm.instance:
				self.schirm.instance.show()
		self.versteckt = None

	def aufraeumen(self):  # the page was closed while it was still hidden
		self.uhr.stop()
		if self.versteckt:
			self.fortschritt(False)
		self.versteckt = None

	def fortschritt(self, rund):
		"""The progress window above the running picture: a rounded window as on a Vu+. These receivers show the picture
		in the corners of a rounded window, which is right here and wrong above a page, so it is set back afterwards."""
		try:
			from Screens.Processing import Processing
			from skin import parseColor, parseRadius
			dialog = Processing.instance.processingDialog
			if rund:
				radius, kanten = parseRadius("36")
				dialog.instance.setBackgroundColor(parseColor("lPanel", 0x001b1c25))
				dialog.instance.setCornerRadius(radius, kanten)
			else:
				radius, kanten = parseRadius("0")
				dialog.instance.setCornerRadius(radius, kanten)
				dialog.instance.setBackgroundColor(parseColor("#0014151d", 0x0014151d))
			for tafel in getattr(dialog, "additionalWidgets", []):  # the card inside would fill the corners again
				tafel.instance.hide() if rund else tafel.instance.show()
			dialog.instance.invalidate()
		except Exception as fehler:
			print("[LumenWait] progress window", type(fehler).__name__, fehler)

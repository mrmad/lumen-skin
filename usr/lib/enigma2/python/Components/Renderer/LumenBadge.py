# Lumen: a badge (HD, 16:9, 5.1, TXT ...) that moves up when a badge in front of it is hidden,
# so a row never shows gaps. Works like the normal Pixmap renderer; row="name" groups the badges of one row.
from weakref import WeakSet
from enigma import ePoint, eTimer
from Components.Renderer.Pixmap import Pixmap

ABSTAND = 12
REIHEN = {}   # (row, window) -> badges
TIMER = {}


def ordnen(schluessel):
	glieder = [b for b in REIHEN.get(schluessel, ()) if b.instance is not None]
	if not glieder:
		return
	for b in glieder:
		if b.x0 is None:
			p = b.instance.position()
			b.x0, b.y0 = p.x(), p.y()
	glieder.sort(key=lambda b: b.x0)
	x = glieder[0].x0
	for b in glieder:
		if b.visible:
			if b.instance.position().x() != x:
				b.instance.move(ePoint(x, b.y0))
			x += b.instance.size().width() + ABSTAND


def sicher(schluessel):
	try:
		ordnen(schluessel)
	except Exception as fehler:  # a badge row must never take the interface down
		print("[LumenBadge]", fehler)


def anstossen(schluessel):
	t = TIMER.get(schluessel)
	if t is None:
		t = TIMER[schluessel] = eTimer()
		t.callback.append(lambda: sicher(schluessel))
	t.start(0, True)


class LumenBadge(Pixmap):
	def __init__(self):
		Pixmap.__init__(self)
		self.reihe = ""
		self.schluessel = None
		self.x0 = self.y0 = None

	def applySkin(self, desktop, parent):
		rest = []
		for k, v in self.skinAttributes:
			if k == "row":
				self.reihe = v
			else:
				rest.append((k, v))
		self.skinAttributes = rest
		self.schluessel = (self.reihe, str(parent))
		REIHEN.setdefault(self.schluessel, WeakSet()).add(self)
		fertig = Pixmap.applySkin(self, desktop, parent)
		anstossen(self.schluessel)
		return fertig

	def postWidgetCreate(self, instance):
		Pixmap.postWidgetCreate(self, instance)
		self.onVisibilityChange.append(self.sichtbar)

	def preWidgetRemove(self, instance):
		REIHEN.get(self.schluessel, set()).discard(self)
		if self.sichtbar in self.onVisibilityChange:
			self.onVisibilityChange.remove(self.sichtbar)

	def sichtbar(self, *args):
		if self.schluessel is not None:
			anstossen(self.schluessel)

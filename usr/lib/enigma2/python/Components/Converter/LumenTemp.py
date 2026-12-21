# Lumen: temperature of the receiver's processor, e.g. "54 °C". Empty when the box has no readable sensor.
# Several places are tried, as each receiver family keeps the value elsewhere.
from Components.Converter.Converter import Converter
from Components.Converter.Poll import Poll
from Components.Element import cached

ORTE = ("/proc/stb/sensors/temp0/value", "/proc/stb/fp/temp_sensor_avs", "/proc/stb/fp/temp_sensor", "/sys/devices/virtual/thermal/thermal_zone0/temp", "/sys/class/thermal/thermal_zone0/temp")


def grad():
	for ort in ORTE:
		try:
			with open(ort) as datei:
				wert = float(datei.read().split()[0])
		except (OSError, ValueError, IndexError):
			continue
		if wert > 1000:  # millidegrees
			wert /= 1000
		if 5 < wert < 130:
			return int(round(wert))
	return None


class LumenTemp(Poll, Converter):
	def __init__(self, token):
		Converter.__init__(self, token)
		Poll.__init__(self)
		self.poll_interval = 30000
		self.poll_enabled = True

	@cached
	def getText(self):
		wert = grad()
		return "" if wert is None else f"{wert} °C"

	text = property(getText)

	@cached
	def getBoolean(self):
		return grad() is not None

	boolean = property(getBoolean)

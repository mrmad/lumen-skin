import re
#!/usr/bin/python3
# Lumen: builds the base file of the skin on the receiver from the installed MetrixHD.
# Only the values of the colours listed under <colors> in skin.xml are replaced, so that windows, lists
# and all other screens get the Lumen colours too. Usage: python3 build.py
import glob, os, re, sys
sys.dont_write_bytecode = True
from restyle import grunddatei, umbauen
import optionen
import plugin_screens
import upscale
import extras
import varianten
import aufloesung
import epgbilder
import logobild
ORT = "/usr/share/enigma2"
S = os.environ.get("LUMEN_SKINS", ORT)  # another folder, only for tests
# Converted to 2560x1440 from the MetrixHD on the box (upscale.py), the skin contains no file of MetrixHD
GRUNDLAGE = S + "/Lumen/base"
# Lumen settings (Extensions > Lumen): colour and views, always starting from the original files of the skin
WAHL = optionen.anwenden(S + "/Lumen/")
print("Files converted:", upscale.schreiben(S + "/MetrixHD/skinfiles", GRUNDLAGE))
print("Screens restyled:", umbauen(GRUNDLAGE, S + "/Lumen/screens"))
print("Plugin screens:", plugin_screens.schreiben(S + "/Lumen/screens"))
src = open(GRUNDLAGE + "/skin_base.MySkin.xml", encoding="utf-8").read()
mine = open(S + "/Lumen/skin.xml", encoding="utf-8").read()
farben = dict(re.findall(r'<color name="([^"]+)" value="([^"]+)"', mine))
n = 0
def ers(m):
	global n
	name = m.group(1)
	if name in farben:
		n += 1
		return '<color name="%s" value="%s"' % (name, farben[name])
	return m.group(0)
out = re.sub(r'<color name="([^"]+)" value="[^"]+"', ers, src)
open(S + "/Lumen/skin_base.lumen.xml", "w", encoding="utf-8").write(grunddatei(out, ORT + "/Lumen"))
print("skin_base.lumen.xml written, %d colours replaced" % n)


# Row templates of the channel list: based on the MetrixHD file, its three list styles get the Lumen row
Z = S + "/Lumen/"
quelle = open(S + "/MetrixHD/WQHD/skinTemplates.xml", encoding="utf-8").read()
zeilen = open(Z + "channellist.xml", encoding="utf-8").read()
kopf = 'fonts="LTitle;34,LText;28,LNumber;32,LNumber;27"'
n = 0
for name in ("Single-line list", "Picture list with remaining time", "Picture list with percentage"):
    m = re.search(r'(<template component="serviceList" name="%s"[^>]*?)fonts="[^"]*"([^>]*>).*?(\n\t</template>)' % re.escape(name), quelle, re.S)
    if m:
        quelle = quelle[:m.start()] + m.group(1) + kopf + m.group(2) + "\n" + zeilen.rstrip("\n") + m.group(3) + quelle[m.end():]
        n += 1
ziel = Z + "skinTemplates.xml"
if os.path.islink(ziel):
    os.remove(ziel)
open(ziel, "w", encoding="utf-8").write(quelle)
print("List templates replaced:", n)


# Graphics: own images come first, then the large ones from MetrixHD/WQHD, then the normal ones from MetrixHD.
# An update of MetrixHD resets its main folder to the small images, MetrixHD/WQHD stays the same.
def inhalt(ordner):
    return set(os.listdir(ordner)) if os.path.isdir(ordner) else set()


def verknuepfen(ordner, eigene=()):  # eigene: file name -> own image of the skin
    ziel = Z + ordner
    if os.path.islink(ziel):
        os.remove(ziel)
    os.makedirs(ziel, exist_ok=True)
    gross, normal = S + "/MetrixHD/WQHD/" + ordner + "/", S + "/MetrixHD/" + ordner + "/"
    soll = inhalt(gross) | inhalt(normal) | set(eigene)
    for datei in inhalt(ziel) - soll:
        if os.path.islink(ziel + "/" + datei) and not os.path.exists(ziel + "/" + datei):
            os.remove(ziel + "/" + datei)  # broken link
    for datei in soll:
        weg = ziel + "/" + datei
        if datei not in eigene and (os.path.isdir(gross + datei) and os.path.isdir(normal + datei) or os.path.isdir(weg) and not os.path.islink(weg)):
            verknuepfen(ordner + "/" + datei)
            continue
        if os.path.lexists(weg):
            os.remove(weg)
        os.symlink(Z + eigene[datei] if datei in eigene else (gross if os.path.exists(gross + datei) else normal) + datei, weg)


def bilder(ordner):
    return {d: ordner + "/" + d for d in os.listdir(Z + ordner) if d.endswith(".png") and not d.startswith(".")}


schalter = {d: "graphics/icons/" + d for d in ("icon_crypt.png", "record.png", "menu_on.png", "menu_off.png")}
NICHT = ("skin.xml", "skin.MySkin.xml", "prev.png", "skinTemplates.xml", "WQHD", "FHD")
for name in sorted((inhalt(S + "/MetrixHD") | inhalt(S + "/MetrixHD/WQHD")) - set(NICHT)):
    gross, normal, weg = S + "/MetrixHD/WQHD/" + name, S + "/MetrixHD/" + name, Z + name
    if name in ("icons", "buttons") or os.path.lexists(weg) and not os.path.islink(weg) and not os.path.isdir(weg):
        continue
    if os.path.isdir(gross):
        verknuepfen(name)
    elif not os.path.isdir(weg) or os.path.islink(weg):
        if os.path.lexists(weg):
            os.remove(weg)
        os.symlink(gross if os.path.exists(gross) else normal, weg)
verknuepfen("icons", {**bilder("graphics/lists"), **schalter})
verknuepfen("icons/message", bilder("graphics/lists/message"))
verknuepfen("buttons", bilder("graphics/keys"))
verknuepfen("epg", bilder("graphics/epg"))
# Weather plugin (MSN): its icon server no longer answers, the plugin looks into <skin>/weather_icons/ first
WETTER = {"storm": (0, 1, 2, 3, 4, 17, 35, 37, 38, 39, 45, 47), "snow": (5, 6, 7, 13, 14, 15, 16, 18, 41, 42, 43, 46), "rain": (8, 9, 10, 11, 12, 40),
    "fog": (19, 20, 21, 22), "clouds": (23, 24, 25, 26, 27, 28), "partly": (29, 30, 44), "moon": (31, 33), "sun": (32, 34, 36)}
os.makedirs(Z + "weather_icons", exist_ok=True)
for art, codes in WETTER.items():
    for code in codes:
        weg = Z + "weather_icons/%d.png" % code
        if os.path.lexists(weg):
            os.remove(weg)
        os.symlink("../graphics/icons/w148_%s.png" % art, weg)
# Boot logo: the large MPEG-1 file is fine on Vu+, other chips (Dreambox, Octagon ...) show it distorted.
# They get the standard MPEG-2 version in 1920x1080 instead.
if not os.path.exists("/proc/stb/info/vumodel") and os.path.isfile(Z + "bootlogo_hd.mvi"):
    import shutil
    shutil.copyfile(Z + "bootlogo_hd.mvi", Z + "bootlogo.mvi")
# pages of settings and other windows -> the key of the menu symbol they get
SEITEN = {"Recording": "recording_setup", "MovieSelection": "movie_selection", "Timeshift": "timshift_setup", "Usage": "usage_setup", "Subtitle": "subtitle_setup", "AutoLanguage": "autolanguage_setup",
	"UserInterface": "user_interface", "RemoteButton": "remote_setup", "ChannelSelection": "channelselection_setup", "Display": "display_setup", "Keyboard": "keyboard", "EPG": "epg_setup", "EPGMulti": "setup_epgmulti",
	"EPGEnhanced": "setup_epgenhanced", "EPGInfobar": "setup_epginfobar", "EPGInfobarGraphical": "setup_epginfobargraphical", "EPGGraphical": "setup_epggraphical", "EPGVertical": "setup_epgvertical", "HardDisk": "harddisk_setup",
	"Logs": "logs_setup", "dvdplayer": "dvdplayer_setup", "SpecialFeatures": "specialfeatures_menu", "OSD3D": "setup_osd3d", "OscamInfo": "oscam_info", "HDMICEC": "hdmicec", "Audio": "audio_setup", "SleepTimer": "sleep",
	"VolumeAdjust": "volume_adjust", "Tuner": "tuner_setup", "CISettings": "ci_settings", "RecordTimer": "timer_edit", "Playback": "playback_setup", "CiSelection": "ci_selection", "Softcam": "softcam_settings",
	"NetworkServicesSetup": "networkservices_setup", "NetworkInadynSetup": "Inadyn_setup", "NetworkMiniDLNASetup": "minidlna_setup", "NetworkuShareSetup": "netushare_setup", "NetworkSambaSetup": "netsamba_setup",
	"NetworkNFSSetup": "netnfs_setup", "Password": "password_setup", "FileCommander": "filecommand", "StorageDeviceAction": "device_manager", "DeviceManagerMountPoints": "mount_manager", "Picon": "picon_setup",
	"WeatherSettings": "Weather_MSN", "DNS": "dns_setup", "SecParameterSettings": "SecParameterSettings", "ShootYourScreen": "picture_info_screen", "specialjump": "numzapext_setup",
	"LocationBox": "backup_location", "InformationReceiver": "receiver_info_screen", "InformationTuner": "tuner_info_screen", "InformationStorage": "storage_info_screen", "InformationMemory": "memory_info_screen",
	"InformationMultiBoot": "multiboot_info_screen", "InformationStreaming": "streaming_info_screen", "InformationGeolocation": "geolocation_info_screen", "InformationService": "service_info_screen",
	"InformationPicture": "picture_info_screen", "InformationBenchmark": "benchmark_info_screen", "SoftcamPanel": "cam", "VideoEnhancementSetup": "videoenhancement_setup", "LocaleSelection": "locale_setup",
	"InputDeviceSelection": "input_device_setup", "uShareSelection": "netushare_setup", "FastScanScreen": "fastscan", "AudioSelection": "audio_menu", "LED_GigaSetup": "LED_Giga", "ConflictTimerOverview": "timer_edit",
	"VirtualKeyboard": "keyboard", "Subtitles": "subtitle_selection", "ScanSetup": "manual_scan", "ScanSimple": "auto_scan", "PermanentClockMenu": "permanent_clock", "LEDBrightnessSetup": "led_setup",
	"LCDdisplayMenu": "display_setup", "PermanentVfdClockMenu": "permanent_clock", "VFD_INISetup": "VFD_INI", "supportchannel_YTChannel": "supportchannel_YTChannel", "CIselectMainMenu": "ci_selection",
	"PiconsUpdaterView": "picon_setup", "UI3DSetupScreen": "setup_osd3d", "FileCommanderContextMenu": "filecommand", "ExtensionsList": "plugin_selection", "MultiBootWizard": "multiboot", "BackupSettingsView": "backup_system",
	"ServiceScan": "scan", "CrashlogReportConfiguration": "logs_setup", "NetflixEd": "Netflix Plugin", "SimpleChannelSelection": "channelselection_setup"}


# groups of windows ("keys"): the character MetrixHD gives them -> the key of the menu symbol
GRUPPEN = {0xE912: "information", 0xE960: "network_info_screen", 0xE964: "netmounts_manager", 0xE9A7: "network", 0xE9BD: "network", 0xE911: "channelselection_setup", 0xE97A: "scan", 0xE9B4: "scan",
	0xE9B6: "setup", 0xE9BF: "parental_setup", 0xE91E: "cccam_info", 0xE9C0: "script_manager", 0xE90F: "harddisk_setup", 0xE9B9: "timermenu", 0xE9C1: "ci_settings", 0xE9C2: "software_update", 0xE956: "plugin_selection",
	0xE903: "bluetooth_setup", 0xE9BB: "Weather_MSN", 0xE9BE: "youtubetv", 0xE9C3: "package_manager", 0xE9C4: "movie_selection", 0xE94C: "distribution_info_screen", 0xE984: "channelselection_setup", 0xE90B: "tempfancontrol",
	0xE9A2: "timer_edit", 0xE9A1: "powertimer_edit", 0xE9C5: "powertimer_edit", 0xE9B5: "video_setup", 0xE909: "filecommand", 0xE982: "tuner_setup", 0xE980: "sat_ip_client", 0xE97E: "positioner_setup", 0xE904: "openwebif",
	0xE910: "hdmicec", 0xE976: "pip_setup", 0xE913: "iptv_config", 0xE96C: "Weather_MSN", 0xE992: "volume_adjust", 0xE981: "streaming_info_screen", 0xE929: "epgrefresh", 0xE930: "epgimporter", 0xE9BA: "animation_setup",
	0xE974: "buttonsetup_setup", 0xE91F: "ci_settings", 0xE9C8: "Weather_MSN", 0xE9C9: "backup_image", 0xE9CB: "software_manager", 0xE9CD: "media_player", 0xE9CE: "Chromium Plugin", 0xE9D0: "information", 0xE9B1: "remote_setup",
	0xE9D1: "movie_selection", 0xE97F: "SecParameterSettings", 0xE9B3: "multiboot", 0xE9DC: "e2mdb", 0xE942: "datetime_setup", 0xE902: "datetime_setup", 0xE98C: "softcam_settings"}


def menuesymbole(ordner):
	"""All menus use Lumen's own symbol font: a fine line, in lists and in the large tile. Every menu key gets a character, also keys a newer MetrixHD adds."""
	import glob
	eigene = dict(re.findall(r'<menu key="([^"]*)" image="([^"]*)"', open(ordner + "skin.xml", encoding="utf-8").read()))
	standard = eigene.get("default", "")
	seite = lambda m: m.group(1) + m.group(2) + m.group(3) + (eigene.get(SEITEN.get(m.group(2), "setup")) or standard) + m.group(4)
	for datei in glob.glob(ordner + "*.xml") + glob.glob(ordner + "screens/*.xml"):
		text = open(datei, encoding="utf-8").read()
		neu = text
		if not datei.endswith("/skin.xml"):
			neu = re.sub(r'(<menu key=")([^"]*)(" image=")[^"]*(")', lambda m: m.group(1) + m.group(2) + m.group(3) + eigene.get(m.group(2), standard) + m.group(4), neu)
			neu = re.sub(r'(<(?:setup|screen) key=")([^"]*)(" image=")[^"]*(")', seite, neu)
			neu = re.sub(r'(<(?:setup|screen) keys="[^"]*" image=")([^"])(")', lambda m: m.group(1) + (eigene.get(GRUPPEN.get(ord(m.group(2)), "setup")) or standard) + m.group(3), neu)
			# MetrixHD also names several keys in one tag: these get the default here, skin.xml names each of them
			neu = re.sub(r'(<menu keys="[^"]*" image=")[^"]*(")', lambda m: m.group(1) + standard + m.group(2), neu)
		neu = re.sub(r'(<widget name="traffic_[a-z]+"[^>]*alphatest=")on(")', r"\1blend\2", neu)  # feed status light: soft edges and glow
		neu = re.sub(r"\n[ \t]*MultiContentEntryPixmap\w*\([^\n]*# index \d+ is the div pixmap[^\n]*", "", neu)  # MetrixHD's bluish divider under each row
		neu = re.sub(r'(<widget name="menuimage"[^>]*font=")MetrixLogos;', r"\1LumenIcons;", neu)
		neu = re.sub(r'(<widget name="Image"[^>]*font=")MetrixLogos;', r"\1LumenIcons;", neu)
		neu = re.sub(r'(<template [^>]*fonts="[^"]*)MetrixLogos;', r"\1LumenIcons;", neu)
		if neu != text:
			open(datei, "w", encoding="utf-8").write(neu)


menuesymbole(Z)
print("Pictures of the guides:", epgbilder.anwenden(Z), "logo:", logobild.anwenden(Z))
optionen.nachziehen(Z, WAHL)
extras.anwenden(Z)
print("Elements of the infobar changed:", varianten.elemente(Z, WAHL))
print("Resolution:", WAHL.get("resolution", "1440"), "screens marked:", aufloesung.anwenden(Z, WAHL))
if optionen.laufschrift_anstossen():  # before OpenATV 8.1: running texts get the label that starts them again at every showing
	anzahl = 0
	for datei in sorted(set(glob.glob(Z + "screens/*.xml") + glob.glob(Z + "*.xml"))):
		text = open(datei, encoding="utf-8").read()
		neu, n = re.subn(r'(<widget\b(?=[^>]*\bscrollText=)[^>]*?\brender=")Label(")', r"\1LumenLabel\2", text)
		if n:
			anzahl += n
			open(datei, "w", encoding="utf-8").write(neu)
	print("Running texts restarted at every showing:", anzahl)
tot = [w + "/" + d for w, ds, fs in os.walk(S + "/Lumen") for d in ds + fs if not os.path.exists(w + "/" + d)]
print("Broken links:", len(tot), *tot[:5])
# Loading ahead makes the image formats the views have asked for. When other views are chosen, the old list goes:
# the receiver then notes anew what the views in use show (Components/Renderer/LumenPoster.py, format_merken).
ansichten = "|".join(str(WAHL.get(k, "")) for k in ("infobar", "secondinfobar", "channellist", "epg", "eventview", "resolution", "artwork", "clock", "facts", "number", "nextcard", "logo"))
try:
	alt = open(optionen.ETC + "/lumen_formats.views", encoding="utf-8").read()
except OSError:
	alt = ""
if alt != ansichten:
	try:
		os.remove(optionen.ETC + "/lumen_formats.json")
	except OSError:
		pass
	try:
		open(optionen.ETC + "/lumen_formats.views", "w", encoding="utf-8").write(ansichten)
		print("Views changed: image formats for loading ahead are noted anew")
	except OSError:
		pass

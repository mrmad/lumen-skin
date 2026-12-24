#!/bin/sh
# Lumen: installs or updates the skin on an OpenATV receiver.
# Run on the receiver:  wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/install.sh | sh
# Installs missing packages (MetrixHD, python3-pillow and Python modules) from the OpenATV feed.
# Touches: /usr/share/enigma2/Lumen, Lumen*.py in Components/Converter and Components/Renderer,
# and the line config.skin.primary_skin in /etc/enigma2/settings. The first installation also selects the channel list with
# cards and logos (three lines config.channelSelection.*). What was set before is remembered for uninstall.sh.
set -e
REPO="mrmad/lumen-skin"
BRANCH="main"
ROOT="${LUMEN_ROOT:-}"          # only for tests: another root folder, no restart
SKINS="$ROOT/usr/share/enigma2"
PY="$ROOT/usr/lib/enigma2/python/Components"
ETC="$ROOT/etc/enigma2"
OPKG="${LUMEN_OPKG:-opkg}"       # only for tests
ADDED=""
INFO="${LUMEN_INFO:-/usr/lib/enigma.info}"

say() { echo "[Lumen] $*"; }
stop() { say "ERROR: $*"; say "The skin has not been changed.${ADDED:+ Packages installed:$ADDED}"; exit 1; }
metrix() { [ -d "$SKINS/MetrixHD/skinfiles" ] && [ -d "$SKINS/MetrixHD/WQHD" ]; }
modules() { python3 -c "import $1" 2>/dev/null; }

# Installs what is missing. Packages that are already there are left alone, nothing is upgraded.
packages() {
	need=""
	metrix || need="$need enigma2-plugin-skins-metrix-atv"
	modules xml.etree.ElementTree || need="$need python3-xml"
	modules json || need="$need python3-json"
	modules "ssl, urllib.request" || need="$need python3-netclient"
	modules html || need="$need python3-html"
	modules "PIL.Image, PIL.ImageDraw, PIL.ImageFont" || need="$need python3-pillow"
	[ -n "$need" ] || { say "All required packages are installed."; return 0; }
	say "Missing packages:$need"
	if [ -n "$ROOT" ] && [ -z "$LUMEN_OPKG" ]; then say "(test: not installed)"; return 0; fi
	"$OPKG" update >/dev/null 2>&1 </dev/null || say "Not every package list could be loaded, trying anyway ..."
	for p in $need; do
		say "Installing $p ..."
		if "$OPKG" install "$p" >"$TMP/opkg.log" 2>&1 </dev/null; then ADDED="$ADDED $p"; else say "$p could not be installed:"; tail -n 3 "$TMP/opkg.log"; fi
	done
}

info() { sed -n "s/^$1=//p" "$INFO" 2>/dev/null | head -n 1 | tr -d "'\""; }

main() {
	[ "$(id -u)" = 0 ] || [ -n "$ROOT" ] || stop "please run as root on the receiver"
	[ "$(info distro)" = openatv ] || stop "this skin is made for OpenATV only"
	# 2560x1440 only on OpenATV 8.1 or newer and on receivers that offer it; everywhere else the skin is built in 1920x1080 (tools/optionen.py decides)
	case "$(info imageversion)" in
		8.[1-9]*|9.*|[1-9][0-9].*) [ "$(info wqhdskin)" = True ] || say "This receiver does not offer 2560x1440 skins: Lumen is built in 1920x1080." ;;
		8.0*) say "Found OpenATV $(info imageversion). 2560x1440 needs OpenATV 8.1 or newer: Lumen is built in 1920x1080 here." ;;
		*) stop "needs OpenATV 8.0 or newer, found $(info imageversion)" ;;
	esac
	command -v python3 >/dev/null || stop "python3 is missing"

	TMP="$(mktemp -d /tmp/lumen.XXXXXX)"
	trap 'rm -rf "$TMP"' EXIT
	packages
	metrix || stop "the MetrixHD skin is missing and could not be installed. Try: opkg update && opkg install enigma2-plugin-skins-metrix-atv"
	modules "xml.etree.ElementTree, json, urllib.request, html" || stop "Python modules are missing and could not be installed"
	if [ -n "$LUMEN_SOURCE" ]; then
		cp -r "$LUMEN_SOURCE" "$TMP/source"
	else
		say "Downloading ..."
		wget -q -O "$TMP/skin.tar.gz" "https://github.com/$REPO/archive/refs/heads/$BRANCH.tar.gz" || stop "download failed"
		mkdir "$TMP/unpacked"
		tar -xzf "$TMP/skin.tar.gz" -C "$TMP/unpacked" || stop "the download is damaged"
		mv "$TMP"/unpacked/* "$TMP/source"
	fi
	new="$TMP/source/usr/share/enigma2/Lumen"
	parts="$TMP/source/usr/lib/enigma2/python/Components"
	[ -f "$new/skin.xml" ] && [ -f "$parts/Renderer/LumenPoster.py" ] || stop "the download is incomplete"

	# Build once in a temporary folder. If MetrixHD has changed too much, it fails here and the receiver stays as it is.
	say "Test build ..."
	mkdir "$TMP/test"
	ln -s "$SKINS/MetrixHD" "$TMP/test/MetrixHD"
	cp -r "$new" "$TMP/test/"
	LUMEN_SKINS="$TMP/test" python3 "$TMP/test/Lumen/tools/build.py" >"$TMP/log" 2>&1 || { cat "$TMP/log"; stop "the skin could not be built"; }
	python3 -c 'import sys, xml.etree.ElementTree as E; [E.parse(f) for f in sys.argv[1:]]' "$TMP/test/Lumen/skin.xml" "$TMP/test/Lumen/skin_base.lumen.xml" "$TMP"/test/Lumen/screens/*.xml || stop "the skin could not be built"

	# Enigma2 writes its settings when it stops, so change them only while it is stopped
	say "Installing ..."
	if [ -z "$ROOT" ]; then
		trap 'rm -rf "$TMP"; init 3' EXIT          # whatever happens, the interface comes back
		init 4; sleep 4
	fi
	first=1
	[ ! -d "$SKINS/Lumen" ] || first=""
	# busybox rm can stop with "Directory not empty" on the many links build.py leaves; a second pass removes the rest
	rm -rf "$SKINS/Lumen" 2>/dev/null || { sleep 1; rm -rf "$SKINS/Lumen"; }
	cp -r "$new" "$SKINS/Lumen"
	LUMEN_SKINS="$SKINS" python3 "$SKINS/Lumen/tools/build.py"
	cp "$parts"/Converter/Lumen*.py "$PY/Converter/"
	cp "$parts"/Renderer/Lumen*.py "$PY/Renderer/"
	# settings in Extensions > Lumen (colour, views, updates)
	rm -rf "$PY/../Plugins/Extensions/Lumen"; mkdir -p "$PY/../Plugins/Extensions"
	cp -r "$parts/../Plugins/Extensions/Lumen" "$PY/../Plugins/Extensions/"
	modules PIL.Image || say "Note: python3-pillow is missing. The skin works, but shows placeholders instead of posters."

	old="$(grep '^config.skin.primary_skin=' "$ETC/settings" | grep -v '=Lumen/' || true)"
	if [ -n "$old" ]; then echo "$old" >"$ETC/lumen-previous-skin.txt"; fi
	grep -v '^config.skin.primary_skin=' "$ETC/settings" >"$ETC/settings.lumen" || true
	echo 'config.skin.primary_skin=Lumen/skin.xml' >>"$ETC/settings.lumen"
	mv "$ETC/settings.lumen" "$ETC/settings"
	# OpenATV starts with its classic list ("Legacy mode"). Select the cards once, updates keep what the user has chosen since.
	if [ -n "$first" ]; then
		: >"$ETC/lumen-assistant"   # the setup assistant opens once after this installation
		list='^config.channelSelection.\(screenStyle\|widgetStyle\|showPicon\)='
		[ -f "$ETC/lumen-previous-list.txt" ] || grep "$list" "$ETC/settings" >"$ETC/lumen-previous-list.txt" || true
		grep -v "$list" "$ETC/settings" >"$ETC/settings.lumen" || true
		{
			echo 'config.channelSelection.screenStyle=ChannelSelectionDefault'
			echo 'config.channelSelection.widgetStyle=Picture list with remaining time'
			echo 'config.channelSelection.showPicon=True'
		} >>"$ETC/settings.lumen"
		mv "$ETC/settings.lumen" "$ETC/settings"
	fi
	[ -z "$ROOT" ] || { say "Done (test)."; exit 0; }
	trap 'rm -rf "$TMP"' EXIT
	rm -rf /tmp/lumen-posters  # images drawn by the version before: a new version may choose other pictures
	init 3
	say "Restarting the user interface, please wait ..."
	i=0
	while [ $i -lt 45 ]; do
		sleep 2
		pidof enigma2 >/dev/null && wget -q -T 2 -O /dev/null http://127.0.0.1/ 2>/dev/null && break
		i=$((i + 1))
	done
	if pidof enigma2 >/dev/null; then say "Done. Enjoy!"; else say "The interface is not running yet. Wait a moment, then see Troubleshooting in the README."; fi
}

# Everything sits in a function so that a broken download never runs half a script
main "$@"

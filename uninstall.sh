#!/bin/sh
# Lumen: removes the skin and brings back the skin that was active before.
# Run on the receiver:  wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/uninstall.sh | sh
set -e
ROOT="${LUMEN_ROOT:-}"
ETC="$ROOT/etc/enigma2"
PY="$ROOT/usr/lib/enigma2/python/Components"

main() {
	[ -n "$ROOT" ] || { init 4; sleep 4; }
	# Only touch the setting if this skin is the active one
	if grep -q '^config.skin.primary_skin=Lumen/' "$ETC/settings"; then
		old="$(cat "$ETC/lumen-previous-skin.txt" 2>/dev/null || true)"
		file="${old#config.skin.primary_skin=}"
		[ -n "$file" ] && [ -f "$ROOT/usr/share/enigma2/$file" ] || old="config.skin.primary_skin=MetrixHD/skin.xml"
		grep -v '^config.skin.primary_skin=' "$ETC/settings" >"$ETC/settings.lumen" || true
		echo "$old" >>"$ETC/settings.lumen"
		mv "$ETC/settings.lumen" "$ETC/settings"
		# Channel list as it was before the first installation
		if [ -f "$ETC/lumen-previous-list.txt" ]; then
			grep -v '^config.channelSelection.\(screenStyle\|widgetStyle\|showPicon\)=' "$ETC/settings" >"$ETC/settings.lumen" || true
			cat "$ETC/lumen-previous-list.txt" >>"$ETC/settings.lumen"
			mv "$ETC/settings.lumen" "$ETC/settings"
		fi
	fi
	rm -rf "$ROOT/usr/share/enigma2/Lumen"
	rm -f "$ETC/lumen-previous-skin.txt" "$ETC/lumen-previous-list.txt" "$ETC/lumen_tmdb.txt" "$ETC/lumen_place.json" "$ETC/lumen.json" "$ETC/lumen_update_seen.txt" "$ETC/lumen-assistant" "$ETC/lumen-secondinfobar" "$ETC/lumen_tvdb.txt"
	rm -f "$PY"/Converter/Lumen*.py* "$PY"/Renderer/Lumen*.py*
	rm -rf "$PY/../Plugins/Extensions/Lumen"
	if [ -z "$ROOT" ]; then
		rm -rf /tmp/lumen-posters /tmp/lumen-picons
		# saved pictures on a hard disk or USB stick
		sed -n 's#^/dev/[^ ]* \(/media/[^ ]*\) .*#\1#p' /proc/mounts | while read -r d; do rm -rf "$(printf '%b' "$d")/lumen-skin"; done
	fi
	[ -n "$ROOT" ] || init 3
	echo "[Lumen] Removed."
}

main "$@"

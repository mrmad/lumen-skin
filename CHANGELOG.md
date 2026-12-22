# Changelog

## 1.4 (2026-12-22)

### New

- Channel list: when a folder is marked (bouquet, provider, satellite), the empty panels on the right make way for the picture. New setting "Marked folder": show its channels there instead, with what is on right now
- Infobar: the temperature has a symbol like the other values
- Tonight at 20:15: OK on a programme that has not started offers to switch, to be reminded at its start or to record it
- Tonight at 20:15: the three best rated programmes carry a mark, blue puts the best rated first
- Enhanced Movie Center: poster of the selected recording
- CPU Control (receivers with an Amlogic processor such as Dreambox One and Two) has a Lumen screen, after a contribution by dniestre in the forum
- Setup assistant: six pages for colour, infobar and channel list, each with its screenshot. Opens once after a first installation with the install command, later under More in the settings

### Changed

- Bouquet overview: folder symbols and names sit further left
- Settings screens: the large accent tile on the right is a smaller dark tile with the symbol in the accent colour
- Software update and plugin lists: the status symbols are slim line symbols instead of filled tiles
- Settings: the preview follows a new value at once

### Fixed

- Settings and other submenus: title, date, clock and the coloured keys stood directly on the TV picture and were hard to read above a bright scene. Both rows have a glass bar now
- Software update: the second line of an entry was cut off

## 1.3 (2026-12-21)

### New

- Settings under Extensions › Lumen: four colours, glass strength and other views for infobar, second infobar, programme details, EPG and channel list, each with a real screenshot as preview
- More choices there: picons on a light tile, text pills for picture and sound, rating and age rating at the title
- Update search in the settings, optionally once after each start. Settings can be backed up to a hard disk or USB stick
- TMDB key and a fresh search for missing posters right in the settings. Posters that xtraEvent has already saved are used first
- Tonight at 20:15: the first TV favourites as a wall of posters, yellow switches to now
- Screens of their own for the recordings list, graphical EPG, radio and OScam Info
- Infobar: satellite position under the channel name (IPTV for streams), FHD badge from 1080 lines, temperature of the receiver

### Changed

- All menus in the look of the channel list: main menu with the running programme, context menus, help and on-screen keyboard
- Extensions in tiles and as a list in the Lumen look
- Weather plugin with icons for wind, humidity and station

### Fixed

- Reception details stayed empty with softcams that write the CCcam format
- Enhanced Movie Center: cut-off titles and key labels
- Weather plugin: missing weather icons, Lumen now brings its own
- Cut-off rows in the help list
- The mark for a key without function covered the title. It is now a small tile in the middle of the screen

## 1.2 (2026-12-21)

### New

- Tuner display A to H in the infobar, red REC tag while recording
- Yes/no, message, input, volume and "please wait" windows in the Lumen look

### Changed

- Smaller menu icons, EPG title under the picture, long titles scroll

### Fixed

- Cut-off rows in 25 lists, for example audio selection and plugin manager
- Installer retries when the old skin folder cannot be removed at once

## 1.1 (2026-12-20)

- New channel list view with live TV at the top right. In the OpenATV settings, set “Channel Selection Screen” to “List and live TV”. The normal view stays the default.
- Channel list: readable font sizes, spacing and colours for the classic list of OpenATV (the one with an adjustable number of rows). Text was far too small there.
- Channel list: a scroll bar at the right edge. It only appears if the list is longer than one page. In “Legacy mode” the selected row has the colour gradient of the cards too, and the progress bars have no frame any more.
- Channel list: programme titles in a muted yellow, to tell them apart from the channel names.
- Long descriptions scroll by themselves after a few seconds, in the EPG, the channel list and the second infobar.
- Posters: images for the channels around the selected one are loaded in advance, and search results are saved on the drive.
- Installer: a new installation now selects the channel list with cards and logos. Before, OpenATV started with its classic list. Updates keep your choice, the uninstaller brings back the previous one.
- The skin is also available as an IPK file.

## 1.0 (2026-12-20)

First version, for OpenATV 8.1 in 2560x1440.

- Infobar, second infobar, channel list, EPG and all menus in one look, plus screens for 34 extensions
- Posters and scene images with or without your own TMDB key, saved on a hard disk or USB stick if there is one
- Title cards and placeholders when there is no picture
- Boot logo, and the same picture when the receiver restarts or shuts down
- Seven languages
- The installer adds missing packages and remembers the previous skin

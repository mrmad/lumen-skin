# Changelog

## 2.3.2 (2027-01-01)

### Fixed

- The timer list (record timers and scheduler) crashed with a green screen after an OpenATV update from 30 December on. MetrixHD now keeps its screens with fixed sizes in files of their own; Lumen builds from the MetrixHD on the receiver and did not read them, so the timer list and ten other parts (among them the remote control picture of the setup wizard and the FileCommander window) were missing. The update builds the skin anew and reads them.

## 2.3.1 (2026-12-31)

### Fixed

- Channel list: **Next** stayed empty after the OpenATV update of 30 December. The MetrixHD package no longer ships the two parts Lumen used for this list and for the number in the volume window. Lumen brings its own now. Reported by malone7
- Loading pictures ahead said "no programme data" when a bouquet chosen for it no longer existed, for example after new settings or a scan. Such a bouquet is forgotten now, in the list and its counter too, and with none left the bouquet on screen is taken

## 2.3 (2026-12-28)

### New

- New infobar **Adjustable, with signal bar**. Under Elements of the infobar you choose: clock in the infobar or in a card above it, technical facts in columns or in one row, backdrop, poster, both or no picture. The next programme has a card of its own. The idea of that card and of the row of reception facts follows the skin Obsidian FHD / Flare by dali44g
- New style **Cards** in the setup assistant, with this infobar, its clock in a card and the backdrop
- For this infobar: channel number in a card or large with a line, top right, top left or bottom left. The channel logo stands in the card or in the infobar
- The standard and the compact infobar have a switch for the backdrop, under **Elements of the infobar** > **Pictures of the programme**. The two views "with backdrop" are gone from the list; whoever uses one keeps the same look
- The infobars are numbered, the same in the settings and in the setup assistant. **Elements of the infobar** stands right below the choice of the infobar
- Setup assistant: a page for the elements of the adjustable infobar
- For this infobar the picture in the settings and in the assistant shows exactly the chosen elements
- The setup assistant offers only the places for the channel number that the chosen infobar has
- Graphical, vertical and infobar guides: redrawn in the style of Lumen, with poster, times and description of the marked programme
- Vertical guide: rows drawn by Lumen, with a bar in the running programme and the day only when it is not today
- Pages of settings: symbols of Lumen instead of the old ones, larger and exactly in the middle
- New switch **Show Lumen in the main menu**, off by default. The entry shows the logo of Lumen in the chosen colour
- New icon in the list of plugins

### Fixed

- Guide with several channels: title, genre, times and progress stood on the running picture. They are on the card with the poster and the description now
- Graphical and infobar guide in 2560x1440: channel names were cut off, the column is wider now
- Infobars: without an age rating the star rating stands at the right end, no gap beside it
- List of recordings and films of OpenATV: posters and backdrops also for file names such as `Friends s03e03.mp4` or `Breaking.Bad.S01E05.1080p.mkv`. Reported by samlukin
- Windows of OpenATV: title, clock and the texts of the colour keys stand exactly in the middle of their bars
- Main menu: the last line of the description is no longer cut off
- Settings: a long name in the heading gets smaller instead of being cut off
- OpenATV information: "OPEN SOURCE" covered the logo
- Minutes left and guide lines could stay empty for up to 20 seconds after zapping
- Octagon SF8008 and other HiSilicon receivers: 2560x1440 can be chosen again. Only the Zgemma H9 stays in 1920x1080
- Settings: the hint at the bottom lay on the last row of the list (playback, recordings, timeshift)
- Settings: a long name no longer runs into its value. It ends with "…", and the full name stands above the explanation
- List "More": the TMDB key shows whether it is set, like the other two
- HDMI-CEC settings: the description covered the address
- IMDb details: the icon tile lay under the rating
- Programme details of the e2mdb plugin: title too low, channel logo across the edge of its card
- Multi EPG: long titles are no longer cut off. The column is wider, the font adapts, and very long titles take two lines
- Choice lists: a clean gap instead of the dashed line
- Long descriptions in the settings and in the guide were cut off at the last line
- Title, date, clock and key labels sit in the middle of their bars
- 1920x1080: keys, check marks and switches in lists were too large and cut off
- 1920x1080: text too large in the guide's description and in the list of recordings

## 2.2 (2026-12-27)

### New

- Settings redesigned: grouped rows, with a preview and a short explanation for each one
- Every choice marks its default with "(Standard)"
- Elements of the infobar: one list for weather, marks, rating, channel number and the encryption bar
- Picture store on its own page, with progress and time left while loading ahead, the choice of bouquets and "Delete all pictures"
- Loading ahead every day, every 3 days or once a week. An interrupted run resumes after a restart and can be stopped
- Unused pictures can be deleted after 1 day already; the store tidies up before it is full
- EPG of one channel: the next backdrops load in the background
- EPG "With backdrop": logo of the programme above the title
- Channel list: MENU › "Lumen: search poster again"
- Channel list: "Tonight" shows tomorrow's programme after 20:15
- Recordings, in the list of OpenATV and in Enhanced Movie Center: narrow list, wide backdrop with the title, poster, length, size and description
- Setup assistant: seven steps instead of thirteen, with ready style sets. A sign tells for every view whether it shows a poster, a backdrop or no picture
- Setup assistant and settings show whether the keys for TMDB, TheTVDB and fanart.tv are set
- Poster search asks in the language of the programme's description first, then in the language of the receiver
- Channel number: under the logo, in the bar above or off, each with its preview
- Settings show 2560x1440 and 1920x1080 side by side
- Channel numbers with five or more digits are no longer cut off
- REC mark in the corner card
- Styling added for messages that had none

### Changed

- All preview pictures are new, on one plain background instead of changing TV pictures
- Defaults: unused pictures go after 1 day, loading ahead runs every 3 days. While loading ahead is on, pictures stay at least one day longer than that interval
- Lucia and Jason: the channel number has a colour of its own
- Less memory: pictures that were shown no longer stay in the cache of enigma2
- The picture search pauses while you zap and runs at low priority
- Backdrops load once the selection rests, not for every row passed
- With FCC the decryption time shows at once and stays
- Progress bars in the infobars have no dark track
- Top line of the infobar: even gaps between symbol and text, new thermometer symbol
- Bitrate of streams is averaged over 10 seconds
- HiSilicon receivers (Zgemma H9 and relatives) build in 1920x1080; 2560x1440 does not start there on OpenATV 8.1.0
- Shorter weather words in English, French, Italian, Spanish and Russian

### Fixed

- Infobar: the decryption line was incomplete on some channels
- EPG of one channel: dark text on the marked row
- Setup assistant: text over the row of keys, wrong value in the weather switch, old preview pictures at the sides after an update
- Setup assistant no longer crashes when it is opened after an update without a restart
- Installing the same version again now builds the new files
- Settings: the line with the state of the keys was cut off
- Loading ahead did not start at the chosen hour
- The report of the picture search lost its count and its start time
- Russian: the pill "СЕЙЧАС" was too narrow

### Removed

- Option to use the pictures of xtraEvent
- Option "Picons: free / on a light tile", it had no effect

## 2.1 (2026-12-26)

### New

- **Infobar "Corner card":** a small card at the bottom left with channel logo, number, title, times, the next programme and the minutes left as a ring. Weather, date and clock stand beside it as small tiles; the rest of the picture stays free
- **Second infobar "Tall, with backdrop and guide":** the logo of the programme on its backdrop, a row of chips with age rating, year, country, genre, rating and length, the description without the lines the broadcaster puts in front of it, the minutes left as a ring, the next three programmes and the logos of the services where the programme can be streamed
- **Second infobar "Poster page at the right edge":** one column over the whole height with poster, clock, channel, title, chips, description and the next three programmes. Two thirds of the picture stay free
- Logo, chips and streaming services come from TMDB and need your TMDB key. Without a key these views show title, description and the next programmes
- **fanart.tv** as a further source of images, with a key of your own under More: backdrops without lettering, posters in the language of the receiver and the logos of programmes
- Loading images ahead: choose the bouquets it covers (the current one, all, or single ones)
- Searching again for posters that were not found now shows a window with the progress and the result
- Switch "Weather in the infobars"
- Setup assistant: the new views with their screenshots

### Changed

- Top line of the infobar: resolution and sound are shown on encrypted channels too; source, hops and protocol are gone and the server name has more room
- A title that does not fit starts to run after three seconds and runs once instead of without end. The lines of the next programmes run too
- OpenATV 8.0: a running title starts again every time the infobar is shown. That image stopped it after the first showing
- Posters: a film that is far better known than one of the same name in your language now wins ("Titanic" showed a film from 1943)
- Stored images: up to 10 GB on a drive, at most half of it. In the flash of the receiver the limit stays at 100 MB
- The keys for TheTVDB and fanart.tv are part of the backup on your drive and come back after a new image
- More plugin windows in the look of the skin

### Fixed

- Searching again for posters found nothing for most titles although a TMDB key was set
- EPG Import: the status lines at the bottom were cut off
- Setup windows: the footnote lay behind the list

## 2.0 (2026-12-24)

### New

- **1920x1080:** Lumen also runs in 1920x1080 now, and with that on OpenATV 8.0 and on receivers that offer no 2560x1440 skins. The installer and the IPK no longer stop there, the skin is built in the resolution the receiver can show. On OpenATV 8.1 with a receiver that offers 2560x1440 you choose it in the setup assistant and under "Resolution" in the settings. Tested on a Vu+ Uno 4K SE with OpenATV 8.0, reports from other boxes are welcome
- Three infobars with the backdrop of the running programme: "Standard with backdrop", "Backdrop, clock on the left" and "Compact with backdrop". Titles that lie on the image still scroll
- Seven more colours: Coral, Turquoise, Ice grey, Rosé and Lime, and with Lucia and Jason two that have a second accent colour. There the tinted progress area runs from pink into orange or turquoise, and the channel number takes the second colour
- IPTV channels without a picon of their own show the picon of the satellite channel with the same name, in the infobars and in the channel list
- Setup assistant: a page for the resolution, and preview pictures for the new infobars and colours

### Changed

- Menu symbols: restarting the interface, flashing online and the update source have symbols of their own instead of sharing one with their neighbours
- Installer and IPK: OpenATV 8.0 is accepted, older images are refused with a clear message

### Fixed

- Menu entries whose symbol number fell on a control character of Enigma2 had no symbol

## 1.5.1 (2026-12-24)

### Changed
- Infobar and second infobar: the channel logo is larger and scaled smoothly, the channel number stands under it as a pill. A channel without a picon shows its name in the place of the logo
- Infobar on an IPTV channel: the bit rate stands in the place of the tuner letters and "IPTV" in the place of the signal value

### Fixed
- Compact infobar: the channel logo was stretched
- Infobar: provider and place of the VPN no longer run into the address when they are long

## 1.5 (2026-12-23)

### New

- Pictures for the channels' own shows: magazines, news, court and game shows that the film databases do not know now get the picture their own country lists them with. Sources: fernsehserien.de (German, Austrian and Swiss television), SRF, RTS and RSI, RaiPlay and Mediaset Infinity, BBC, RTVE. Only the exact title counts, so a show no longer gets the picture of something that merely sounds alike. A picture with the show's logo is never cut: in a poster it stands whole on top of the title card
- Optional key for thetvdb.com (Extensions › Lumen › More): it knows more daily shows than TMDB and brings real posters for them. The key stays on the box
- Progress in the infobar as a tinted area, with or without the thin bar (setting "Progress in the infobar"). The idea comes from the Fluid Next skin
- More pictures for German programmes: the search of the ARD Mediathek is a further source. It knows the magazines, daily shows and series of ARD, ZDF, arte, 3sat and the regional channels that the film databases miss
- Channel list with live TV as a choice in the setup assistant and in the Lumen settings ("With live TV"). Lumen sets OpenATV's "Channel Selection Screen" by itself, in both directions
- CacheFlush has Lumen screens: settings with the memory bar, the memory table and the status note
- Second infobar "With backdrop": the wide image of the running programme fills the right part of the card and fades into it, next is one line
- Programme details "With backdrop": the image of the programme fills the screen, channel, title and description stand on it
- EPG of one channel "With backdrop": the image of the marked programme fills the screen behind the list
- Setup assistant: four more pages with a preview picture each, for the progress in the infobar, the second infobar, the programme details and the EPG
- "Load pictures ahead": Lumen fetches the pictures of the coming twelve hours of the current bouquet in the background, every day at a set hour or at once under "More". They land in the poster storage, so they are there when you scroll. Needs a hard disk, SSD or USB stick as poster storage; Lumen refuses it on the flash of the box and says why

### Changed

- Setup assistant after a first installation: the new views are picked in advance (tinted area as progress, backdrop views for the second infobar, the programme details and the EPG of one channel). Leaving the assistant keeps the standard views
- Compact infobar: channel number under the logo, date under the clock, more room for the next title
- Running text for long titles starts after one second instead of five and runs faster
- After a build the interface restarts by itself, without a question in between

### Fixed

- Poster storage: a USB stick that claims to spin was listed as a USB hard disk without its free space
- Loading pictures ahead is refused for the internal data partition (/data) too, not only for the system flash
- Package list on receivers other than Vu+: while the list is loaded the running picture stays, with the progress window above it, as on a Vu+
- Plugin download: the empty list card no longer stands behind the progress window while the list is loaded
- VPN display without a tunnel on the receiver: the provider of the public address is asked from three services in turn, because a shared VPN address is often over the free limit of one. No answer is shown as unknown, no longer as a red OFF
- Progress window on receivers other than Vu+: the dark corners are hardly visible any more (smaller radius, tone between page and card)
- Second infobar: current OpenATV opens the programme details on the second OK, so the view chosen in Lumen was never shown. Choosing a view for the second infobar now sets OpenATV to show it
- Small windows above other screens (progress, key without function, subservices): Vu+ receivers get the rounded window of 1.4 back, where it was clean. Other receivers keep the solution for the Dreambox One. Lumen picks by the brand of the receiver
- Wrong pictures for sport and shows: Lumen took whatever xtraEvent had collected, before its own search. Now its own search comes first, xtraEvent pictures are off by default (setting "Use xtraEvent pictures too")
- Sport broadcasts no longer get a film poster of the same name: only the image of the broadcast itself or the title card of the genre
- Programme details showed the same picture twice, wide at the top and as a poster on the left. The poster now appears only if it is a picture of its own
- Compact infobar: the clock was cut with wide digits, "06:00" lost its last zero

## 1.4.1 (2026-12-22)

### New

- Setup assistant: a page for the weather place. Type the name, pick from the hits, done. Without it the place still comes from the OpenATV weather setting. Also under More in the settings
- Setup assistant: the TMDB key can be entered on the posters page. It stays optional

### Changed

- **Menu symbols:** all menus have new symbols in one style, CPU Control included: a fine line, in the lists and in the large tile. They come from the Solar Icon Set by 480 Design (CC BY 4.0) and ship as a small font; MetrixHD's symbol font is not touched
- **Quick launch menu:** its ten symbols are drawn in the same style as the menus
- **Feed status light** in the software management: redrawn as a fine capsule with three rings, the active one filled and glowing
- Temperature in the infobar: symbol from the same set as the menus
- Menu symbol for the Bluetooth setup
- Posters made from a wide picture (ARD, ZDF): the blurred lower part is a little see-through, so the glass panel behind it shows
- Reception bar: a channel that is marked as scrambled but plays anyway shows resolution and sound after "Not descrambled"
- Network bar: without a local status service the public address, its provider and its place are asked from ipinfo.io (fallback for the address: api.ipify.org, icanhazip.com), in the background and at most every ten minutes. A VPN on the router shows up that way. Before, only the address in the home network was shown

### Fixed

- **Sleeping hard disk:** opening the menu, the infobar or the EPG no longer wakes a hard disk. Lumen kept its posters on the first drive below /media and looked there for pictures from xtraEvent. By default spinning disks are now left alone; USB sticks, SD cards and SSDs are used as before. New in the Lumen settings: "Poster storage", with automatic, internal memory, memory only, or a drive of your choice. Each drive is named by its kind (SSD, USB stick, SD card, hard disk) and the status line shows the path and the free space
- Questions and selection lists: the text sits in the middle of the selection bar, not at its top
- The menu entry "Setup - Lumen" with "Enable Lumen pro" is gone. OpenATV adds it for every skin it does not know, and for Lumen it did nothing
- Software update and package lists: the bluish divider line under each row is gone
- With blue, mint or violet the yellow key turned into the accent colour and the red one was tinted. Colour keys keep their colour now
- Plugin browser: during and after an installation the list and the messages were left mostly unpainted. The progress window, the mark for a key without function and the subservice bar no longer carry their round corners on the window itself, which OpenATV handles badly
- Reception bar: "Viaccess 0500" and other long system names were cut off
- On-screen keyboard: the marked key hid its own character behind the accent colour
- Boot logo: distorted on receivers without a Vu+ chip, such as the Dreambox One. They get a standard MPEG-2 version in 1920x1080 now
- Colour keys: a long label such as "Systeminformationen" ran into the next key. It is set smaller now and ends before the next dot
- The mark for a key without function showed the TV picture at its four corners when it appeared above a menu
- Network bar: an idle kernel device such as tunl0 on Dreambox receivers was shown as an active VPN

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

# Lumen Skin for OpenATV (WQHD-FHD)

**English** · [Deutsch](docs/README.de.md) · [Italiano](docs/README.it.md) · [Español](docs/README.es.md) · [Français](docs/README.fr.md) · [Русский](docs/README.ru.md) · [العربية](docs/README.ar.md)

In many skins the channel list is a spreadsheet in a bad mood. In Lumen it shows logos, time left and the poster, and tells you what is on tonight. A warm, dark skin for OpenATV receivers in 2560x1440 or 1920x1080, built bit by bit until I liked it.

![Lumen](docs/images/cover.jpg)

## Important

- Built for **OpenATV 8.1** in **2560x1440**. Since 2.0 Lumen also runs in **1920x1080**, and with that on OpenATV 8.0 and on receivers that offer no 2560x1440 skins. The installer picks what the receiver can show. Developed on a Vu+ Uno 4K SE and, since 1.5, also tested on a Dreambox One. Reports from other boxes are listed under [Confirmed receivers](#confirmed-receivers).
- Not tested on any other image. MetrixHD, which this skin builds on, may only be used with OpenATV.
- 1920x1080 is tested on a Vu+ Uno 4K SE with OpenATV 8.0; a user reports it running on a Zgemma H9 Twin SE. 1280x720 is not supported.
- OpenATV 8.1 was still a beta when this was made. Make a backup of your settings first.

## Confirmed receivers

Receivers on which Lumen is confirmed to run. Everything else is untested, not ruled out.

| Receiver | Image | Lumen | Confirmed by |
|---|---|---|---|
| Vu+ Uno 4K SE | OpenATV 8.1 (beta) | 2.3.1 | my own box, used daily |
| Vu+ Uno 4K SE | OpenATV 8.0 | 2.0, 1920x1080 | my own box, second image |
| Octagon SF8008 | OpenATV 8.1 | 1.1 | user report in the forum thread |
| Vu+ Zero 4K | OpenATV 8.1 | 1.1 | user report in the forum thread |
| Dreambox One | OpenATV 8.1.0 beta, build of 18 December 2026 | 1.2 | user report in the forum thread |
| Dreambox Two | OpenATV 8.1 | 1.3 | user report in the forum thread |
| GigaBlue UHD Quad 4K Pro | OpenATV 8.1 | 1.4 | user report in the forum thread |
| Zgemma H9 Twin SE | OpenATV 8.1 | 1920x1080 | user report in the forum thread |

Running it on another box? Post the receiver, the image build and the Lumen version in the [forum thread](https://www.linuxsat-support.com/thread/164515-lumen-skin-for-openatv-wqhd-fhd/) and I will add it.

## What you get

- Infobar with channel logo, current and next programme, progress, weather, signal and reception details. Press OK twice for the second infobar with programme descriptions.
- Channel list as cards: logo, programme, time left, poster and tonight at 20:15.
- On request a channel list with live TV, selected in OpenATV itself.
- EPG with scene images and posters. If nothing is found, the receiver draws its own title card.
- Main menu with weather for today and the next three days, and what is running right now.
- All OpenATV menus and many plugins in the same look.
- Own icons and colour buttons, a boot logo, and the same picture when the receiver restarts or shuts down.
- Views with backdrop: the image of the programme behind the second infobar, the programme details and the EPG of one channel.
- Pictures also for magazines, news and shows the film databases do not know, taken from the broadcasters of your country.
- On request the pictures of the coming programmes are loaded ahead, so they are there when you scroll.
- A small settings menu: eleven colours, glass strength, the resolution and a few views. Few options on purpose. A thousand of them do not make a skin better, only fuller.

## New in 2.3

- **Adjustable infobar**, number 2 in the list. You choose where the clock stands, whether the technical facts stand in columns or in one row, and whether it shows a backdrop, a poster, both or no picture. The next programme has a card of its own, the signal is a slim bar with its dB value. The preview shows exactly what you have chosen.
- **Channel number** of this infobar: in a card or large with a line, in one of three corners.
- **Infobars with numbers**, the same in the settings and in the setup assistant. The standard and the compact infobar now have a switch for the backdrop.
- **Cards**, a new style in the setup assistant. If you set everything up yourself, the elements of the infobar have a page of their own there.
- **Guides redrawn:** the graphical, the vertical and the infobar guide. Long titles in the guide with several channels are no longer cut off.
- **Lumen in the main menu**, if you want it there.
- **Tidied up:** many small places where text lay on a picture or was cut off, most of them in 1920x1080.

The full list is in the [changelog](CHANGELOG.md).

## Screens

The screenshots come straight from my Vu+ Uno 4K SE, only the VPN data is blacked out. The pictures of the adjustable infobar, the graphical guide, the guide with several channels, the settings, the assistant and the recordings come from a test system.

### Infobar

![Infobar](docs/images/infobar-numbered.jpg)

1. Channel logo and number. A channel without a logo shows its name here. An IPTV channel without its own logo borrows the one of the satellite channel with the same name
2. Current programme with start, end and time left. The progress is the tinted area behind it (a setting; a thin bar is the other choice)
3. Next programme
4. Reception: free or encrypted, resolution (HD, FHD, UHD), sound
5. VPN and network address
6. Clock, date, weather, tuners A to H and signal strength (for IPTV: bit rate)

Six infobars to choose from in the Lumen settings, each with its number. Number 2 is new in 2.3 and adjustable. Here are four of its combinations:

![Adjustable infobar](docs/images/infobar-adjustable.jpg)

![Elements of the infobar](docs/images/infobar-elements.jpg)

| | |
|---|---|
| ![Standard](docs/images/infobar.jpg)<br>Standard | ![Compact, one bar](docs/images/infobar-compact.jpg)<br>Compact, one bar |
| ![With poster and short text](docs/images/infobar-poster.jpg)<br>With poster and short text | ![Backdrop, clock on the left](docs/images/infobar-backdrop-clock-left.jpg)<br>Backdrop, clock on the left |
| ![Corner card](docs/images/infobar-corner-card.jpg)<br>Corner card | |

The numbers 1 and 3 with the backdrop switched on:

| | |
|---|---|
| ![Standard with backdrop](docs/images/infobar-backdrop.jpg)<br>Standard with backdrop | ![Compact with backdrop](docs/images/infobar-backdrop-compact.jpg)<br>Compact with backdrop |

### Second infobar

Press OK a second time and the infobar makes room for text: what the current programme is about on the left, the next one on the right.

![Second infobar](docs/images/second-infobar.jpg)

New in 2.1, chosen in the Lumen settings: two more views. The tall one shows the logo of the programme on its backdrop, chips with age rating, year, country, genre, rating and length, the minutes left as a ring, the next three programmes and the services where it can be streamed. The poster page is one column at the right edge and keeps two thirds of the picture free. Logo, chips and streaming services come from TMDB and need your TMDB key.

| | |
|---|---|
| ![Tall, with backdrop and guide](docs/images/second-infobar-tall.jpg)<br>Tall, with backdrop and guide | ![Poster page at the right edge](docs/images/second-infobar-poster-page.jpg)<br>Poster page at the right edge |

### Channel list

![Channel list](docs/images/channellist-numbered.jpg)

1. Channels with logo, current programme, time left and progress
2. Colour buttons for all channels, reception lists, providers and favourites
3. Poster, time and description of the selected programme
4. What comes next, and what is on at 20:15
5. Reception details of the channel
6. VPN and network address

The right side follows the selection. Scroll through the list and poster, description and evening programme change with it, without switching the channel.

**Choose the view.** In the channel list settings of OpenATV, “Channel Selection Screen” offers these views. The first one is set during installation:

| Setting | What you see |
|---|---|
| List and event details | Channels as cards with a large poster, reception details and network, as shown above |
| List and live TV | The running channel as live TV at the top right, below it a small poster, description, what comes next and the programme at 20:15 |
| Legacy mode | The classic list of OpenATV with an adjustable number of rows |

“Full screen” shows the same as the first view. In the live TV view the picture stays on the running channel while you scroll, the text below it belongs to the selected one.

![Channel list with live TV](docs/images/channellist-live-tv.jpg)

### EPG

The EPG of a channel shows a scene image above the description. The programme details add the poster and format badges such as HD or 5.1. Left and right jump to the previous and next programme.

| | |
|---|---|
| ![EPG of a channel](docs/images/epg.jpg)<br>EPG of a channel | ![Programme details](docs/images/programme-details.jpg)<br>Programme details |
| ![Graphical guide](docs/images/epg-graphical.jpg)<br>Graphical guide | ![Several channels](docs/images/epg-multi.jpg)<br>Several channels |

### Programmes without a picture

If no picture is found, the receiver draws a title card. The colour depends on the kind of programme, for example blue for news and green for sport. Every title gets its own landscape.

![Programmes without a picture](docs/images/title-card.jpg)

### Views with backdrop

New in 1.5 and chosen in the Lumen settings: the image of the programme lies behind the text. The fourth picture shows the compact infobar.

| | |
|---|---|
| ![Second infobar](docs/images/second-infobar-backdrop.jpg)<br>Second infobar | ![Programme details](docs/images/programme-details-backdrop.jpg)<br>Programme details |
| ![EPG of one channel](docs/images/epg-backdrop.jpg)<br>EPG of one channel | ![Compact infobar](docs/images/infobar-compact.jpg)<br>Compact infobar |

### Menus

The main menu shows the weather for today and the next three days, and next to it the running programme with its poster. Settings, timers, context menus and the quick menu behind the blue button look the same, so you never end up back in the old grey.

| | |
|---|---|
| ![Main menu](docs/images/menu.jpg)<br>Main menu | ![Settings](docs/images/settings.jpg)<br>Settings |
| ![Quick menu](docs/images/quick-menu.jpg)<br>Quick menu | ![Timers](docs/images/timers.jpg)<br>Timers |

### Extensions

The extension list is a grid of tiles with the logo of each plugin. Plugins without a look of their own get one, for example the ARD Mediathek.

| | |
|---|---|
| ![Extensions](docs/images/extensions.jpg)<br>Extensions | ![ARD Mediathek](docs/images/ard-mediathek.jpg)<br>ARD Mediathek |
| ![Recordings](docs/images/recordings.jpg)<br>Recordings | ![Lumen settings](docs/images/lumen-settings.jpg)<br>Lumen settings |

### Boot, restart and shutdown

The boot logo comes with the skin, OpenATV picks it up by itself. The boot logo of your image stays untouched and is back as soon as you use another skin. The same picture appears when the receiver restarts or shuts down.

![Boot, restart and shutdown](docs/images/bootlogo.jpg)

## Installation

Log in to the receiver by SSH or Telnet as `root` and run:

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/install.sh | sh
```

The script checks image and resolution and installs missing packages from the OpenATV feed (MetrixHD, `python3-pillow`, Python modules). Then it builds the skin once as a test, installs it and restarts the user interface. If a check fails, your current skin stays active. MetrixHD only has to be installed, it does not have to be the active skin. A running recording is interrupted by the restart.

### As an IPK

The [releases page](https://github.com/mrmad/lumen-skin/releases) also has an IPK file. Copy it to `/tmp` on the receiver and run:

```sh
opkg update && opkg install /tmp/enigma2-plugin-skins-lumen_2.3.2_all.ipk
```

The IPK builds the skin, but does not restart anything and does not switch the skin. Choose Lumen in the skin selection afterwards, then set “Channel Selection Screen” to “List and event details” and “Channel Selection List” to “Picture list with remaining time”. To remove it, choose another skin first and run `opkg remove enigma2-plugin-skins-lumen`.

## Settings

Under **Extensions › Lumen** you can choose:

| Setting | Choices |
|---|---|
| Colour | Amber, Blue, Mint, Violet, Coral, Turquoise, Ice grey, Rosé, Lime, Lucia, Jason; Lucia and Jason have a second accent colour |
| Resolution | 2560x1440, as drawn · 1920x1080, scaled down (2560x1440 only on OpenATV 8.1 or newer and on receivers that offer it) |
| Glass | Light · Medium · Opaque (how much of the picture shows through the bars) |
| Infobar | 1 Standard · 2 Adjustable, with signal bar · 3 Compact, one bar · 4 With poster and short text · 5 Backdrop, clock on the left · 6 Corner card |
| Elements of the infobar | All infobars offer only what they have. **Standard:** backdrop on or off, channel number (under the logo, in the bar above, off), technical bar (above, below, off), weather, picture and sound marks (symbols or text pills), rating and age. **Compact:** backdrop, channel number. **Adjustable:** channel number (card, large with a line, off) and its corner, place of the channel logo, clock (in the infobar or in a card above it), technical facts (columns or one row), pictures (none, backdrop, poster instead of the logo, both), card of the next programme, weather, marks, rating and age |
| Progress in the infobar | Thin bar · Tinted area · Area and bar |
| Second infobar | Standard · With posters for now and next · With backdrop · Tall, with backdrop and guide · Poster page at the right edge |
| Programme details | Standard · Text only · With backdrop |
| EPG of one channel | Standard · Wide list without image · Portrait poster · With backdrop |
| Channel list | Standard · Without poster · Only the list · With live TV |
| Marked folder | Only the list · With its channels (name, number of channels and what is on in the first ten) |
| Poster storage | Automatic (stick, card or SSD, never a spinning hard disk) · Internal memory · Memory only · a drive of your choice |
| Look for updates by itself | Yes / No |
| Load pictures ahead | Off · every day at an hour of your choice (only with a hard disk, SSD or USB stick as poster storage) |
| Load ahead how often | Every day · Every 3 days · Once a week |
| Picture store (OK on the row of the poster storage) | Bouquets to load ahead · Remove unused pictures after 1 to 60 days · Largest size 2, 5, 10 or 20 GB · Delete all pictures |
| Show Lumen in the main menu | Yes / No |

Every view shows a preview beside the list, and every row a sentence that explains it. Green saves. The skin is then built again on the receiver, which takes about a minute, and the interface restarts. Every build starts from the files that came with the skin, so you can always go back to Standard and Amber. The choices are kept in `/etc/enigma2/lumen.json` and survive updates. Recolouring the images needs `python3-pillow`; without it only the texts and lines change colour.

Yellow looks for a new version. Blue opens **More**: Tonight at 20:15, the setup assistant, loading the pictures now, the weather place, the keys for TMDB, TheTVDB and fanart.tv, a fresh search for posters that were not found, and saving or loading your settings.

Blue also opens **Tonight at 20:15**: the programmes of your first TV favourites at 20:15 as a wall of posters, yellow switches to what runs now, OK switches to the channel. It is also in the plugin list and in the menu of the Info key.

![Tonight at 20:15](docs/images/tonight.jpg)

For a programme that has not started yet, OK offers three things: switch now, be reminded at its start, or record it. The three best rated programmes of the evening carry a mark, and blue puts the best rated first.

**Setup assistant.** After a first installation with the install command it opens once: resolution, style, colour, weather place, the keys for posters, then one build. A style sets all views together (Classic, Cinema, Big picture, Cards, Posters); “Set it up yourself” goes through every view one by one. A sign above the preview tells whether the view shows a poster, a backdrop or no picture of the programme. Weather place and keys are optional. Later you find the assistant under Blue in the settings.

![Setup assistant](docs/images/assistant.jpg)

| | |
|---|---|
| ![Colour](docs/images/assistant-colour.jpg)<br>Colour | ![Choosing the infobar](docs/images/assistant-infobar.jpg)<br>Choosing the infobar |

![The colours](docs/images/colours.jpg)

Every colour on the full screen:

| | |
|---|---|
| ![Amber](docs/images/colour-amber.jpg)<br>Amber | ![Blue](docs/images/colour-blue.jpg)<br>Blue |
| ![Mint](docs/images/colour-mint.jpg)<br>Mint | ![Violet](docs/images/colour-violet.jpg)<br>Violet |
| ![Coral](docs/images/colour-coral.jpg)<br>Coral | ![Turquoise](docs/images/colour-turquoise.jpg)<br>Turquoise |
| ![Ice grey](docs/images/colour-ice.jpg)<br>Ice grey | ![Rosé](docs/images/colour-rose.jpg)<br>Rosé |
| ![Lime](docs/images/colour-lime.jpg)<br>Lime | ![Lucia](docs/images/colour-lucia.jpg)<br>Lucia |
| ![Jason](docs/images/colour-jason.jpg)<br>Jason |  |

Without a setting: the recordings list shows a scene image, poster and details of the recording, the graphical EPG has a poster at its description, radio shows a large clock with weather and the station, and the infobar shows the temperature of the receiver if it has a sensor. Under the channel name you see the satellite position, or IPTV for a stream.

## Update

Run the same command again, or use Extensions › Lumen › blue › “Search for an update now”. With “Look for updates by itself” switched on, Lumen asks GitHub once after each start of the interface and tells you once about every new version.

## Uninstall

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/uninstall.sh | sh
```

This brings back the skin you used before.

## Posters and scene images

No extra plugin is needed, the search is part of the skin. Where the images come from:

| Source | Needs | Covers |
|---|---|---|
| TVmaze | nothing | series |
| ARD programme guide | nothing | German public channels (list below) |
| TMDB | a free key from themoviedb.org | films and series, more hits |
| TheTVDB | your own key from thetvdb.com | daily shows, magazines and series TMDB does not know |
| fanart.tv | your own key from fanart.tv, entered under Extensions › Lumen › More | better images for a title TMDB has found: backdrops without lettering, posters in your language, the logo of the programme |
| Broadcasters and national listings | nothing | the channels' own shows: fernsehserien.de (German, Austrian and Swiss television), SRF, RTS and RSI, RaiPlay and Mediaset Infinity, BBC, RTVE |

Without a key you get images for series and the public channels; for films and everything else a title card in the colour of the genre appears. You can enter the key in the setup assistant or under Extensions › Lumen › blue, or put the key or read access token into a file:

```sh
echo 'TMDB_KEY' > /etc/enigma2/lumen_tmdb.txt && chmod 600 /etc/enigma2/lumen_tmdb.txt
```

The keys are small text files in the settings folder of the receiver, not in the Lumen folder. Each file holds only the key, so you can also copy it by FTP in both directions:

| Key | File |
|---|---|
| TMDB | `/etc/enigma2/lumen_tmdb.txt` |
| TheTVDB (optional) | `/etc/enigma2/lumen_tvdb.txt` |
| fanart.tv (optional) | `/etc/enigma2/lumen_fanart.txt` |

If you create a file on Windows, save it as UTF-8 without BOM.

The key for TheTVDB is optional and is entered under Extensions › Lumen › More, or the same way in `/etc/enigma2/lumen_tvdb.txt`. Which national source is asked depends on the language of the programme description. Only the exact title counts, and a picture that carries the logo of a show is never cut: in a poster it stands whole on top of the title card.

Only programme titles are sent to the service, never the channel. If you stay on a channel in the channel list for about a second, the images for up to seven channels around it are loaded too, so their current programme titles are sent as well. If a hard disk or USB stick with at least 1 GB of free space is connected, found images are saved there in the folder `lumen-skin` (up to 10 GB and at most half of the drive; pictures nobody needed go after 1 day, or after the interval of loading ahead plus one day; both can be set) and survive a reboot. The same folder keeps the results of the search, hits for 30 days and misses for 3 days, so the same title is not searched again and again. Without a drive they stay in memory only. While the search is running you see a placeholder. For German public channels (Das Erste, regional channels, arte, 3sat, KiKA, phoenix, ZDFneo, ZDFinfo) the pictures come from the ARD programme guide, loaded once per day. This needs `python3-pillow`.

## Weather, VPN and reception

- Weather: choose the place in the setup assistant or under Blue › Weather place. Without one, Lumen uses the location from the OpenATV weather setting. Data and place search: Open-Meteo.
- VPN and address: with a tunnel on the receiver (`wg0`, `tun0` and so on) the line is green. Provider, place and public address are asked from ipinfo.io, in the background and at most every ten minutes. That also names the provider when the VPN runs on the router. If the service does not answer, the address in your home network is shown.
- Reception details come from `/tmp/ecm.info` of your softcam, in the OSCam or the CCcam format. Card and provider IDs are not shown.

## Plugins in this look

| Topic | Own screens | Shared look | Unchanged (own skin) |
|---|---|---|---|
| **EPG and timers** | xtraEvent | AutoTimer<br>EPGImport<br>EPGRefresh<br>EPGSearch<br>IMDb | JediEPGXtream |
| **Video and media** | ARD Mediathek<br>Enhanced Movie Center<br>ServiceApp | CutListEditor<br>DVDPlayer<br>MediaPlayer<br>PicturePlayer | Rai Play<br>XStreamity |
| **Channels and reception** | AutoBouquetsMaker<br>OScam Info<br>PositionerSetup | Blindscan<br>CableScan<br>CommonInterfaceAssignment<br>Programmlisten-Updater<br>Satfinder<br>SocketMMI | BouquetMakerXtream<br>dmxcsa Monitor |
| **Channel logos** | Chocholousek Picons<br>PiconManager<br>SetPicon | – | E2Piconizer |
| **Network and weather** | NetSpeedTest<br>WeatherPlugin<br>WireGuard VPN | OpenWebif | – |
| **System** | CrashReporter<br>ScreenGrabber | Bootlogo<br>FileCommander<br>MPHelp<br>MyMetrixLite<br>RemoteControlCode<br>VideoEnhancement<br>VideoTune | – |

The list reflects the plugins installed on the test receiver. Other plugins that use standard OpenATV screens get the look too.

## Languages

The skin follows the language set in OpenATV: English, German, Italian, Spanish, French, Russian and Arabic. Other languages show the skin texts in English. Menu texts come from OpenATV itself. Cyrillic and Arabic use a font from MetrixHD because Sora and Hanken Grotesk lack these letters. Enigma2 does not mirror the layout for Arabic.

## Troubleshooting

- **No picture or menus after installing:** wait two minutes, then run the uninstall command by SSH.
- **Look is broken after an OpenATV update:** run the installation again. It rebuilds the skin from the current MetrixHD files.
- **Plain channel list without cards:** in the channel list settings of OpenATV, set “Channel Selection Screen” to “List and event details” and “Channel Selection List” to “Picture list with remaining time”. The cards always show 9 channels per page. If you want more rows, choose “Legacy mode”. There you can set the number of rows.
- **No programme information:** the receiver only knows data from transponders it has visited. Set up EPGRefresh or EPGImport.
- **No posters:** check the internet connection, `python3-pillow` and the TMDB key. Titles without a hit are not searched again for 3 days. Extensions › Lumen › blue › “Search again for posters not found” clears that list at once.
- **Reporting a problem:** open an issue with receiver model, image version, plugin name and a screenshot. Remove addresses and keys first.

## Licence and credits

For many years I have benefited from what others built for these receivers. Lumen is a tiny contribution back.

Own files: MIT licence, see [LICENSE](LICENSE). Fonts: Sora and Hanken Grotesk, SIL Open Font License. Menu symbols: Solar Icon Set by 480 Design, CC BY 4.0. This repository contains no MetrixHD files. They are read on your receiver and converted there. MetrixHD is by iMaxxx and the openATV Team, details in [NOTICE.md](NOTICE.md). Not affiliated with OpenATV, Vu+ or the plugin authors. The CPU Control screen follows a layout contributed by dniestre in the forum thread. The card of the next programme and the row of reception facts in the adjustable infobar follow an idea of the skin Obsidian FHD / Flare by dali44g.

**Picture sources.** Metadata provided by [TheTVDB](https://thetvdb.com). Please consider adding missing information or subscribing. This product uses the [TMDB](https://www.themoviedb.org) API but is not endorsed or certified by TMDB. Series data by [TVmaze](https://www.tvmaze.com). Pictures of the channels' own shows come from the broadcasters' media libraries and from [fernsehserien.de](https://www.fernsehserien.de). All pictures belong to their owners; Lumen stores them only on your receiver.

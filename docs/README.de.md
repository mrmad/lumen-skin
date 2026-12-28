# Lumen Skin for OpenATV (WQHD-FHD)

[English](../README.md) · **Deutsch** · [Italiano](README.it.md) · [Español](README.es.md) · [Français](README.fr.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

In vielen Skins ist die Senderliste eine Tabelle mit schlechter Laune. Bei Lumen siehst du Logos, Restzeit und das Poster zur Sendung, und was heute Abend läuft, steht gleich daneben. Ein warmer, dunkler Skin für OpenATV-Receiver in 2560x1440 oder 1920x1080, nach und nach gebaut, bis er mir gefiel.

![Lumen](images/openatv-skin-lumen.jpg)

## Wichtig

- Gebaut für **OpenATV 8.1** in **2560x1440**. Seit 2.0 läuft Lumen auch in **1920x1080** und damit auf OpenATV 8.0 und auf Receivern, die keine Skins in 2560x1440 anbieten. Der Installer nimmt, was die Box darstellen kann. Entwickelt auf einer Vu+ Uno 4K SE und seit 1.5 zusätzlich auf einer Dreambox One getestet. Rückmeldungen von anderen Boxen stehen unter [Bestätigte Receiver](#bestätigte-receiver).
- Auf anderen Images nicht getestet. MetrixHD, auf dem dieser Skin aufbaut, darf nur mit OpenATV benutzt werden.
- 1920x1080 ist auf einer Vu+ Uno 4K SE mit OpenATV 8.0 getestet; ein Nutzer meldet, dass es auf einer Zgemma H9 Twin SE läuft. 1280x720 wird nicht unterstützt.
- OpenATV 8.1 war zum Zeitpunkt der Entwicklung noch Beta. Sichere vorher deine Einstellungen.

## Bestätigte Receiver

Receiver, auf denen Lumen nachweislich läuft. Alles andere ist ungetestet, nicht ausgeschlossen.

| Receiver | Image | Lumen | Bestätigt durch |
|---|---|---|---|
| Vu+ Uno 4K SE | OpenATV 8.1 (Beta) | 2.3 | meine eigene Box, täglich in Benutzung |
| Vu+ Uno 4K SE | OpenATV 8.0 | 2.0, 1920x1080 | meine eigene Box, zweites Image |
| Octagon SF8008 | OpenATV 8.1 | 1.1 | Rückmeldung im Forum-Thread |
| Vu+ Zero 4K | OpenATV 8.1 | 1.1 | Rückmeldung im Forum-Thread |
| Dreambox One | OpenATV 8.1.0 Beta, Build vom 18. Dezember 2026 | 1.2 | Rückmeldung im Forum-Thread |
| Dreambox Two | OpenATV 8.1 | 1.3 | Rückmeldung im Forum-Thread |
| GigaBlue UHD Quad 4K Pro | OpenATV 8.1 | 1.4 | Rückmeldung im Forum-Thread |
| Zgemma H9 Twin SE | OpenATV 8.1 | 1920x1080 | Rückmeldung im Forum-Thread |

Läuft es bei dir auf einer anderen Box? Schreib Receiver, Image-Build und Lumen-Version in den [Forum-Thread](https://www.linuxsat-support.com/thread/164515-lumen-skin-for-openatv-wqhd-fhd/), dann trage ich sie ein.

## Was drin ist

- Infobar mit Senderlogo, laufender und nächster Sendung, Fortschritt, Wetter, Signal und Empfangsdaten. Zweimal OK öffnet die zweite Infobar mit Beschreibungen.
- Senderliste als Karten: Logo, Sendung, Restzeit, Poster und das Programm um 20:15 Uhr.
- Auf Wunsch eine Senderliste mit laufendem Fernsehbild, direkt in OpenATV auswählbar.
- EPG mit Szenenbildern und Postern. Gibt es keins, zeichnet der Receiver eine eigene Titelkarte.
- Hauptmenü mit Wetter für heute und die nächsten drei Tage, dazu das laufende Programm.
- Alle OpenATV-Menüs und viele Erweiterungen im selben Look.
- Eigene Symbole und Farbtasten, ein Bootlogo und dasselbe Bild beim Neustarten und Abschalten.
- Ansichten mit Hintergrundbild: das Bild der Sendung hinter der zweiten Infoleiste, der Sendungsinfo und dem EPG eines Senders.
- Bilder auch für Magazine, Nachrichten und Shows, die Filmdatenbanken nicht kennen, direkt von den Sendern deines Landes.
- Auf Wunsch lädt Lumen die Bilder der kommenden Sendungen vorab, dann sind sie beim Blättern schon da.
- Ein kleines Einstellungsmenü: elf Farben, Glasstärke, die Auflösung und ein paar Ansichten. Mit Absicht wenige Optionen. Tausend davon machen einen Skin nicht besser, nur voller.

## Neu in 2.3

- **Anpassbare Infoleiste**, Nummer 2 in der Liste. Du bestimmst, wo die Uhr steht, ob die technischen Angaben in Spalten oder in einer Zeile stehen und ob ein Hintergrundbild, ein Poster, beides oder kein Bild zu sehen ist. Die nächste Sendung hat eine eigene Karte, das Signal ist ein schmaler Balken mit dB-Wert. Die Vorschau zeigt genau das, was du gewählt hast.
- **Sendernummer** dieser Infoleiste: in einer Karte oder groß mit Strich, in einer von drei Ecken.
- **Infoleisten mit Nummern**, gleich in den Einstellungen und im Einrichtungsassistenten. Die Standard- und die kompakte Leiste haben jetzt einen Schalter für das Hintergrundbild.
- **Karten**, ein neuer Stil im Einrichtungsassistenten. Wer alles selbst einstellt, bekommt dort eine eigene Seite für die Elemente der Infoleiste.
- **EPG neu gezeichnet:** das grafische, das vertikale und das EPG in der Infoleiste. Lange Titel im EPG mehrerer Sender werden nicht mehr abgeschnitten.
- **Lumen im Hauptmenü**, wenn du es dort haben willst.
- **Aufgeräumt:** viele kleine Stellen, an denen Text auf einem Bild lag oder abgeschnitten war, die meisten in 1920x1080.

Die ganze Liste steht im [Changelog](../CHANGELOG.md) (Englisch).

## Ansichten

Die Aufnahmen kommen direkt von meiner Vu+ Uno 4K SE, nur die VPN-Daten sind geschwärzt. Die Bilder der anpassbaren Infoleiste, des grafischen EPG, des EPG mehrerer Sender, der Einstellungen, des Assistenten und der Aufnahmeliste stammen von einem Testsystem.

### Infobar

![Infobar](images/infobar-numbered.jpg)

1. Senderlogo und Programmplatz. Ein Sender ohne Logo zeigt hier seinen Namen. Ein IPTV-Sender ohne eigenes Logo leiht sich das des gleichnamigen Sat-Senders
2. Laufende Sendung mit Beginn, Ende und Restzeit. Der Fortschritt ist die getönte Fläche dahinter (eine Einstellung; die andere Wahl ist ein dünner Balken)
3. Nächste Sendung
4. Empfang: frei oder verschlüsselt, Auflösung (HD, FHD, UHD), Ton
5. VPN und Netzwerkadresse
6. Uhrzeit, Datum, Wetter, Tuner A bis H und Signalstärke (bei IPTV: Datenrate)

Sechs Infoleisten stehen in den Lumen-Einstellungen zur Wahl, jede mit ihrer Nummer. Nummer 2 ist neu in 2.3 und anpassbar. Hier vier ihrer Kombinationen:

![Anpassbare Infoleiste](images/infobar-adjustable.jpg)

![Elemente der Infoleiste](images/infobar-elements.jpg)

| | |
|---|---|
| ![Standard](images/infobar.jpg)<br>Standard | ![Kompakt, eine Leiste](images/infobar-compact.jpg)<br>Kompakt, eine Leiste |
| ![Mit Poster und Kurztext](images/infobar-poster.jpg)<br>Mit Poster und Kurztext | ![Hintergrundbild, Uhr links](images/infobar-backdrop-clock-left.jpg)<br>Hintergrundbild, Uhr links |
| ![Eck-Karte](images/infobar-corner-card.jpg)<br>Eck-Karte | |

Die Nummern 1 und 3 mit eingeschaltetem Hintergrundbild:

| | |
|---|---|
| ![Standard mit Hintergrundbild](images/infobar-backdrop.jpg)<br>Standard mit Hintergrundbild | ![Kompakt mit Hintergrundbild](images/infobar-backdrop-compact.jpg)<br>Kompakt mit Hintergrundbild |

### Zweite Infobar

Drückst du ein zweites Mal OK, macht die Infobar Platz für Text: links, worum es in der laufenden Sendung geht, rechts die nächste.

![Zweite Infobar](images/second-infobar.jpg)

Neu in 2.1, wählbar in den Lumen-Einstellungen: zwei weitere Ansichten. Die hohe zeigt das Logo der Sendung auf ihrem Hintergrundbild, Marken mit Altersfreigabe, Jahr, Land, Genre, Wertung und Länge, die Restminuten als Ring, die nächsten drei Sendungen und die Dienste, bei denen sie zu streamen ist. Die Plakat-Seite ist eine Spalte am rechten Rand und lässt zwei Drittel des Bildes frei. Logo, Marken und Streaming-Dienste kommen von TMDB und brauchen deinen TMDB-Schlüssel.

| | |
|---|---|
| ![Hoch, mit Hintergrundbild und Programm](images/second-infobar-tall.jpg)<br>Hoch, mit Hintergrundbild und Programm | ![Plakat-Seite am rechten Rand](images/second-infobar-poster-page.jpg)<br>Plakat-Seite am rechten Rand |

### Senderliste

![Senderliste](images/channellist-numbered.jpg)

1. Sender mit Logo, laufender Sendung, Restzeit und Fortschritt
2. Farbtasten für alle Sender, Empfangslisten, Anbieter und Favoriten
3. Poster, Uhrzeit und Beschreibung der markierten Sendung
4. Was danach kommt und was um 20:15 Uhr läuft
5. Empfangsdaten des Senders
6. VPN und Netzwerkadresse

Die rechte Seite folgt der Markierung. Beim Blättern wechseln Poster, Beschreibung und Abendprogramm mit, ohne dass der Receiver umschaltet.

**Ansicht wählen.** In den OpenATV-Einstellungen der Senderliste gibt es unter „Senderliste / Bildschirm“ diese Ansichten. Die erste stellt der Installer ein:

| Einstellung | Was du siehst |
|---|---|
| List and event details | Sender als Karten mit großem Poster, Empfangsdaten und Netzwerk, wie oben gezeigt |
| List and live TV | Rechts oben läuft der eingeschaltete Sender weiter, darunter kleines Poster, Beschreibung, die nächsten Sendungen und das Programm um 20:15 Uhr |
| Alter Modus | Die klassische Liste von OpenATV mit einstellbarer Zeilenzahl |

„Full screen“ zeigt dasselbe wie die erste Ansicht. Beim Blättern bleibt in der Live-TV-Ansicht das Bild auf dem laufenden Sender, der Text darunter gehört zum markierten.

![Senderliste mit Live-TV](images/channellist-live-tv.jpg)

### EPG

Das EPG eines Senders zeigt über der Beschreibung ein Szenenbild. In den Sendungsdetails kommen das Poster und Abzeichen wie HD oder 5.1 dazu. Mit links und rechts springst du zur vorigen und nächsten Sendung.

| | |
|---|---|
| ![EPG eines Senders](images/epg.jpg)<br>EPG eines Senders | ![Sendungsdetails](images/programme-details.jpg)<br>Sendungsdetails |
| ![Grafisches EPG](images/epg-graphical.jpg)<br>Grafisches EPG | ![Mehrere Sender](images/epg-multi.jpg)<br>Mehrere Sender |

### Sendungen ohne Bild

Findet sich kein Bild, zeichnet der Receiver eine Titelkarte. Die Farbe richtet sich nach der Art der Sendung, zum Beispiel Blau für Nachrichten und Grün für Sport. Jeder Titel bekommt seine eigene Landschaft.

![Sendungen ohne Bild](images/title-card.jpg)

### Ansichten mit Hintergrundbild

Neu in 1.5 und in den Lumen-Einstellungen wählbar: Das Bild der Sendung liegt hinter dem Text. Das vierte Bild zeigt die kompakte Infoleiste.

| | |
|---|---|
| ![Zweite Infoleiste](images/second-infobar-backdrop.jpg)<br>Zweite Infoleiste | ![Sendungsinfo](images/programme-details-backdrop.jpg)<br>Sendungsinfo |
| ![EPG eines Senders](images/epg-backdrop.jpg)<br>EPG eines Senders | ![Kompakte Infoleiste](images/infobar-compact.jpg)<br>Kompakte Infoleiste |

### Menüs

Das Hauptmenü zeigt das Wetter für heute und die nächsten drei Tage, daneben das laufende Programm mit Poster. Einstellungen, Timer, Kontextmenüs und das Schnellmenü hinter der blauen Taste sehen genauso aus, du landest also nie wieder im alten Grau.

| | |
|---|---|
| ![Hauptmenü](images/menu.jpg)<br>Hauptmenü | ![Einstellungen](images/settings.jpg)<br>Einstellungen |
| ![Schnellmenü](images/quick-menu.jpg)<br>Schnellmenü | ![Timer](images/timers.jpg)<br>Timer |

### Erweiterungen

Die Erweiterungen liegen als Kacheln mit ihrem Logo nebeneinander. Wer kein eigenes Aussehen mitbringt, bekommt eins, zum Beispiel die ARD Mediathek.

| | |
|---|---|
| ![Erweiterungen](images/extensions.jpg)<br>Erweiterungen | ![ARD Mediathek](images/ard-mediathek.jpg)<br>ARD Mediathek |
| ![Aufnahmen](images/recordings.jpg)<br>Aufnahmen | ![Lumen-Einstellungen](images/lumen-settings.jpg)<br>Lumen-Einstellungen |

### Starten, Neustarten, Abschalten

Das Bootlogo steckt im Skin, OpenATV holt es sich von selbst. Das Logo deines Images bleibt unangetastet und ist wieder da, sobald du einen anderen Skin benutzt. Dasselbe Bild erscheint, wenn der Receiver neu startet oder abschaltet.

![Starten, Neustarten, Abschalten](images/bootlogo.jpg)

## Installation

Per SSH oder Telnet als `root` am Receiver anmelden und ausführen:

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/install.sh | sh
```

Das Skript prüft Image und Auflösung und installiert fehlende Pakete aus dem OpenATV-Feed nach (MetrixHD, `python3-pillow`, Python-Module). Dann baut es den Skin einmal zur Probe, installiert ihn und startet die Oberfläche neu. Schlägt eine Prüfung fehl, bleibt dein bisheriger Skin aktiv. MetrixHD muss nur installiert sein, nicht eingeschaltet. Eine laufende Aufnahme wird durch den Neustart unterbrochen.

### Als IPK

Auf der [Release-Seite](https://github.com/mrmad/lumen-skin/releases) liegt auch eine IPK-Datei. Nach `/tmp` auf den Receiver kopieren und ausführen:

```sh
opkg update && opkg install /tmp/enigma2-plugin-skins-lumen_2.3_all.ipk
```

Das IPK baut den Skin, startet aber nichts neu und schaltet den Skin nicht um. Wähle Lumen danach in der Skin-Auswahl und stelle „Senderliste / Bildschirm“ auf „List and event details“ und „Senderliste / Liste“ auf „Picture list with remaining time“. Zum Entfernen erst einen anderen Skin wählen, dann `opkg remove enigma2-plugin-skins-lumen` ausführen.

## Einstellungen

Unter **Erweiterungen › Lumen** lässt sich einstellen:

| Einstellung | Auswahl |
|---|---|
| Farbe | Amber, Blau, Mint, Violett, Koralle, Türkis, Eisgrau, Rosé, Limette, Lucia, Jason; Lucia und Jason haben eine zweite Akzentfarbe |
| Auflösung | 2560x1440, wie gezeichnet · 1920x1080, verkleinert (2560x1440 nur ab OpenATV 8.1 und auf Receivern, die es anbieten) |
| Glas | Leicht · Mittel · Deckend (wie viel Bild durch die Leisten scheint) |
| Infoleiste | 1 Standard · 2 Anpassbar, mit SNR-Balken · 3 Kompakt, eine Leiste · 4 Mit Poster und Kurztext · 5 Hintergrundbild, Uhr links · 6 Eck-Karte |
| Elemente der Infoleiste | Jede Infoleiste bietet nur an, was sie hat. **Standard:** Hintergrundbild an oder aus, Sendernummer (unter dem Logo, in der Leiste, aus), Technik-Leiste (darüber, darunter, aus), Wetter, Bild- und Tonsymbole (Symbole oder Text), Bewertung und FSK. **Kompakt:** Hintergrundbild, Sendernummer. **Anpassbar:** Sendernummer (Karte, groß mit Strich, aus) und ihre Ecke, Platz des Senderlogos, Uhr (in der Infoleiste oder in einer Karte darüber), technische Angaben (Spalten oder eine Zeile), Bilder (keine, Hintergrundbild, Poster statt Logo, beides), Karte der nächsten Sendung, Wetter, Symbole, Bewertung und FSK |
| Fortschritt in der Infoleiste | Dünner Balken · Getönte Fläche · Fläche und Balken |
| Zweite Infoleiste | Standard · Mit Postern für Jetzt und Danach · Mit Hintergrundbild · Hoch, mit Hintergrundbild und Programm · Plakat-Seite am rechten Rand |
| Sendungsinfo | Standard · Nur Text · Mit Hintergrundbild |
| EPG eines Senders | Standard · Breite Liste ohne Bild · Hochformat-Poster · Mit Hintergrundbild |
| Senderliste | Standard · Ohne Poster · Nur die Liste · Mit Live-Bild |
| Markierter Ordner | Nur die Liste · Mit seinen Sendern (Name, Anzahl und was auf den ersten zehn läuft) |
| Poster-Ablage | Automatisch (Stick, Karte oder SSD, nie eine drehende Festplatte) · Interner Speicher · Nur Arbeitsspeicher · ein Laufwerk deiner Wahl |
| Selbst nach Updates suchen | Ja / Nein |
| Bilder vorab laden | Aus · täglich zu einer Stunde deiner Wahl (nur mit Festplatte, SSD oder USB-Stick als Poster-Ablage) |
| Wie oft vorausladen | Jeden Tag · Alle 3 Tage · Einmal die Woche |
| Bildablage (OK auf der Zeile „Poster-Ablage“) | Bouquets zum Vorausladen · Unbenutzte Bilder löschen nach 1 bis 60 Tagen · Größte Ablage 2, 5, 10 oder 20 GB · Alle Bilder löschen |
| Lumen im Hauptmenü anzeigen | Ja / Nein |

Jede Ansicht zeigt neben der Liste eine Vorschau, und jede Zeile einen Satz, der sie erklärt. Grün speichert. Danach baut die Box den Skin neu, das dauert etwa eine Minute, und die Oberfläche startet neu. Jeder Bau beginnt bei den Dateien, mit denen der Skin kam, Standard und Amber sind also jederzeit wieder da. Die Auswahl steht in `/etc/enigma2/lumen.json` und übersteht Updates. Zum Umfärben der Bilder braucht es `python3-pillow`, ohne wechseln nur Texte und Linien die Farbe.

Gelb sucht nach einer neuen Version. Blau öffnet **Mehr**: Heute Abend um 20:15, den Einrichtungsassistenten, Bilder jetzt vorab laden, den Wetter-Ort, die Schlüssel für TMDB, TheTVDB und fanart.tv, die neue Suche nach nicht gefundenen Postern sowie Sichern und Laden deiner Einstellungen.

Unter Blau steht auch **Heute Abend um 20:15**: die Sendungen der ersten TV-Favoriten um 20:15 als Posterwand, Gelb schaltet auf das, was gerade läuft, OK schaltet um. Das gibt es auch in der Pluginliste und im Menü der Info-Taste.

![Heute 20:15](images/tonight.jpg)

Bei einer Sendung, die noch nicht läuft, bietet OK drei Dinge an: jetzt umschalten, zum Beginn erinnern oder aufnehmen. Die drei bestbewerteten Sendungen des Abends tragen eine Marke, Blau stellt die Bestbewerteten nach vorn.

**Einrichtungsassistent.** Nach einer Erstinstallation mit dem Installationsbefehl öffnet er sich einmal: Auflösung, Stil, Farbe, Wetter-Ort, die Schlüssel für Poster, danach wird einmal gebaut. Ein Stil stellt alle Ansichten zusammen ein (Klassisch, Kino, Großes Bild, Karten, Poster); „Selbst einstellen“ geht jede Ansicht einzeln durch. Ein Schild über der Vorschau sagt, ob die Ansicht ein Poster, ein Hintergrundbild oder kein Bild der Sendung zeigt. Wetter-Ort und Schlüssel sind freiwillig. Später steht der Assistent unter Blau in den Einstellungen.

![Einrichtungsassistent](images/assistant.jpg)

| | |
|---|---|
| ![Farbauswahl](images/assistant-colour.jpg)<br>Farbauswahl | ![Auswahl der Infoleiste](images/assistant-infobar.jpg)<br>Auswahl der Infoleiste |

![Die Farben](images/colours.jpg)

Jede Farbe im ganzen Bild:

| | |
|---|---|
| ![Amber](images/colour-amber.jpg)<br>Amber | ![Blau](images/colour-blue.jpg)<br>Blau |
| ![Mint](images/colour-mint.jpg)<br>Mint | ![Violett](images/colour-violet.jpg)<br>Violett |
| ![Koralle](images/colour-coral.jpg)<br>Koralle | ![Türkis](images/colour-turquoise.jpg)<br>Türkis |
| ![Eisgrau](images/colour-ice.jpg)<br>Eisgrau | ![Rosé](images/colour-rose.jpg)<br>Rosé |
| ![Limette](images/colour-lime.jpg)<br>Limette | ![Lucia](images/colour-lucia.jpg)<br>Lucia |
| ![Jason](images/colour-jason.jpg)<br>Jason |  |

Ohne Einstellung: Die Aufnahmeliste zeigt Szenenbild, Poster und Details der Aufnahme, das grafische EPG hat ein Poster an der Beschreibung, Radio zeigt eine große Uhr mit Wetter und Sender, und die Infoleiste zeigt die Temperatur der Box, wenn sie einen Sensor hat. Unter dem Sendernamen steht die Satellitenposition, bei einem Stream IPTV.

## Aktualisieren

Denselben Befehl noch einmal ausführen oder Erweiterungen › Lumen › Blau › „Jetzt nach Update suchen“. Ist „Selbst nach Updates suchen“ an, fragt Lumen nach jedem Start der Oberfläche einmal bei GitHub nach und meldet jede neue Version einmal.

## Entfernen

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/uninstall.sh | sh
```

Danach ist wieder der Skin aktiv, den du vorher benutzt hast.

## Poster und Szenenbilder

Ein zusätzliches Plugin braucht es nicht, die Suche steckt im Skin. Woher die Bilder kommen:

| Quelle | Braucht | Liefert |
|---|---|---|
| TVmaze | nichts | Serien |
| ARD-Programm | nichts | Öffentlich-Rechtliche (Liste unten) |
| TMDB | kostenlosen Schlüssel von themoviedb.org | Filme und Serien, mehr Treffer |

Ohne Schlüssel gibt es Bilder für Serien und die Öffentlich-Rechtlichen, für Filme und den Rest erscheint eine Titelkarte in der Farbe des Genres. Den Schlüssel im Einrichtungsassistenten oder unter Erweiterungen › Lumen › Blau eintragen oder ihn bzw. das Lese-Token in eine Datei schreiben:

```sh
echo 'TMDB_KEY' > /etc/enigma2/lumen_tmdb.txt && chmod 600 /etc/enigma2/lumen_tmdb.txt
```

Die Schlüssel liegen als kleine Textdateien im Einstellungsordner des Receivers, nicht im Lumen-Ordner. In jeder Datei steht nur der Schlüssel, sie lässt sich also auch per FTP in beide Richtungen kopieren:

| Schlüssel | Datei |
|---|---|
| TMDB | `/etc/enigma2/lumen_tmdb.txt` |
| TheTVDB (freiwillig) | `/etc/enigma2/lumen_tvdb.txt` |
| fanart.tv (freiwillig) | `/etc/enigma2/lumen_fanart.txt` |

Wer eine Datei unter Windows anlegt, speichert sie als UTF-8 ohne BOM.

Neu in 2.1: Ein eigener Schlüssel von fanart.tv, einzutragen unter Erweiterungen › Lumen › Mehr, bringt bessere Bilder zu Titeln, die TMDB gefunden hat: Hintergründe ohne Schrift, Poster in deiner Sprache und das Logo der Sendung. Er ist freiwillig.

Seit 1.5 kommen zwei Quellen dazu. Die Sender selbst und die Programmlisten der Länder liefern Bilder für Magazine, Nachrichten und Shows, ohne Schlüssel: fernsehserien.de (Deutschland, Österreich, Schweiz), SRF, RTS und RSI, RaiPlay und Mediaset Infinity, BBC, RTVE. Ein eigener Schlüssel von thetvdb.com ist freiwillig und wird unter Erweiterungen › Lumen › Mehr eingetragen oder genauso in `/etc/enigma2/lumen_tvdb.txt` abgelegt. Es zählt nur der exakte Titel, und ein Bild mit dem Logo einer Sendung wird nie beschnitten.

Übertragen werden nur Sendungstitel, nie der Sender. Bleibst du in der Senderliste etwa eine Sekunde auf einem Sender, werden auch die Bilder für bis zu sieben Sender drumherum geladen. Deren aktuelle Sendungstitel werden dann ebenfalls übertragen. Hängt eine Festplatte oder ein USB-Stick mit mindestens 1 GB freiem Platz am Receiver, werden gefundene Bilder dort im Ordner `lumen-skin` gespeichert (höchstens 10 GB und nie mehr als das halbe Laufwerk; Bilder, die niemand brauchte, verschwinden nach 1 Tag, mit Vorausladen nach dessen Abstand plus einem Tag; beides ist einstellbar) und überstehen einen Neustart. Im selben Ordner liegen die Suchergebnisse, Treffer 30 Tage und erfolglose Suchen 3 Tage lang. Ohne Laufwerk bleiben sie nur im Arbeitsspeicher. Solange gesucht wird, siehst du einen Platzhalter. Für Das Erste, die Dritten, arte, 3sat, KiKA, phoenix, ZDFneo und ZDFinfo kommen die Bilder aus dem Programm der ARD, das einmal je Tag geladen wird. Nötig ist `python3-pillow`.

## Wetter, VPN und Empfang

- Wetter: Den Ort wählst du im Einrichtungsassistenten oder unter Blau › Wetter-Ort. Ohne Ort nimmt Lumen den aus der OpenATV-Wettereinstellung. Daten und Ortssuche: Open-Meteo.
- VPN und Adresse: Läuft ein Tunnel auf dem Receiver (`wg0`, `tun0` und so weiter), ist die Zeile grün. Anbieter, Ort und externe Adresse fragt Lumen bei ipinfo.io ab, im Hintergrund und höchstens alle zehn Minuten. So steht der Anbieter auch da, wenn das VPN auf dem Router läuft. Antwortet der Dienst nicht, steht dort die Adresse im Heimnetz.
- Die Empfangsdaten kommen aus `/tmp/ecm.info` deiner Softcam, im OSCam- oder im CCcam-Format. Karten- und Anbieterkennungen werden nicht angezeigt.

## Erweiterungen in diesem Look

| Thema | Eigens gestaltet | Gemeinsamer Look | Unverändert (eigener Skin) |
|---|---|---|---|
| **EPG und Timer** | xtraEvent | AutoTimer<br>EPGImport<br>EPGRefresh<br>EPGSearch<br>IMDb | JediEPGXtream |
| **Video und Medien** | ARD Mediathek<br>Enhanced Movie Center<br>ServiceApp | CutListEditor<br>DVDPlayer<br>MediaPlayer<br>PicturePlayer | Rai Play<br>XStreamity |
| **Sender und Empfang** | AutoBouquetsMaker<br>OScam Info<br>PositionerSetup | Blindscan<br>CableScan<br>CommonInterfaceAssignment<br>Programmlisten-Updater<br>Satfinder<br>SocketMMI | BouquetMakerXtream<br>dmxcsa Monitor |
| **Senderlogos** | Chocholousek Picons<br>PiconManager<br>SetPicon | – | E2Piconizer |
| **Netz und Wetter** | NetSpeedTest<br>WeatherPlugin<br>WireGuard VPN | OpenWebif | – |
| **System** | CrashReporter<br>ScreenGrabber | Bootlogo<br>FileCommander<br>MPHelp<br>MyMetrixLite<br>RemoteControlCode<br>VideoEnhancement<br>VideoTune | – |

Die Liste entspricht den Erweiterungen auf dem Testgerät. Andere Erweiterungen, die OpenATV-Standardbildschirme benutzen, bekommen den Look ebenfalls.

## Sprachen

Der Skin folgt der in OpenATV eingestellten Sprache: Deutsch, Englisch, Italienisch, Spanisch, Französisch, Russisch und Arabisch. Bei anderen Sprachen sind die Skin-Texte englisch. Die Menütexte kommen von OpenATV selbst. Für Kyrillisch und Arabisch springt eine Schrift aus MetrixHD ein, weil Sora und Hanken Grotesk diese Zeichen nicht haben. Enigma2 spiegelt das Layout für Arabisch nicht.

## Wenn etwas hakt

- **Nach der Installation kein Bild oder keine Menüs:** zwei Minuten warten, dann per SSH den Befehl zum Entfernen ausführen.
- **Nach einem OpenATV-Update sieht etwas kaputt aus:** die Installation noch einmal ausführen. Der Skin wird dann aus den aktuellen MetrixHD-Dateien neu gebaut.
- **Schlichte Senderliste ohne Karten:** In den OpenATV-Einstellungen der Senderliste „Senderliste / Bildschirm“ auf „List and event details“ und „Senderliste / Liste“ auf „Picture list with remaining time“ stellen. Die Karten zeigen immer 9 Sender pro Seite. Wer mehr Zeilen will, wählt „Alter Modus“. Dort lässt sich die Zeilenzahl einstellen.
- **Keine Sendungsinfos:** Der Receiver kennt nur Daten von Transpondern, auf denen er schon war. EPGRefresh oder EPGImport einrichten.
- **Keine Poster:** Internetverbindung, `python3-pillow` und TMDB-Schlüssel prüfen. Titel ohne Treffer werden 3 Tage lang nicht neu gesucht. Erweiterungen › Lumen › Blau › „Nicht gefundene Poster neu suchen“ leert diese Liste sofort.
- **Fehler melden:** ein Issue mit Receivermodell, Image-Version, Name der Erweiterung und Bildschirmfoto öffnen. Adressen und Schlüssel vorher entfernen.

## Lizenz und Dank

Viele Jahre lang habe ich von dem profitiert, was andere für diese Receiver gebaut haben. Lumen ist ein klitzekleiner Beitrag zurück.

Eigene Dateien: MIT-Lizenz, siehe [LICENSE](../LICENSE). Schriften: Sora und Hanken Grotesk, SIL Open Font License. Menü-Symbole: Solar Icon Set von 480 Design, CC BY 4.0. Dieses Repository enthält keine MetrixHD-Dateien. Sie werden auf deinem Receiver gelesen und dort umgerechnet. MetrixHD stammt von iMaxxx und dem openATV Team, Näheres in [NOTICE.md](../NOTICE.md). Keine Verbindung zu OpenATV, Vu+ oder den Autoren der Erweiterungen. Das Fenster „CPU Control“ folgt einem Entwurf, den dniestre im Forum-Thread beigesteuert hat. Die Karte der nächsten Sendung und die Zeile mit den Empfangsdaten in der anpassbaren Infoleiste folgen einer Idee des Skins Obsidian FHD / Flare von dali44g.

**Picture sources.** Metadata provided by [TheTVDB](https://thetvdb.com). Please consider adding missing information or subscribing. This product uses the [TMDB](https://www.themoviedb.org) API but is not endorsed or certified by TMDB. Series data by [TVmaze](https://www.tvmaze.com). Pictures of the channels' own shows come from the broadcasters' media libraries and from [fernsehserien.de](https://www.fernsehserien.de). All pictures belong to their owners; Lumen stores them only on your receiver.

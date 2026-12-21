# Lumen Skin

[English](../README.md) · **Deutsch** · [Italiano](README.it.md) · [Español](README.es.md) · [Français](README.fr.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

In vielen Skins ist die Senderliste eine Tabelle mit schlechter Laune. Bei Lumen siehst du Logos, Restzeit und das Poster zur Sendung, und was heute Abend läuft, steht gleich daneben. Ein warmer, dunkler Skin für OpenATV-Receiver in 2560x1440, nach und nach gebaut, bis er mir gefiel.

![Lumen](images/openatv-skin-lumen.jpg)

## Wichtig

- Gebaut nur für **OpenATV 8.1** und **2560x1440**. Entwickelt und getestet auf einem einzigen Receiver, einer Vu+ Uno 4K SE.
- Auf anderen Images nicht getestet. MetrixHD, auf dem dieser Skin aufbaut, darf nur mit OpenATV benutzt werden.
- Niedrigere Auflösungen (1280x720, 1920x1080) werden nicht unterstützt und sind nicht getestet. Eine Version dafür wird es auch nicht geben.
- OpenATV 8.1 war zum Zeitpunkt der Entwicklung noch Beta. Sichere vorher deine Einstellungen.

## Was drin ist

- Infobar mit Senderlogo, laufender und nächster Sendung, Fortschritt, Wetter, Signal und Empfangsdaten. Zweimal OK öffnet die zweite Infobar mit Beschreibungen.
- Senderliste als Karten: Logo, Sendung, Restzeit, Poster und das Programm um 20:15 Uhr.
- Auf Wunsch eine Senderliste mit laufendem Fernsehbild, direkt in OpenATV auswählbar.
- EPG mit Szenenbildern und Postern. Gibt es keins, zeichnet der Receiver eine eigene Titelkarte.
- Hauptmenü mit Wetter für heute und die nächsten drei Tage.
- Alle OpenATV-Menüs und viele Erweiterungen im selben Look.
- Eigene Symbole und Farbtasten, ein Bootlogo und dasselbe Bild beim Neustarten und Abschalten.
- Kein Einstellungsmenü, weil sonst ständig etwas kaputtgeht. Du stellst eine Sache um, und drei Menüs weiter ist eine andere zerschossen. Tausend Optionen machen einen Skin nicht besser, nur voller.

## Ansichten

Alle Aufnahmen kommen direkt von meiner Vu+ Uno 4K SE. Nur die VPN-Daten sind geschwärzt.

### Infobar

![Infobar](images/infobar-numbered.jpg)

1. Senderlogo, Programmplatz und Name
2. Laufende Sendung mit Beginn, Ende, Restzeit und Fortschritt
3. Nächste Sendung
4. Empfang: frei oder verschlüsselt, Auflösung, Ton
5. VPN und Netzwerkadresse
6. Uhrzeit, Datum, Wetter, Tuner A bis H und Signalstärke

### Zweite Infobar

Drückst du ein zweites Mal OK, macht die Infobar Platz für Text: links, worum es in der laufenden Sendung geht, rechts die nächste.

![Zweite Infobar](images/second-infobar.jpg)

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

*Klassische Liste, hier mit eingeschaltetem MiniTV:*

![Klassische Liste, hier mit eingeschaltetem MiniTV](images/channellist-classic.jpg)

### EPG

Das EPG eines Senders zeigt über der Beschreibung ein Szenenbild. In den Sendungsdetails kommen das Poster und Abzeichen wie HD oder 5.1 dazu. Mit links und rechts springst du zur vorigen und nächsten Sendung.

| | |
|---|---|
| ![EPG eines Senders](images/epg.jpg)<br>EPG eines Senders | ![Sendungsdetails](images/programme-details.jpg)<br>Sendungsdetails |

### Sendungen ohne Bild

Findet sich kein Bild, zeichnet der Receiver eine Titelkarte. Die Farbe richtet sich nach der Art der Sendung, zum Beispiel Blau für Nachrichten und Grün für Sport. Jeder Titel bekommt seine eigene Landschaft.

![Sendungen ohne Bild](images/title-card.jpg)

### Menüs

Das Hauptmenü zeigt das Wetter für heute und die nächsten drei Tage. Einstellungen, Timer und das Schnellmenü hinter der blauen Taste sehen genauso aus, du landest also nie wieder im alten Grau.

| | |
|---|---|
| ![Hauptmenü](images/menu.jpg)<br>Hauptmenü | ![Einstellungen](images/settings.jpg)<br>Einstellungen |
| ![Schnellmenü](images/quick-menu.jpg)<br>Schnellmenü | ![Timer](images/timers.jpg)<br>Timer |

### Erweiterungen

Die Erweiterungen liegen als Kacheln mit ihrem Logo nebeneinander. Wer kein eigenes Aussehen mitbringt, bekommt eins, zum Beispiel die ARD Mediathek.

| | |
|---|---|
| ![Erweiterungen](images/extensions.jpg)<br>Erweiterungen | ![ARD Mediathek](images/ard-mediathek.jpg)<br>ARD Mediathek |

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
opkg update && opkg install /tmp/enigma2-plugin-skins-lumen_1.2_all.ipk
```

Das IPK baut den Skin, startet aber nichts neu und schaltet den Skin nicht um. Wähle Lumen danach in der Skin-Auswahl und stelle „Senderliste / Bildschirm“ auf „List and event details“ und „Senderliste / Liste“ auf „Picture list with remaining time“. Zum Entfernen erst einen anderen Skin wählen, dann `opkg remove enigma2-plugin-skins-lumen` ausführen.

## Aktualisieren

Denselben Befehl noch einmal ausführen.

## Entfernen

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/uninstall.sh | sh
```

Danach ist wieder der Skin aktiv, den du vorher benutzt hast.

## Poster und Szenenbilder

Ohne Einrichtung kommen die Bilder von TVmaze (nur Serien). Mit einem kostenlosen TMDB-Schlüssel gibt es auch Filme und mehr Treffer. Den Schlüssel oder das Lese-Token in eine Datei schreiben:

```sh
echo 'TMDB_KEY' > /etc/enigma2/lumen_tmdb.txt && chmod 600 /etc/enigma2/lumen_tmdb.txt
```

Übertragen werden nur Sendungstitel, nie der Sender. Bleibst du in der Senderliste etwa eine Sekunde auf einem Sender, werden auch die Bilder für bis zu sieben Sender drumherum geladen. Deren aktuelle Sendungstitel werden dann ebenfalls übertragen. Hängt eine Festplatte oder ein USB-Stick mit mindestens 1 GB freiem Platz am Receiver, werden gefundene Bilder dort im Ordner `lumen-skin` gespeichert (höchstens 500 MB, 60 Tage lang) und überstehen einen Neustart. Im selben Ordner liegen die Suchergebnisse, Treffer 30 Tage und erfolglose Suchen 3 Tage lang. Ohne Laufwerk bleiben sie nur im Arbeitsspeicher. Solange gesucht wird, siehst du einen Platzhalter. Für Das Erste, die Dritten, arte, 3sat, KiKA, phoenix, ZDFneo und ZDFinfo kommen die Bilder aus dem Programm der ARD, das einmal je Tag geladen wird. Nötig ist `python3-pillow`.

## Wetter, VPN und Empfang

- Das Wetter nutzt den Ort aus der OpenATV-Wettereinstellung. Daten: Open-Meteo.
- VPN zeigt den aktiven Tunnel (`wg0`, `tun0` und so weiter). Die Adresse daneben ist die im Heimnetz. Nach außen wird dafür nichts gefragt.
- Die Empfangsdaten kommen aus `/tmp/ecm.info` deiner Softcam. Karten- und Anbieterkennungen werden nicht angezeigt.

## Erweiterungen in diesem Look

| Thema | Eigens gestaltet | Gemeinsamer Look | Unverändert (eigener Skin) |
|---|---|---|---|
| **EPG und Timer** | xtraEvent | AutoTimer<br>EPGImport<br>EPGRefresh<br>EPGSearch<br>IMDb | JediEPGXtream |
| **Video und Medien** | ARD Mediathek<br>Enhanced Movie Center<br>ServiceApp | CutListEditor<br>DVDPlayer<br>MediaPlayer<br>PicturePlayer | Rai Play<br>XStreamity |
| **Sender und Empfang** | AutoBouquetsMaker<br>PositionerSetup | Blindscan<br>CableScan<br>CommonInterfaceAssignment<br>Programmlisten-Updater<br>Satfinder<br>SocketMMI | BouquetMakerXtream<br>dmxcsa Monitor |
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
- **Keine Poster:** Internetverbindung, `python3-pillow` und TMDB-Schlüssel prüfen.
- **Fehler melden:** ein Issue mit Receivermodell, Image-Version, Name der Erweiterung und Bildschirmfoto öffnen. Adressen und Schlüssel vorher entfernen.

## Lizenz und Dank

Viele Jahre lang habe ich von dem profitiert, was andere für diese Receiver gebaut haben. Lumen ist ein klitzekleiner Beitrag zurück.

Eigene Dateien: MIT-Lizenz, siehe [LICENSE](../LICENSE). Schriften: Sora und Hanken Grotesk, SIL Open Font License. Dieses Repository enthält keine MetrixHD-Dateien. Sie werden auf deinem Receiver gelesen und dort umgerechnet. MetrixHD stammt von iMaxxx und dem openATV Team, Näheres in [NOTICE.md](../NOTICE.md). Keine Verbindung zu OpenATV, Vu+ oder den Autoren der Erweiterungen.

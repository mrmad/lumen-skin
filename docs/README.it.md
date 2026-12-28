# Lumen Skin for OpenATV (WQHD-FHD)

[English](../README.md) · [Deutsch](README.de.md) · **Italiano** · [Español](README.es.md) · [Français](README.fr.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

In molte skin la lista canali è una tabella di cattivo umore. In Lumen ci sono loghi, tempo rimanente e locandina, e accanto c’è già il programma della serata. Una skin calda e scura per ricevitori OpenATV in 2560x1440 o 1920x1080, costruita un pezzo alla volta finché non mi è piaciuta.

![Lumen](images/cover.jpg)

## Importante

- Creata per **OpenATV 8.1** in **2560x1440**. Dalla 2.0 Lumen funziona anche in **1920x1080**, quindi anche su OpenATV 8.0 e sui ricevitori che non offrono skin in 2560x1440. L’installer sceglie ciò che il ricevitore può mostrare. Sviluppata su un Vu+ Uno 4K SE e, dalla 1.5, provata anche su una Dreambox One. Le segnalazioni da altri ricevitori sono elencate in [Ricevitori confermati](#ricevitori-confermati).
- Non provata su altre immagini. MetrixHD, su cui si basa questa skin, può essere usata solo con OpenATV.
- 1920x1080 è provata su un Vu+ Uno 4K SE con OpenATV 8.0; un utente segnala che funziona su uno Zgemma H9 Twin SE. 1280x720 non è supportata.
- Durante lo sviluppo OpenATV 8.1 era ancora in beta. Fai prima un backup delle impostazioni.

## Ricevitori confermati

Ricevitori su cui il funzionamento di Lumen è confermato. Tutto il resto non è stato provato, ma non è escluso.

| Ricevitore | Immagine | Lumen | Confermato da |
|---|---|---|---|
| Vu+ Uno 4K SE | OpenATV 8.1 (beta) | 2.3 | il mio ricevitore, usato ogni giorno |
| Vu+ Uno 4K SE | OpenATV 8.0 | 2.0, 1920x1080 | il mio ricevitore, seconda immagine |
| Octagon SF8008 | OpenATV 8.1 | 1.1 | segnalazione di un utente nel thread del forum |
| Vu+ Zero 4K | OpenATV 8.1 | 1.1 | segnalazione di un utente nel thread del forum |
| Dreambox One | OpenATV 8.1.0 beta, build del 18 dicembre 2026 | 1.2 | segnalazione di un utente nel thread del forum |
| Dreambox Two | OpenATV 8.1 | 1.3 | segnalazione di un utente nel thread del forum |
| GigaBlue UHD Quad 4K Pro | OpenATV 8.1 | 1.4 | segnalazione di un utente nel thread del forum |
| Zgemma H9 Twin SE | OpenATV 8.1 | 1920x1080 | segnalazione di un utente nel thread del forum |

Funziona su un altro ricevitore? Scrivi ricevitore, build dell’immagine e versione di Lumen nel [thread del forum](https://www.linuxsat-support.com/thread/164515-lumen-skin-for-openatv-wqhd-fhd/) e lo aggiungo.

## Cosa offre

- Infobar con logo del canale, programma attuale e successivo, avanzamento, meteo, segnale e dati di ricezione. Premi OK due volte per la seconda infobar con le descrizioni.
- Lista canali a schede: logo, programma, tempo rimanente, locandina e prima serata alle 20:15.
- A richiesta una lista canali con TV dal vivo, selezionabile direttamente in OpenATV.
- EPG con immagini di scena e locandine. Se non si trova nulla, il ricevitore disegna una propria scheda con il titolo.
- Menu principale con il meteo di oggi e dei tre giorni seguenti, più il programma in onda.
- Tutti i menu di OpenATV e molti plugin con lo stesso aspetto.
- Icone e tasti colorati propri, un logo di avvio e la stessa immagine al riavvio e allo spegnimento.
- Viste con immagine di sfondo: l'immagine del programma dietro la seconda barra info, i dettagli del programma e l'EPG di un canale.
- Immagini anche per rubriche, telegiornali e show che le banche dati dei film non conoscono, prese direttamente dalle emittenti del tuo paese.
- Su richiesta le immagini dei prossimi programmi vengono caricate in anticipo, così sono già pronte quando scorri.
- Un piccolo menu di impostazioni: undici colori, intensità del vetro, la risoluzione e alcune viste. Poche opzioni, di proposito. Mille opzioni non rendono una skin migliore, solo più piena.

## Novità della 2.3

- **Barra info personalizzabile**, numero 2 nell'elenco. Scegli dove sta l'orologio, se i dati tecnici stanno in colonne o su una riga e se mostrare uno sfondo, una locandina, entrambi o nessuna immagine. Il programma successivo ha una scheda propria, il segnale è una barra sottile con il valore in dB. L'anteprima mostra esattamente ciò che hai scelto.
- **Numero del canale** in questa barra: in una scheda o grande con una linea, in uno di tre angoli.
- **Barre info numerate**, uguali nelle impostazioni e nella configurazione guidata. La barra standard e quella compatta hanno ora un interruttore per lo sfondo.
- **Schede**, un nuovo stile nella configurazione guidata. Se imposti tutto da te, lì trovi una pagina per gli elementi della barra info.
- **EPG ridisegnati:** quello grafico, quello verticale e quello nella barra info. I titoli lunghi nell'EPG con più canali non vengono più tagliati.
- **Lumen nel menu principale**, se lo vuoi lì.
- **Messo in ordine:** molti piccoli punti in cui il testo stava sopra un'immagine o era tagliato, quasi tutti in 1920x1080.

L'elenco completo è nel [changelog](../CHANGELOG.md) (in inglese).

## Schermate

Le schermate arrivano direttamente dal mio Vu+ Uno 4K SE. Solo i dati VPN sono oscurati. Le immagini della barra info personalizzabile, dell'EPG grafico, dell'EPG con più canali, delle impostazioni, della configurazione guidata e delle registrazioni vengono da un sistema di prova.

### Infobar

![Infobar](images/infobar-numbered.jpg)

1. Logo e numero del canale. Un canale senza logo mostra qui il suo nome. Un canale IPTV senza logo proprio prende quello del canale satellitare con lo stesso nome
2. Programma in corso con inizio, fine e tempo rimanente. L'avanzamento è l'area colorata sullo sfondo (un'impostazione; l'altra scelta è una barra sottile)
3. Programma successivo
4. Ricezione: in chiaro o codificato, risoluzione (HD, FHD, UHD), audio
5. VPN e indirizzo di rete
6. Ora, data, meteo, tuner da A a H e livello del segnale (per IPTV: bitrate)

Nelle impostazioni di Lumen ci sono sei barre info, ognuna con il suo numero. La numero 2 è nuova nella 2.3 e si può personalizzare. Ecco quattro delle sue combinazioni:

![Barra info personalizzabile](images/infobar-adjustable.jpg)

![Elementi della barra info](images/infobar-elements.jpg)

| | |
|---|---|
| ![Standard](images/infobar.jpg)<br>Standard | ![Compatta, una barra](images/infobar-compact.jpg)<br>Compatta, una barra |
| ![Con locandina e testo](images/infobar-poster.jpg)<br>Con locandina e testo | ![Sfondo, orologio a sinistra](images/infobar-backdrop-clock-left.jpg)<br>Sfondo, orologio a sinistra |
| ![Scheda d'angolo](images/infobar-corner-card.jpg)<br>Scheda d'angolo | |

I numeri 1 e 3 con lo sfondo acceso:

| | |
|---|---|
| ![Standard con sfondo](images/infobar-backdrop.jpg)<br>Standard con sfondo | ![Compatta con sfondo](images/infobar-backdrop-compact.jpg)<br>Compatta con sfondo |

### Seconda infobar

Premendo OK una seconda volta la barra lascia spazio al testo: a sinistra la trama del programma in corso, a destra quella del successivo.

![Seconda infobar](images/second-infobar.jpg)

Novità della 2.1, da scegliere nelle impostazioni di Lumen: due viste in più. Quella alta mostra il logo del programma sul suo sfondo, etichette con età consigliata, anno, paese, genere, voto e durata, i minuti rimanenti come anello, i prossimi tre programmi e i servizi su cui è disponibile in streaming. La pagina locandina è una colonna sul bordo destro e lascia liberi due terzi dell'immagine. Logo, etichette e servizi di streaming arrivano da TMDB e richiedono la tua chiave TMDB.

| | |
|---|---|
| ![Alta, con sfondo e guida](images/second-infobar-tall.jpg)<br>Alta, con sfondo e guida | ![Pagina locandina sul bordo destro](images/second-infobar-poster-page.jpg)<br>Pagina locandina sul bordo destro |

### Lista canali

![Lista canali](images/channellist-numbered.jpg)

1. Canali con logo, programma in corso, tempo rimanente e avanzamento
2. Tasti colorati per tutti i canali, liste di ricezione, provider e preferiti
3. Locandina, orario e descrizione del programma selezionato
4. Cosa viene dopo e cosa c’è alle 20:15
5. Dati di ricezione del canale
6. VPN e indirizzo di rete

Il lato destro segue la selezione. Scorrendo la lista cambiano locandina, descrizione e programma serale, senza cambiare canale.

**Scegliere la vista.** Nelle impostazioni della lista canali di OpenATV, “Channel Selection Screen” offre queste viste. La prima viene impostata durante l’installazione:

| Impostazione | Cosa vedi |
|---|---|
| List and event details | Canali a schede con locandina grande, dati di ricezione e rete, come sopra |
| List and live TV | In alto a destra il canale in onda dal vivo, sotto una locandina piccola, la descrizione, i programmi successivi e quello delle 20:15 |
| Legacy mode | La lista classica di OpenATV con numero di righe regolabile |

“Full screen” mostra la stessa cosa della prima vista. Nella vista con TV dal vivo l’immagine resta sul canale in onda mentre scorri, il testo sotto si riferisce a quello selezionato.

![Lista canali con TV dal vivo](images/channellist-live-tv.jpg)

### EPG

L’EPG di un canale mostra un’immagine di scena sopra la descrizione. Nei dettagli si aggiungono la locandina e simboli come HD o 5.1. Con sinistra e destra si passa al programma precedente e successivo.

| | |
|---|---|
| ![EPG di un canale](images/epg.jpg)<br>EPG di un canale | ![Dettagli del programma](images/programme-details.jpg)<br>Dettagli del programma |
| ![EPG grafico](images/epg-graphical.jpg)<br>EPG grafico | ![Più canali](images/epg-multi.jpg)<br>Più canali |

### Programmi senza immagine

Se non si trova un’immagine, il ricevitore disegna una scheda con il titolo. Il colore dipende dal tipo di programma, per esempio blu per le notizie e verde per lo sport. Ogni titolo ha il suo paesaggio.

![Programmi senza immagine](images/title-card.jpg)

### Viste con immagine di sfondo

Novità della 1.5, da scegliere nelle impostazioni di Lumen: l'immagine del programma sta dietro il testo. La quarta immagine mostra la barra info compatta.

| | |
|---|---|
| ![Seconda barra info](images/second-infobar-backdrop.jpg)<br>Seconda barra info | ![Dettagli programma](images/programme-details-backdrop.jpg)<br>Dettagli programma |
| ![EPG di un canale](images/epg-backdrop.jpg)<br>EPG di un canale | ![Barra info compatta](images/infobar-compact.jpg)<br>Barra info compatta |

### Menu

Il menu principale mostra il meteo di oggi e dei tre giorni successivi, e accanto il programma in onda con la locandina. Impostazioni, timer, menu contestuali e menu rapido sul tasto blu hanno lo stesso aspetto, così non torni mai al vecchio grigio.

| | |
|---|---|
| ![Menu principale](images/menu.jpg)<br>Menu principale | ![Impostazioni](images/settings.jpg)<br>Impostazioni |
| ![Menu rapido](images/quick-menu.jpg)<br>Menu rapido | ![Timer](images/timers.jpg)<br>Timer |

### Plugin

I plugin sono riquadri affiancati con il loro logo. Chi non ha un aspetto proprio ne riceve uno, per esempio la ARD Mediathek.

| | |
|---|---|
| ![Plugin](images/extensions.jpg)<br>Plugin | ![ARD Mediathek](images/ard-mediathek.jpg)<br>ARD Mediathek |
| ![Registrazioni](images/recordings.jpg)<br>Registrazioni | ![Impostazioni Lumen](images/lumen-settings.jpg)<br>Impostazioni Lumen |

### Avvio, riavvio e spegnimento

Il logo di avvio è nella skin e OpenATV lo prende da solo. Il logo della tua immagine resta intatto e torna appena usi un’altra skin. La stessa immagine appare quando il ricevitore si riavvia o si spegne.

![Avvio, riavvio e spegnimento](images/bootlogo.jpg)

## Installazione

Accedi al ricevitore via SSH o Telnet come `root` ed esegui:

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/install.sh | sh
```

Lo script controlla immagine e risoluzione e installa i pacchetti mancanti dal feed OpenATV (MetrixHD, `python3-pillow`, moduli Python). Poi costruisce la skin una volta per prova, la installa e riavvia l’interfaccia. Se un controllo fallisce, resta attiva la skin attuale. MetrixHD deve solo essere installata, non attiva. Il riavvio interrompe una registrazione in corso.

### Come IPK

Nella [pagina delle release](https://github.com/mrmad/lumen-skin/releases) c’è anche un file IPK. Copialo in `/tmp` sul ricevitore ed esegui:

```sh
opkg update && opkg install /tmp/enigma2-plugin-skins-lumen_2.3_all.ipk
```

L’IPK costruisce la skin, ma non riavvia nulla e non cambia skin. Scegli poi Lumen nella selezione delle skin e imposta “Channel Selection Screen” su “List and event details” e “Channel Selection List” su “Picture list with remaining time”. Per rimuoverlo scegli prima un’altra skin, poi esegui `opkg remove enigma2-plugin-skins-lumen`.

## Impostazioni

In **Plugin › Lumen** puoi scegliere:

| Impostazione | Scelte |
|---|---|
| Colore | Ambra, Blu, Menta, Viola, Corallo, Turchese, Grigio ghiaccio, Rosa, Lime, Lucia, Jason; Lucia e Jason hanno un secondo colore d’accento |
| Risoluzione | 2560x1440, come disegnato · 1920x1080, ridotto (2560x1440 solo da OpenATV 8.1 e sui ricevitori che la offrono) |
| Vetro | Leggero · Medio · Coprente (quanto si vede l’immagine attraverso le barre) |
| Barra info | 1 Standard · 2 Personalizzabile, con barra SNR · 3 Compatta, una barra · 4 Con locandina e testo · 5 Sfondo, orologio a sinistra · 6 Scheda d'angolo |
| Elementi della barra info | Ogni barra offre solo ciò che possiede. **Standard:** sfondo acceso o spento, numero del canale (sotto il logo, nella barra, spento), barra tecnica (sopra, sotto, spenta), meteo, simboli audio e video (simboli o etichette), voto ed età. **Compatta:** sfondo, numero del canale. **Personalizzabile:** numero del canale (scheda, grande con linea, spento) e il suo angolo, posto del logo, orologio (nella barra o in una scheda sopra), dati tecnici (colonne o una riga), immagini (nessuna, sfondo, locandina al posto del logo, entrambi), scheda del programma successivo, meteo, simboli, voto ed età |
| Avanzamento nella barra | Barra sottile · Area colorata · Area e barra |
| Seconda barra info | Standard · Con locandine · Con immagine di sfondo · Alta, con sfondo e guida · Pagina locandina sul bordo destro |
| Dettagli programma | Standard · Solo testo · Con immagine di sfondo |
| EPG di un canale | Standard · Lista larga senza immagine · Locandina verticale · Con immagine di sfondo |
| Lista canali | Standard · Senza locandina · Solo la lista · Con TV in diretta |
| Cartella selezionata | Solo la lista · Con i suoi canali (nome, numero di canali e cosa va in onda sui primi dieci) |
| Archivio locandine | Automatico (chiavetta, scheda o SSD, mai un disco rigido) · Memoria interna · Solo memoria · un'unità a scelta |
| Cerca aggiornamenti | Sì / No |
| Carica le immagini in anticipo | Spento · ogni giorno a un'ora a scelta (solo con disco rigido, SSD o chiavetta USB come archivio delle locandine) |
| Ogni quanto caricare | Ogni giorno · Ogni 3 giorni · Una volta a settimana |
| Archivio immagini (OK sulla riga dell'archivio locandine) | Bouquet da precaricare · Elimina le immagini non usate dopo 1–60 giorni · Dimensione massima 2, 5, 10 o 20 GB · Elimina tutte le immagini |
| Mostra Lumen nel menu principale | Sì / No |

Ogni vista mostra un'anteprima accanto all'elenco, e ogni riga una frase che la spiega. Il verde salva. Poi la skin viene ricostruita sul ricevitore, ci vuole circa un minuto, e l’interfaccia si riavvia. Ogni costruzione parte dai file originali della skin, quindi puoi sempre tornare a Standard e Amber. Le scelte sono salvate in `/etc/enigma2/lumen.json` e restano dopo gli aggiornamenti. Per ricolorare le immagini serve `python3-pillow`; senza cambiano colore solo testi e linee.

Il giallo cerca una nuova versione. Il blu apre **Altro**: Stasera alle 20:15, la configurazione guidata, il caricamento immediato delle immagini, la località del meteo, le chiavi di TMDB, TheTVDB e fanart.tv, una nuova ricerca delle locandine non trovate e il salvataggio o il ripristino delle impostazioni.

Sotto il blu c’è anche **Stasera alle 20:15**: i programmi delle 20:15 dei tuoi primi preferiti TV come parete di locandine; il giallo passa a ciò che è in onda ora, OK cambia canale. Si trova anche nell’elenco dei plugin e nel menu del tasto Info.

![Stasera alle 20:15](images/tonight.jpg)

Per un programma non ancora iniziato, OK propone tre cose: passare subito al canale, ricevere un promemoria all’inizio oppure registrarlo. I tre programmi meglio valutati della serata hanno un contrassegno, il tasto blu mette prima i migliori.

**Configurazione guidata.** Dopo una prima installazione con il comando di installazione si apre una sola volta: risoluzione, stile, colore, località del meteo, chiavi per le locandine, poi una sola ricostruzione. Uno stile imposta tutte le viste insieme; con la scelta manuale le passi una per una. Un'etichetta sopra l'anteprima dice se la vista mostra una locandina, uno sfondo o nessuna immagine del programma. Località e chiavi sono facoltative. In seguito si trova sotto il tasto blu nelle impostazioni.

![Configurazione guidata](images/assistant.jpg)

| | |
|---|---|
| ![Scelta del colore](images/assistant-colour.jpg)<br>Scelta del colore | ![Scelta della barra info](images/assistant-infobar.jpg)<br>Scelta della barra info |

![I colori](images/colours.jpg)

Ogni colore a schermo intero:

| | |
|---|---|
| ![Ambra](images/colour-amber.jpg)<br>Ambra | ![Blu](images/colour-blue.jpg)<br>Blu |
| ![Menta](images/colour-mint.jpg)<br>Menta | ![Viola](images/colour-violet.jpg)<br>Viola |
| ![Corallo](images/colour-coral.jpg)<br>Corallo | ![Turchese](images/colour-turquoise.jpg)<br>Turchese |
| ![Grigio ghiaccio](images/colour-ice.jpg)<br>Grigio ghiaccio | ![Rosa](images/colour-rose.jpg)<br>Rosa |
| ![Lime](images/colour-lime.jpg)<br>Lime | ![Lucia](images/colour-lucia.jpg)<br>Lucia |
| ![Jason](images/colour-jason.jpg)<br>Jason |  |

Senza impostazioni: l’elenco delle registrazioni mostra immagine di scena, locandina e dettagli, l’EPG grafico ha una locandina accanto alla descrizione, la radio mostra un grande orologio con meteo ed emittente, e l’infobar mostra la temperatura del ricevitore se ha un sensore. Sotto il nome del canale c’è la posizione del satellite, oppure IPTV per uno stream.

## Aggiornamento

Esegui di nuovo lo stesso comando, oppure usa Plugin › Lumen › blu › “Cerca aggiornamento ora”. Con “Cerca aggiornamenti” attivo, Lumen interroga GitHub una volta dopo ogni avvio dell’interfaccia e segnala una sola volta ogni nuova versione.

## Disinstallazione

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/uninstall.sh | sh
```

Torna attiva la skin che usavi prima.

## Locandine e immagini di scena

La chiave TMDB si può inserire anche in Plugin › Lumen › giallo.

Senza configurazione le immagini arrivano da TVmaze (solo serie). Con una chiave TMDB gratuita ci sono anche i film e più risultati. Scrivi la chiave o il token di lettura in un file:

```sh
echo 'TMDB_KEY' > /etc/enigma2/lumen_tmdb.txt && chmod 600 /etc/enigma2/lumen_tmdb.txt
```

Le chiavi sono piccoli file di testo nella cartella delle impostazioni del ricevitore, non nella cartella di Lumen. Ogni file contiene solo la chiave, quindi si può copiare anche via FTP in entrambe le direzioni:

| Chiave | File |
|---|---|
| TMDB | `/etc/enigma2/lumen_tmdb.txt` |
| TheTVDB (facoltativa) | `/etc/enigma2/lumen_tvdb.txt` |
| fanart.tv (facoltativa) | `/etc/enigma2/lumen_fanart.txt` |

Se crei un file con Windows, salvalo in UTF-8 senza BOM.

Novità della 2.1: una chiave personale di fanart.tv, da inserire in Estensioni › Lumen › Altro, porta immagini migliori per i titoli trovati da TMDB: sfondi senza scritte, locandine nella tua lingua e il logo del programma. È facoltativa.

Dalla 1.5 si aggiungono due fonti. Le emittenti stesse e le guide TV nazionali forniscono immagini per rubriche, telegiornali e show, senza chiave: fernsehserien.de (Germania, Austria, Svizzera), SRF, RTS e RSI, RaiPlay e Mediaset Infinity, BBC, RTVE. Una tua chiave di thetvdb.com è facoltativa: si inserisce in Plugin › Lumen › Altro oppure allo stesso modo in `/etc/enigma2/lumen_tvdb.txt`. Conta solo il titolo esatto e un'immagine con il logo di un programma non viene mai ritagliata.

Vengono inviati solo titoli di programmi, mai il canale. Se resti circa un secondo su un canale della lista, vengono caricate anche le immagini di un massimo di sette canali vicini, quindi vengono inviati anche i titoli dei loro programmi in onda. Se è collegato un disco o una chiavetta USB con almeno 1 GB libero, le immagini trovate vengono salvate lì nella cartella `lumen-skin` (massimo 10 GB e mai più di metà dell'unità; le immagini non usate spariscono dopo 1 giorno, con il caricamento anticipato dopo il suo intervallo più un giorno; entrambi si possono impostare) e restano anche dopo il riavvio. Nella stessa cartella vengono salvati i risultati della ricerca: 30 giorni quelli trovati, 3 giorni quelli senza esito. Senza un’unità restano solo in memoria. Durante la ricerca vedi un segnaposto. Per i canali pubblici tedeschi (Das Erste, i regionali, arte, 3sat, KiKA, phoenix, ZDFneo, ZDFinfo) le immagini arrivano dalla guida TV di ARD, caricata una volta al giorno. Serve `python3-pillow`.

## Meteo, VPN e ricezione

- Meteo: scegli la località nella configurazione guidata o sotto Blu › Località meteo. Senza, Lumen usa quella impostata in OpenATV. Dati e ricerca della località: Open-Meteo.
- VPN e indirizzo: con un tunnel sul ricevitore (`wg0`, `tun0` e così via) la riga è verde. Provider, luogo e indirizzo pubblico vengono chiesti a ipinfo.io, in background e al massimo ogni dieci minuti. Così il provider compare anche quando la VPN gira sul router. Se il servizio non risponde, viene mostrato l’indirizzo della rete di casa.
- I dati di ricezione vengono da `/tmp/ecm.info` della tua softcam. Gli ID di carta e fornitore non sono mostrati. Vengono letti i formati OSCam e CCcam.

## Plugin con questo aspetto

| Tema | Schermate dedicate | Aspetto comune | Invariati (skin propria) |
|---|---|---|---|
| **EPG e timer** | xtraEvent | AutoTimer<br>EPGImport<br>EPGRefresh<br>EPGSearch<br>IMDb | JediEPGXtream |
| **Video e media** | ARD Mediathek<br>Enhanced Movie Center<br>ServiceApp | CutListEditor<br>DVDPlayer<br>MediaPlayer<br>PicturePlayer | Rai Play<br>XStreamity |
| **Canali e ricezione** | AutoBouquetsMaker<br>OScam Info<br>PositionerSetup | Blindscan<br>CableScan<br>CommonInterfaceAssignment<br>Programmlisten-Updater<br>Satfinder<br>SocketMMI | BouquetMakerXtream<br>dmxcsa Monitor |
| **Loghi dei canali** | Chocholousek Picons<br>PiconManager<br>SetPicon | – | E2Piconizer |
| **Rete e meteo** | NetSpeedTest<br>WeatherPlugin<br>WireGuard VPN | OpenWebif | – |
| **Sistema** | CrashReporter<br>ScreenGrabber | Bootlogo<br>FileCommander<br>MPHelp<br>MyMetrixLite<br>RemoteControlCode<br>VideoEnhancement<br>VideoTune | – |

L’elenco corrisponde ai plugin del ricevitore di prova. Anche altri plugin che usano le schermate standard di OpenATV ricevono questo aspetto.

## Lingue

La skin segue la lingua impostata in OpenATV: italiano, inglese, tedesco, spagnolo, francese, russo e arabo. Con altre lingue i testi della skin sono in inglese. I testi dei menu vengono da OpenATV. Per cirillico e arabo si usa un carattere di MetrixHD, perché Sora e Hanken Grotesk non hanno queste lettere. Enigma2 non specchia il layout per l’arabo.

## Problemi

- **Nessuna immagine o menu dopo l’installazione:** aspetta due minuti, poi esegui via SSH il comando di disinstallazione.
- **Aspetto rovinato dopo un aggiornamento di OpenATV:** ripeti l’installazione. La skin viene ricostruita dai file MetrixHD attuali.
- **Lista canali semplice, senza schede:** nelle impostazioni della lista canali di OpenATV imposta “Channel Selection Screen” su “List and event details” e “Channel Selection List” su “Picture list with remaining time”. Le schede mostrano sempre 9 canali per pagina. Se vuoi più righe, scegli “Legacy mode”. Lì puoi impostare il numero di righe.
- **Nessuna informazione sui programmi:** il ricevitore conosce solo i dati dei transponder già visitati. Configura EPGRefresh o EPGImport.
- **Nessuna locandina:** controlla la connessione, `python3-pillow` e la chiave TMDB. I titoli senza risultato non vengono cercati di nuovo per 3 giorni. Plugin › Lumen › blu › “Cerca di nuovo le locandine mancanti” svuota subito quell’elenco.
- **Segnalare un problema:** apri una issue con modello, versione dell’immagine, nome del plugin e una schermata. Togli prima indirizzi e chiavi.

## Licenza e ringraziamenti

Per molti anni ho approfittato di ciò che altri hanno creato per questi ricevitori. Lumen è un piccolissimo contributo in cambio.

File propri: licenza MIT, vedi [LICENSE](../LICENSE). Caratteri: Sora e Hanken Grotesk, SIL Open Font License. Simboli dei menu: Solar Icon Set di 480 Design, CC BY 4.0. Questo repository non contiene file di MetrixHD. Vengono letti e convertiti sul tuo ricevitore. MetrixHD è di iMaxxx e dell’openATV Team, dettagli in [NOTICE.md](../NOTICE.md). Nessun legame con OpenATV, Vu+ o gli autori dei plugin. La schermata CPU Control segue un layout proposto da dniestre nel thread del forum. La scheda del programma successivo e la riga dei dati di ricezione nella barra personalizzabile seguono un'idea della skin Obsidian FHD / Flare di dali44g.

**Picture sources.** Metadata provided by [TheTVDB](https://thetvdb.com). Please consider adding missing information or subscribing. This product uses the [TMDB](https://www.themoviedb.org) API but is not endorsed or certified by TMDB. Series data by [TVmaze](https://www.tvmaze.com). Pictures of the channels' own shows come from the broadcasters' media libraries and from [fernsehserien.de](https://www.fernsehserien.de). All pictures belong to their owners; Lumen stores them only on your receiver.

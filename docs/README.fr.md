# Lumen Skin for OpenATV (WQHD-FHD)

[English](../README.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Español](README.es.md) · **Français** · [Русский](README.ru.md) · [العربية](README.ar.md)

Dans beaucoup de skins, la liste des chaînes est un tableau de mauvaise humeur. Dans Lumen, vous voyez les logos, le temps restant et l’affiche, et le programme de la soirée est juste à côté. Un skin chaud et sombre pour récepteurs OpenATV en 2560x1440 ou 1920x1080, construit petit à petit jusqu’à ce qu’il me plaise.

![Lumen](images/cover.jpg)

## Important

- Conçu pour **OpenATV 8.1** en **2560x1440**. Depuis la 2.0, Lumen fonctionne aussi en **1920x1080**, donc aussi sur OpenATV 8.0 et sur les récepteurs qui ne proposent pas de skins en 2560x1440. L’installateur choisit ce que le récepteur peut afficher. Développé sur un Vu+ Uno 4K SE et, depuis la 1.5, testé aussi sur une Dreambox One. Les retours d’autres récepteurs figurent sous [Récepteurs confirmés](#récepteurs-confirmés).
- Non testé sur d’autres images. MetrixHD, sur lequel repose ce skin, ne peut être utilisé qu’avec OpenATV.
- Le 1920x1080 est testé sur un Vu+ Uno 4K SE avec OpenATV 8.0 ; un utilisateur signale qu'il fonctionne sur un Zgemma H9 Twin SE. Le 1280x720 n’est pas pris en charge.
- OpenATV 8.1 était encore en bêta pendant le développement. Sauvegardez d’abord vos réglages.

## Récepteurs confirmés

Récepteurs sur lesquels le fonctionnement de Lumen est confirmé. Tout le reste n’est pas testé, mais pas exclu.

| Récepteur | Image | Lumen | Confirmé par |
|---|---|---|---|
| Vu+ Uno 4K SE | OpenATV 8.1 (bêta) | 2.3 | mon propre récepteur, utilisé tous les jours |
| Vu+ Uno 4K SE | OpenATV 8.0 | 2.0, 1920x1080 | mon propre récepteur, deuxième image |
| Octagon SF8008 | OpenATV 8.1 | 1.1 | retour d’un utilisateur dans le fil du forum |
| Vu+ Zero 4K | OpenATV 8.1 | 1.1 | retour d’un utilisateur dans le fil du forum |
| Dreambox One | OpenATV 8.1.0 bêta, build du 18 décembre 2026 | 1.2 | retour d’un utilisateur dans le fil du forum |
| Dreambox Two | OpenATV 8.1 | 1.3 | retour d’un utilisateur dans le fil du forum |
| GigaBlue UHD Quad 4K Pro | OpenATV 8.1 | 1.4 | retour d’un utilisateur dans le fil du forum |
| Zgemma H9 Twin SE | OpenATV 8.1 | 1920x1080 | retour d’un utilisateur dans le fil du forum |

Lumen tourne sur un autre récepteur ? Indiquez le récepteur, le build de l’image et la version de Lumen dans le [fil du forum](https://www.linuxsat-support.com/thread/164515-lumen-skin-for-openatv-wqhd-fhd/) et je l’ajoute.

## Contenu

- Infobar avec logo de la chaîne, émission en cours et suivante, progression, météo, signal et données de réception. Deux appuis sur OK ouvrent la deuxième infobar avec les descriptions.
- Liste des chaînes en cartes : logo, émission, temps restant, affiche et programme de 20:15.
- Au choix, une liste des chaînes avec TV en direct, à sélectionner dans OpenATV même.
- EPG avec images de scène et affiches. À défaut, le récepteur dessine sa propre carte de titre.
- Menu principal avec la météo du jour et des trois jours suivants, plus l’émission en cours.
- Tous les menus OpenATV et de nombreux plugins dans le même style.
- Icônes et touches de couleur propres, un logo de démarrage et la même image au redémarrage et à l’arrêt.
- Vues avec image de fond : l'image de l'émission derrière la seconde barre d'infos, les détails de l'émission et l'EPG d'une chaîne.
- Des images aussi pour les magazines, journaux télévisés et divertissements que les bases de données de films ne connaissent pas, prises directement chez les diffuseurs de ton pays.
- Sur demande, les images des prochaines émissions sont chargées à l'avance et sont déjà là quand tu fais défiler.
- Un petit menu de réglages : onze couleurs, intensité du verre, la résolution et quelques vues. Peu d’options, exprès. Mille options ne rendent pas un skin meilleur, seulement plus chargé.

## Nouveautés de la 2.3

- **Barre d'infos ajustable**, numéro 2 de la liste. Tu choisis où se trouve l'horloge, si les données techniques sont en colonnes ou sur une ligne, et si l'on voit un arrière-plan, une affiche, les deux ou aucune image. L'émission suivante a sa propre carte, le signal est une barre fine avec sa valeur en dB. L'aperçu montre exactement ce que tu as choisi.
- **Numéro de chaîne** de cette barre : dans une carte ou en grand avec un trait, dans l'un des trois coins.
- **Barres d'infos numérotées**, les mêmes dans les réglages et dans l'assistant. La barre standard et la compacte ont maintenant un interrupteur pour l'arrière-plan.
- **Cartes**, un nouveau style dans l'assistant de configuration. Si tu règles tout toi-même, une page y est réservée aux éléments de la barre d'infos.
- **EPG redessinés :** le graphique, le vertical et celui de la barre d'infos. Les titres longs de l'EPG à plusieurs chaînes ne sont plus coupés.
- **Lumen dans le menu principal**, si tu le veux là.
- **Rangé :** beaucoup de petits endroits où le texte passait sur une image ou était coupé, la plupart en 1920x1080.

La liste complète est dans le [changelog](../CHANGELOG.md) (en anglais).

## Écrans

Les captures viennent directement de mon Vu+ Uno 4K SE. Seules les données VPN sont masquées. Les images de la barre d'infos ajustable, de l'EPG graphique, de l'EPG à plusieurs chaînes, des réglages, de l'assistant et des enregistrements viennent d'un système de test.

### Infobar

![Infobar](images/infobar-numbered.jpg)

1. Logo et numéro de la chaîne. Une chaîne sans logo affiche ici son nom. Une chaîne IPTV sans logo propre emprunte celui de la chaîne satellite du même nom
2. Programme en cours avec début, fin et temps restant. La progression est la zone teintée en arrière-plan (un réglage ; l'autre choix est une barre fine)
3. Programme suivant
4. Réception : en clair ou crypté, résolution (HD, FHD, UHD), son
5. VPN et adresse réseau
6. Heure, date, météo, tuners A à H et niveau du signal (en IPTV : débit)

Six barres d'infos au choix dans les réglages de Lumen, chacune avec son numéro. La numéro 2 est nouvelle dans la 2.3 et ajustable. Voici quatre de ses combinaisons :

![Barre d'infos ajustable](images/infobar-adjustable.jpg)

![Éléments de la barre d'infos](images/infobar-elements.jpg)

| | |
|---|---|
| ![Standard](images/infobar.jpg)<br>Standard | ![Compacte, une barre](images/infobar-compact.jpg)<br>Compacte, une barre |
| ![Avec affiche et texte](images/infobar-poster.jpg)<br>Avec affiche et texte | ![Arrière-plan, horloge à gauche](images/infobar-backdrop-clock-left.jpg)<br>Arrière-plan, horloge à gauche |
| ![Carte d'angle](images/infobar-corner-card.jpg)<br>Carte d'angle | |

Les numéros 1 et 3 avec l'arrière-plan activé :

| | |
|---|---|
| ![Standard avec arrière-plan](images/infobar-backdrop.jpg)<br>Standard avec arrière-plan | ![Compacte avec arrière-plan](images/infobar-backdrop-compact.jpg)<br>Compacte avec arrière-plan |

### Deuxième infobar

Un deuxième appui sur OK et la barre laisse la place au texte : à gauche le sujet du programme en cours, à droite celui du suivant.

![Deuxième infobar](images/second-infobar.jpg)

Nouveau dans la 2.1, à choisir dans les réglages de Lumen : deux vues de plus. La vue haute montre le logo du programme sur son arrière-plan, des étiquettes avec l'âge conseillé, l'année, le pays, le genre, la note et la durée, les minutes restantes en anneau, les trois programmes suivants et les services où il est disponible en streaming. La page affiche est une colonne au bord droit et laisse libres deux tiers de l'image. Le logo, les étiquettes et les services de streaming viennent de TMDB et demandent ta clé TMDB.

| | |
|---|---|
| ![Haute, avec arrière-plan et guide](images/second-infobar-tall.jpg)<br>Haute, avec arrière-plan et guide | ![Page affiche au bord droit](images/second-infobar-poster-page.jpg)<br>Page affiche au bord droit |

### Liste des chaînes

![Liste des chaînes](images/channellist-numbered.jpg)

1. Chaînes avec logo, programme en cours, temps restant et progression
2. Touches de couleur pour toutes les chaînes, listes de réception, fournisseurs et favoris
3. Affiche, horaire et description du programme sélectionné
4. La suite et le programme de 20:15
5. Données de réception de la chaîne
6. VPN et adresse réseau

La partie droite suit la sélection. En parcourant la liste, l’affiche, la description et le programme du soir changent, sans changer de chaîne.

**Choisir la vue.** Dans les réglages de la liste des chaînes d’OpenATV, « Channel Selection Screen » propose ces vues. La première est activée à l’installation :

| Réglage | Ce que vous voyez |
|---|---|
| List and event details | Chaînes en cartes avec grande affiche, données de réception et réseau, comme ci-dessus |
| List and live TV | En haut à droite la chaîne en cours en direct, en dessous une petite affiche, la description, les émissions suivantes et le programme de 20:15 |
| Legacy mode | La liste classique d’OpenATV avec un nombre de lignes réglable |

« Full screen » affiche la même chose que la première vue. Dans la vue avec TV en direct, l’image reste sur la chaîne en cours pendant le défilement, le texte en dessous concerne la chaîne sélectionnée.

![Liste des chaînes avec TV en direct](images/channellist-live-tv.jpg)

### EPG

L’EPG d’une chaîne montre une image de scène au-dessus de la description. Les détails ajoutent l’affiche et des badges comme HD ou 5.1. Gauche et droite mènent au programme précédent et au suivant.

| | |
|---|---|
| ![EPG d’une chaîne](images/epg.jpg)<br>EPG d’une chaîne | ![Détails de l’émission](images/programme-details.jpg)<br>Détails de l’émission |
| ![EPG graphique](images/epg-graphical.jpg)<br>EPG graphique | ![Plusieurs chaînes](images/epg-multi.jpg)<br>Plusieurs chaînes |

### Programmes sans image

Si aucune image n’est trouvée, le récepteur dessine une carte avec le titre. La couleur dépend du type de programme, par exemple bleu pour les infos et vert pour le sport. Chaque titre a son propre paysage.

![Programmes sans image](images/title-card.jpg)

### Vues avec image de fond

Nouveau dans la 1.5, à choisir dans les réglages de Lumen : l'image de l'émission se trouve derrière le texte. La quatrième image montre la barre d'infos compacte.

| | |
|---|---|
| ![Seconde barre d'infos](images/second-infobar-backdrop.jpg)<br>Seconde barre d'infos | ![Détails de l'émission](images/programme-details-backdrop.jpg)<br>Détails de l'émission |
| ![EPG d'une chaîne](images/epg-backdrop.jpg)<br>EPG d'une chaîne | ![Barre d'infos compacte](images/infobar-compact.jpg)<br>Barre d'infos compacte |

### Menus

Le menu principal affiche la météo du jour et des trois jours suivants, et à côté l’émission en cours avec son affiche. Réglages, programmations, menus contextuels et menu rapide de la touche bleue ont le même aspect : on ne retombe jamais dans l’ancien gris.

| | |
|---|---|
| ![Menu principal](images/menu.jpg)<br>Menu principal | ![Réglages](images/settings.jpg)<br>Réglages |
| ![Menu rapide](images/quick-menu.jpg)<br>Menu rapide | ![Programmations](images/timers.jpg)<br>Programmations |

### Extensions

Les extensions sont présentées en tuiles avec leur logo. Celles qui n’ont pas de style propre en reçoivent un, par exemple la ARD Mediathek.

| | |
|---|---|
| ![Extensions](images/extensions.jpg)<br>Extensions | ![ARD Mediathek](images/ard-mediathek.jpg)<br>ARD Mediathek |
| ![Enregistrements](images/recordings.jpg)<br>Enregistrements | ![Réglages Lumen](images/lumen-settings.jpg)<br>Réglages Lumen |

### Démarrage, redémarrage et arrêt

Le logo de démarrage est dans le skin et OpenATV le prend tout seul. Le logo de votre image reste intact et revient dès que vous utilisez un autre skin. La même image apparaît quand le récepteur redémarre ou s’éteint.

![Démarrage, redémarrage et arrêt](images/bootlogo.jpg)

## Installation

Connectez-vous au récepteur en SSH ou Telnet en tant que `root` et lancez :

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/install.sh | sh
```

Le script vérifie l’image et la résolution et installe les paquets manquants depuis le feed OpenATV (MetrixHD, `python3-pillow`, modules Python). Il construit ensuite le skin une fois à titre d’essai, l’installe et redémarre l’interface. Si une vérification échoue, votre skin actuel reste actif. MetrixHD doit seulement être installé, pas activé. Le redémarrage interrompt un enregistrement en cours.

### En IPK

La [page des versions](https://github.com/mrmad/lumen-skin/releases) contient aussi un fichier IPK. Copiez-le dans `/tmp` sur le récepteur et lancez :

```sh
opkg update && opkg install /tmp/enigma2-plugin-skins-lumen_2.3_all.ipk
```

L’IPK construit le skin, mais ne redémarre rien et ne change pas de skin. Choisissez ensuite Lumen dans la sélection des skins, puis mettez « Channel Selection Screen » sur « List and event details » et « Channel Selection List » sur « Picture list with remaining time ». Pour le supprimer, choisissez d’abord un autre skin, puis lancez `opkg remove enigma2-plugin-skins-lumen`.

## Réglages

Sous **Extensions › Lumen**, vous pouvez choisir :

| Réglage | Choix |
|---|---|
| Couleur | Ambre, Bleu, Menthe, Violet, Corail, Turquoise, Gris glacier, Rosé, Citron vert, Lucia, Jason ; Lucia et Jason ont une seconde couleur d’accent |
| Résolution | 2560x1440, comme dessiné · 1920x1080, réduit (2560x1440 seulement à partir d’OpenATV 8.1 et sur les récepteurs qui la proposent) |
| Verre | Léger · Moyen · Opaque (la part d’image visible à travers les barres) |
| Barre d'infos | 1 Standard · 2 Ajustable, avec barre SNR · 3 Compacte, une barre · 4 Avec affiche et texte · 5 Arrière-plan, horloge à gauche · 6 Carte d'angle |
| Éléments de la barre d'infos | Chaque barre ne propose que ce qu'elle possède. **Standard :** arrière-plan activé ou non, numéro de chaîne (sous le logo, dans la barre, désactivé), barre technique (au-dessus, en dessous, désactivée), météo, symboles image et son (symboles ou pastilles), note et âge. **Compacte :** arrière-plan, numéro de chaîne. **Ajustable :** numéro de chaîne (carte, grand avec trait, désactivé) et son coin, place du logo, horloge (dans la barre ou dans une carte au-dessus), données techniques (colonnes ou une ligne), images (aucune, arrière-plan, affiche à la place du logo, les deux), carte de l'émission suivante, météo, symboles, note et âge |
| Progression dans la barre | Barre fine · Zone teintée · Zone et barre |
| Seconde barre d'infos | Standard · Avec affiches · Avec image de fond · Haute, avec arrière-plan et guide · Page affiche au bord droit |
| Détails de l'émission | Standard · Texte seul · Avec image de fond |
| EPG d'une chaîne | Standard · Liste large sans image · Affiche portrait · Avec image de fond |
| Liste des chaînes | Standard · Sans affiche · Liste seule · Avec TV en direct |
| Dossier sélectionné | Liste seule · Avec ses chaînes (nom, nombre de chaînes et programme en cours des dix premières) |
| Stockage des affiches | Automatique (clé, carte ou SSD, jamais un disque dur) · Mémoire interne · Mémoire seulement · un lecteur au choix |
| Chercher les mises à jour | Oui / Non |
| Charger les images à l’avance | Désactivé · chaque jour à l'heure de ton choix (seulement avec un disque dur, un SSD ou une clé USB comme stockage des affiches) |
| Fréquence du chargement | Chaque jour · Tous les 3 jours · Une fois par semaine |
| Stockage des images (OK sur la ligne du stockage des affiches) | Bouquets à précharger · Supprimer les images inutilisées après 1 à 60 jours · Taille maximale 2, 5, 10 ou 20 Go · Supprimer toutes les images |
| Afficher Lumen dans le menu principal | Oui / Non |

Chaque vue montre un aperçu à côté de la liste, et chaque ligne une phrase qui l'explique. Le vert enregistre. Le skin est alors reconstruit sur le récepteur, ce qui prend environ une minute, puis l’interface redémarre. Chaque construction part des fichiers d’origine du skin : on peut toujours revenir à Standard et Amber. Les choix sont conservés dans `/etc/enigma2/lumen.json` et survivent aux mises à jour. La recoloration des images nécessite `python3-pillow` ; sans lui, seuls les textes et les lignes changent de couleur.

Le jaune cherche une nouvelle version. Le bleu ouvre **Plus** : Ce soir à 20h15, l'assistant de configuration, le chargement immédiat des images, le lieu de la météo, les clés TMDB, TheTVDB et fanart.tv, une nouvelle recherche des affiches introuvables, ainsi que la sauvegarde et le chargement de tes réglages.

Le bleu ouvre aussi **Ce soir à 20h15** : les émissions de 20h15 de vos premiers favoris TV sous forme de mur d’affiches ; le jaune passe à ce qui est diffusé maintenant, OK change de chaîne. On le trouve aussi dans la liste des plugins et dans le menu de la touche Info.

![Ce soir à 20h15](images/tonight.jpg)

Pour une émission qui n’a pas encore commencé, OK propose trois choses : passer tout de suite sur la chaîne, recevoir un rappel au début ou l’enregistrer. Les trois émissions les mieux notées de la soirée portent une marque, et le bouton bleu place les mieux notées en premier.

**Assistant de configuration.** Après une première installation avec la commande d’installation, il s’ouvre une seule fois : résolution, style, couleur, lieu de la météo, clés pour les affiches, puis une seule reconstruction. Un style règle toutes les vues ensemble ; en réglant toi-même, tu les parcours une par une. Une étiquette au-dessus de l'aperçu dit si la vue montre une affiche, un fond ou aucune image de l'émission. Le lieu et les clés sont facultatifs. Ensuite, il se trouve sous le bouton bleu dans les réglages.

![Assistant de configuration](images/assistant.jpg)

| | |
|---|---|
| ![Choix de la couleur](images/assistant-colour.jpg)<br>Choix de la couleur | ![Choix de la barre d'infos](images/assistant-infobar.jpg)<br>Choix de la barre d'infos |

![Les couleurs](images/colours.jpg)

Chaque couleur en plein écran :

| | |
|---|---|
| ![Ambre](images/colour-amber.jpg)<br>Ambre | ![Bleu](images/colour-blue.jpg)<br>Bleu |
| ![Menthe](images/colour-mint.jpg)<br>Menthe | ![Violet](images/colour-violet.jpg)<br>Violet |
| ![Corail](images/colour-coral.jpg)<br>Corail | ![Turquoise](images/colour-turquoise.jpg)<br>Turquoise |
| ![Gris glacier](images/colour-ice.jpg)<br>Gris glacier | ![Rosé](images/colour-rose.jpg)<br>Rosé |
| ![Citron vert](images/colour-lime.jpg)<br>Citron vert | ![Lucia](images/colour-lucia.jpg)<br>Lucia |
| ![Jason](images/colour-jason.jpg)<br>Jason |  |

Sans réglage : la liste des enregistrements affiche image de scène, affiche et détails, l’EPG graphique a une affiche près de la description, la radio affiche une grande horloge avec la météo et la station, et l’infobar indique la température du récepteur s’il a un capteur. Sous le nom de la chaîne figure la position du satellite, ou IPTV pour un flux.

## Mise à jour

Relancez la même commande, ou utilisez Extensions › Lumen › bleu › « Chercher une mise à jour ». Avec « Chercher les mises à jour » activé, Lumen interroge GitHub une fois après chaque démarrage de l’interface et signale une seule fois chaque nouvelle version.

## Désinstallation

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/uninstall.sh | sh
```

Le skin utilisé auparavant redevient actif.

## Affiches et images de scène

La clé TMDB peut aussi être saisie sous Extensions › Lumen › jaune.

Sans réglage, les images viennent de TVmaze (séries seulement). Avec une clé TMDB gratuite, il y a aussi les films et plus de résultats. Écrivez la clé ou le jeton de lecture dans un fichier :

```sh
echo 'TMDB_KEY' > /etc/enigma2/lumen_tmdb.txt && chmod 600 /etc/enigma2/lumen_tmdb.txt
```

Les clés sont de petits fichiers texte dans le dossier des réglages du récepteur, pas dans celui de Lumen. Chaque fichier ne contient que la clé, on peut donc aussi le copier par FTP dans les deux sens :

| Clé | Fichier |
|---|---|
| TMDB | `/etc/enigma2/lumen_tmdb.txt` |
| TheTVDB (facultative) | `/etc/enigma2/lumen_tvdb.txt` |
| fanart.tv (facultative) | `/etc/enigma2/lumen_fanart.txt` |

Sous Windows, enregistrez le fichier en UTF-8 sans BOM.

Nouveau dans la 2.1 : une clé personnelle de fanart.tv, à saisir dans Extensions › Lumen › Plus, apporte de meilleures images pour les titres trouvés par TMDB : des arrière-plans sans texte, des affiches dans ta langue et le logo du programme. Elle est facultative.

Depuis la 1.5, deux sources s'ajoutent. Les chaînes elles-mêmes et les guides nationaux fournissent des images pour les magazines, journaux télévisés et divertissements, sans clé : fernsehserien.de (Allemagne, Autriche, Suisse), SRF, RTS et RSI, RaiPlay et Mediaset Infinity, BBC, RTVE. Une clé personnelle de thetvdb.com est facultative : elle se saisit sous Extensions › Lumen › Plus ou de la même façon dans `/etc/enigma2/lumen_tvdb.txt`. Seul le titre exact compte, et une image portant le logo d'une émission n'est jamais recadrée.

Seuls des titres d’émissions sont transmis, jamais la chaîne. Si tu restes environ une seconde sur une chaîne de la liste, les images de sept chaînes voisines au maximum sont aussi chargées, et les titres de leurs émissions en cours sont donc transmis également. Si un disque dur ou une clé USB avec au moins 1 Go libre est branché, les images trouvées y sont enregistrées dans le dossier `lumen-skin` (10 Go au maximum et jamais plus de la moitié du disque ; les images inutilisées partent après 1 jour, avec le chargement à l'avance après son intervalle plus un jour ; les deux se règlent) et survivent au redémarrage. Le même dossier garde les résultats de recherche : 30 jours pour les images trouvées, 3 jours pour les recherches sans résultat. Sans support, elles restent seulement en mémoire. Pendant la recherche, une image provisoire s’affiche. Pour les chaînes publiques allemandes (Das Erste, les régionales, arte, 3sat, KiKA, phoenix, ZDFneo, ZDFinfo), les images viennent du guide des programmes de l’ARD, chargé une fois par jour. `python3-pillow` est nécessaire.

## Météo, VPN et réception

- Météo : choisissez le lieu dans l’assistant de configuration ou sous Bleu › Lieu météo. Sans lieu, Lumen utilise celui réglé dans OpenATV. Données et recherche du lieu : Open-Meteo.
- VPN et adresse : avec un tunnel sur le récepteur (`wg0`, `tun0`, etc.) la ligne est verte. Le fournisseur, le lieu et l’adresse publique sont demandés à ipinfo.io, en arrière-plan et au plus toutes les dix minutes. Le fournisseur apparaît ainsi même quand le VPN tourne sur le routeur. Si le service ne répond pas, l’adresse du réseau domestique est affichée.
- Les données de réception viennent de `/tmp/ecm.info` de votre softcam. Les identifiants de carte et de fournisseur ne sont pas affichés. Les formats OSCam et CCcam sont lus.

## Plugins dans ce style

| Thème | Écrans dédiés | Style commun | Inchangés (skin propre) |
|---|---|---|---|
| **EPG et programmations** | xtraEvent | AutoTimer<br>EPGImport<br>EPGRefresh<br>EPGSearch<br>IMDb | JediEPGXtream |
| **Vidéo et médias** | ARD Mediathek<br>Enhanced Movie Center<br>ServiceApp | CutListEditor<br>DVDPlayer<br>MediaPlayer<br>PicturePlayer | Rai Play<br>XStreamity |
| **Chaînes et réception** | AutoBouquetsMaker<br>OScam Info<br>PositionerSetup | Blindscan<br>CableScan<br>CommonInterfaceAssignment<br>Programmlisten-Updater<br>Satfinder<br>SocketMMI | BouquetMakerXtream<br>dmxcsa Monitor |
| **Logos des chaînes** | Chocholousek Picons<br>PiconManager<br>SetPicon | – | E2Piconizer |
| **Réseau et météo** | NetSpeedTest<br>WeatherPlugin<br>WireGuard VPN | OpenWebif | – |
| **Système** | CrashReporter<br>ScreenGrabber | Bootlogo<br>FileCommander<br>MPHelp<br>MyMetrixLite<br>RemoteControlCode<br>VideoEnhancement<br>VideoTune | – |

La liste correspond aux plugins du récepteur de test. Les autres plugins qui utilisent les écrans standard d’OpenATV prennent aussi ce style.

## Langues

Le skin suit la langue d’OpenATV : français, anglais, allemand, italien, espagnol, russe et arabe. Pour les autres langues, les textes du skin sont en anglais. Les textes des menus viennent d’OpenATV. Pour le cyrillique et l’arabe, une police de MetrixHD prend le relais, car Sora et Hanken Grotesk n’ont pas ces lettres. Enigma2 n’inverse pas la mise en page pour l’arabe.

## Dépannage

- **Pas d’image ni de menus après l’installation :** attendez deux minutes, puis lancez en SSH la commande de désinstallation.
- **Affichage abîmé après une mise à jour d’OpenATV :** relancez l’installation. Le skin est reconstruit à partir des fichiers MetrixHD actuels.
- **Liste de chaînes simple, sans cartes :** dans les réglages de la liste des chaînes d’OpenATV, mettez « Channel Selection Screen » sur « List and event details » et « Channel Selection List » sur « Picture list with remaining time ». Les cartes affichent toujours 9 chaînes par page. Pour avoir plus de lignes, choisissez « Legacy mode ». Le nombre de lignes y est réglable.
- **Pas d’informations sur les émissions :** le récepteur ne connaît que les données des transpondeurs déjà visités. Configurez EPGRefresh ou EPGImport.
- **Pas d’affiches :** vérifiez la connexion, `python3-pillow` et la clé TMDB. Les titres sans résultat ne sont pas recherchés de nouveau pendant 3 jours. Extensions › Lumen › bleu › « Rechercher les affiches manquantes » vide cette liste immédiatement.
- **Signaler un problème :** ouvrez une issue avec le modèle, la version de l’image, le nom du plugin et une capture. Retirez d’abord adresses et clés.

## Licence et remerciements

Pendant de nombreuses années, j’ai profité de ce que d’autres ont créé pour ces récepteurs. Lumen est une toute petite contribution en retour.

Fichiers propres : licence MIT, voir [LICENSE](../LICENSE). Polices : Sora et Hanken Grotesk, SIL Open Font License. Symboles des menus : Solar Icon Set de 480 Design, CC BY 4.0. Ce dépôt ne contient aucun fichier MetrixHD. Ils sont lus et convertis sur votre récepteur. MetrixHD est de iMaxxx et de l’openATV Team, détails dans [NOTICE.md](../NOTICE.md). Aucun lien avec OpenATV, Vu+ ou les auteurs des plugins. L’écran CPU Control suit une mise en page proposée par dniestre dans le fil du forum. La carte de l'émission suivante et la ligne des données de réception de la barre ajustable suivent une idée du skin Obsidian FHD / Flare de dali44g.

**Picture sources.** Metadata provided by [TheTVDB](https://thetvdb.com). Please consider adding missing information or subscribing. This product uses the [TMDB](https://www.themoviedb.org) API but is not endorsed or certified by TMDB. Series data by [TVmaze](https://www.tvmaze.com). Pictures of the channels' own shows come from the broadcasters' media libraries and from [fernsehserien.de](https://www.fernsehserien.de). All pictures belong to their owners; Lumen stores them only on your receiver.

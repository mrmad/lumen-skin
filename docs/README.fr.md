# Lumen Skin

[English](../README.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Español](README.es.md) · **Français** · [Русский](README.ru.md) · [العربية](README.ar.md)

Dans beaucoup de skins, la liste des chaînes est un tableau de mauvaise humeur. Dans Lumen, vous voyez les logos, le temps restant et l’affiche, et le programme de la soirée est juste à côté. Un skin chaud et sombre pour récepteurs OpenATV en 2560x1440, construit petit à petit jusqu’à ce qu’il me plaise.

![Lumen](images/cover.jpg)

## Important

- Conçu uniquement pour **OpenATV 8.1** et **2560x1440**. Développé et testé sur un seul récepteur, un Vu+ Uno 4K SE.
- Non testé sur d’autres images. MetrixHD, sur lequel repose ce skin, ne peut être utilisé qu’avec OpenATV.
- Les résolutions inférieures (1280x720, 1920x1080) ne sont ni prises en charge ni testées. Il n’y aura pas de version pour elles.
- OpenATV 8.1 était encore en bêta pendant le développement. Sauvegardez d’abord vos réglages.

## Contenu

- Infobar avec logo de la chaîne, émission en cours et suivante, progression, météo, signal et données de réception. Deux appuis sur OK ouvrent la deuxième infobar avec les descriptions.
- Liste des chaînes en cartes : logo, émission, temps restant, affiche et programme de 20:15.
- Au choix, une liste des chaînes avec TV en direct, à sélectionner dans OpenATV même.
- EPG avec images de scène et affiches. À défaut, le récepteur dessine sa propre carte de titre.
- Menu principal avec la météo du jour et des trois jours suivants.
- Tous les menus OpenATV et de nombreux plugins dans le même style.
- Icônes et touches de couleur propres, un logo de démarrage et la même image au redémarrage et à l’arrêt.
- Pas de menu de réglages, parce que sinon quelque chose casse sans arrêt. On change un détail et, trois menus plus loin, un autre est abîmé. Mille options ne rendent pas un skin meilleur, seulement plus chargé.

## Écrans

Toutes les captures viennent directement de mon Vu+ Uno 4K SE. Seules les données VPN sont masquées.

### Infobar

![Infobar](images/infobar-numbered.jpg)

1. Logo, numéro et nom de la chaîne
2. Programme en cours avec début, fin, temps restant et progression
3. Programme suivant
4. Réception : en clair ou crypté, résolution, son
5. VPN et adresse réseau
6. Heure, date, météo, tuners A à H et niveau du signal

### Deuxième infobar

Un deuxième appui sur OK et la barre laisse la place au texte : à gauche le sujet du programme en cours, à droite celui du suivant.

![Deuxième infobar](images/second-infobar.jpg)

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

*Liste classique, ici avec MiniTV activé:*

![Liste classique, ici avec MiniTV activé](images/channellist-classic.jpg)

### EPG

L’EPG d’une chaîne montre une image de scène au-dessus de la description. Les détails ajoutent l’affiche et des badges comme HD ou 5.1. Gauche et droite mènent au programme précédent et au suivant.

| | |
|---|---|
| ![EPG d’une chaîne](images/epg.jpg)<br>EPG d’une chaîne | ![Détails de l’émission](images/programme-details.jpg)<br>Détails de l’émission |

### Programmes sans image

Si aucune image n’est trouvée, le récepteur dessine une carte avec le titre. La couleur dépend du type de programme, par exemple bleu pour les infos et vert pour le sport. Chaque titre a son propre paysage.

![Programmes sans image](images/title-card.jpg)

### Menus

Le menu principal affiche la météo du jour et des trois jours suivants. Les réglages, les programmations et le menu rapide de la touche bleue ont le même aspect, vous ne retombez donc jamais sur l’ancien gris.

| | |
|---|---|
| ![Menu principal](images/menu.jpg)<br>Menu principal | ![Réglages](images/settings.jpg)<br>Réglages |
| ![Menu rapide](images/quick-menu.jpg)<br>Menu rapide | ![Programmations](images/timers.jpg)<br>Programmations |

### Extensions

Les extensions sont présentées en tuiles avec leur logo. Celles qui n’ont pas de style propre en reçoivent un, par exemple la ARD Mediathek.

| | |
|---|---|
| ![Extensions](images/extensions.jpg)<br>Extensions | ![ARD Mediathek](images/ard-mediathek.jpg)<br>ARD Mediathek |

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
opkg update && opkg install /tmp/enigma2-plugin-skins-lumen_1.2_all.ipk
```

L’IPK construit le skin, mais ne redémarre rien et ne change pas de skin. Choisissez ensuite Lumen dans la sélection des skins, puis mettez « Channel Selection Screen » sur « List and event details » et « Channel Selection List » sur « Picture list with remaining time ». Pour le supprimer, choisissez d’abord un autre skin, puis lancez `opkg remove enigma2-plugin-skins-lumen`.

## Mise à jour

Relancez la même commande.

## Désinstallation

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/uninstall.sh | sh
```

Le skin utilisé auparavant redevient actif.

## Affiches et images de scène

Sans réglage, les images viennent de TVmaze (séries seulement). Avec une clé TMDB gratuite, il y a aussi les films et plus de résultats. Écrivez la clé ou le jeton de lecture dans un fichier :

```sh
echo 'TMDB_KEY' > /etc/enigma2/lumen_tmdb.txt && chmod 600 /etc/enigma2/lumen_tmdb.txt
```

Seuls des titres d’émissions sont transmis, jamais la chaîne. Si tu restes environ une seconde sur une chaîne de la liste, les images de sept chaînes voisines au maximum sont aussi chargées, et les titres de leurs émissions en cours sont donc transmis également. Si un disque dur ou une clé USB avec au moins 1 Go libre est branché, les images trouvées y sont enregistrées dans le dossier `lumen-skin` (500 Mo au maximum, pendant 60 jours) et survivent au redémarrage. Le même dossier garde les résultats de recherche : 30 jours pour les images trouvées, 3 jours pour les recherches sans résultat. Sans support, elles restent seulement en mémoire. Pendant la recherche, une image provisoire s’affiche. Pour les chaînes publiques allemandes (Das Erste, les régionales, arte, 3sat, KiKA, phoenix, ZDFneo, ZDFinfo), les images viennent du guide des programmes de l’ARD, chargé une fois par jour. `python3-pillow` est nécessaire.

## Météo, VPN et réception

- La météo utilise le lieu réglé dans OpenATV. Données : Open-Meteo.
- VPN affiche le tunnel actif (`wg0`, `tun0`, etc.). L’adresse à côté est celle du réseau domestique. Aucun service extérieur n’est interrogé.
- Les données de réception viennent de `/tmp/ecm.info` de votre softcam. Les identifiants de carte et de fournisseur ne sont pas affichés.

## Plugins dans ce style

| Thème | Écrans dédiés | Style commun | Inchangés (skin propre) |
|---|---|---|---|
| **EPG et programmations** | xtraEvent | AutoTimer<br>EPGImport<br>EPGRefresh<br>EPGSearch<br>IMDb | JediEPGXtream |
| **Vidéo et médias** | ARD Mediathek<br>Enhanced Movie Center<br>ServiceApp | CutListEditor<br>DVDPlayer<br>MediaPlayer<br>PicturePlayer | Rai Play<br>XStreamity |
| **Chaînes et réception** | AutoBouquetsMaker<br>PositionerSetup | Blindscan<br>CableScan<br>CommonInterfaceAssignment<br>Programmlisten-Updater<br>Satfinder<br>SocketMMI | BouquetMakerXtream<br>dmxcsa Monitor |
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
- **Pas d’affiches :** vérifiez la connexion, `python3-pillow` et la clé TMDB.
- **Signaler un problème :** ouvrez une issue avec le modèle, la version de l’image, le nom du plugin et une capture. Retirez d’abord adresses et clés.

## Licence et remerciements

Pendant de nombreuses années, j’ai profité de ce que d’autres ont créé pour ces récepteurs. Lumen est une toute petite contribution en retour.

Fichiers propres : licence MIT, voir [LICENSE](../LICENSE). Polices : Sora et Hanken Grotesk, SIL Open Font License. Ce dépôt ne contient aucun fichier MetrixHD. Ils sont lus et convertis sur votre récepteur. MetrixHD est de iMaxxx et de l’openATV Team, détails dans [NOTICE.md](../NOTICE.md). Aucun lien avec OpenATV, Vu+ ou les auteurs des plugins.

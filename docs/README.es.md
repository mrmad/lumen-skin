# Lumen Skin

[English](../README.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · **Español** · [Français](README.fr.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

En muchos skins la lista de canales es una tabla de mal humor. En Lumen ves logos, tiempo restante y el póster del programa, y al lado lo que hay esta noche. Un skin cálido y oscuro para receptores OpenATV en 2560x1440, hecho poco a poco hasta que me gustó.

![Lumen](images/cover.jpg)

## Importante

- Hecho solo para **OpenATV 8.1** y **2560x1440**. Desarrollado y probado en un único receptor, un Vu+ Uno 4K SE.
- No probado en otras imágenes. MetrixHD, en el que se basa este skin, solo puede usarse con OpenATV.
- Las resoluciones inferiores (1280x720, 1920x1080) no son compatibles ni se han probado. No habrá una versión para ellas.
- Durante el desarrollo OpenATV 8.1 aún era beta. Haz antes una copia de tus ajustes.

## Qué incluye

- Infobar con logo del canal, programa actual y siguiente, progreso, tiempo, señal y datos de recepción. Pulsa OK dos veces para la segunda infobar con descripciones.
- Lista de canales en tarjetas: logo, programa, tiempo restante, póster y lo que empieza a las 20:15.
- Si quieres, una lista de canales con TV en directo, que se elige en el propio OpenATV.
- EPG con imágenes de escena y pósteres. Si no hay ninguna, el receptor dibuja su propia tarjeta con el título.
- Menú principal con el tiempo de hoy y de los tres días siguientes.
- Todos los menús de OpenATV y muchos plugins con el mismo aspecto.
- Iconos y botones de color propios, un logo de arranque y la misma imagen al reiniciar y al apagar.
- Sin menú de ajustes, porque si no siempre se rompe algo. Cambias una cosa y tres menús más allá se estropea otra. Mil opciones no hacen mejor un skin, solo más lleno.

## Pantallas

Todas las capturas salen directamente de mi Vu+ Uno 4K SE. Solo los datos VPN están tapados.

### Infobar

![Infobar](images/infobar-numbered.jpg)

1. Logo, número y nombre del canal
2. Programa actual con inicio, fin, tiempo restante y progreso
3. Programa siguiente
4. Recepción: en abierto o codificado, resolución, sonido
5. VPN y dirección de red
6. Hora, fecha, tiempo, sintonizadores A a H e intensidad de la señal

### Segunda infobar

Al pulsar OK por segunda vez, la barra deja sitio al texto: a la izquierda, de qué trata el programa actual; a la derecha, el siguiente.

![Segunda infobar](images/second-infobar.jpg)

### Lista de canales

![Lista de canales](images/channellist-numbered.jpg)

1. Canales con logo, programa actual, tiempo restante y progreso
2. Botones de color para todos los canales, listas de recepción, proveedores y favoritos
3. Póster, hora y descripción del programa seleccionado
4. Lo que viene después y lo que hay a las 20:15
5. Datos de recepción del canal
6. VPN y dirección de red

El lado derecho sigue la selección. Al recorrer la lista cambian el póster, la descripción y el programa de la noche, sin cambiar de canal.

**Elegir la vista.** En los ajustes de la lista de canales de OpenATV, «Channel Selection Screen» ofrece estas vistas. La primera se activa durante la instalación:

| Ajuste | Qué ves |
|---|---|
| List and event details | Canales en tarjetas con póster grande, datos de recepción y red, como arriba |
| List and live TV | Arriba a la derecha el canal en directo, debajo un póster pequeño, la descripción, los programas siguientes y el de las 20:15 |
| Legacy mode | La lista clásica de OpenATV con número de filas ajustable |

«Full screen» muestra lo mismo que la primera vista. En la vista con TV en directo la imagen se queda en el canal activo mientras te desplazas, el texto de abajo corresponde al seleccionado.

![Lista de canales con TV en directo](images/channellist-live-tv.jpg)

*Lista clásica, aquí con MiniTV activado:*

![Lista clásica, aquí con MiniTV activado](images/channellist-classic.jpg)

### EPG

La EPG de un canal muestra una imagen de escena sobre la descripción. Los detalles añaden el póster y distintivos como HD o 5.1. Con izquierda y derecha se pasa al programa anterior y al siguiente.

| | |
|---|---|
| ![EPG de un canal](images/epg.jpg)<br>EPG de un canal | ![Detalles del programa](images/programme-details.jpg)<br>Detalles del programa |

### Programas sin imagen

Si no se encuentra ninguna imagen, el receptor dibuja una tarjeta con el título. El color depende del tipo de programa, por ejemplo azul para noticias y verde para deportes. Cada título tiene su propio paisaje.

![Programas sin imagen](images/title-card.jpg)

### Menús

El menú principal muestra el tiempo de hoy y de los tres días siguientes. Los ajustes, los temporizadores y el menú rápido del botón azul tienen el mismo aspecto, así que nunca vuelves al gris de antes.

| | |
|---|---|
| ![Menú principal](images/menu.jpg)<br>Menú principal | ![Ajustes](images/settings.jpg)<br>Ajustes |
| ![Menú rápido](images/quick-menu.jpg)<br>Menú rápido | ![Temporizadores](images/timers.jpg)<br>Temporizadores |

### Extensiones

Las extensiones aparecen como mosaicos con su logo. Las que no traen un aspecto propio reciben uno, por ejemplo la ARD Mediathek.

| | |
|---|---|
| ![Extensiones](images/extensions.jpg)<br>Extensiones | ![ARD Mediathek](images/ard-mediathek.jpg)<br>ARD Mediathek |

### Arranque, reinicio y apagado

El logo de arranque va en el skin y OpenATV lo toma solo. El logo de tu imagen no se toca y vuelve en cuanto uses otro skin. La misma imagen aparece cuando el receptor se reinicia o se apaga.

![Arranque, reinicio y apagado](images/bootlogo.jpg)

## Instalación

Entra en el receptor por SSH o Telnet como `root` y ejecuta:

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/install.sh | sh
```

El script comprueba la imagen y la resolución e instala los paquetes que faltan desde el feed de OpenATV (MetrixHD, `python3-pillow`, módulos de Python). Después construye el skin una vez como prueba, lo instala y reinicia la interfaz. Si falla una comprobación, sigue activo el skin actual. MetrixHD solo tiene que estar instalado, no activado. El reinicio interrumpe una grabación en curso.

### Como IPK

En la [página de versiones](https://github.com/mrmad/lumen-skin/releases) hay también un archivo IPK. Cópialo en `/tmp` en el receptor y ejecuta:

```sh
opkg update && opkg install /tmp/enigma2-plugin-skins-lumen_1.2_all.ipk
```

El IPK construye el skin, pero no reinicia nada ni cambia de skin. Después elige Lumen en la selección de skins y pon «Channel Selection Screen» en «List and event details» y «Channel Selection List» en «Picture list with remaining time». Para quitarlo, elige antes otro skin y ejecuta `opkg remove enigma2-plugin-skins-lumen`.

## Actualizar

Ejecuta otra vez el mismo comando.

## Desinstalar

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/uninstall.sh | sh
```

Vuelve a activarse el skin que usabas antes.

## Pósteres e imágenes de escena

Sin configurar nada, las imágenes vienen de TVmaze (solo series). Con una clave gratuita de TMDB hay también películas y más resultados. Escribe la clave o el token de lectura en un archivo:

```sh
echo 'TMDB_KEY' > /etc/enigma2/lumen_tmdb.txt && chmod 600 /etc/enigma2/lumen_tmdb.txt
```

Solo se envían títulos de programas, nunca el canal. Si te quedas cerca de un segundo en un canal de la lista, se cargan también las imágenes de hasta siete canales cercanos, así que también se envían los títulos de sus programas actuales. Si hay un disco duro o una memoria USB con al menos 1 GB libre, las imágenes encontradas se guardan allí en la carpeta `lumen-skin` (500 MB como máximo, durante 60 días) y se conservan al reiniciar. En la misma carpeta se guardan los resultados de la búsqueda: 30 días los aciertos y 3 días las búsquedas sin resultado. Sin una unidad solo quedan en memoria. Durante la búsqueda se ve una imagen provisional. Para los canales públicos alemanes (Das Erste, los regionales, arte, 3sat, KiKA, phoenix, ZDFneo, ZDFinfo) las imágenes vienen de la guía de programas de ARD, que se carga una vez al día. Hace falta `python3-pillow`.

## Tiempo, VPN y recepción

- El tiempo usa la localidad configurada en OpenATV. Datos: Open-Meteo.
- VPN muestra el túnel activo (`wg0`, `tun0`, etc.). La dirección de al lado es la de tu red doméstica. No se consulta ningún servicio externo.
- Los datos de recepción vienen de `/tmp/ecm.info` de tu softcam. No se muestran los identificadores de tarjeta ni de proveedor.

## Plugins con este aspecto

| Tema | Pantallas propias | Aspecto común | Sin cambios (skin propio) |
|---|---|---|---|
| **EPG y temporizadores** | xtraEvent | AutoTimer<br>EPGImport<br>EPGRefresh<br>EPGSearch<br>IMDb | JediEPGXtream |
| **Vídeo y multimedia** | ARD Mediathek<br>Enhanced Movie Center<br>ServiceApp | CutListEditor<br>DVDPlayer<br>MediaPlayer<br>PicturePlayer | Rai Play<br>XStreamity |
| **Canales y recepción** | AutoBouquetsMaker<br>PositionerSetup | Blindscan<br>CableScan<br>CommonInterfaceAssignment<br>Programmlisten-Updater<br>Satfinder<br>SocketMMI | BouquetMakerXtream<br>dmxcsa Monitor |
| **Logos de canales** | Chocholousek Picons<br>PiconManager<br>SetPicon | – | E2Piconizer |
| **Red y tiempo** | NetSpeedTest<br>WeatherPlugin<br>WireGuard VPN | OpenWebif | – |
| **Sistema** | CrashReporter<br>ScreenGrabber | Bootlogo<br>FileCommander<br>MPHelp<br>MyMetrixLite<br>RemoteControlCode<br>VideoEnhancement<br>VideoTune | – |

La lista corresponde a los plugins del receptor de prueba. Otros plugins que usan pantallas estándar de OpenATV también reciben este aspecto.

## Idiomas

El skin sigue el idioma de OpenATV: español, inglés, alemán, italiano, francés, ruso y árabe. Con otros idiomas los textos del skin aparecen en inglés. Los textos de los menús son de OpenATV. Para cirílico y árabe se usa una fuente de MetrixHD, porque Sora y Hanken Grotesk no tienen esas letras. Enigma2 no invierte el diseño para el árabe.

## Solución de problemas

- **Sin imagen o menús tras instalar:** espera dos minutos y ejecuta por SSH el comando de desinstalación.
- **Aspecto roto tras actualizar OpenATV:** repite la instalación. El skin se reconstruye con los archivos actuales de MetrixHD.
- **Lista de canales sencilla, sin tarjetas:** en los ajustes de la lista de canales de OpenATV, pon «Channel Selection Screen» en «List and event details» y «Channel Selection List» en «Picture list with remaining time». Las tarjetas muestran siempre 9 canales por página. Si quieres más filas, elige «Legacy mode». Ahí puedes ajustar el número de filas.
- **Sin información de programas:** el receptor solo conoce los datos de los transpondedores que ya ha visitado. Configura EPGRefresh o EPGImport.
- **Sin pósteres:** comprueba la conexión, `python3-pillow` y la clave de TMDB.
- **Informar de un problema:** abre una issue con modelo, versión de la imagen, nombre del plugin y una captura. Quita antes direcciones y claves.

## Licencia y créditos

Durante muchos años me he beneficiado de lo que otros han creado para estos receptores. Lumen es una pequeñísima contribución a cambio.

Archivos propios: licencia MIT, ver [LICENSE](../LICENSE). Fuentes: Sora y Hanken Grotesk, SIL Open Font License. Este repositorio no contiene archivos de MetrixHD. Se leen y convierten en tu receptor. MetrixHD es de iMaxxx y del openATV Team, detalles en [NOTICE.md](../NOTICE.md). Sin relación con OpenATV, Vu+ ni los autores de los plugins.

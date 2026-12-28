# Lumen Skin for OpenATV (WQHD-FHD)

[English](../README.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · **Español** · [Français](README.fr.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

En muchos skins la lista de canales es una tabla de mal humor. En Lumen ves logos, tiempo restante y el póster del programa, y al lado lo que hay esta noche. Un skin cálido y oscuro para receptores OpenATV en 2560x1440 o 1920x1080, hecho poco a poco hasta que me gustó.

![Lumen](images/cover.jpg)

## Importante

- Hecho para **OpenATV 8.1** en **2560x1440**. Desde la 2.0 Lumen funciona también en **1920x1080**, y con ello en OpenATV 8.0 y en receptores que no ofrecen skins en 2560x1440. El instalador elige lo que el receptor puede mostrar. Desarrollado en un Vu+ Uno 4K SE y, desde la 1.5, probado también en una Dreambox One. Los informes de otros receptores están en [Receptores confirmados](#receptores-confirmados).
- No probado en otras imágenes. MetrixHD, en el que se basa este skin, solo puede usarse con OpenATV.
- 1920x1080 está probado en un Vu+ Uno 4K SE con OpenATV 8.0; un usuario informa de que funciona en un Zgemma H9 Twin SE. 1280x720 no es compatible.
- Durante el desarrollo OpenATV 8.1 aún era beta. Haz antes una copia de tus ajustes.

## Receptores confirmados

Receptores en los que está confirmado que Lumen funciona. Todo lo demás no está probado, pero tampoco descartado.

| Receptor | Imagen | Lumen | Confirmado por |
|---|---|---|---|
| Vu+ Uno 4K SE | OpenATV 8.1 (beta) | 2.3 | mi propio receptor, en uso diario |
| Vu+ Uno 4K SE | OpenATV 8.0 | 2.0, 1920x1080 | mi propio receptor, segunda imagen |
| Octagon SF8008 | OpenATV 8.1 | 1.1 | informe de un usuario en el hilo del foro |
| Vu+ Zero 4K | OpenATV 8.1 | 1.1 | informe de un usuario en el hilo del foro |
| Dreambox One | OpenATV 8.1.0 beta, compilación del 18 de diciembre de 2026 | 1.2 | informe de un usuario en el hilo del foro |
| Dreambox Two | OpenATV 8.1 | 1.3 | informe de un usuario en el hilo del foro |
| GigaBlue UHD Quad 4K Pro | OpenATV 8.1 | 1.4 | informe de un usuario en el hilo del foro |
| Zgemma H9 Twin SE | OpenATV 8.1 | 1920x1080 | informe de un usuario en el hilo del foro |

¿Te funciona en otro receptor? Escribe el receptor, la compilación de la imagen y la versión de Lumen en el [hilo del foro](https://www.linuxsat-support.com/thread/164515-lumen-skin-for-openatv-wqhd-fhd/) y lo añado.

## Qué incluye

- Infobar con logo del canal, programa actual y siguiente, progreso, tiempo, señal y datos de recepción. Pulsa OK dos veces para la segunda infobar con descripciones.
- Lista de canales en tarjetas: logo, programa, tiempo restante, póster y lo que empieza a las 20:15.
- Si quieres, una lista de canales con TV en directo, que se elige en el propio OpenATV.
- EPG con imágenes de escena y pósteres. Si no hay ninguna, el receptor dibuja su propia tarjeta con el título.
- Menú principal con el tiempo de hoy y de los tres días siguientes, además del programa en emisión.
- Todos los menús de OpenATV y muchos plugins con el mismo aspecto.
- Iconos y botones de color propios, un logo de arranque y la misma imagen al reiniciar y al apagar.
- Vistas con imagen de fondo: la imagen del programa detrás de la segunda barra de info, de los detalles del programa y del EPG de un canal.
- Imágenes también para magacines, informativos y programas de entretenimiento que las bases de datos de cine no conocen, tomadas directamente de las cadenas de tu país.
- Si quieres, las imágenes de los próximos programas se cargan por adelantado y ya están ahí al desplazarte.
- Un pequeño menú de ajustes: once colores, intensidad del cristal, la resolución y algunas vistas. Pocas opciones, a propósito. Mil opciones no hacen mejor una skin, solo más llena.

## Novedades de la 2.3

- **Barra de info ajustable**, número 2 de la lista. Tú decides dónde está el reloj, si los datos técnicos van en columnas o en una línea y si se ve un fondo, un póster, ambos o ninguna imagen. El programa siguiente tiene su propia tarjeta y la señal es una barra fina con su valor en dB. La vista previa muestra exactamente lo que has elegido.
- **Número de canal** de esta barra: en una tarjeta o grande con una línea, en una de tres esquinas.
- **Barras de info con número**, igual en los ajustes y en el asistente. La barra estándar y la compacta tienen ahora un interruptor para el fondo.
- **Tarjetas**, un estilo nuevo en el asistente de configuración. Si lo ajustas todo tú mismo, allí hay una página para los elementos de la barra de info.
- **EPG redibujados:** el gráfico, el vertical y el de la barra de info. Los títulos largos del EPG con varios canales ya no se cortan.
- **Lumen en el menú principal**, si lo quieres ahí.
- **Ordenado:** muchos detalles donde el texto quedaba sobre una imagen o se cortaba, casi todos en 1920x1080.

La lista completa está en el [changelog](../CHANGELOG.md) (en inglés).

## Pantallas

Las capturas salen directamente de mi Vu+ Uno 4K SE. Solo los datos VPN están tapados. Las imágenes de la barra de info ajustable, del EPG gráfico, del EPG con varios canales, de los ajustes, del asistente y de las grabaciones vienen de un sistema de prueba.

### Infobar

![Infobar](images/infobar-numbered.jpg)

1. Logo y número del canal. Un canal sin logo muestra aquí su nombre. Un canal IPTV sin logo propio toma el del canal de satélite con el mismo nombre
2. Programa actual con inicio, fin y tiempo restante. El progreso es el área teñida del fondo (un ajuste; la otra opción es una barra fina)
3. Programa siguiente
4. Recepción: en abierto o codificado, resolución (HD, FHD, UHD), sonido
5. VPN y dirección de red
6. Hora, fecha, tiempo, sintonizadores A a H e intensidad de la señal (en IPTV: tasa de bits)

En los ajustes de Lumen hay seis barras de info, cada una con su número. La número 2 es nueva en la 2.3 y se puede ajustar. Estas son cuatro de sus combinaciones:

![Barra de info ajustable](images/infobar-adjustable.jpg)

![Elementos de la barra de info](images/infobar-elements.jpg)

| | |
|---|---|
| ![Estándar](images/infobar.jpg)<br>Estándar | ![Compacta, una barra](images/infobar-compact.jpg)<br>Compacta, una barra |
| ![Con póster y texto](images/infobar-poster.jpg)<br>Con póster y texto | ![Fondo, reloj a la izquierda](images/infobar-backdrop-clock-left.jpg)<br>Fondo, reloj a la izquierda |
| ![Tarjeta de esquina](images/infobar-corner-card.jpg)<br>Tarjeta de esquina | |

Los números 1 y 3 con el fondo activado:

| | |
|---|---|
| ![Estándar con fondo](images/infobar-backdrop.jpg)<br>Estándar con fondo | ![Compacta con fondo](images/infobar-backdrop-compact.jpg)<br>Compacta con fondo |

### Segunda infobar

Al pulsar OK por segunda vez, la barra deja sitio al texto: a la izquierda, de qué trata el programa actual; a la derecha, el siguiente.

![Segunda infobar](images/second-infobar.jpg)

Novedad de la 2.1, se elige en los ajustes de Lumen: dos vistas más. La alta muestra el logotipo del programa sobre su fondo, etiquetas con edad recomendada, año, país, género, nota y duración, los minutos restantes como anillo, los tres programas siguientes y los servicios donde se puede ver en streaming. La página de póster es una columna en el borde derecho y deja libres dos tercios de la imagen. El logotipo, las etiquetas y los servicios de streaming vienen de TMDB y necesitan tu clave de TMDB.

| | |
|---|---|
| ![Alta, con fondo y guía](images/second-infobar-tall.jpg)<br>Alta, con fondo y guía | ![Página de póster en el borde derecho](images/second-infobar-poster-page.jpg)<br>Página de póster en el borde derecho |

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

### EPG

La EPG de un canal muestra una imagen de escena sobre la descripción. Los detalles añaden el póster y distintivos como HD o 5.1. Con izquierda y derecha se pasa al programa anterior y al siguiente.

| | |
|---|---|
| ![EPG de un canal](images/epg.jpg)<br>EPG de un canal | ![Detalles del programa](images/programme-details.jpg)<br>Detalles del programa |
| ![EPG gráfico](images/epg-graphical.jpg)<br>EPG gráfico | ![Varios canales](images/epg-multi.jpg)<br>Varios canales |

### Programas sin imagen

Si no se encuentra ninguna imagen, el receptor dibuja una tarjeta con el título. El color depende del tipo de programa, por ejemplo azul para noticias y verde para deportes. Cada título tiene su propio paisaje.

![Programas sin imagen](images/title-card.jpg)

### Vistas con imagen de fondo

Novedad de la 1.5, se elige en los ajustes de Lumen: la imagen del programa queda detrás del texto. La cuarta imagen muestra la barra de info compacta.

| | |
|---|---|
| ![Segunda barra de info](images/second-infobar-backdrop.jpg)<br>Segunda barra de info | ![Detalles del programa](images/programme-details-backdrop.jpg)<br>Detalles del programa |
| ![EPG de un canal](images/epg-backdrop.jpg)<br>EPG de un canal | ![Barra de info compacta](images/infobar-compact.jpg)<br>Barra de info compacta |

### Menús

El menú principal muestra el tiempo de hoy y de los tres días siguientes, y al lado el programa en emisión con su póster. Ajustes, temporizadores, menús contextuales y el menú rápido del botón azul tienen el mismo aspecto, así que nunca vuelves al viejo gris.

| | |
|---|---|
| ![Menú principal](images/menu.jpg)<br>Menú principal | ![Ajustes](images/settings.jpg)<br>Ajustes |
| ![Menú rápido](images/quick-menu.jpg)<br>Menú rápido | ![Temporizadores](images/timers.jpg)<br>Temporizadores |

### Extensiones

Las extensiones aparecen como mosaicos con su logo. Las que no traen un aspecto propio reciben uno, por ejemplo la ARD Mediathek.

| | |
|---|---|
| ![Extensiones](images/extensions.jpg)<br>Extensiones | ![ARD Mediathek](images/ard-mediathek.jpg)<br>ARD Mediathek |
| ![Grabaciones](images/recordings.jpg)<br>Grabaciones | ![Ajustes de Lumen](images/lumen-settings.jpg)<br>Ajustes de Lumen |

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
opkg update && opkg install /tmp/enigma2-plugin-skins-lumen_2.3_all.ipk
```

El IPK construye el skin, pero no reinicia nada ni cambia de skin. Después elige Lumen en la selección de skins y pon «Channel Selection Screen» en «List and event details» y «Channel Selection List» en «Picture list with remaining time». Para quitarlo, elige antes otro skin y ejecuta `opkg remove enigma2-plugin-skins-lumen`.

## Ajustes

En **Extensiones › Lumen** puedes elegir:

| Ajuste | Opciones |
|---|---|
| Color | Ámbar, Azul, Menta, Violeta, Coral, Turquesa, Gris hielo, Rosa, Lima, Lucia, Jason; Lucia y Jason tienen un segundo color de acento |
| Resolución | 2560x1440, como dibujado · 1920x1080, reducido (2560x1440 solo desde OpenATV 8.1 y en receptores que la ofrecen) |
| Cristal | Ligero · Medio · Opaco (cuánta imagen se ve a través de las barras) |
| Barra de info | 1 Estándar · 2 Ajustable, con barra SNR · 3 Compacta, una barra · 4 Con póster y texto · 5 Fondo, reloj a la izquierda · 6 Tarjeta de esquina |
| Elementos de la barra de info | Cada barra ofrece solo lo que tiene. **Estándar:** fondo sí o no, número de canal (bajo el logotipo, en la barra, apagado), barra técnica (encima, debajo, apagada), tiempo, símbolos de imagen y sonido (símbolos o etiquetas), nota y edad. **Compacta:** fondo, número de canal. **Ajustable:** número de canal (tarjeta, grande con línea, apagado) y su esquina, lugar del logotipo, reloj (en la barra o en una tarjeta encima), datos técnicos (columnas o una línea), imágenes (ninguna, fondo, póster en lugar del logotipo, ambos), tarjeta del programa siguiente, tiempo, símbolos, nota y edad |
| Progreso en la barra | Barra fina · Área teñida · Área y barra |
| Segunda barra de info | Estándar · Con pósteres · Con imagen de fondo · Alta, con fondo y guía · Página de póster en el borde derecho |
| Detalles del programa | Estándar · Solo texto · Con imagen de fondo |
| EPG de un canal | Estándar · Lista ancha sin imagen · Póster vertical · Con imagen de fondo |
| Lista de canales | Estándar · Sin póster · Solo la lista · Con TV en directo |
| Carpeta marcada | Solo la lista · Con sus canales (nombre, número de canales y lo que emiten los diez primeros) |
| Almacén de carteles | Automático (memoria USB, tarjeta o SSD, nunca un disco duro) · Memoria interna · Solo memoria · una unidad a elegir |
| Buscar actualizaciones | Sí / No |
| Cargar las imágenes por adelantado | Apagado · cada día a la hora que elijas (solo con disco duro, SSD o memoria USB como almacén de pósteres) |
| Cada cuánto cargar | Cada día · Cada 3 días · Una vez por semana |
| Almacén de imágenes (OK en la fila del almacén de carteles) | Bouquets a precargar · Borrar las imágenes sin usar tras 1 a 60 días · Tamaño máximo 2, 5, 10 o 20 GB · Borrar todas las imágenes |
| Mostrar Lumen en el menú principal | Sí / No |

Cada vista muestra una vista previa junto a la lista, y cada fila una frase que la explica. El verde guarda. Después la skin se vuelve a construir en el receptor, tarda alrededor de un minuto, y la interfaz se reinicia. Cada construcción parte de los archivos originales de la skin, así que siempre puedes volver a Standard y Amber. Las opciones se guardan en `/etc/enigma2/lumen.json` y sobreviven a las actualizaciones. Para recolorear las imágenes hace falta `python3-pillow`; sin él solo cambian de color los textos y las líneas.

El amarillo busca una versión nueva. El azul abre **Más**: Esta noche a las 20:15, el asistente de configuración, la carga inmediata de las imágenes, la ubicación para el tiempo, las claves de TMDB, TheTVDB y fanart.tv, una nueva búsqueda de los pósteres no encontrados y guardar o cargar tus ajustes.

En el azul también está **Esta noche a las 20:15**: los programas de las 20:15 de tus primeros favoritos de TV como un muro de pósteres; el amarillo cambia a lo que se emite ahora y OK cambia de canal. También está en la lista de plugins y en el menú de la tecla Info.

![Esta noche a las 20:15](images/tonight.jpg)

Para un programa que aún no ha empezado, OK ofrece tres cosas: cambiar ahora, recibir un aviso al empezar o grabarlo. Los tres programas mejor valorados de la noche llevan una marca, y el botón azul pone primero los mejores.

**Asistente de configuración.** Tras una primera instalación con el comando de instalación se abre una sola vez: resolución, estilo, color, ubicación para el tiempo, claves para los pósteres, y después una sola reconstrucción. Un estilo ajusta todas las vistas a la vez; con el ajuste manual las recorres una a una. Un rótulo sobre la vista previa dice si la vista muestra un póster, un fondo o ninguna imagen del programa. La ubicación y las claves son opcionales. Más tarde lo encuentras en el botón azul en los ajustes.

![Asistente de configuración](images/assistant.jpg)

| | |
|---|---|
| ![Elección del color](images/assistant-colour.jpg)<br>Elección del color | ![Elección de la barra de info](images/assistant-infobar.jpg)<br>Elección de la barra de info |

![Los colores](images/colours.jpg)

Cada color en pantalla completa:

| | |
|---|---|
| ![Ámbar](images/colour-amber.jpg)<br>Ámbar | ![Azul](images/colour-blue.jpg)<br>Azul |
| ![Menta](images/colour-mint.jpg)<br>Menta | ![Violeta](images/colour-violet.jpg)<br>Violeta |
| ![Coral](images/colour-coral.jpg)<br>Coral | ![Turquesa](images/colour-turquoise.jpg)<br>Turquesa |
| ![Gris hielo](images/colour-ice.jpg)<br>Gris hielo | ![Rosa](images/colour-rose.jpg)<br>Rosa |
| ![Lima](images/colour-lime.jpg)<br>Lima | ![Lucia](images/colour-lucia.jpg)<br>Lucia |
| ![Jason](images/colour-jason.jpg)<br>Jason |  |

Sin ajustes: la lista de grabaciones muestra imagen de escena, póster y detalles, la EPG gráfica tiene un póster junto a la descripción, la radio muestra un reloj grande con el tiempo y la emisora, y la infobar muestra la temperatura del receptor si tiene sensor. Bajo el nombre del canal aparece la posición del satélite, o IPTV en un stream.

## Actualizar

Ejecuta de nuevo el mismo comando, o usa Extensiones › Lumen › azul › “Buscar actualización ahora”. Con “Buscar actualizaciones” activado, Lumen consulta GitHub una vez tras cada arranque de la interfaz y avisa una sola vez de cada versión nueva.

## Desinstalar

```sh
wget -qO- https://raw.githubusercontent.com/mrmad/lumen-skin/main/uninstall.sh | sh
```

Vuelve a activarse el skin que usabas antes.

## Pósteres e imágenes de escena

La clave de TMDB también se puede introducir en Extensiones › Lumen › amarillo.

Sin configurar nada, las imágenes vienen de TVmaze (solo series). Con una clave gratuita de TMDB hay también películas y más resultados. Escribe la clave o el token de lectura en un archivo:

```sh
echo 'TMDB_KEY' > /etc/enigma2/lumen_tmdb.txt && chmod 600 /etc/enigma2/lumen_tmdb.txt
```

Las claves son pequeños archivos de texto en la carpeta de ajustes del receptor, no en la de Lumen. Cada archivo contiene solo la clave, así que también se puede copiar por FTP en ambos sentidos:

| Clave | Archivo |
|---|---|
| TMDB | `/etc/enigma2/lumen_tmdb.txt` |
| TheTVDB (opcional) | `/etc/enigma2/lumen_tvdb.txt` |
| fanart.tv (opcional) | `/etc/enigma2/lumen_fanart.txt` |

Si creas un archivo en Windows, guárdalo en UTF-8 sin BOM.

Novedad de la 2.1: una clave propia de fanart.tv, que se introduce en Extensiones › Lumen › Más, trae mejores imágenes para los títulos que TMDB ha encontrado: fondos sin texto, pósteres en tu idioma y el logotipo del programa. Es opcional.

Desde la 1.5 hay dos fuentes más. Las propias cadenas y las guías nacionales aportan imágenes para magacines, informativos y programas de entretenimiento, sin clave: fernsehserien.de (Alemania, Austria, Suiza), SRF, RTS y RSI, RaiPlay y Mediaset Infinity, BBC, RTVE. Una clave propia de thetvdb.com es opcional: se introduce en Extensiones › Lumen › Más o del mismo modo en `/etc/enigma2/lumen_tvdb.txt`. Solo cuenta el título exacto, y una imagen con el logotipo de un programa nunca se recorta.

Solo se envían títulos de programas, nunca el canal. Si te quedas cerca de un segundo en un canal de la lista, se cargan también las imágenes de hasta siete canales cercanos, así que también se envían los títulos de sus programas actuales. Si hay un disco duro o una memoria USB con al menos 1 GB libre, las imágenes encontradas se guardan allí en la carpeta `lumen-skin` (10 GB como máximo y nunca más de la mitad de la unidad; las imágenes que nadie usó se borran tras 1 día, con la carga anticipada tras su intervalo más un día; ambas cosas se pueden ajustar) y se conservan al reiniciar. En la misma carpeta se guardan los resultados de la búsqueda: 30 días los aciertos y 3 días las búsquedas sin resultado. Sin una unidad solo quedan en memoria. Durante la búsqueda se ve una imagen provisional. Para los canales públicos alemanes (Das Erste, los regionales, arte, 3sat, KiKA, phoenix, ZDFneo, ZDFinfo) las imágenes vienen de la guía de programas de ARD, que se carga una vez al día. Hace falta `python3-pillow`.

## Tiempo, VPN y recepción

- Tiempo: elige el lugar en el asistente de configuración o en Azul › Lugar del tiempo. Sin él, Lumen usa la localidad configurada en OpenATV. Datos y búsqueda del lugar: Open-Meteo.
- VPN y dirección: con un túnel en el receptor (`wg0`, `tun0`, etc.) la línea es verde. El proveedor, el lugar y la dirección pública se consultan en ipinfo.io, en segundo plano y como mucho cada diez minutos. Así aparece el proveedor también cuando la VPN está en el router. Si el servicio no responde, se muestra la dirección de tu red doméstica.
- Los datos de recepción vienen de `/tmp/ecm.info` de tu softcam. No se muestran los identificadores de tarjeta ni de proveedor. Se leen los formatos OSCam y CCcam.

## Plugins con este aspecto

| Tema | Pantallas propias | Aspecto común | Sin cambios (skin propio) |
|---|---|---|---|
| **EPG y temporizadores** | xtraEvent | AutoTimer<br>EPGImport<br>EPGRefresh<br>EPGSearch<br>IMDb | JediEPGXtream |
| **Vídeo y multimedia** | ARD Mediathek<br>Enhanced Movie Center<br>ServiceApp | CutListEditor<br>DVDPlayer<br>MediaPlayer<br>PicturePlayer | Rai Play<br>XStreamity |
| **Canales y recepción** | AutoBouquetsMaker<br>OScam Info<br>PositionerSetup | Blindscan<br>CableScan<br>CommonInterfaceAssignment<br>Programmlisten-Updater<br>Satfinder<br>SocketMMI | BouquetMakerXtream<br>dmxcsa Monitor |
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
- **Sin pósteres:** comprueba la conexión, `python3-pillow` y la clave de TMDB. Los títulos sin resultado no se vuelven a buscar durante 3 días. Extensiones › Lumen › azul › “Buscar de nuevo los pósteres” vacía esa lista al momento.
- **Informar de un problema:** abre una issue con modelo, versión de la imagen, nombre del plugin y una captura. Quita antes direcciones y claves.

## Licencia y créditos

Durante muchos años me he beneficiado de lo que otros han creado para estos receptores. Lumen es una pequeñísima contribución a cambio.

Archivos propios: licencia MIT, ver [LICENSE](../LICENSE). Fuentes: Sora y Hanken Grotesk, SIL Open Font License. Símbolos de los menús: Solar Icon Set de 480 Design, CC BY 4.0. Este repositorio no contiene archivos de MetrixHD. Se leen y convierten en tu receptor. MetrixHD es de iMaxxx y del openATV Team, detalles en [NOTICE.md](../NOTICE.md). Sin relación con OpenATV, Vu+ ni los autores de los plugins. La pantalla CPU Control sigue un diseño aportado por dniestre en el hilo del foro. La tarjeta del programa siguiente y la línea con los datos de recepción de la barra ajustable siguen una idea de la skin Obsidian FHD / Flare de dali44g.

**Picture sources.** Metadata provided by [TheTVDB](https://thetvdb.com). Please consider adding missing information or subscribing. This product uses the [TMDB](https://www.themoviedb.org) API but is not endorsed or certified by TMDB. Series data by [TVmaze](https://www.tvmaze.com). Pictures of the channels' own shows come from the broadcasters' media libraries and from [fernsehserien.de](https://www.fernsehserien.de). All pictures belong to their owners; Lumen stores them only on your receiver.

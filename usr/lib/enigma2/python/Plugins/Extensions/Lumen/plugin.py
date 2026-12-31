# Lumen settings: colour, views of four screens, update search, TMDB key, forgotten posters.
# Saving writes /etc/enigma2/lumen.json and builds the skin again (tools/build.py), then the interface restarts.
import json
import os
import re
import sys
import threading
from urllib.request import Request, urlopen

from enigma import eConsoleAppContainer
from Components.ActionMap import ActionMap
from Components.ConfigList import ConfigListScreen
from Components.config import ConfigSelection, ConfigYesNo, getConfigListEntry
from Components.Label import Label
from Components.Language import language
from Components.Pixmap import Pixmap
from Components.ProgressBar import ProgressBar
from Components.Sources.StaticText import StaticText
from Plugins.Plugin import PluginDescriptor
from Screens.ChoiceBox import ChoiceBox
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Screens.Standby import TryQuitMainloop
from Screens.VirtualKeyBoard import VirtualKeyBoard
from Tools import Notifications
from Tools.LoadPixmap import LoadPixmap
from .leistenbild import leiste_bild, leistenbild

LUMEN = "/usr/share/enigma2/Lumen/"
sys.path.insert(0, LUMEN + "tools")
import optionen  # noqa: E402

ROH = "https://raw.githubusercontent.com/mrmad/lumen-skin/main/"
SCHLUESSEL = "/etc/enigma2/lumen_tmdb.txt"
SCHLUESSEL_FANART = "/etc/enigma2/lumen_fanart.txt"  # optional: fanart.tv, backdrops without lettering
SCHLUESSEL_TVDB = "/etc/enigma2/lumen_tvdb.txt"  # optional: thetvdb.com knows more daily shows than TMDB
GESEHEN = optionen.ETC + "/lumen_update_seen.txt"
def infoleisten():
	"""The infobars in the order of the settings and the assistant. The number belongs to the place: with it people can name one."""
	namen = (("A", "Standard"), ("I", "Adjustable, with signal bar"), ("B", "Compact, one bar"), ("C", "With poster and short text"),
		("E", "Backdrop, clock on the left"), ("H", "Corner card"))
	return [(k, "%d · %s" % (nr, t(name))) for nr, (k, name) in enumerate(namen, 1)]


ERSTMALS = optionen.ETC + "/lumen-assistant"  # left by install.sh after a first installation
BILDER = os.path.dirname(os.path.abspath(__file__)) + "/previews/"

# English: German, Italian, Spanish, French, Russian, Arabic
WORTE = {
	"Lumen settings": ("Lumen-Einstellungen", "Impostazioni Lumen", "Ajustes de Lumen", "Réglages Lumen", "Настройки Lumen", "إعدادات Lumen"),
	"Colour": ("Farbe", "Colore", "Color", "Couleur", "Цвет", "اللون"),
	"Amber": ("Amber", "Ambra", "Ámbar", "Ambre", "Янтарь", "كهرماني"),
	"Blue": ("Blau", "Blu", "Azul", "Bleu", "Синий", "أزرق"),
	"Mint": ("Mint", "Menta", "Menta", "Menthe", "Мята", "نعناعي"),
	"Violet": ("Violett", "Viola", "Violeta", "Violet", "Фиолетовый", "بنفسجي"),
	"Coral": ("Koralle", "Corallo", "Coral", "Corail", "Коралловый", "مرجاني"),
	"Turquoise": ("Türkis", "Turchese", "Turquesa", "Turquoise", "Бирюзовый", "فيروزي"),
	"Ice grey": ("Eisgrau", "Grigio ghiaccio", "Gris hielo", "Gris glacier", "Ледяной серый", "رمادي ثلجي"),
	"Rosé": ("Rosé", "Rosa", "Rosa", "Rosé", "Розовый", "وردي"),
	"Lime": ("Limette", "Lime", "Lima", "Citron vert", "Лайм", "ليموني"),
	"Infobar": ("Infoleiste", "Barra info", "Barra de info", "Barre d'infos", "Инфопанель", "شريط المعلومات"),
	"Programme details": ("Sendungsinfo", "Dettagli programma", "Detalles del programa", "Détails de l'émission", "О передаче", "تفاصيل البرنامج"),
	"EPG of one channel": ("EPG eines Senders", "EPG di un canale", "EPG de un canal", "EPG d'une chaîne", "EPG канала", "دليل قناة واحدة"),
	"Channel list": ("Senderliste", "Lista canali", "Lista de canales", "Liste des chaînes", "Список каналов", "قائمة القنوات"),
	"Standard": ("Standard", "Standard", "Estándar", "Standard", "Стандарт", "قياسي"),
	"Compact, one bar": ("Kompakt, eine Leiste", "Compatta, una barra", "Compacta, una barra", "Compacte, une barre", "Компактно", "مضغوط"),
	"Standard with backdrop": ("Standard mit Hintergrundbild", "Standard con sfondo", "Estándar con fondo", "Standard avec arrière-plan", "Стандарт с фоном", "قياسي مع خلفية"),
	"Backdrop, clock on the left": ("Hintergrundbild, Uhr links", "Sfondo, orologio a sinistra", "Fondo, reloj a la izquierda", "Arrière-plan, horloge à gauche", "Фон, часы слева", "خلفية، الساعة يسارًا"),
	"Compact with backdrop": ("Kompakt mit Hintergrundbild", "Compatta con sfondo", "Compacta con fondo", "Compacte avec arrière-plan", "Компактная с фоном", "مضغوط مع خلفية"),
	"Adjustable, with signal bar": ("Anpassbar, mit SNR-Balken", "Personalizzabile, con barra SNR", "Ajustable, con barra SNR", "Ajustable, avec barre SNR", "Настраиваемая, с полосой SNR", "قابل للتعديل، مع شريط SNR"),
	"Adjust this infobar: channel number, clock, technical facts, pictures and more. All of it can be changed later in the settings.": ("Diese Infoleiste anpassen: Sendernummer, Uhr, technische Angaben, Bilder und mehr. Alles lässt sich später in den Einstellungen ändern.", "Personalizza questa infobar: numero del canale, ora, dati tecnici, immagini e altro. Tutto si può cambiare dopo nelle impostazioni.", "Ajusta esta infobar: número de canal, hora, datos técnicos, imágenes y más. Todo se puede cambiar después en los ajustes.", "Ajuster cette infobar : numéro de chaîne, heure, données techniques, images et plus. Tout reste modifiable dans les réglages.", "Настройте этот инфобар: номер канала, часы, технические данные, изображения и другое. Всё можно изменить позже в настройках.", "عدّل شريط المعلومات هذا: رقم القناة والساعة والبيانات التقنية والصور والمزيد. يمكن تغيير كل شيء لاحقًا في الإعدادات."),
	"Choose the elements": ("Elemente wählen", "Scegli gli elementi", "Elegir los elementos", "Choisir les éléments", "Выбрать элементы", "اختيار العناصر"),
	"Clock and date": ("Uhr und Datum", "Ora e data", "Hora y fecha", "Heure et date", "Часы и дата", "الساعة والتاريخ"),
	"In a card above it": ("Eigene Karte darüber", "In un riquadro sopra", "En una tarjeta encima", "Dans une carte au-dessus", "В карточке над ней", "في بطاقة فوقه"),
	"Technical facts": ("Technische Angaben", "Dati tecnici", "Datos técnicos", "Données techniques", "Технические данные", "البيانات التقنية"),
	"In columns": ("In Spalten", "In colonne", "En columnas", "En colonnes", "В столбцах", "في أعمدة"),
	"In one row": ("In einer Zeile", "Su una riga", "En una línea", "Sur une ligne", "В одну строку", "في سطر واحد"),
	"Style": ("Stil", "Stile", "Estilo", "Style", "Стиль", "النمط"),
	"How Lumen should look. One choice sets all views together.": ("Wie Lumen aussehen soll. Eine Wahl stellt alle Ansichten zusammen ein.", "Come deve apparire Lumen. Una scelta imposta tutte le viste insieme.", "Cómo debe verse Lumen. Una elección ajusta todas las vistas a la vez.", "L'apparence de Lumen. Un choix règle toutes les vues ensemble.", "Как должен выглядеть Lumen. Один выбор настраивает все виды сразу.", "كيف يظهر Lumen. اختيار واحد يضبط كل العروض معاً."),
	"Classic": ("Klassisch", "Classico", "Clásico", "Classique", "Классика", "كلاسيكي"),
	"Cinema": ("Kino", "Cinema", "Cine", "Cinéma", "Кино", "سينما"),
	"Big picture": ("Großes Bild", "Immagine grande", "Imagen grande", "Grande image", "Большая картинка", "صورة كبيرة"),
	"Set it up yourself": ("Selbst einstellen", "Imposta da solo", "Ajustar uno mismo", "Régler soi-même", "Настроить самому", "اضبط بنفسك"),
	"The standard views: clear bars, logo and clock. Only the channel list, the EPG and the details show pictures.": ("Die Standard-Ansichten: klare Leisten, Logo und Uhr. Bilder zeigen nur Senderliste, EPG und Sendungsinfo.", "Le viste standard: barre chiare, logo e orologio. Immagini solo in lista canali, EPG e dettagli.", "Las vistas estándar: barras claras, logo y reloj. Imágenes solo en la lista de canales, la EPG y los detalles.", "Les vues standard : barres claires, logo et horloge. Images seulement dans la liste, l'EPG et les détails.", "Стандартные виды: чёткие панели, логотип и часы. Картинки только в списке каналов, EPG и описании.", "العروض القياسية: أشرطة واضحة، شعار وساعة. الصور فقط في قائمة القنوات والدليل والتفاصيل."),
	"Without a picture of the programme": ("Ohne Bild der Sendung", "Senza immagine del programma", "Sin imagen del programa", "Sans image de l'émission", "Без картинки передачи", "بلا صورة للبرنامج"),
	"With poster of the programme": ("Mit Poster der Sendung", "Con locandina del programma", "Con póster del programa", "Avec affiche de l'émission", "С постером передачи", "مع ملصق البرنامج"),
	"With backdrop of the programme": ("Mit Hintergrundbild der Sendung", "Con sfondo del programma", "Con fondo del programa", "Avec fond de l'émission", "С фоном передачи", "مع خلفية البرنامج"),
	"With poster and backdrop": ("Mit Poster und Hintergrundbild", "Con locandina e sfondo", "Con póster y fondo", "Avec affiche et fond", "С постером и фоном", "مع ملصق وخلفية"),
	"The backdrop of the programme in the infobar, the second infobar and the programme details.": ("Das Hintergrundbild der Sendung in Infoleiste, zweiter Infoleiste und Sendungsinfo.", "Lo sfondo del programma nella barra info, nella seconda barra e nei dettagli.", "El fondo del programa en la barra de info, la segunda barra y los detalles.", "L'arrière-plan de l'émission dans la barre d'infos, la seconde barre et les détails.", "Фон передачи в инфопанели, второй инфопанели и сведениях о передаче.", "خلفية البرنامج في شريط المعلومات والشريط الثاني وتفاصيل البرنامج."),
	"As much of the picture as possible: a small card in the corner, the list without panels.": ("So viel Bild wie möglich: eine kleine Karte in der Ecke, die Liste ohne Felder daneben.", "Più immagine possibile: una piccola scheda nell'angolo, la lista senza pannelli.", "Toda la imagen posible: una tarjeta pequeña en la esquina, la lista sin paneles.", "Le plus d'image possible : une petite carte dans l'angle, la liste sans panneaux.", "Как можно больше картинки: маленькая карточка в углу, список без панелей.", "أكبر قدر من الصورة: بطاقة صغيرة في الزاوية وقائمة بلا لوحات."),
	"Posters in the infobar, the second infobar and the EPG.": ("Poster in Infoleiste, zweiter Infoleiste und EPG.", "Locandine nella barra info, nella seconda barra e nell'EPG.", "Pósteres en la barra de info, la segunda barra y la EPG.", "Affiches dans la barre d'infos, la seconde barre et l'EPG.", "Постеры в инфопанели, второй инфопанели и EPG.", "ملصقات في شريط المعلومات والشريط الثاني ودليل البرامج."),
	"Choose every view yourself, step by step.": ("Jede Ansicht selbst wählen, Schritt für Schritt.", "Scegli ogni vista da solo, passo dopo passo.", "Elige cada vista tú mismo, paso a paso.", "Choisir chaque vue soi-même, pas à pas.", "Выбрать каждый вид самому, шаг за шагом.", "اختر كل عرض بنفسك، خطوة بخطوة."),
	"Step %d of %d": ("Schritt %d von %d", "Passo %d di %d", "Paso %d de %d", "Étape %d sur %d", "Шаг %d из %d", "الخطوة %d من %d"),
	"Browse": ("blättern", "sfoglia", "hojear", "parcourir", "листать", "تصفح"),
	"Lumen finds posters for series and the public channels by itself. Free keys add more: TMDB brings films and ratings, TheTVDB daily shows, fanart.tv backdrops without lettering. All three are optional.": ("Poster für Serien und die öffentlich-rechtlichen Sender findet Lumen von selbst. Kostenlose Schlüssel bringen mehr: TMDB Filme und Bewertungen, TheTVDB tägliche Sendungen, fanart.tv Hintergrundbilder ohne Schrift. Alle drei sind freiwillig.", "Lumen trova da solo le locandine di serie e canali pubblici. Chiavi gratuite aggiungono altro: TMDB film e voti, TheTVDB programmi quotidiani, fanart.tv sfondi senza scritte. Tutte e tre sono facoltative.", "Lumen encuentra solo los pósteres de series y canales públicos. Las claves gratuitas añaden más: TMDB películas y valoraciones, TheTVDB programas diarios, fanart.tv fondos sin texto. Las tres son opcionales.", "Lumen trouve seul les affiches des séries et des chaînes publiques. Des clés gratuites en ajoutent : TMDB films et notes, TheTVDB émissions quotidiennes, fanart.tv arrière-plans sans texte. Les trois sont facultatives.", "Lumen сам находит постеры сериалов и общественных каналов. Бесплатные ключи дают больше: TMDB фильмы и оценки, TheTVDB ежедневные передачи, fanart.tv фоны без надписей. Все три необязательны.", "يجد Lumen ملصقات المسلسلات والقنوات العامة بنفسه. المفاتيح المجانية تضيف المزيد: TMDB للأفلام والتقييمات، TheTVDB للبرامج اليومية، fanart.tv لخلفيات بلا كتابة. الثلاثة اختيارية."),
	"That does not look like a key. Nothing was saved.": ("Das sieht nicht nach einem Schlüssel aus. Nichts gespeichert.", "Non sembra una chiave. Nulla è stato salvato.", "No parece una clave. No se guardó nada.", "Cela ne ressemble pas à une clé. Rien n'a été enregistré.", "Это не похоже на ключ. Ничего не сохранено.", "لا يبدو هذا مفتاحاً. لم يُحفظ شيء."),
	"not set": ("nicht gesetzt", "non impostata", "no configurada", "non définie", "не задан", "غير مضبوط"),
	"No key yet. OK opens the keyboard.": ("Noch kein Schlüssel. OK öffnet die Eingabe.", "Nessuna chiave. OK apre la tastiera.", "Aún sin clave. OK abre el teclado.", "Pas encore de clé. OK ouvre le clavier.", "Ключа пока нет. OK открывает клавиатуру.", "لا يوجد مفتاح بعد. OK يفتح لوحة المفاتيح."),
	"Elements of the infobar": ("Elemente der Infoleiste", "Elementi della barra info", "Elementos de la barra de info", "Éléments de la barre d'infos", "Элементы инфопанели", "عناصر شريط المعلومات"),
	"OK opens the list": ("OK öffnet die Liste", "OK apre l'elenco", "OK abre la lista", "OK ouvre la liste", "OK открывает список", "OK يفتح القائمة"),
	"The elements take effect after saving.": ("Die Elemente wirken nach dem Speichern.", "Gli elementi valgono dopo il salvataggio.", "Los elementos se aplican al guardar.", "Les éléments s'appliquent après l'enregistrement.", "Элементы применяются после сохранения.", "تُطبَّق العناصر بعد الحفظ."),
	"Channel number": ("Sendernummer", "Numero del canale", "Número de canal", "Numéro de chaîne", "Номер канала", "رقم القناة"),
	"Technical bar": ("Technik-Leiste", "Barra tecnica", "Barra técnica", "Barre technique", "Техническая панель", "الشريط التقني"),
	"The backdrop of the programme behind this infobar, or none.": ("Das Hintergrundbild der Sendung hinter dieser Infoleiste, oder keins.", "Lo sfondo del programma dietro questa infobar, oppure nessuno.", "El fondo del programa detrás de esta infobar, o ninguno.", "L'arrière-plan du programme derrière cette infobar, ou aucun.", "Фон передачи за этим инфобаром или без него.", "خلفية البرنامج خلف شريط المعلومات هذا، أو بدونها."),
	"Above the infobar": ("Über der Infoleiste", "Sopra la barra info", "Sobre la barra de info", "Au-dessus de la barre", "Над инфопанелью", "فوق شريط المعلومات"),
	"Below the infobar": ("Unter der Infoleiste", "Sotto la barra info", "Bajo la barra de info", "Sous la barre", "Под инфопанелью", "تحت شريط المعلومات"),
	"These switches apply to every view of the infobar. A view that does not have an element stays as it is. Nothing moves except the bar.": ("Diese Schalter gelten für jede Ansicht der Infoleiste. Hat eine Ansicht ein Element nicht, bleibt sie, wie sie ist. Verschoben wird nur die Leiste.", "Questi interruttori valgono per ogni vista della barra info. Una vista senza un elemento resta com'è. Si sposta solo la barra.", "Estos interruptores valen para cada vista de la barra. Una vista sin un elemento queda como está. Solo se mueve la barra.", "Ces réglages valent pour chaque vue de la barre d'infos. Une vue sans un élément reste telle quelle. Seule la barre se déplace.", "Эти переключатели действуют для каждого вида инфопанели. Вид без элемента остаётся как есть. Сдвигается только панель.", "هذه المفاتيح تسري على كل عرض لشريط المعلومات. العرض الذي ليس فيه عنصر يبقى كما هو. لا يتحرك إلا الشريط."),
	"Whether the infobar shows the number of the channel under its logo.": ("Ob die Infoleiste die Nummer des Senders unter seinem Logo zeigt.", "Se la barra info mostra il numero del canale sotto il logo.", "Si la barra muestra el número del canal bajo su logo.", "Si la barre d'infos affiche le numéro de la chaîne sous son logo.", "Показывать ли номер канала под логотипом.", "هل يُظهر الشريط رقم القناة تحت شعارها."),
	"The narrow bar with encryption, picture, sound and network.": ("Die schmale Leiste mit Verschlüsselung, Bild, Ton und Netz.", "La barra stretta con codifica, immagine, audio e rete.", "La barra estrecha con cifrado, imagen, sonido y red.", "La barre étroite avec chiffrement, image, son et réseau.", "Узкая панель: шифрование, картинка, звук, сеть.", "الشريط الضيق للتشفير والصورة والصوت والشبكة."),
	"Show": ("Anzeigen", "Mostra", "Mostrar", "Afficher", "Показывать", "إظهار"),
	"Hide": ("Ausblenden", "Nascondi", "Ocultar", "Masquer", "Скрыть", "إخفاء"),
	"Under the logo": ("Unter dem Logo", "Sotto il logo", "Bajo el logo", "Sous le logo", "Под логотипом", "تحت الشعار"),
	"In the bar above": ("In der Leiste", "Nella barra", "En la barra", "Dans la barre", "В панели", "في الشريط"),
	"Where the infobar shows the number of the channel.": ("Wo die Infoleiste die Nummer des Senders zeigt.", "Dove la barra info mostra il numero del canale.", "Dónde muestra la barra el número del canal.", "Où la barre d'infos affiche le numéro de la chaîne.", "Где инфопанель показывает номер канала.", "أين يُظهر الشريط رقم القناة."),
	"Cards": ("Karten", "Schede", "Tarjetas", "Cartes", "Карточки", "بطاقات"),
	"The infobar as one card with the backdrop, the next programme and the channel number in cards of their own.": ("Die Infoleiste als eine Karte mit Hintergrundbild, die nächste Sendung und die Sendernummer in eigenen Karten.", "La barra info come una scheda con lo sfondo; il programma successivo e il numero del canale in schede proprie.", "La barra de info como una tarjeta con el fondo; el siguiente programa y el número del canal en tarjetas propias.", "La barre d'infos en une seule carte avec l'arrière-plan ; l'émission suivante et le numéro de chaîne dans leurs propres cartes.", "Инфопанель одной карточкой с фоном; следующая передача и номер канала в отдельных карточках.", "شريط المعلومات كبطاقة واحدة مع الخلفية، والبرنامج التالي ورقم القناة في بطاقات منفصلة."),
	"Picture store": ("Bildablage", "Archivio immagini", "Almacén de imágenes", "Réserve d'images", "Хранилище картинок", "مخزن الصور"),
	"Remove unused pictures after": ("Unbenutzte Bilder löschen nach", "Rimuovi immagini non usate dopo", "Borrar imágenes sin uso tras", "Supprimer les images inutilisées après", "Удалять неиспользуемые через", "حذف الصور غير المستخدمة بعد"),
	"%s days": ("%s Tagen", "%s giorni", "%s días", "%s jours", "%s дн.", "%s يومًا"),
	"Largest size of the store": ("Größte Ablage", "Dimensione massima", "Tamaño máximo", "Taille maximale", "Наибольший размер", "أقصى حجم للمخزن"),
	"Load now": ("Jetzt laden", "Carica ora", "Cargar ahora", "Charger", "Загрузить", "حمّل الآن"),
	"Clean up now": ("Aufräumen", "Pulisci ora", "Limpiar", "Nettoyer", "Очистить", "نظّف الآن"),
	"Delete all pictures": ("Alle Bilder löschen", "Elimina tutte le immagini", "Borrar todas las imágenes", "Supprimer toutes les images", "Удалить все картинки", "حذف كل الصور"),
	"OK deletes, after asking": ("OK löscht, mit Nachfrage", "OK elimina, con conferma", "OK borra, con confirmación", "OK supprime, avec confirmation", "OK удаляет, с подтверждением", "OK يحذف بعد التأكيد"),
	"Delete all %d pictures of the store (%s)? They are fetched again when they are needed.": ("Alle %d Bilder der Ablage löschen (%s)? Sie werden neu geholt, sobald sie gebraucht werden.", "Eliminare tutte le %d immagini (%s)? Verranno scaricate di nuovo quando servono.", "¿Borrar las %d imágenes (%s)? Se descargan de nuevo cuando hagan falta.", "Supprimer les %d images (%s) ? Elles seront rechargées au besoin.", "Удалить все %d картинок (%s)? Они загрузятся снова, когда понадобятся.", "حذف كل الصور (%d، %s)؟ ستُجلب من جديد عند الحاجة."),
	"Deleting …": ("Lösche …", "Elimino …", "Borrando …", "Suppression …", "Удаляю …", "جارٍ الحذف …"),
	"Loading ahead fetches the pictures of the coming programmes once a day, so they are there when you zap. A picture nobody asked for in the days set here is removed, the least used ones first when the store is full. The store never lies in the flash of the box at this size.": ("Das Vorab-Laden holt einmal am Tag die Bilder der kommenden Sendungen, damit sie beim Zappen schon da sind. Ein Bild, das in der eingestellten Zeit niemand gebraucht hat, wird gelöscht; ist die Ablage voll, gehen die am längsten unbenutzten zuerst. In dieser Größe liegt die Ablage nie im Flash der Box.", "Il caricamento anticipato scarica una volta al giorno le immagini dei prossimi programmi. Un'immagine non richiesta nei giorni impostati viene rimossa; se l'archivio è pieno, prima quelle meno usate. A questa dimensione l'archivio non sta mai nella flash del box.", "La carga anticipada descarga una vez al día las imágenes de los próximos programas. Una imagen que nadie pidió en los días fijados se borra; si el almacén está lleno, primero las menos usadas. Con este tamaño el almacén nunca está en la flash del receptor.", "Le préchargement récupère une fois par jour les images des programmes à venir. Une image que personne n'a demandée pendant les jours fixés est supprimée ; si la réserve est pleine, les moins utilisées d'abord. À cette taille, la réserve n'est jamais dans la flash du récepteur.", "Предзагрузка раз в день получает картинки ближайших передач. Картинка, которую никто не запрашивал заданное число дней, удаляется; при заполнении сначала уходят давно не использованные. При таком размере хранилище никогда не лежит во флеш-памяти.", "التحميل المسبق يجلب مرة يوميًا صور البرامج القادمة. الصورة التي لم يطلبها أحد خلال الأيام المحددة تُحذف، وعند امتلاء المخزن تُحذف الأقل استخدامًا أولًا. بهذا الحجم لا يكون المخزن أبدًا في ذاكرة الجهاز."),
	"Store": ("Ablage", "Archivio", "Almacén", "Réserve", "Хранилище", "المخزن"),
	"not available": ("nicht verfügbar", "non disponibile", "no disponible", "indisponible", "недоступно", "غير متاح"),
	"No drive: pictures stay in memory only": ("Kein Laufwerk: Bilder nur im Arbeitsspeicher", "Nessun disco: immagini solo in memoria", "Sin unidad: imágenes solo en memoria", "Pas de disque : images en mémoire seulement", "Нет диска: картинки только в памяти", "لا يوجد قرص: الصور في الذاكرة فقط"),
	"Pictures": ("Bilder", "Immagini", "Imágenes", "Images", "Картинки", "الصور"),
	"of": ("von", "di", "de", "sur", "из", "من"),
	"Loading ahead": ("Vorab-Laden", "Caricamento anticipato", "Carga anticipada", "Préchargement", "Предзагрузка", "التحميل المسبق"),
	"running: %d of %d, %d new": ("läuft: %d von %d, %d neu", "in corso: %d di %d, %d nuove", "en curso: %d de %d, %d nuevas", "en cours : %d sur %d, %d nouvelles", "идёт: %d из %d, новых %d", "يعمل: %d من %d، %d جديدة"),
	"Last run": ("Letzter Lauf", "Ultima esecuzione", "Última ejecución", "Dernier passage", "Последний запуск", "آخر تشغيل"),
	"%d channels, %d titles": ("%d Sender, %d Titel", "%d canali, %d titoli", "%d canales, %d títulos", "%d chaînes, %d titres", "%d каналов, %d названий", "%d قناة، %d عنوانًا"),
	"Newly loaded": ("Neu geladen", "Nuove", "Nuevas", "Nouvelles", "Загружено новых", "جديدة"),
	"%d pictures, done %s": ("%d Bilder, fertig %s", "%d immagini, finito %s", "%d imágenes, fin %s", "%d images, fini %s", "%d картинок, готово %s", "%d صورة، انتهى %s"),
	"Not finished: the box was restarted or switched off. It goes on by itself a few minutes after the start.": ("Nicht fertig: Die Box wurde neu gestartet oder ausgeschaltet. Es geht wenige Minuten nach dem Start von selbst weiter.", "Non terminato: il box è stato riavviato o spento. Riprende da solo pochi minuti dopo l'avvio.", "Sin terminar: el receptor se reinició o se apagó. Continúa solo unos minutos después del arranque.", "Inachevé : le récepteur a été redémarré ou éteint. Il reprend tout seul quelques minutes après le démarrage.", "Не завершено: ресивер был перезапущен или выключен. Продолжится само через несколько минут после запуска.", "لم يكتمل: أُعيد تشغيل الجهاز أو أُطفئ. يُستأنف تلقائياً بعد دقائق من التشغيل."),
	"interrupted": ("abgebrochen oder läuft nicht mehr", "interrotto", "interrumpido", "interrompu", "прервано", "توقف"),
	"none noted yet": ("noch keiner festgehalten", "nessuna ancora", "ninguna aún", "aucun pour l'instant", "пока нет", "لا شيء بعد"),
	"Next run": ("Nächster Lauf", "Prossima esecuzione", "Próxima ejecución", "Prochain passage", "Следующий запуск", "التشغيل القادم"),
	"today": ("heute", "oggi", "hoy", "aujourd'hui", "сегодня", "اليوم"),
	"tomorrow": ("morgen", "domani", "mañana", "demain", "завтра", "غدًا"),
	"Last cleaned": ("Zuletzt gelöscht", "Ultima pulizia", "Última limpieza", "Dernier nettoyage", "Последняя очистка", "آخر تنظيف"),
	"%d pictures, %s": ("%d Bilder, %s", "%d immagini, %s", "%d imágenes, %s", "%d images, %s", "%d картинок, %s", "%d صورة، %s"),
	"checked %s, nothing to remove": ("geprüft %s, nichts zu löschen", "controllato %s, niente da rimuovere", "revisado %s, nada que borrar", "vérifié %s, rien à supprimer", "проверено %s, удалять нечего", "فُحص %s، لا شيء للحذف"),
	"not yet": ("noch nicht", "non ancora", "aún no", "pas encore", "ещё нет", "ليس بعد"),
	"Saved": ("Gespeichert", "Salvato", "Guardado", "Enregistré", "Сохранено", "تم الحفظ"),
	"Cleaning up …": ("Räume auf …", "Pulizia …", "Limpiando …", "Nettoyage …", "Очистка …", "جارٍ التنظيف …"),
	"Removed: %d pictures, %d MB": ("Gelöscht: %d Bilder, %d MB", "Rimosse: %d immagini, %d MB", "Borradas: %d imágenes, %d MB", "Supprimées : %d images, %d Mo", "Удалено: %d картинок, %d МБ", "حُذفت: %d صورة، %d م.ب"),
	"Shown is what this infobar has: %s.": ("Gezeigt wird, was diese Infoleiste hat: %s.", "È mostrato ciò che ha questa barra: %s.", "Se muestra lo que tiene esta barra: %s.", "Est affiché ce que cette barre possède : %s.", "Показано то, что есть в этой панели: %s.", "يظهر ما يحتويه هذا الشريط: %s."),
	"Another infobar can offer other rows. What is not listed here keeps its setting.": ("Eine andere Infoleiste kann andere Zeilen anbieten. Was hier nicht steht, behält seine Einstellung.", "Un'altra barra può offrire altre righe. Ciò che non è elencato mantiene la sua impostazione.", "Otra barra puede ofrecer otras filas. Lo que no aparece conserva su ajuste.", "Une autre barre peut proposer d'autres lignes. Ce qui n'est pas listé garde son réglage.", "Другая панель может предлагать другие строки. Чего здесь нет, сохраняет свою настройку.", "شريط آخر قد يعرض صفوفًا أخرى. ما لا يظهر هنا يحتفظ بإعداده."),
	"Pictures of the programme": ("Bilder der Sendung", "Immagini del programma", "Imágenes del programa", "Images du programme", "Картинки передачи", "صور البرنامج"),
	"Backdrop": ("Hintergrundbild", "Sfondo", "Fondo", "Arrière-plan", "Фон", "خلفية"),
	"Poster instead of the logo": ("Poster statt Senderlogo", "Poster al posto del logo", "Póster en lugar del logo", "Affiche à la place du logo", "Постер вместо логотипа", "ملصق بدل الشعار"),
	"Backdrop and poster": ("Hintergrundbild und Poster", "Sfondo e poster", "Fondo y póster", "Arrière-plan et affiche", "Фон и постер", "خلفية وملصق"),
	"None": ("Keine", "Nessuna", "Ninguna", "Aucune", "Нет", "بدون"),
	"Loading ahead fetches the pictures of the coming programmes once a day, so they are there when you zap.": ("Das Vorab-Laden holt einmal am Tag die Bilder der kommenden Sendungen. So sind sie beim Zappen schon da.", "Il caricamento anticipato scarica una volta al giorno le immagini dei prossimi programmi, così sono pronte quando cambi canale.", "La carga anticipada descarga una vez al día las imágenes de los próximos programas, para que estén listas al zapear.", "Le préchargement récupère une fois par jour les images des programmes à venir : elles sont là quand vous zappez.", "Предзагрузка раз в день получает картинки ближайших передач, чтобы они были готовы при переключении.", "التحميل المسبق يجلب مرة يوميًا صور البرامج القادمة لتكون جاهزة عند التنقل."),
	"A picture nobody needed in the time set is removed. When the store is full, the ones unused longest go first.": ("Ein Bild, das in der eingestellten Zeit niemand gebraucht hat, wird gelöscht. Ist die Ablage voll, gehen die am längsten unbenutzten zuerst.", "Un'immagine non usata nel tempo impostato viene rimossa. Se l'archivio è pieno, prima quelle inutilizzate da più tempo.", "Una imagen que nadie necesitó en el tiempo fijado se borra. Si el almacén está lleno, primero las que llevan más sin usarse.", "Une image dont personne n'a eu besoin pendant la durée fixée est supprimée. Si la réserve est pleine, les plus anciennes inutilisées partent d'abord.", "Картинка, не понадобившаяся за заданное время, удаляется. Если хранилище заполнено, первыми уходят дольше всего не использованные.", "الصورة التي لم يحتجها أحد خلال المدة المحددة تُحذف. عند امتلاء المخزن تُحذف الأقدم استخدامًا أولًا."),
	"A store of this size never lies in the flash of the box.": ("Eine Ablage dieser Größe liegt nie im Flash der Box.", "Un archivio di queste dimensioni non sta mai nella flash del box.", "Un almacén de este tamaño nunca está en la flash del receptor.", "Une réserve de cette taille n'est jamais dans la flash du récepteur.", "Хранилище такого размера никогда не лежит во флеш-памяти.", "مخزن بهذا الحجم لا يكون أبدًا في ذاكرة الجهاز."),
	"no drive": ("kein Laufwerk", "nessun disco", "sin unidad", "pas de disque", "нет диска", "لا يوجد قرص"),
	"Used": ("Belegt", "Occupato", "Ocupado", "Occupé", "Занято", "المستخدم"),
	"Loading ahead fetches the pictures of the coming programmes at the hour set, as often as chosen. So they are there when you zap.": ("Das Vorab-Laden holt zur eingestellten Stunde die Bilder der kommenden Sendungen, so oft wie gewählt. So sind sie beim Zappen schon da.", "Il caricamento anticipato scarica all'ora impostata le immagini dei prossimi programmi, con la frequenza scelta. Così sono pronte quando cambi canale.", "La carga anticipada descarga a la hora fijada las imágenes de los próximos programas, con la frecuencia elegida. Así están listas al zapear.", "Le préchargement récupère à l'heure réglée les images des programmes à venir, à la fréquence choisie. Elles sont là quand vous zappez.", "Предзагрузка в заданный час получает картинки ближайших передач с выбранной частотой. Они готовы при переключении.", "التحميل المسبق يجلب في الساعة المحددة صور البرامج القادمة بالتكرار المختار، لتكون جاهزة عند التنقل."),
	"Running: %d of %d pictures checked, %d already there, %d newly loaded.": ("Läuft: %d von %d Bildern geprüft, %d schon vorhanden, %d neu geladen.", "In corso: %d di %d immagini controllate, %d già presenti, %d nuove.", "En curso: %d de %d imágenes revisadas, %d ya presentes, %d nuevas.", "En cours : %d images sur %d vérifiées, %d déjà présentes, %d nouvelles.", "Идёт: проверено %d из %d картинок, уже есть %d, новых %d.", "يعمل: فُحصت %d من %d صورة، %d موجودة، %d جديدة."),
	"Running: %d of %d pictures checked, %d newly loaded.": ("Läuft: %d von %d Bildern geprüft, %d neu geladen.", "In corso: %d di %d immagini controllate, %d nuove.", "En curso: %d de %d imágenes revisadas, %d nuevas.", "En cours : %d images sur %d vérifiées, %d nouvelles.", "Идёт: проверено %d из %d картинок, новых %d.", "يعمل: فُحصت %d من %d صورة، %d جديدة."),
	"%d new pictures, done at %s": ("%d neue Bilder, fertig um %s", "%d immagini nuove, finito alle %s", "%d imágenes nuevas, terminado a las %s", "%d nouvelles images, terminé à %s", "%d новых картинок, готово в %s", "%d صورة جديدة، انتهى في %s"),
	"Not finished: the box was restarted or switched off.": ("Nicht beendet: Die Box wurde neu gestartet oder ausgeschaltet.", "Non terminato: il box è stato riavviato o spento.", "No terminado: el receptor se reinició o apagó.", "Non terminé : le récepteur a été redémarré ou éteint.", "Не завершено: приёмник был перезапущен или выключен.", "لم يكتمل: أُعيد تشغيل الجهاز أو أُطفئ."),
	"No run noted yet. Yellow starts one now.": ("Noch kein Lauf festgehalten. Gelb startet jetzt einen.", "Nessuna esecuzione registrata. Il giallo ne avvia una.", "Aún no hay ejecuciones. El amarillo inicia una.", "Aucun passage noté. Le jaune en lance un.", "Запусков ещё не было. Жёлтая кнопка запускает.", "لا تشغيل مسجل بعد. الأصفر يبدأ واحدًا الآن."),
	"Cleaning up": ("Aufräumen", "Pulizia", "Limpieza", "Nettoyage", "Очистка", "التنظيف"),
	"Last removed %s:  %d pictures, %s": ("Zuletzt gelöscht %s:  %d Bilder, %s", "Ultima rimozione %s:  %d immagini, %s", "Último borrado %s:  %d imágenes, %s", "Dernière suppression %s :  %d images, %s", "Последнее удаление %s:  %d картинок, %s", "آخر حذف %s:  %d صورة، %s"),
	"Last checked %s": ("Zuletzt geprüft %s", "Ultimo controllo %s", "Última revisión %s", "Dernière vérification %s", "Последняя проверка %s", "آخر فحص %s"),
	"Last checked %s:  nothing to remove.": ("Zuletzt geprüft %s:  nichts zu löschen.", "Ultimo controllo %s:  niente da rimuovere.", "Última revisión %s:  nada que borrar.", "Dernière vérification %s :  rien à supprimer.", "Последняя проверка %s:  удалять нечего.", "آخر فحص %s:  لا شيء للحذف."),
	"Not checked yet. It runs after every loading ahead, or with Blue.": ("Noch nicht geprüft. Aufgeräumt wird nach jedem Vorab-Laden oder mit Blau.", "Non ancora controllato. Avviene dopo ogni caricamento o con il blu.", "Aún sin revisar. Se hace tras cada carga o con el azul.", "Pas encore vérifié. Cela se fait après chaque préchargement ou avec le bleu.", "Ещё не проверялось. Выполняется после каждой предзагрузки или синей кнопкой.", "لم يُفحص بعد. يعمل بعد كل تحميل مسبق أو بالأزرق."),
	"Started: pictures for %d programmes.": ("Gestartet: Bilder für %d Sendungen.", "Avviato: immagini per %d programmi.", "Iniciado: imágenes para %d programas.", "Lancé : images pour %d programmes.", "Запущено: картинки для %d передач.", "بدأ: صور لـ %d برنامجًا."),
	"It runs in the background, also when you leave this page. A notice appears when it is done.": ("Das läuft im Hintergrund weiter, auch wenn du die Seite verlässt. Am Ende erscheint eine kurze Meldung.", "Continua in background anche se lasci la pagina. Alla fine appare un avviso.", "Sigue en segundo plano aunque salgas de la página. Al terminar aparece un aviso.", "Cela continue en arrière-plan même si vous quittez la page. Un message s'affiche à la fin.", "Работает в фоне, даже если закрыть страницу. В конце появится сообщение.", "يستمر في الخلفية حتى لو غادرت الصفحة. تظهر رسالة عند الانتهاء."),
	"Loading ahead is done: %d new pictures.": ("Vorab-Laden fertig: %d neue Bilder.", "Caricamento anticipato terminato: %d immagini nuove.", "Carga anticipada terminada: %d imágenes nuevas.", "Préchargement terminé : %d nouvelles images.", "Предзагрузка завершена: новых картинок %d.", "انتهى التحميل المسبق: %d صورة جديدة."),
	"Nothing to remove: every picture was needed in the time set, and the store is below its limit.": ("Nichts zu löschen: Jedes Bild wurde in der eingestellten Zeit gebraucht, und die Ablage liegt unter ihrer Grenze.", "Niente da rimuovere: ogni immagine è stata usata nel tempo impostato e l'archivio è sotto il limite.", "Nada que borrar: cada imagen se usó en el tiempo fijado y el almacén está bajo su límite.", "Rien à supprimer : chaque image a servi pendant la durée fixée et la réserve est sous sa limite.", "Удалять нечего: все картинки были нужны в заданное время, и хранилище ниже предела.", "لا شيء للحذف: كل صورة استُخدمت خلال المدة المحددة والمخزن دون حدّه."),
	"About %d min left.": ("Noch etwa %d Min.", "Ancora circa %d min.", "Quedan unos %d min.", "Encore environ %d min.", "Осталось около %d мин.", "بقي نحو %d دقيقة."),
	"About %d h left.": ("Noch etwa %d Std.", "Ancora circa %d h.", "Quedan unas %d h.", "Encore environ %d h.", "Осталось около %d ч.", "بقي نحو %d ساعة."),
	"Corner card": ("Eck-Karte", "Scheda d'angolo", "Tarjeta de esquina", "Carte d'angle", "Угловая карточка", "بطاقة زاوية"),
	"Poster page at the right edge": ("Plakat-Seite am rechten Rand", "Pagina locandina sul bordo destro", "Página de póster en el borde derecho", "Page affiche au bord droit", "Страница с постером у правого края", "صفحة ملصق على الحافة اليمنى"),
	"With poster and short text": ("Mit Poster und Kurztext", "Con locandina e testo", "Con póster y texto", "Avec affiche et texte", "С постером и текстом", "مع ملصق ونص"),
	"Text only": ("Nur Text", "Solo testo", "Solo texto", "Texte seul", "Только текст", "نص فقط"),
	"Wide list without image": ("Breite Liste ohne Bild", "Lista larga senza immagine", "Lista ancha sin imagen", "Liste large sans image", "Широкий список", "قائمة عريضة"),
	"Portrait poster": ("Hochformat-Poster", "Locandina verticale", "Póster vertical", "Affiche portrait", "Вертикальный постер", "ملصق عمودي"),
	"Marked folder": ("Markierter Ordner", "Cartella selezionata", "Carpeta marcada", "Dossier sélectionné", "Выбранная папка", "المجلد المحدد"),
	"With its channels": ("Mit seinen Sendern", "Con i suoi canali", "Con sus canales", "Avec ses chaînes", "С каналами", "مع قنواته"),
	"Set up Lumen": ("Lumen einrichten", "Configura Lumen", "Configurar Lumen", "Configurer Lumen", "Настройка Lumen", "إعداد Lumen"),
	"Weather": ("Wetter", "Meteo", "Tiempo", "Météo", "Погода", "الطقس"),
	"Weather place": ("Wetter-Ort", "Località meteo", "Lugar del tiempo", "Lieu météo", "Место для погоды", "مكان الطقس"),
	"For which place should Lumen show the weather? Without a place the weather stays empty, unless one is set in the OpenATV weather.": ("Für welchen Ort soll Lumen das Wetter zeigen? Ohne Ort bleibt das Wetter leer, außer im OpenATV-Wetter ist einer gesetzt.", "Per quale località Lumen deve mostrare il meteo? Senza località il meteo resta vuoto, a meno che non sia impostata nel meteo di OpenATV.", "¿Para qué lugar debe mostrar Lumen el tiempo? Sin lugar el tiempo queda vacío, salvo que haya uno en el tiempo de OpenATV.", "Pour quel lieu Lumen doit-il afficher la météo ? Sans lieu la météo reste vide, sauf si un lieu est réglé dans la météo d’OpenATV.", "Для какого места Lumen должен показывать погоду? Без места погода остаётся пустой, если оно не задано в погоде OpenATV.", "لأي مكان يعرض Lumen الطقس؟ بدون مكان يبقى الطقس فارغًا، إلا إذا كان محددًا في طقس OpenATV."),
	"Enter the place": ("Ort eingeben", "Inserisci la località", "Introducir el lugar", "Saisir le lieu", "Ввести место", "إدخال المكان"),
	"Continue without a place": ("Ohne Ort weiter", "Continua senza località", "Continuar sin lugar", "Continuer sans lieu", "Продолжить без места", "المتابعة بدون مكان"),
	"Keep %s": ("%s behalten", "Mantieni %s", "Mantener %s", "Garder %s", "Оставить %s", "الإبقاء على %s"),
	"Place, for example Stuttgart": ("Ort, zum Beispiel Stuttgart", "Località, per esempio Stuttgart", "Lugar, por ejemplo Stuttgart", "Lieu, par exemple Stuttgart", "Место, например Stuttgart", "المكان، مثلًا Stuttgart"),
	"Searching ...": ("Suche ...", "Ricerca ...", "Buscando ...", "Recherche ...", "Поиск ...", "جارٍ البحث ..."),
	"No place found.": ("Kein Ort gefunden.", "Nessuna località trovata.", "No se encontró ningún lugar.", "Aucun lieu trouvé.", "Место не найдено.", "لم يُعثر على مكان."),
	"The search did not answer. Check the internet connection.": ("Die Suche hat nicht geantwortet. Prüfe die Internetverbindung.", "La ricerca non ha risposto. Controlla la connessione a internet.", "La búsqueda no respondió. Comprueba la conexión a internet.", "La recherche n’a pas répondu. Vérifiez la connexion internet.", "Поиск не ответил. Проверьте подключение к интернету.", "لم يستجب البحث. تحقق من اتصال الإنترنت."),
	"Which place?": ("Welcher Ort?", "Quale località?", "¿Qué lugar?", "Quel lieu ?", "Какое место?", "أي مكان؟"),
	"Weather for %s": ("Wetter für %s", "Meteo per %s", "Tiempo para %s", "Météo pour %s", "Погода для %s", "الطقس في %s"),
	"Lumen finds posters for series and the public channels by itself. A free key from themoviedb.org adds films and ratings. It is optional.": ("Poster für Serien und die öffentlich-rechtlichen Sender findet Lumen von selbst. Ein kostenloser Schlüssel von themoviedb.org bringt Filme und Bewertungen dazu. Er ist freiwillig.", "Lumen trova da solo le locandine delle serie e dei canali pubblici. Una chiave gratuita di themoviedb.org aggiunge film e valutazioni. È facoltativa.", "Lumen encuentra por sí mismo los pósteres de series y canales públicos. Una clave gratuita de themoviedb.org añade películas y valoraciones. Es opcional.", "Lumen trouve lui-même les affiches des séries et des chaînes publiques. Une clé gratuite de themoviedb.org ajoute films et notes. Elle est facultative.", "Постеры сериалов и общественных каналов Lumen находит сам. Бесплатный ключ themoviedb.org добавляет фильмы и оценки. Он необязателен.", "يجد Lumen ملصقات المسلسلات والقنوات العامة بنفسه. مفتاح مجاني من themoviedb.org يضيف الأفلام والتقييمات. هو اختياري."),
	"Enter a TMDB key": ("TMDB-Schlüssel eingeben", "Inserisci una chiave TMDB", "Introducir una clave TMDB", "Saisir une clé TMDB", "Ввести ключ TMDB", "إدخال مفتاح TMDB"),
	"Continue without a key": ("Ohne Schlüssel weiter", "Continua senza chiave", "Continuar sin clave", "Continuer sans clé", "Продолжить без ключа", "المتابعة بدون مفتاح"),
	"A key is already set. After a new image Lumen brings it back from its backup on your drive.": (
		"Ein Schlüssel ist schon gesetzt. Nach einem neuen Image holt Lumen ihn aus seiner Sicherung auf deinem Laufwerk zurück.",
		"Una chiave è già impostata. Dopo una nuova immagine Lumen la recupera dal suo backup sul tuo disco.",
		"Ya hay una clave guardada. Tras una imagen nueva, Lumen la recupera de su copia en tu unidad.",
		"Une clé est déjà enregistrée. Après une nouvelle image, Lumen la récupère depuis sa sauvegarde sur votre disque.",
		"Ключ уже задан. После новой прошивки Lumen возвращает его из резервной копии на вашем накопителе.",
		"يوجد مفتاح محفوظ بالفعل. بعد صورة جديدة يستعيده Lumen من نسخته الاحتياطية على قرصك."),
	"Keep the key that is set": ("Gesetzten Schlüssel behalten", "Mantieni la chiave impostata", "Mantener la clave guardada", "Garder la clé enregistrée", "Оставить заданный ключ", "الإبقاء على المفتاح المحفوظ"),
	"That does not look like a TMDB key. Nothing was saved.": ("Das sieht nicht nach einem TMDB-Schlüssel aus. Nichts gespeichert.", "Non sembra una chiave TMDB. Nulla è stato salvato.", "No parece una clave TMDB. No se guardó nada.", "Cela ne ressemble pas à une clé TMDB. Rien n’a été enregistré.", "Это не похоже на ключ TMDB. Ничего не сохранено.", "هذا لا يبدو مفتاح TMDB. لم يُحفظ شيء."),
	"TMDB key saved.": ("TMDB-Schlüssel gespeichert.", "Chiave TMDB salvata.", "Clave TMDB guardada.", "Clé TMDB enregistrée.", "Ключ TMDB сохранён.", "تم حفظ مفتاح TMDB."),
	"Your choice matches what is already built. Nothing has to be built, the weather place and the key are saved.": ("Deine Auswahl entspricht dem, was schon gebaut ist. Es muss nichts neu gebaut werden, Wetter-Ort und Schlüssel sind gespeichert.", "La tua scelta corrisponde a ciò che è già costruito. Non serve ricostruire, località meteo e chiave sono salvate.", "Tu elección coincide con lo ya construido. No hay que construir nada, el lugar del tiempo y la clave están guardados.", "Votre choix correspond à ce qui est déjà construit. Rien à reconstruire, le lieu météo et la clé sont enregistrés.", "Ваш выбор совпадает с уже собранным. Пересборка не нужна, место для погоды и ключ сохранены.", "اختيارك يطابق ما هو مبني بالفعل. لا حاجة لإعادة البناء، ومكان الطقس والمفتاح محفوظان."),
	"Done": ("Fertig", "Fine", "Listo", "Terminé", "Готово", "تم"),
	"Setup assistant": ("Einrichtungsassistent", "Configurazione guidata", "Asistente de configuración", "Assistant de configuration", "Мастер настройки", "مساعد الإعداد"),
	"Welcome": ("Willkommen", "Benvenuto", "Bienvenido", "Bienvenue", "Добро пожаловать", "مرحبًا"),
	"Posters": ("Poster", "Locandine", "Pósteres", "Affiches", "Постеры", "الملصقات"),
	"Overview": ("Übersicht", "Riepilogo", "Resumen", "Récapitulatif", "Обзор", "الملخص"),
	"Let's go": ("Los geht es", "Iniziamo", "Empezar", "C’est parti", "Начать", "لنبدأ"),
	"Continue with the defaults": ("Mit den Vorgaben weitermachen", "Continua con le impostazioni predefinite", "Seguir con los valores por defecto", "Continuer avec les réglages par défaut", "Оставить настройки по умолчанию", "المتابعة بالإعدادات الافتراضية"),
	"Continue": ("Weiter", "Avanti", "Continuar", "Continuer", "Далее", "متابعة"),
	"Back": ("Zurück", "Indietro", "Atrás", "Retour", "Назад", "رجوع"),
	"Later": ("Später", "Più tardi", "Más tarde", "Plus tard", "Позже", "لاحقًا"),
	"Start": ("Start", "Avvia", "Empezar", "Démarrer", "Начать", "ابدأ"),
	"Apply": ("Übernehmen", "Applica", "Aplicar", "Appliquer", "Применить", "تطبيق"),
	"Apply and build": ("Übernehmen und bauen", "Applica e ricostruisci", "Aplicar y reconstruir", "Appliquer et reconstruire", "Применить и собрать", "تطبيق وإعادة البناء"),
	"Leave without a change": ("Ohne Änderung beenden", "Esci senza modifiche", "Salir sin cambios", "Quitter sans modification", "Выйти без изменений", "الخروج دون تغيير"),
	"Lumen is installed and runs with its defaults. In a few steps you choose how it should look. Everything can be changed later under Extensions › Lumen.": (
		"Lumen ist installiert und läuft mit den Vorgaben. In ein paar Schritten wählst du, wie es aussehen soll. Alles lässt sich später unter Erweiterungen › Lumen ändern.",
		"Lumen è installato e funziona con le impostazioni predefinite. In pochi passi scegli l’aspetto. Tutto si può cambiare più tardi in Estensioni › Lumen.",
		"Lumen está instalado y funciona con los valores por defecto. En pocos pasos eliges su aspecto. Todo se puede cambiar después en Extensiones › Lumen.",
		"Lumen est installé et fonctionne avec ses réglages par défaut. En quelques étapes, vous choisissez son apparence. Tout reste modifiable dans Extensions › Lumen.",
		"Lumen установлен и работает с настройками по умолчанию. За несколько шагов вы выберете его вид. Всё можно изменить позже в Расширения › Lumen.",
		"تم تثبيت Lumen ويعمل بالإعدادات الافتراضية. في بضع خطوات تختار مظهره. يمكن تغيير كل شيء لاحقًا من الإضافات › Lumen."),
	"The accent colour of the selection, the symbols and the bars.": ("Die Akzentfarbe für Auswahl, Symbole und Balken.", "Il colore di accento per selezione, simboli e barre.", "El color de acento de la selección, los símbolos y las barras.", "La couleur d’accent de la sélection, des symboles et des barres.", "Акцентный цвет выделения, значков и полос.", "لون التمييز للتحديد والرموز والأشرطة."),
	"What appears when you switch channels.": ("Was beim Umschalten erscheint.", "Ciò che appare quando cambi canale.", "Lo que aparece al cambiar de canal.", "Ce qui s’affiche quand vous changez de chaîne.", "Что появляется при переключении каналов.", "ما يظهر عند تبديل القنوات."),
	"What stands to the right of the channels.": ("Was rechts neben den Sendern steht.", "Ciò che sta a destra dei canali.", "Lo que hay a la derecha de los canales.", "Ce qui se trouve à droite des chaînes.", "Что находится справа от каналов.", "ما يظهر على يمين القنوات."),
	"Lumen finds posters for series and for the public channels by itself. Films need a free TMDB key. You enter it later under Extensions › Lumen › More.": (
		"Poster für Serien und für die Öffentlich-Rechtlichen findet Lumen von selbst. Für Filme braucht es einen kostenlosen TMDB-Schlüssel. Den trägst du später unter Erweiterungen › Lumen › Mehr ein.",
		"Lumen trova da solo le locandine delle serie e dei canali pubblici. Per i film serve una chiave TMDB gratuita, da inserire più tardi in Estensioni › Lumen › Altro.",
		"Lumen encuentra por sí solo los pósteres de las series y de los canales públicos. Para las películas hace falta una clave TMDB gratuita, que se introduce después en Extensiones › Lumen › Más.",
		"Lumen trouve seul les affiches des séries et des chaînes publiques. Pour les films, il faut une clé TMDB gratuite, à saisir plus tard dans Extensions › Lumen › Plus.",
		"Постеры сериалов и общественных каналов Lumen находит сам. Для фильмов нужен бесплатный ключ TMDB, его вводят позже в Расширения › Lumen › Ещё.",
		"يجد Lumen ملصقات المسلسلات والقنوات العامة بنفسه. للأفلام يلزم مفتاح TMDB مجاني يُدخَل لاحقًا من الإضافات › Lumen › المزيد."),
	"Lumen is now built once with your choice, that takes about a minute. Then the interface restarts.": (
		"Lumen wird jetzt einmal mit deiner Auswahl gebaut, das dauert etwa eine Minute. Danach startet die Oberfläche neu.",
		"Ora Lumen viene ricostruito una volta con la tua scelta, ci vuole circa un minuto. Poi l’interfaccia si riavvia.",
		"Ahora Lumen se reconstruye una vez con tu elección, tarda cerca de un minuto. Después se reinicia la interfaz.",
		"Lumen est maintenant reconstruit une fois avec votre choix, cela prend environ une minute. L’interface redémarre ensuite.",
		"Сейчас Lumen будет один раз собран с вашим выбором, это займёт около минуты. Затем интерфейс перезапустится.",
		"سيُعاد بناء Lumen الآن مرة واحدة باختيارك، ويستغرق ذلك نحو دقيقة. ثم تُعاد تشغيل الواجهة."),
	"Without poster": ("Ohne Poster", "Senza locandina", "Sin póster", "Sans affiche", "Без постера", "بدون ملصق"),
	"How the infobar shows how far the programme has run.": ("Wie die Infoleiste zeigt, wie weit die Sendung gelaufen ist.", "Come la barra mostra a che punto è il programma.", "Cómo muestra la barra cuánto ha avanzado el programa.", "Comment la barre montre l’avancement de l’émission.", "Как инфопанель показывает, сколько прошло от передачи.", "كيف يعرض الشريط مقدار ما مضى من البرنامج."),
	"What a second press of OK shows: now and next with the description.": ("Was ein zweiter Druck auf OK zeigt: jetzt und danach mit Beschreibung.", "Ciò che mostra una seconda pressione di OK: ora e dopo con la descrizione.", "Lo que muestra una segunda pulsación de OK: ahora y después con la descripción.", "Ce qu’affiche un second appui sur OK : maintenant et ensuite avec la description.", "Что показывает второе нажатие OK: сейчас и далее с описанием.", "ما يعرضه الضغط الثاني على OK: الآن والتالي مع الوصف."),
	"The page of one programme, opened with INFO.": ("Die Seite einer Sendung, geöffnet mit INFO.", "La pagina di un programma, aperta con INFO.", "La página de un programa, abierta con INFO.", "La page d’une émission, ouverte avec INFO.", "Страница одной передачи, открывается кнопкой INFO.", "صفحة برنامج واحد، تُفتح بزر INFO."),
	"The programme of one channel as a list.": ("Das Programm eines Senders als Liste.", "Il programma di un canale come elenco.", "La programación de un canal como lista.", "Le programme d’une chaîne sous forme de liste.", "Программа одного канала списком.", "برنامج قناة واحدة كقائمة."),
	"Load pictures ahead": ("Bilder vorab laden", "Carica le immagini in anticipo", "Cargar las imágenes por adelantado", "Charger les images à l’avance", "Загружать картинки заранее", "تحميل الصور مسبقًا"),
	"Bouquets for loading ahead": ("Bouquets für das Vorab-Laden", "Bouquet per il caricamento anticipato", "Bouquets para la carga anticipada", "Bouquets pour le chargement à l’avance", "Букеты для загрузки заранее", "الباقات للتحميل المسبق"),
	"Only the bouquet on screen": ("Nur das Bouquet auf dem Bildschirm", "Solo il bouquet a schermo", "Solo el bouquet en pantalla", "Seulement le bouquet à l’écran", "Только букет на экране", "الباقة المعروضة فقط"),
	"Bouquets to load ahead": ("Bouquets zum Vorausladen", "Bouquet da precaricare", "Bouquets a precargar", "Bouquets à précharger", "Букеты для загрузки", "الباقات للتحميل المسبق"),
	"The current one": ("Nur das aktuelle", "Solo quello attuale", "Solo el actual", "Seulement l'actuel", "Только текущий", "الحالية فقط"),
	"All": ("Alle", "Tutti", "Todos", "Tous", "Все", "الكل"),
	"%d chosen": ("%d gewählt", "%d scelti", "%d elegidos", "%d choisis", "выбрано: %d", "%d مختارة"),
	"All bouquets": ("Alle Bouquets", "Tutti i bouquet", "Todos los bouquets", "Tous les bouquets", "Все букеты", "كل الباقات"),
	"Done": ("Fertig", "Fatto", "Listo", "Terminé", "Готово", "تم"),
	"Tall, with backdrop and guide": ("Hoch, mit Hintergrundbild und Programm", "Alta, con sfondo e guida", "Alta, con fondo y guía", "Haute, avec arrière-plan et guide", "Высокая, с фоном и программой", "مرتفع، مع خلفية ودليل"),
	"Weather in the infobars": ("Wetter in den Infoleisten", "Meteo nelle barre info", "Tiempo en las barras de info", "Météo dans les barres d’info", "Погода в инфопанелях", "الطقس في أشرطة المعلومات"),
	"Load pictures ahead now": ("Bilder jetzt vorab laden", "Carica ora le immagini in anticipo", "Cargar ahora las imágenes por adelantado", "Charger les images à l’avance maintenant", "Загрузить картинки заранее сейчас", "تحميل الصور مسبقًا الآن"),
	"Load ahead how often": ("Wie oft vorausladen", "Ogni quanto caricare in anticipo", "Con qué frecuencia cargar por adelantado", "Fréquence du chargement anticipé", "Как часто загружать заранее", "عدد مرات التحميل المسبق"),
	"Every day": ("Jeden Tag", "Ogni giorno", "Cada día", "Chaque jour", "Каждый день", "كل يوم"),
	"Every %s days": ("Alle %s Tage", "Ogni %s giorni", "Cada %s días", "Tous les %s jours", "Каждые %s дн.", "كل %s أيام"),
	"Once a week": ("Einmal pro Woche", "Una volta a settimana", "Una vez por semana", "Une fois par semaine", "Раз в неделю", "مرة في الأسبوع"),
	"1 day": ("1 Tag", "1 giorno", "1 día", "1 jour", "1 дня", "يوم واحد"),
	"All rows are back at the standard. Green applies it.": ("Alle Zeilen stehen wieder auf Standard. Grün übernimmt es.", "Tutte le righe sono tornate allo standard. Il verde lo applica.", "Todas las filas vuelven al estándar. El verde lo aplica.", "Toutes les lignes sont revenues au standard. Le vert l'applique.", "Все строки снова стандартные. Зелёная применяет.", "عادت كل الصفوف إلى الوضع القياسي. الأخضر يطبّقه."),
	"Lumen: search poster again": ("Lumen: Poster neu suchen", "Lumen: cerca di nuovo il poster", "Lumen: buscar póster de nuevo", "Lumen : chercher l'affiche à nouveau", "Lumen: искать постер заново", "Lumen: البحث عن الملصق مجددًا"),
	"Searching pictures again for: %s": ("Bilder werden neu gesucht für: %s", "Nuova ricerca immagini per: %s", "Buscando imágenes de nuevo para: %s", "Nouvelle recherche d'images pour : %s", "Повторный поиск изображений: %s", "إعادة البحث عن الصور لـ: %s"),
	"This channel has no programme data, so there is nothing to search for.": ("Dieser Sender hat keine Programmdaten, es gibt nichts zu suchen.", "Questo canale non ha dati sul programma, non c'è nulla da cercare.", "Este canal no tiene datos de programa, no hay nada que buscar.", "Cette chaîne n'a pas de données de programme, rien à chercher.", "У этого канала нет данных о программе, искать нечего.", "لا توجد بيانات برنامج لهذه القناة، فلا يوجد ما يُبحث عنه."),
	"Daily at %s": ("Täglich um %s", "Ogni giorno alle %s", "Cada día a las %s", "Chaque jour à %s", "Ежедневно в %s", "يوميًا عند %s"),
	"Pictures for %d programmes are loaded in the background. That can take a while.": ("Bilder für %d Sendungen werden im Hintergrund geladen. Das kann eine Weile dauern.", "Le immagini di %d programmi vengono caricate in background. Può richiedere un po’.", "Las imágenes de %d programas se cargan en segundo plano. Puede tardar un rato.", "Les images de %d émissions sont chargées en arrière-plan. Cela peut prendre un moment.", "Картинки для %d передач загружаются в фоне. Это может занять время.", "يجري تحميل صور %d برنامجًا في الخلفية. قد يستغرق ذلك بعض الوقت."),
	"Nothing to load: no programme data for this bouquet.": ("Nichts zu laden: keine Programmdaten für dieses Bouquet.", "Niente da caricare: nessun dato di programma per questo bouquet.", "Nada que cargar: no hay datos de programación para este bouquet.", "Rien à charger : pas de données de programme pour ce bouquet.", "Нечего загружать: нет программы для этого букета.", "لا شيء للتحميل: لا توجد بيانات برامج لهذه الباقة."),
	"Loading pictures ahead needs a hard disk, SSD or USB stick as poster storage. The memory of the box is too small for several hundred pictures and would wear out. Connect a drive and choose it under Poster storage.": ("Bilder vorab laden braucht eine Festplatte, SSD oder einen USB-Stick als Poster-Ablage. Der Speicher der Box ist für mehrere hundert Bilder zu klein und würde sich abnutzen. Schließe ein Laufwerk an und wähle es unter Poster-Ablage.", "Il caricamento anticipato richiede un disco rigido, un SSD o una chiavetta USB come archivio locandine. La memoria del box è troppo piccola per centinaia di immagini e si usurerebbe. Collega un’unità e sceglila in Archivio locandine.", "La carga anticipada necesita un disco duro, un SSD o una memoria USB como almacén de carteles. La memoria del receptor es demasiado pequeña para cientos de imágenes y se desgastaría. Conecta una unidad y elígela en Almacén de carteles.", "Le chargement à l’avance nécessite un disque dur, un SSD ou une clé USB comme stockage d’affiches. La mémoire du récepteur est trop petite pour des centaines d’images et s’userait. Branchez un support et choisissez-le sous Stockage des affiches.", "Для предварительной загрузки нужен жёсткий диск, SSD или USB-накопитель как хранилище постеров. Память ресивера слишком мала для сотен картинок и изнашивалась бы. Подключите накопитель и выберите его в пункте хранилища постеров.", "التحميل المسبق يحتاج إلى قرص صلب أو SSD أو ذاكرة USB كمخزن للملصقات. ذاكرة الجهاز صغيرة جدًا لمئات الصور وستتآكل. صِل وحدة تخزين واخترها ضمن مخزن الملصقات."),
	"Off": ("Aus", "Spento", "Apagado", "Désactivé", "Выкл.", "إيقاف"),
	"Progress in the infobar": ("Fortschritt in der Infoleiste", "Avanzamento nella barra", "Progreso en la barra", "Progression dans la barre", "Прогресс в инфопанели", "التقدم في الشريط"),
	"Resolution": ("Auflösung", "Risoluzione", "Resolución", "Résolution", "Разрешение", "الدقة"),
	"2560x1440, as drawn": ("2560x1440, wie gezeichnet", "2560x1440, come disegnato", "2560x1440, como dibujado", "2560x1440, comme dessiné", "2560x1440, как нарисовано", "2560x1440، كما رُسم"),
	"1920x1080, scaled down": ("1920x1080, verkleinert", "1920x1080, ridotto", "1920x1080, reducido", "1920x1080, réduit", "1920x1080, уменьшено", "1920x1080، مصغّر"),
	"Lumen is drawn in 2560x1440. Boxes that are slow with it can use 1920x1080.": ("Lumen ist in 2560x1440 gezeichnet. Boxen, die damit träge sind, können 1920x1080 nehmen.", "Lumen è disegnato in 2560x1440. I box lenti possono usare 1920x1080.", "Lumen está dibujado en 2560x1440. Los receptores lentos pueden usar 1920x1080.", "Lumen est dessiné en 2560x1440. Les récepteurs lents peuvent utiliser 1920x1080.", "Lumen нарисован в 2560x1440. Медленные ресиверы могут использовать 1920x1080.", "Lumen مرسوم بدقة 2560x1440. الأجهزة البطيئة يمكنها استخدام 1920x1080."),
	"This image is %s. 2560x1440 needs OpenATV 8.1 or newer, so Lumen runs in 1920x1080 here.": ("Dieses Image ist %s. 2560x1440 braucht OpenATV 8.1 oder neuer, deshalb läuft Lumen hier in 1920x1080.", "Questa immagine è %s. 2560x1440 richiede OpenATV 8.1 o più recente, quindi qui Lumen funziona in 1920x1080.", "Esta imagen es %s. 2560x1440 necesita OpenATV 8.1 o posterior, por eso Lumen funciona aquí en 1920x1080.", "Cette image est %s. 2560x1440 demande OpenATV 8.1 ou plus récent, Lumen tourne donc ici en 1920x1080.", "Этот образ: %s. Для 2560x1440 нужен OpenATV 8.1 или новее, поэтому здесь Lumen работает в 1920x1080.", "هذه الصورة هي %s. دقة 2560x1440 تحتاج OpenATV 8.1 أو أحدث، لذلك يعمل Lumen هنا بدقة 1920x1080."),
	"unknown": ("unbekannt", "sconosciuta", "desconocida", "inconnue", "неизвестен", "غير معروفة"),
	"Thin bar": ("Dünner Balken", "Barra sottile", "Barra fina", "Barre fine", "Тонкая полоса", "شريط رفيع"),
	"Area and bar": ("Fläche und Balken", "Area e barra", "Área y barra", "Zone et barre", "Область и полоса", "منطقة وشريط"),
	"Tinted area": ("Getönte Fläche", "Area colorata", "Área teñida", "Zone teintée", "Цветная область", "منطقة ملونة"),
	"With live TV": ("Mit Live-Bild", "Con TV in diretta", "Con TV en directo", "Avec TV en direct", "С живым ТВ", "مع بث مباشر"),
	"Only the list": ("Nur die Liste", "Solo la lista", "Solo la lista", "Liste seule", "Только список", "القائمة فقط"),
	"Card of the next programme": ("Karte der nächsten Sendung", "Riquadro del programma successivo", "Tarjeta del siguiente programa", "Carte de l'émission suivante", "Карточка следующей передачи", "بطاقة البرنامج التالي"),
	"With picture": ("Mit Bild", "Con immagine", "Con imagen", "Avec image", "С картинкой", "مع صورة"),
	"Flat, in one row": ("Flach, in einer Zeile", "Piatto, su una riga", "Plana, en una línea", "Plate, sur une ligne", "Плоская, в одну строку", "مسطحة، في سطر واحد"),
	"Card in the corner": ("Karte in der Ecke", "Riquadro nell'angolo", "Tarjeta en la esquina", "Carte dans le coin", "Карточка в углу", "بطاقة في الزاوية"),
	"Position of the number": ("Position der Nummer", "Posizione del numero", "Posición del número", "Position du numéro", "Положение номера", "موضع الرقم"),
	"Top right": ("Oben rechts", "In alto a destra", "Arriba a la derecha", "En haut à droite", "Вверху справа", "أعلى اليمين"),
	"Top left": ("Oben links", "In alto a sinistra", "Arriba a la izquierda", "En haut à gauche", "Вверху слева", "أعلى اليسار"),
	"Bottom left, above the infobar": ("Unten links, über der Infoleiste", "In basso a sinistra, sopra la infobar", "Abajo a la izquierda, sobre la infobar", "En bas à gauche, au-dessus de l'infobar", "Внизу слева, над инфобаром", "أسفل اليسار، فوق شريط المعلومات"),
	"Channel logo": ("Senderlogo", "Logo del canale", "Logo del canal", "Logo de la chaîne", "Логотип канала", "شعار القناة"),
	"In the card": ("In der Karte", "Nel riquadro", "En la tarjeta", "Dans la carte", "В карточке", "داخل البطاقة"),
	"In the infobar": ("In der Infoleiste", "Nella infobar", "En la infobar", "Dans l'infobar", "В инфобаре", "في شريط المعلومات"),
	"Large with a line": ("Groß mit Strich", "Grande con una linea", "Grande con una línea", "Grand avec un trait", "Крупно с линией", "كبير مع خط"),
	"Show Lumen in the main menu": ("Lumen im Hauptmenü anzeigen", "Mostra Lumen nel menu principale", "Mostrar Lumen en el menú principal", "Afficher Lumen dans le menu principal", "Показывать Lumen в главном меню", "إظهار Lumen في القائمة الرئيسية"),
	"Puts an entry for these settings into the main menu of the receiver.": ("Setzt einen Eintrag für diese Einstellungen ins Hauptmenü des Receivers.", "Aggiunge una voce per queste impostazioni al menu principale del ricevitore.", "Añade una entrada para estos ajustes al menú principal del receptor.", "Ajoute une entrée pour ces réglages au menu principal du récepteur.", "Добавляет пункт этих настроек в главное меню ресивера.", "يضيف إدخالاً لهذه الإعدادات إلى القائمة الرئيسية للجهاز."),
	"Look for updates by itself": ("Selbst nach Updates suchen", "Cerca aggiornamenti", "Buscar actualizaciones", "Chercher les mises à jour", "Искать обновления", "البحث عن تحديثات"),
	"Poster storage": ("Poster-Ablage", "Archivio locandine", "Almacén de carteles", "Stockage des affiches", "Хранение постеров", "تخزين الملصقات"),
	"Automatic": ("Automatisch", "Automatico", "Automático", "Automatique", "Автоматически", "تلقائي"),
	"no drive, memory only": ("kein Laufwerk, nur Arbeitsspeicher", "nessuna unità, solo memoria", "sin unidad, solo memoria", "aucun lecteur, mémoire seulement", "нет диска, только память", "لا يوجد قرص، الذاكرة فقط"),
	"Internal memory": ("Interner Speicher", "Memoria interna", "Memoria interna", "Mémoire interne", "Внутренняя память", "الذاكرة الداخلية"),
	"Memory only, gone after a restart": ("Nur Arbeitsspeicher, nach Neustart weg", "Solo memoria, persa al riavvio", "Solo memoria, se pierde al reiniciar", "Mémoire seulement, perdue au redémarrage", "Только в памяти, до перезапуска", "الذاكرة فقط، تُفقد بعد إعادة التشغيل"),
	"Hard disk": ("Festplatte", "Disco rigido", "Disco duro", "Disque dur", "Жёсткий диск", "قرص صلب"),
	"USB hard disk": ("USB-Festplatte", "Disco rigido USB", "Disco duro USB", "Disque dur USB", "USB-диск", "قرص صلب USB"),
	"USB stick": ("USB-Stick", "Chiavetta USB", "Memoria USB", "Clé USB", "USB-флешка", "ذاكرة USB"),
	"SD card": ("SD-Karte", "Scheda SD", "Tarjeta SD", "Carte SD", "SD-карта", "بطاقة SD"),
	"Memory only": ("Nur Arbeitsspeicher", "Solo memoria", "Solo memoria", "Mémoire seulement", "Только в памяти", "الذاكرة فقط"),
	"is woken for every new poster": ("wird für jedes neue Poster geweckt", "viene riattivato per ogni nuova locandina", "se activa con cada cartel nuevo", "est réveillé pour chaque nouvelle affiche", "будится для каждого нового постера", "يُوقَظ مع كل ملصق جديد"),
	"at most 100 MB": ("höchstens 100 MB", "al massimo 100 MB", "como máximo 100 MB", "100 Mo au plus", "не более 100 МБ", "100 ميغابايت كحد أقصى"),
	"free": ("frei", "liberi", "libres", "libres", "свободно", "متاح"),
	"not connected": ("nicht angeschlossen", "non collegato", "no conectado", "non connecté", "не подключено", "غير متصل"),
	"Glass": ("Glas", "Vetro", "Cristal", "Verre", "Стекло", "الزجاج"),
	"Light": ("Leicht", "Leggero", "Ligero", "Léger", "Лёгкое", "خفيف"),
	"Medium": ("Mittel", "Medio", "Medio", "Moyen", "Среднее", "متوسط"),
	"Opaque": ("Deckend", "Coprente", "Opaco", "Opaque", "Непрозрачное", "معتم"),
	"Second infobar": ("Zweite Infoleiste", "Seconda barra info", "Segunda barra de info", "Seconde barre d'infos", "Вторая инфопанель", "شريط المعلومات الثاني"),
	"With backdrop": ("Mit Hintergrundbild", "Con immagine di sfondo", "Con imagen de fondo", "Avec image de fond", "С фоновым изображением", "مع صورة خلفية"),
	"With posters": ("Mit Postern", "Con locandine", "Con pósteres", "Avec affiches", "С постерами", "مع ملصقات"),
	"Picons": ("Picons", "Picon", "Picons", "Picons", "Пиконы", "شعارات القنوات"),
	"Free": ("Frei", "Liberi", "Libres", "Libres", "Свободно", "حرة"),
	"On a light tile": ("Auf heller Kachel", "Su riquadro chiaro", "Sobre fondo claro", "Sur tuile claire", "На светлой плитке", "على مربع فاتح"),
	"Picture and sound marks": ("Bild- und Tonsymbole", "Simboli audio e video", "Símbolos de imagen y sonido", "Symboles image et son", "Значки изображения и звука", "رموز الصورة والصوت"),
	"Symbols": ("Symbole", "Simboli", "Símbolos", "Symboles", "Значки", "رموز"),
	"Text pills": ("Plaketten mit Text", "Etichette", "Etiquetas", "Pastilles", "Плашки", "شارات نصية"),
	"Rating and age at the title": ("Bewertung und FSK am Titel", "Voto ed età al titolo", "Nota y edad en el título", "Note et âge au titre", "Рейтинг и возраст", "التقييم والعمر"),
	"Tonight at 20:15": ("Heute Abend um 20:15", "Stasera alle 20:15", "Esta noche a las 20:15", "Ce soir à 20h15", "Сегодня в 20:15", "الليلة في 20:15"),
	"Save": ("Speichern", "Salva", "Guardar", "Enregistrer", "Сохранить", "حفظ"),
	"Close": ("Beenden", "Chiudi", "Cerrar", "Fermer", "Закрыть", "إغلاق"),
	"fanart.tv key": ("fanart.tv-Schlüssel", "Chiave fanart.tv", "Clave fanart.tv", "Clé fanart.tv", "Ключ fanart.tv", "مفتاح fanart.tv"),
	"Remove the fanart.tv key": ("fanart.tv-Schlüssel entfernen", "Rimuovi chiave fanart.tv", "Quitar clave fanart.tv", "Supprimer la clé fanart.tv", "Удалить ключ fanart.tv", "إزالة مفتاح fanart.tv"),
	"Key from fanart.tv (personal API key)": ("Schlüssel von fanart.tv (persönlicher API-Schlüssel)", "Chiave di fanart.tv (chiave API personale)", "Clave de fanart.tv (clave API personal)", "Clé de fanart.tv (clé API personnelle)", "Ключ с fanart.tv (личный API-ключ)", "مفتاح من fanart.tv (مفتاح API شخصي)"),
	"TheTVDB key": ("TheTVDB-Schlüssel", "Chiave TheTVDB", "Clave TheTVDB", "Clé TheTVDB", "Ключ TheTVDB", "مفتاح TheTVDB"),
	"Remove the TheTVDB key": ("TheTVDB-Schlüssel entfernen", "Rimuovi chiave TheTVDB", "Quitar clave TheTVDB", "Supprimer la clé TheTVDB", "Удалить ключ TheTVDB", "إزالة مفتاح TheTVDB"),
	"Key from thetvdb.com (API key v4)": ("Schlüssel von thetvdb.com (API-Schlüssel v4)", "Chiave da thetvdb.com (API v4)", "Clave de thetvdb.com (API v4)", "Clé de thetvdb.com (API v4)", "Ключ thetvdb.com (API v4)", "مفتاح من thetvdb.com"),
	"Appearance": ("Aussehen", "Aspetto", "Aspecto", "Apparence", "Внешний вид", "المظهر"),
	"Views": ("Ansichten", "Viste", "Vistas", "Vues", "Виды", "العروض"),
	"Drive": ("Laufwerk", "Unità", "Unidad", "Lecteur", "Диск", "القرص"),
	"Installed": ("Installiert", "Installata", "Instalada", "Installée", "Установлено", "المثبّت"),
	"Search": ("Suche", "Ricerca", "Búsqueda", "Recherche", "Поиск", "البحث"),
	"daily": ("täglich", "ogni giorno", "a diario", "chaque jour", "ежедневно", "يوميًا"),
	"never": ("nie", "mai", "nunca", "jamais", "никогда", "أبدًا"),
	"Space in the store": ("Platz in der Ablage", "Spazio nell'archivio", "Espacio en el almacén", "Place dans le stock", "Место в хранилище", "المساحة في المخزن"),
	"newly loaded": ("neu geladen", "nuove", "nuevas", "nouvelles", "новых", "جديدة"),
	"TMDB key set": ("TMDB-Schlüssel gesetzt", "Chiave TMDB impostata", "Clave TMDB puesta", "Clé TMDB définie", "Ключ TMDB задан", "مفتاح TMDB مضبوط"),
	"No TMDB key: series via TVmaze only": ("Kein TMDB-Schlüssel: Serien nur über TVmaze", "Nessuna chiave TMDB: serie solo via TVmaze", "Sin clave TMDB: series solo vía TVmaze", "Pas de clé TMDB : séries via TVmaze seulement", "Нет ключа TMDB: сериалы только через TVmaze", "لا مفتاح TMDB: المسلسلات عبر TVmaze فقط"),
	"The accent colour of bars, marks and buttons. The picture shows where it appears.": ("Die Akzentfarbe für Balken, Markierungen und Tasten. Das Bild zeigt, wo sie vorkommt.", "Il colore d'accento di barre, selezioni e tasti. L'immagine mostra dove compare.", "El color de acento de barras, marcas y botones. La imagen muestra dónde aparece.", "La couleur d'accent des barres, des repères et des touches. L'image montre où elle apparaît.", "Акцентный цвет полос, отметок и кнопок. На картинке видно, где он используется.", "لون التمييز للأشرطة والعلامات والأزرار. تُظهر الصورة أماكن ظهوره."),
	"The size the skin is drawn in. 2560x1440 is sharper; 1920x1080 is for boxes that do not start with the large size.": ("Die Größe, in der der Skin gezeichnet wird. 2560x1440 ist schärfer; 1920x1080 ist für Boxen, die mit der großen Größe nicht starten.", "La dimensione in cui è disegnato lo skin. 2560x1440 è più nitido; 1920x1080 è per i box che non partono con la dimensione grande.", "El tamaño en que se dibuja el skin. 2560x1440 es más nítido; 1920x1080 es para receptores que no arrancan con el tamaño grande.", "La taille dans laquelle le skin est dessiné. 2560x1440 est plus net ; 1920x1080 est pour les box qui ne démarrent pas avec la grande taille.", "Размер, в котором рисуется скин. 2560x1440 чётче; 1920x1080 для ресиверов, которые не запускаются с большим размером.", "الحجم الذي يُرسم به المظهر. 2560x1440 أوضح؛ 1920x1080 للأجهزة التي لا تبدأ بالحجم الكبير."),
	"How much of the TV picture shows through the panels.": ("Wie stark das Fernsehbild durch die Flächen scheint.", "Quanto l'immagine TV traspare dai pannelli.", "Cuánto se ve la imagen de TV a través de los paneles.", "À quel point l'image TV transparaît à travers les panneaux.", "Насколько ТВ-картинка просвечивает сквозь панели.", "مقدار ظهور صورة التلفاز عبر اللوحات."),
	"The bar that appears when you zap or press OK.": ("Die Leiste, die beim Umschalten oder mit OK erscheint.", "La barra che appare quando cambi canale o premi OK.", "La barra que aparece al cambiar de canal o pulsar OK.", "La barre qui apparaît quand vous zappez ou appuyez sur OK.", "Панель, которая появляется при переключении или по OK.", "الشريط الذي يظهر عند تغيير القناة أو ضغط OK."),
	"How the infobar shows how far the programme is: as a thin bar, as a tinted area or both.": ("Wie die Infoleiste zeigt, wie weit die Sendung ist: als dünner Balken, als getönte Fläche oder beides.", "Come la infobar mostra a che punto è il programma: barra sottile, area colorata o entrambe.", "Cómo muestra la infobar el avance del programa: barra fina, área teñida o ambas.", "Comment l'infobar montre l'avancement de l'émission : barre fine, zone teintée ou les deux.", "Как инфопанель показывает ход передачи: тонкой полосой, тонированной областью или обоими.", "كيف يعرض شريط المعلومات تقدّم البرنامج: شريط رفيع أو مساحة ملوّنة أو كلاهما."),
	"The second page of the infobar, on pressing OK twice.": ("Die zweite Seite der Infoleiste, mit zweimal OK.", "La seconda pagina della infobar, premendo OK due volte.", "La segunda página de la infobar, pulsando OK dos veces.", "La deuxième page de l'infobar, en appuyant deux fois sur OK.", "Вторая страница инфопанели, по двойному OK.", "الصفحة الثانية لشريط المعلومات، بضغط OK مرتين."),
	"The page with the full description of a programme.": ("Die Seite mit der vollen Beschreibung einer Sendung.", "La pagina con la descrizione completa di un programma.", "La página con la descripción completa de un programa.", "La page avec la description complète d'une émission.", "Страница с полным описанием передачи.", "الصفحة التي فيها الوصف الكامل للبرنامج."),
	"The programme list of one channel.": ("Die Programmliste eines Senders.", "L'elenco dei programmi di un canale.", "La lista de programas de un canal.", "La liste des émissions d'une chaîne.", "Список передач одного канала.", "قائمة برامج قناة واحدة."),
	"The channel list with what is on now.": ("Die Senderliste mit dem, was gerade läuft.", "L'elenco canali con ciò che è in onda.", "La lista de canales con lo que se emite ahora.", "La liste des chaînes avec ce qui passe en ce moment.", "Список каналов с тем, что идёт сейчас.", "قائمة القنوات مع ما يُعرض الآن."),
	"What the right side shows while a folder is marked in the channel list.": ("Was die rechte Seite zeigt, solange in der Senderliste ein Ordner markiert ist.", "Cosa mostra il lato destro mentre nell'elenco canali è selezionata una cartella.", "Lo que muestra el lado derecho mientras hay una carpeta marcada en la lista de canales.", "Ce que montre le côté droit quand un dossier est sélectionné dans la liste des chaînes.", "Что показывает правая сторона, пока в списке каналов выделена папка.", "ما يعرضه الجانب الأيمن عند تحديد مجلد في قائمة القنوات."),
	"Which parts the infobar shows: weather, rating, channel number, decryption line and more. OK opens the list.": ("Welche Teile die Infoleiste zeigt: Wetter, Bewertung, Sendernummer, Entschlüsselungszeile und mehr. OK öffnet die Liste.", "Quali parti mostra la infobar: meteo, voto, numero canale, riga di decodifica e altro. OK apre l'elenco.", "Qué partes muestra la infobar: tiempo, valoración, número de canal, línea de descifrado y más. OK abre la lista.", "Quelles parties montre l'infobar : météo, note, numéro de chaîne, ligne de décryptage et plus. OK ouvre la liste.", "Какие части показывает инфопанель: погода, рейтинг, номер канала, строка декодирования и другое. OK открывает список.", "أي أجزاء يعرضها شريط المعلومات: الطقس والتقييم ورقم القناة وسطر فك التشفير وغيرها. OK يفتح القائمة."),
	"Lumen looks for a new version once a day and tells you. Nothing is installed without you.": ("Lumen sucht einmal am Tag nach einer neuen Version und meldet sie. Installiert wird nichts ohne dich.", "Lumen cerca una nuova versione una volta al giorno e ti avvisa. Niente viene installato senza di te.", "Lumen busca una versión nueva una vez al día y te avisa. Nada se instala sin ti.", "Lumen cherche une nouvelle version une fois par jour et vous prévient. Rien n'est installé sans vous.", "Lumen раз в день ищет новую версию и сообщает. Без вас ничего не устанавливается.", "يبحث Lumen عن إصدار جديد مرة يوميًا ويخبرك. لا يُثبَّت شيء دونك."),
	"Where posters and backdrops are kept, so they are there right after a restart. OK opens the picture store.": ("Wo Poster und Hintergrundbilder liegen, damit sie nach einem Neustart sofort da sind. OK öffnet die Bildablage.", "Dove stanno poster e sfondi, così ci sono subito dopo un riavvio. OK apre l'archivio immagini.", "Dónde se guardan pósteres y fondos, para que estén tras un reinicio. OK abre el almacén de imágenes.", "Où sont gardés affiches et arrière-plans, pour qu'ils soient là dès le redémarrage. OK ouvre le stock d'images.", "Где хранятся постеры и фоны, чтобы они были сразу после перезапуска. OK открывает хранилище картинок.", "أين تُحفظ الملصقات والخلفيات لتكون حاضرة بعد إعادة التشغيل. OK يفتح مخزن الصور."),
	"At this hour Lumen fetches the pictures of the coming programmes, so they are there when you zap.": ("Zu dieser Stunde holt Lumen die Bilder der kommenden Sendungen, damit sie beim Zappen schon da sind.", "A quest'ora Lumen scarica le immagini dei prossimi programmi, così ci sono quando cambi canale.", "A esta hora Lumen descarga las imágenes de los próximos programas, para que estén al cambiar de canal.", "À cette heure Lumen récupère les images des émissions à venir, pour qu'elles soient là quand vous zappez.", "В этот час Lumen загружает картинки ближайших передач, чтобы они были готовы при переключении.", "في هذه الساعة يجلب Lumen صور البرامج القادمة لتكون حاضرة عند التنقل."),
	"How often that run happens. Less often means it reads further ahead in the EPG at once.": ("Wie oft dieser Lauf stattfindet. Seltener heißt: Er liest auf einmal weiter ins EPG voraus.", "Ogni quanto avviene questa esecuzione. Più di rado significa che legge più avanti nell'EPG in una volta.", "Cada cuánto ocurre esta ejecución. Menos a menudo significa que lee más adelante en la EPG de una vez.", "À quelle fréquence a lieu ce passage. Moins souvent signifie qu'il lit plus loin dans l'EPG en une fois.", "Как часто идёт этот проход. Реже значит: он за раз читает EPG дальше вперёд.", "كم مرة يجري هذا التشغيل. الأقل تكرارًا يعني أنه يقرأ أبعد في الدليل دفعة واحدة."),
	"On": ("An", "Acceso", "Encendido", "Activé", "Вкл", "تشغيل"),
	"Yellow": ("Gelb", "Giallo", "Amarillo", "Jaune", "Жёлтая", "الأصفر"),
	"looks for a new version now": ("sucht jetzt nach einer neuen Version", "cerca ora una nuova versione", "busca ahora una versión nueva", "cherche maintenant une nouvelle version", "ищет новую версию сейчас", "يبحث الآن عن إصدار جديد"),
	"OK opens it: clean up, size, start a run": ("OK öffnet sie: aufräumen, Größe, Lauf starten", "OK lo apre: pulizia, dimensione, avvio", "OK lo abre: limpiar, tamaño, iniciar", "OK l'ouvre : nettoyer, taille, lancer", "OK открывает: очистка, размер, запуск", "OK يفتحه: تنظيف، الحجم، بدء تشغيل"),
	"TMDB key": ("TMDB-Schlüssel", "Chiave TMDB", "Clave TMDB", "Clé TMDB", "Ключ TMDB", "مفتاح TMDB"),
	"More": ("Mehr", "Altro", "Más", "Plus", "Ещё", "المزيد"),
	"Update": ("Update", "Aggiorna", "Actualizar", "Mise à jour", "Обновить", "تحديث"),
	"set": ("gesetzt", "impostata", "configurada", "définie", "задан", "مضبوط"),
	"not set, series via TVmaze only": ("nicht gesetzt, Serien nur über TVmaze", "non impostata, serie solo via TVmaze", "sin clave, series solo con TVmaze", "absente, séries via TVmaze seulement", "не задан, только сериалы TVmaze", "غير مضبوط، المسلسلات فقط عبر TVmaze"),
	"Search for an update now": ("Jetzt nach Update suchen", "Cerca aggiornamento ora", "Buscar actualización ahora", "Chercher une mise à jour", "Проверить обновление", "البحث عن تحديث الآن"),
	"Search again for posters not found": ("Nicht gefundene Poster neu suchen", "Cerca di nuovo le locandine mancanti", "Buscar de nuevo los pósteres", "Rechercher les affiches manquantes", "Снова искать постеры", "إعادة البحث عن الملصقات"),
	"Back up the settings now": ("Einstellungen jetzt sichern", "Salva le impostazioni", "Guardar copia de ajustes", "Sauvegarder les réglages", "Сохранить настройки", "نسخ الإعدادات احتياطيًا"),
	"Load the backed-up settings": ("Gesicherte Einstellungen laden", "Carica le impostazioni salvate", "Cargar ajustes guardados", "Charger les réglages sauvegardés", "Загрузить сохранённые", "تحميل الإعدادات المحفوظة"),
	"Settings backed up on the hard disk or USB stick. After a new image Lumen takes them back by itself.": ("Einstellungen auf Festplatte oder USB-Stick gesichert. Nach einem neuen Image holt Lumen sie selbst zurück.", "Impostazioni salvate su disco o USB.", "Ajustes guardados en disco o USB.", "Réglages sauvegardés sur disque ou clé USB.", "Настройки сохранены на диск или USB.", "تم حفظ الإعدادات على القرص أو USB."),
	"No hard disk or USB stick found.": ("Keine Festplatte und kein USB-Stick gefunden.", "Nessun disco o USB trovato.", "No hay disco ni USB.", "Aucun disque ni clé USB.", "Диск или USB не найден.", "لم يُعثر على قرص أو USB."),
	"A key is set. Type a new one to replace it.": ("Ein Schlüssel ist gesetzt. Neuen eintippen, um ihn zu ersetzen.", "Una chiave è impostata. Scrivine una nuova per sostituirla.", "Hay una clave guardada. Escribe una nueva para sustituirla.", "Une clé est enregistrée. Saisissez-en une nouvelle pour la remplacer.", "Ключ уже задан. Введите новый, чтобы заменить.", "المفتاح محفوظ. اكتب مفتاحًا جديدًا لاستبداله."),
	"Remove the TMDB key": ("TMDB-Schlüssel entfernen", "Rimuovi chiave TMDB", "Quitar clave TMDB", "Supprimer la clé TMDB", "Удалить ключ TMDB", "إزالة مفتاح TMDB"),
	"Applying, this takes about a minute ...": ("Wird übernommen, das dauert etwa eine Minute ...", "Applicazione, circa un minuto ...", "Aplicando, tarda un minuto ...", "Application, environ une minute ...", "Применяется, около минуты ...", "جارٍ التطبيق، دقيقة تقريبًا ..."),
	"Done. Restart the interface now?": ("Fertig. Oberfläche jetzt neu starten?", "Fatto. Riavviare l'interfaccia?", "Listo. ¿Reiniciar la interfaz?", "Terminé. Redémarrer l'interface ?", "Готово. Перезапустить интерфейс?", "تم. إعادة تشغيل الواجهة الآن؟"),
	"The skin could not be built, nothing was changed:": ("Der Skin ließ sich nicht bauen, nichts wurde geändert:", "Impossibile creare la skin:", "No se pudo crear la skin:", "Impossible de construire le skin :", "Не удалось собрать скин:", "تعذّر بناء الواجهة:"),
	"Lumen %s is available, you have %s. Install it now? The interface restarts.": ("Lumen %s ist da, du hast %s. Jetzt installieren? Die Oberfläche startet neu.", "Lumen %s è disponibile, hai %s. Installare ora?", "Lumen %s está disponible, tienes %s. ¿Instalar ahora?", "Lumen %s est disponible, vous avez %s. Installer ?", "Доступен Lumen %s, у вас %s. Установить?", "Lumen %s متاح، لديك %s. التثبيت الآن؟"),
	"Lumen %s is up to date.": ("Lumen %s ist aktuell.", "Lumen %s è aggiornato.", "Lumen %s está al día.", "Lumen %s est à jour.", "Lumen %s актуален.", "Lumen %s محدّث."),
	"No connection to GitHub.": ("Keine Verbindung zu GitHub.", "Nessuna connessione a GitHub.", "Sin conexión con GitHub.", "Pas de connexion à GitHub.", "Нет связи с GitHub.", "لا اتصال بـ GitHub."),
	"%d searches without result forgotten. The posters are looked for again.": ("%d Suchen ohne Treffer vergessen. Die Poster werden neu gesucht.", "%d ricerche dimenticate.", "%d búsquedas olvidadas.", "%d recherches oubliées.", "Забыто поисков: %d.", "تم نسيان %d عملية بحث."),
	"The search is still running: %d of %d titles.": ("Die Suche läuft noch: %d von %d Titeln.", "La ricerca è ancora in corso: %d di %d titoli.", "La búsqueda sigue en curso: %d de %d títulos.", "La recherche est encore en cours : %d titres sur %d.", "Поиск ещё идёт: %d из %d.", "البحث ما زال جارياً: %d من %d."),
	"%d titles without a picture are searched again now, in the background. The result is shown here in the Lumen settings.": ("%d Titel ohne Bild werden jetzt im Hintergrund neu gesucht. Das Ergebnis steht danach hier in den Lumen-Einstellungen.", "%d titoli senza immagine vengono cercati di nuovo ora, in background. Il risultato appare qui nelle impostazioni di Lumen.", "%d títulos sin imagen se buscan de nuevo ahora, en segundo plano. El resultado aparece aquí en los ajustes de Lumen.", "%d titres sans image sont recherchés à nouveau maintenant, en arrière-plan. Le résultat s'affiche ici dans les réglages de Lumen.", "Сейчас в фоне заново ищутся названия без картинки: %d. Результат появится здесь, в настройках Lumen.", "يجري الآن في الخلفية البحث مجدداً عن %d عنواناً بلا صورة. تظهر النتيجة هنا في إعدادات Lumen."),
	"No title is missing a picture.": ("Kein Titel ist ohne Bild.", "Nessun titolo è senza immagine.", "Ningún título está sin imagen.", "Aucun titre n'est sans image.", "Названий без картинки нет.", "لا يوجد عنوان بلا صورة."),
	"Poster search: %d of %d titles, %d found so far": ("Postersuche: %d von %d Titeln, bisher %d gefunden", "Ricerca locandine: %d di %d titoli, %d trovati finora", "Búsqueda de pósteres: %d de %d títulos, %d encontrados hasta ahora", "Recherche d'affiches : %d titres sur %d, %d trouvés pour l'instant", "Поиск постеров: %d из %d, найдено %d", "البحث عن الملصقات: %d من %d، وُجد %d حتى الآن"),
	"Poster search running\n\n%d of %d titles checked\n%d pictures found\n\nOK closes this window, the search goes on in the background.": (
		"Postersuche läuft\n\n%d von %d Titeln geprüft\n%d Bilder gefunden\n\nOK schließt dieses Fenster, die Suche läuft im Hintergrund weiter.",
		"Ricerca locandine in corso\n\n%d di %d titoli controllati\n%d immagini trovate\n\nOK chiude questa finestra, la ricerca continua in background.",
		"Búsqueda de pósteres en curso\n\n%d de %d títulos comprobados\n%d imágenes encontradas\n\nOK cierra esta ventana, la búsqueda sigue en segundo plano.",
		"Recherche d'affiches en cours\n\n%d titres vérifiés sur %d\n%d images trouvées\n\nOK ferme cette fenêtre, la recherche continue en arrière-plan.",
		"Идёт поиск постеров\n\nПроверено %d из %d названий\nНайдено изображений: %d\n\nOK закрывает это окно, поиск продолжается в фоне.",
		"جارٍ البحث عن الملصقات\n\nتم فحص %d من %d عنوان\nتم العثور على %d صورة\n\nOK يغلق هذه النافذة ويستمر البحث في الخلفية."),
	"Poster search finished\n\n%d of %d titles have a picture now.\n\nFor the others no film database has one: sport, news, shopping and cooking shows usually have no poster.": (
		"Postersuche fertig\n\n%d von %d Titeln haben jetzt ein Bild.\n\nFür die übrigen hat keine Filmdatenbank eins: Sport, Nachrichten, Shopping- und Kochsendungen haben meist kein Poster.",
		"Ricerca locandine terminata\n\n%d di %d titoli hanno ora un'immagine.\n\nPer gli altri nessuna banca dati ne ha una: sport, notiziari, televendite e programmi di cucina di solito non hanno locandina.",
		"Búsqueda de pósteres terminada\n\n%d de %d títulos tienen ahora una imagen.\n\nPara los demás ninguna base de datos tiene una: deportes, noticias, teletienda y programas de cocina no suelen tener póster.",
		"Recherche d'affiches terminée\n\n%d titres sur %d ont maintenant une image.\n\nPour les autres, aucune base de données n'en a : sport, infos, téléachat et émissions de cuisine n'ont en général pas d'affiche.",
		"Поиск постеров завершён\n\nИзображение теперь есть у %d из %d названий.\n\nДля остальных его нет ни в одной базе: у спорта, новостей, телемагазинов и кулинарных шоу постеров обычно нет.",
		"انتهى البحث عن الملصقات\n\n%d من %d عنوان لديها الآن صورة.\n\nالبقية لا توجد لها صورة في أي قاعدة بيانات: الرياضة والأخبار وبرامج التسوق والطبخ غالبًا بلا ملصق."),
	"Poster search finished: %d of %d titles have a picture now": ("Postersuche fertig: %d von %d Titeln haben jetzt ein Bild", "Ricerca locandine terminata: %d di %d titoli hanno ora un'immagine", "Búsqueda de pósteres terminada: %d de %d títulos tienen ahora imagen", "Recherche d'affiches terminée : %d titres sur %d ont maintenant une image", "Поиск постеров завершён: картинка есть у %d из %d", "انتهى البحث عن الملصقات: %d من %d عنواناً لها صورة الآن"),
	"Key from themoviedb.org (API key v3)": ("Schlüssel von themoviedb.org (API-Schlüssel v3)", "Chiave da themoviedb.org (API v3)", "Clave de themoviedb.org (API v3)", "Clé de themoviedb.org (API v3)", "Ключ themoviedb.org (API v3)", "مفتاح من themoviedb.org"),
	"The views take effect after saving. Posters: without a TMDB key Lumen finds series (TVmaze) and the public channels (ARD guide), films only with the key.": (
		"Die Ansichten gelten nach dem Speichern. Poster: Ohne TMDB-Schlüssel findet Lumen Serien (TVmaze) und die Öffentlich-Rechtlichen (ARD-Programm), Filme nur mit Schlüssel.",
		"Le viste valgono dopo il salvataggio. Locandine: senza chiave TMDB solo serie (TVmaze) e canali ARD.",
		"Las vistas se aplican al guardar. Pósteres: sin clave TMDB solo series (TVmaze) y canales ARD.",
		"Les vues s'appliquent après l'enregistrement. Affiches : sans clé TMDB, séries (TVmaze) et chaînes ARD seulement.",
		"Виды применяются после сохранения. Без ключа TMDB только сериалы (TVmaze) и каналы ARD.",
		"تُطبَّق العروض بعد الحفظ. بدون مفتاح TMDB: المسلسلات وقنوات ARD فقط."),
}


def standard_zeigen(felder):
	"""Marks the curated choice in every selection, so that someone who tried the others finds the way back."""
	for k, _, feld in felder:
		try:
			vor = optionen.VORGABE.get(k)
			wahl = feld.choices.choices if isinstance(feld, ConfigSelection) else None
			if k == "number" and wahl and vor not in [w[0] for w in wahl]:  # this infobar does not offer the usual place: its own first choice
				vor = wahl[0][0]
			if isinstance(vor, str) and isinstance(wahl, list) and any(isinstance(w, tuple) and w[0] == vor for w in wahl):
				feld.setChoices([(w[0], w[1] + ("   (%s)" % t("Standard") if w[0] == vor and not w[1].endswith(t("Standard")) else "")) for w in wahl], default=feld.value)
		except Exception as fehler:
			print("[Lumen] default mark", type(fehler).__name__)


def t(text):
	try:
		nr = ("de", "it", "es", "fr", "ru", "ar").index(language.getLanguage()[:2])
		return WORTE[text][nr]
	except (ValueError, KeyError, AttributeError):
		return text


def zahlen(v):
	try:
		return tuple(int(x) for x in v.split("."))
	except ValueError:
		return ()


def neueste():
	"""Version on GitHub, or None without connection."""
	try:
		with urlopen(Request(ROH + "usr/share/enigma2/Lumen/VERSION", headers={"User-Agent": "Lumen"}), timeout=15) as antwort:
			return antwort.read(32).decode().strip()
	except Exception:
		return None


def installieren():
	"""Loads install.sh and lets it run on its own: it stops and restarts the interface itself."""
	with urlopen(Request(ROH + "install.sh", headers={"User-Agent": "Lumen"}), timeout=30) as antwort:
		skript = antwort.read()
	if not skript.startswith(b"#!"):
		raise ValueError("install.sh")
	with open("/tmp/lumen-install.sh", "wb") as datei:
		datei.write(skript)
	os.system("(setsid sh /tmp/lumen-install.sh > /tmp/lumen-install.log 2>&1 || nohup sh /tmp/lumen-install.sh > /tmp/lumen-install.log 2>&1) &")


def im_hintergrund(arbeit, fertig):
	from twisted.internet import reactor

	def lauf():
		try:
			ergebnis = arbeit()
		except Exception as fehler:
			ergebnis = fehler
		reactor.callFromThread(fertig, ergebnis)
	threading.Thread(target=lauf, daemon=True).start()


ORT = optionen.ETC + "/lumen_place.json"


def ort_gesetzt():
	try:
		with open(ORT, encoding="utf-8") as datei:
			return str(json.load(datei)["name"])
	except (OSError, ValueError, KeyError, TypeError):
		return ""


def orte_suchen(name):
	"""Up to eight places for a name, from the geocoding of Open-Meteo (the same service as the weather, no key)."""
	from urllib.parse import quote
	from urllib.request import urlopen
	try:
		sprache = language.getLanguage()[:2]
	except Exception:
		sprache = "en"
	adresse = "https://geocoding-api.open-meteo.com/v1/search?count=8&format=json&language=%s&name=%s" % (sprache, quote(name))
	with urlopen(adresse, timeout=10) as antwort:
		treffer = json.load(antwort).get("results") or []
	aus = []
	for o in treffer:
		zusatz = ", ".join(x for x in (o.get("admin1"), o.get("country")) if x)
		aus.append((("%s  ·  %s" % (o["name"], zusatz)) if zusatz else o["name"], {"name": o["name"], "lat": round(float(o["latitude"]), 2), "lon": round(float(o["longitude"]), 2)}))
	return aus


def ort_speichern(ort):
	with open(ORT + ".new", "w", encoding="utf-8") as datei:
		json.dump(ort, datei, ensure_ascii=False)
	os.replace(ORT + ".new", ORT)
	try:  # the weather is fetched again at once
		from Components.Converter import LumenWeather
		LumenWeather.stand["naechste"] = 0
	except Exception:
		pass


def schluessel_pruefen(text):
	text = (text or "").strip()
	return text if len(text) >= 16 and text.replace(".", "").replace("-", "").replace("_", "").isalnum() else ""


def schluessel_speichern(text, ziel=SCHLUESSEL):
	with open(ziel + ".new", "w") as datei:
		datei.write(text + "\n")
	os.chmod(ziel + ".new", 0o600)
	os.replace(ziel + ".new", ziel)
	try:
		optionen.sichern_extern()  # a new key goes to the backup on the drive right away
	except Exception as fehler:
		print("[Lumen] key backup", type(fehler).__name__)


class OrtWahl:
	"""Asks for a place: keyboard, search, choice. Used by the settings and by the assistant; self.ort_fertig(name or "") is called at the end."""

	def ort_fragen(self):
		self.session.openWithCallback(self.ort_getippt, VirtualKeyBoard, title=t("Place, for example Stuttgart"), text="")

	def ort_getippt(self, text):
		text = (text or "").strip()
		if len(text) < 2:
			return self.ort_fertig("")
		im_hintergrund(lambda: orte_suchen(text), self.ort_gefunden)

	def ort_gefunden(self, treffer):
		if isinstance(treffer, Exception):
			print("[Lumen] place", type(treffer).__name__)
			self.session.open(MessageBox, t("The search did not answer. Check the internet connection."), MessageBox.TYPE_ERROR, timeout=8)
			return self.ort_fertig("")
		if not treffer:
			self.session.open(MessageBox, t("No place found."), MessageBox.TYPE_INFO, timeout=6)
			return self.ort_fertig("")
		self.session.openWithCallback(self.ort_gewaehlt, ChoiceBox, title=t("Which place?"), list=treffer)

	def ort_gewaehlt(self, punkt):
		if not punkt:
			return self.ort_fertig("")
		try:
			ort_speichern(punkt[1])
		except OSError as fehler:
			print("[Lumen] place", type(fehler).__name__)
			return self.ort_fertig("")
		self.ort_fertig(punkt[1]["name"])


def schluessel_gesetzt(ziel=SCHLUESSEL):
	try:
		return len(open(ziel, encoding="utf-8-sig").read().strip()) > 10
	except OSError:
		return False


def laufwerke(gewaehlt):
	"""Choices for the poster store, each saying what it is and how much is free: automatic (with the drive it picks now),
	the box's own flash, memory only, then every writable drive. A spinning hard disk is not touched: no free space for it."""
	funde = []
	try:
		with open("/proc/mounts", encoding="utf-8") as datei:
			for zeile in datei:
				geraet, ort, art, rechte = zeile.split()[:4]
				ort = ort.replace("\\040", " ")
				if not geraet.startswith("/dev/") or not (ort.startswith("/media/") or ort == "/data") or art in ("iso9660", "udf", "squashfs") or "rw" not in rechte.split(",") or ort in [f[0] for f in funde]:
					continue
				name = os.path.basename(os.path.realpath(geraet))
				stamm = re.sub(r"p?\d+$", "", name) if name.startswith(("nvme", "mmcblk")) else name.rstrip("0123456789")

				def lies(was, stamm=stamm):
					try:
						with open("/sys/block/%s/%s" % (stamm, was)) as f:
							return f.read().strip()
					except OSError:
						return ""
				dreht = lies("queue/rotational") == "1" and lies("removable") != "1"  # many sticks claim to spin
				am_usb = "/usb" in os.path.realpath("/sys/block/" + stamm)
				if ort == "/data":
					art_name = t("Internal memory")
				elif dreht:
					art_name = t("USB hard disk") if am_usb else t("Hard disk")
				elif name.startswith("mmcblk"):
					art_name = t("SD card")
				elif name.startswith("nvme") or not am_usb:
					art_name = "SSD"
				else:
					art_name = t("USB stick") if lies("removable") == "1" else "USB-SSD"
				frei = -1
				if not dreht:
					try:
						platz = os.statvfs(ort)
						frei = platz.f_bavail * platz.f_frsize
					except OSError:
						pass
				funde.append((ort, art_name, dreht, frei))
	except OSError:
		pass

	def kurz(fund):
		return "%s %s" % (fund[1], fund[0])

	def zeile(fund):
		return kurz(fund) + ("  ·  %s %s" % (groesse(fund[3]), t("free")) if fund[3] >= 0 else "  ·  " + t("is woken for every new poster") if fund[2] else "")
	auto = [f for f in sorted(funde, key=lambda f: (f[0] != "/media/hdd", not f[0].startswith("/media/usb"), f[0])) if not f[2] and f[0] != "/data" and f[3] > 1024 ** 3]
	daten = any(f[0] == "/data" for f in funde)  # a box with its own data partition: offer that one, not the system flash as well
	wahl = [("auto", t("Automatic"))] + ([] if daten and gewaehlt != "internal" else [("internal", t("Internal memory"))]) + [("off", t("Memory only"))] + [(f[0], kurz(f)) for f in funde]
	lang = {"auto": t("Automatic") + ":  " + (zeile(auto[0]) if auto else t("no drive, memory only")),
		"off": t("Memory only, gone after a restart")}
	try:
		platz = os.statvfs("/home/root")
		lang["internal"] = "%s  ·  %s %s  ·  %s" % (t("Internal memory"), groesse(platz.f_bavail * platz.f_frsize), t("free"), t("at most 100 MB"))
	except OSError:
		lang["internal"] = t("Internal memory")
	for f in funde:
		lang[f[0]] = zeile(f)
	if gewaehlt not in [w[0] for w in wahl]:
		wahl.append((gewaehlt, gewaehlt))
		lang[gewaehlt] = "%s  (%s)" % (gewaehlt, t("not connected"))
	return wahl, lang


def groesse(byte):
	return "%d GB" % (byte // 1024 ** 3) if byte >= 10 * 1024 ** 3 else "%.1f GB" % (byte / 1024 ** 3) if byte >= 1024 ** 3 else "%d MB" % (byte // 1024 ** 2)


class SuchFenster(MessageBox):
	"""The poster search with its progress in front of the user. It looks like every other message of the skin. OK and EXIT close it,
	the search goes on; the line in the settings keeps counting."""

	def __init__(self, session):
		MessageBox.__init__(self, session, self.stand(), MessageBox.TYPE_INFO)
		from enigma import eTimer
		self.takt = eTimer()
		self.takt.callback.append(self.neu)
		self.takt.start(1000)
		self.onClose.append(self.takt.stop)

	def stand(self):
		from Components.Renderer import LumenPoster
		n = LumenPoster.nachsuche
		if n["laeuft"]:
			return t("Poster search running\n\n%d of %d titles checked\n%d pictures found\n\nOK closes this window, the search goes on in the background.") % (n["fertig"], n["gesamt"], n["gefunden"])
		return t("Poster search finished\n\n%d of %d titles have a picture now.\n\nFor the others no film database has one: sport, news, shopping and cooking shows usually have no poster.") % (n["gefunden"], n["gesamt"])

	def neu(self):
		try:
			text = self.stand()
			self["text"].setText(text)
			if "Text" in self:
				self["Text"].setText(text)
		except Exception as fehler:
			print("[Lumen] search window", type(fehler).__name__)


ELEMENTE = ("number", "corner", "logo", "clock", "facts", "nextcard", "ecmbar", "weather", "badges", "rating", "artwork")


ELEMENT_IN = {"logo": "I", "corner": "I", "clock": "I", "facts": "I", "nextcard": "I", "artwork": "IAB", "ecmbar": "ACE", "weather": "ACHI", "badges": "ACEI", "rating": "ACEI"}  # element -> the infobars that have it
NUMMER_IN = {"pill": "ABE", "bar": "AE", "card": "I", "line": "I", "off": "ABEI"}  # place of the number -> the infobars that can show it there


def ueberschrift_passend(feld):
	"""A long name beside a wide pill: smaller letters first, then two lines, so that nothing is cut off in any language."""
	from enigma import gFont
	try:
		ding = feld.instance
		breit, hoch = ding.size().width(), ding.size().height()
		ding.setNoWrap(1)
		for teil in (56, 52, 48, 44, 40):  # drawn for a field 88 high; in 1080p everything is smaller by the same part
			ding.setFont(gFont("LTitle", hoch * teil // 88))
			if ding.calculateSize().width() <= breit:
				return
		ding.setNoWrap(0)
		for teil in (34, 30, 26):
			ding.setFont(gFont("LTitle", hoch * teil // 88))
			if ding.calculateSize().height() <= hoch:
				return
	except Exception as fehler:
		print("[Lumen] heading", type(fehler).__name__)


class LumenElemente(ConfigListScreen, Screen):
	"""What the infobar shows. One list instead of a switch per view, and only the rows the chosen infobar has: a view without the
	reception bar offers no place for it, a view built in one piece offers no place for the number. What is not shown keeps its value.
	Uses the screen of the settings."""

	def __init__(self, session, werte, infobar="A", name=""):
		Screen.__init__(self, session)
		self.skinName = ["LumenSettings"]
		self.setTitle(t("Elements of the infobar"))
		self.felder = [
			("number", t("Channel number"), ConfigSelection(default=werte["number"], choices=[("pill", t("Under the logo")), ("bar", t("In the bar above")), ("card", t("Card in the corner")), ("line", t("Large with a line")), ("off", t("Off"))])),
			("corner", t("Position of the number"), ConfigSelection(default=werte["corner"], choices=[("right", t("Top right")), ("left", t("Top left")), ("below", t("Bottom left, above the infobar"))])),
			("logo", t("Channel logo"), ConfigSelection(default=werte["logo"], choices=[("top", t("In the card")), ("bottom", t("In the infobar"))])),
			("clock", t("Clock and date"), ConfigSelection(default=werte["clock"], choices=[("bar", t("In the infobar")), ("card", t("In a card above it"))])),
			("facts", t("Technical facts"), ConfigSelection(default=werte["facts"], choices=[("columns", t("In columns")), ("line", t("In one row"))])),
			("artwork", t("Pictures of the programme"), ConfigSelection(default=werte["artwork"], choices=[("off", t("None")), ("backdrop", t("Backdrop")), ("poster", t("Poster instead of the logo")), ("both", t("Backdrop and poster"))])),
			("nextcard", t("Card of the next programme"), ConfigSelection(default=werte["nextcard"], choices=[("picture", t("With picture")), ("line", t("Flat, in one row"))])),
			("ecmbar", t("Technical bar"), ConfigSelection(default=werte["ecmbar"], choices=[("top", t("Above the infobar")), ("bottom", t("Below the infobar")), ("off", t("Off"))])),
			("weather", t("Weather in the infobars"), ConfigYesNo(default=werte["weather"])),
			("badges", t("Picture and sound marks"), ConfigSelection(default=werte["badges"], choices=[("icons", t("Symbols")), ("pills", t("Text pills"))])),
			("rating", t("Rating and age at the title"), ConfigYesNo(default=werte["rating"])),
		]
		self.alle = dict(werte)
		self.infobar = infobar
		orte = [(k, n) for k, n in self.felder[0][2].choices.choices if infobar in NUMMER_IN[k]]
		self.felder = [f for f in self.felder if infobar in ELEMENT_IN.get(f[0], "")]
		if orte:
			self.felder.insert(0, ("number", t("Channel number"), ConfigSelection(default=werte["number"] if werte["number"] in dict(orte) else orte[0][0], choices=orte)))
		if infobar in ("A", "B"):  # these two have the backdrop only; it stands first, it changes the most
			self.felder = [f for f in self.felder if f[0] != "artwork"]
			self.felder.insert(0, ("artwork", t("Pictures of the programme"), ConfigSelection(default="backdrop" if werte["artwork"] in ("backdrop", "both") else "off", choices=[("off", t("None")), ("backdrop", t("Backdrop"))])))
		standard_zeigen(self.felder)
		self.felder_alle = self.felder
		self.felder = self.sichtbar()
		ConfigListScreen.__init__(self, [getConfigListEntry(name, feld) for _, name, feld in self.felder], session=session)
		self["zeile"] = Label("")  # the screen of the settings: its name, pill and facts exist here too
		self["wert"] = Label("")
		self["keys"] = StaticText("")
		for n in FAKTEN:
			self[n] = ProgressBar() if n == "platz" else Label("")
		self["key_red"] = StaticText(t("Back"))
		self["key_green"] = StaticText(t("Apply"))
		self["key_yellow"] = StaticText(t("Standard"))
		self["key_blue"] = StaticText("")
		self["status"] = StaticText("")
		self.hinweis = (t("Shown is what this infobar has: %s.") % name + "  " if name else "") + t("Another infobar can offer other rows. What is not listed here keeps its setting.")
		self["hint"] = StaticText(self.hinweis)
		self["preview"] = Pixmap()
		self["actions"] = ActionMap(["SetupActions", "ColorActions"], {
			"cancel": lambda: self.close(None), "red": lambda: self.close(None), "green": self.fertig, "save": self.fertig, "ok": self.fertig,
			"yellow": self.standard,
		}, -2)
		self["config"].onSelectionChanged.append(self.vorschau)
		if hasattr(self, "onChangedEntry"):
			self.onChangedEntry.append(self.vorschau)
		self.onLayoutFinish.append(self.vorschau)

	def sichtbar(self):
		"""The place of the logo is a question only while the number stands in the card, the corner only while it stands in one.
		The flat form of the next programme fits only beside a clock that stands in the bar."""
		w = {k: f.value for k, _, f in self.felder_alle}
		weg = {"logo": w.get("number") != "card", "corner": w.get("number") not in ("card", "line"), "nextcard": w.get("clock") == "card"}
		return [f for f in self.felder_alle if not weg.get(f[0])]

	# as in the settings: onChangedEntry alone does not fire on every image
	def keyLeft(self):
		ConfigListScreen.keyLeft(self)
		self.vorschau()

	def keyRight(self):
		ConfigListScreen.keyRight(self)
		self.vorschau()

	def neu_ordnen(self):
		felder = self.sichtbar()
		if len(felder) != len(self.felder):
			stelle = self["config"].getCurrentIndex()
			self.felder = felder
			self["config"].setList([getConfigListEntry(name, feld) for _, name, feld in felder])
			self["config"].setCurrentIndex(min(stelle, len(felder) - 1))

	def vorschau(self, *_):
		try:
			if self["wert"].instance is None:
				return
			self.neu_ordnen()
			art, name, feld = self.felder[self["config"].getCurrentIndex()]
			wert = feld.value
			for n in FAKTEN:
				self[n].hide()
			self["zeile"].setText(name)
			self["hint"].setText(t("The narrow bar with encryption, picture, sound and network.") if art == "ecmbar" else self.hinweis)
			LumenSettings.pille(self, (t("On") if wert else t("Off")) if isinstance(wert, bool) else feld.getText().split("   (")[0])
			if isinstance(wert, bool):
				wert = "on" if wert else "off"
			werte = dict(self.alle, **{k: f.value for k, _, f in self.felder_alle})
			datei = (leiste_bild if art == "artwork" else leistenbild)(self.infobar, werte) or BILDER + "%s_%s.jpg" % (art, wert)
			if os.path.exists(datei):
				self["preview"].instance.setPixmap(LoadPixmap(datei))
				self["preview"].show()
			else:
				self["preview"].hide()
		except Exception as fehler:
			print("[Lumen] elements", type(fehler).__name__)

	def standard(self):
		"""Yellow: every row back to the curated choice. Nothing is saved before "Apply"."""
		for k, _, feld in self.felder_alle:
			vor = optionen.VORGABE.get(k)
			if isinstance(feld, ConfigSelection) and vor not in [w[0] if isinstance(w, tuple) else w for w in feld.choices.choices]:
				vor = feld.choices.choices[0][0]  # this infobar does not offer the usual place: its own first choice
			feld.value = vor
		self["config"].setList(self["config"].getList())
		self["status"].setText(t("All rows are back at the standard. Green applies it."))
		self.vorschau()

	def fertig(self):
		self.alle.update({k: f.value for k, _, f in self.felder_alle})
		self.close(self.alle)


class LumenAblage(ConfigListScreen, Screen):
	"""The picture store: three settings on the left. On the right what the store holds (three tiles), what loading ahead did or is
	doing (with a bar), what cleaning removed, the answer to the last key, and a short explanation. The settings are saved here;
	the right side is read again every few seconds."""

	TEXTE = ("kopf_a", "zahl_a", "unter_a", "kopf_b", "zahl_b", "unter_b", "kopf_c", "zahl_c", "unter_c", "titel_lauf", "text_lauf", "titel_raum", "text_raum")

	def __init__(self, session):
		Screen.__init__(self, session)
		self.skinName = ["LumenStore"]
		self.setTitle(t("Picture store"))
		wahl = optionen.lesen()
		self.felder = [
			("preload", t("Load pictures ahead"), ConfigSelection(default=wahl.get("preload", "off"), choices=[("off", t("Off"))] + [(str(h), t("Daily at %s") % ("%02d:00" % h)) for h in range(24)])),
			("preloaddays", t("Load ahead how often"), ConfigSelection(default=wahl.get("preloaddays", "3"), choices=[("1", t("Every day")), ("3", t("Every %s days") % 3), ("7", t("Once a week"))])),
			("_bouquets", t("Bouquets to load ahead"), ConfigSelection(default="x", choices=[("x", bouquet_text())])),
			("keep", t("Remove unused pictures after"), ConfigSelection(default=wahl.get("keep", "1"), choices=[(n, t("1 day") if n == "1" else t("%s days") % n) for n in optionen.WAHL["keep"]])),
			("storelimit", t("Largest size of the store"), ConfigSelection(default=wahl.get("storelimit", "10"), choices=[(n, "%s GB" % n) for n in optionen.WAHL["storelimit"]])),
			("_clear", t("Delete all pictures"), ConfigSelection(default="x", choices=[("x", t("OK deletes, after asking"))])),
		]
		standard_zeigen(self.felder)
		ConfigListScreen.__init__(self, [getConfigListEntry(name, feld) for _, name, feld in self.felder], session=session)
		from Components.ProgressBar import ProgressBar
		self["key_red"] = StaticText(t("Back"))
		self["key_green"] = StaticText(t("Save"))
		self["key_yellow"] = StaticText(t("Load now"))
		self["key_blue"] = StaticText(t("Clean up now"))
		self["status"] = StaticText("")
		self["hint"] = StaticText("\n\n".join((
			t("Loading ahead fetches the pictures of the coming programmes at the hour set, as often as chosen. So they are there when you zap."),
			t("A picture nobody needed in the time set is removed. When the store is full, the ones unused longest go first."),
			t("A store of this size never lies in the flash of the box."))))
		for name in self.TEXTE:
			self[name] = StaticText("")
		self["platz"] = ProgressBar()
		self["lauf"] = ProgressBar()
		self["actions"] = ActionMap(["SetupActions", "ColorActions"], {
			"cancel": self.zurueck, "red": self.zurueck, "green": self.sichern, "save": self.sichern, "yellow": self.laden, "blue": self.raeumen, "ok": self.ok,
		}, -2)
		from enigma import eTimer
		self.takt = eTimer()
		self.takt.callback.append(self.neu_lesen)
		self.onLayoutFinish.append(self.anfang)
		self.onClose.append(self.takt.stop)
		if hasattr(self, "onChangedEntry"):
			self.onChangedEntry.append(self.neu_lesen)

	def anfang(self):
		self.neu_lesen()
		self.takt.start(3000, False)

	def bouquets_zeigen(self):
		"""The row of the bouquets says what is chosen; it is read again after the chooser closed."""
		try:
			feld = [f for k, _, f in self.felder if k == "_bouquets"][0]
			text = bouquet_text()
			if feld.choices.choices != [("x", text)]:
				feld.setChoices([("x", text)], default="x")
				self["config"].setList(self["config"].getList())
		except Exception as fehler:
			print("[Lumen] picture store", type(fehler).__name__)

	def neu_lesen(self, *_):
		from time import localtime, strftime
		self.bouquets_zeigen()
		try:
			from Components.Renderer import LumenPoster
			s = LumenPoster.ablage_stand()
		except Exception as fehler:
			print("[Lumen] picture store", type(fehler).__name__)
			return
		heute = strftime("%d.%m.")
		wann = lambda z: (strftime("%H:%M", localtime(z)) if strftime("%d.%m.", localtime(z)) == heute else strftime("%d.%m. %H:%M", localtime(z))) if z else "–"
		gb = lambda b: ("%.1f GB" % (b / 1024 ** 3)).replace(".", "." if t("OFF") == "OFF" else ",") if b >= 1024 ** 3 else "%d MB" % (b // 1048576)
		setzen = lambda name, wert: self[name].setText(wert)
		b = s["bericht"]
		# tiles
		setzen("kopf_a", t("Pictures"))
		setzen("zahl_a", str(s["bilder"]) if s["ordner"] else "–")
		setzen("unter_a", s["ordner"].replace("/lumen-skin/images/", "") if s["ordner"] else t("no drive"))
		setzen("kopf_b", t("Used"))
		setzen("zahl_b", gb(s["bytes"]) if s["ordner"] else "–")
		setzen("unter_b", ("%s %s" % (t("of"), gb(s["grenze"]))) if s["ordner"] else "")
		self["platz"].setValue(min(100, s["bytes"] * 100 // s["grenze"]) if s["grenze"] else 0)
		stunde = self.felder[0][2].value
		setzen("kopf_c", t("Next run"))
		if stunde == "off":
			setzen("zahl_c", t("Off"))
			setzen("unter_c", "")
		else:
			setzen("zahl_c", "%02d:00" % int(stunde))
			setzen("unter_c", t("today") if localtime().tm_hour < int(stunde) and optionen_tag() != strftime("%Y-%m-%d") else t("tomorrow"))
		# loading ahead
		setzen("titel_lauf", t("Loading ahead"))
		if s["laeuft"]:
			self["lauf"].setValue(s["fertig"] * 100 // max(1, s["gesamt"]))
			from time import time
			rest = ""
			if b.get("start") and s["fertig"] > 50:  # an estimate from the pace so far; pictures already in the store go fast, new ones slowly
				minuten = int((time() - b["start"]) / s["fertig"] * (s["gesamt"] - s["fertig"]) / 60) + 1
				rest = "  " + (t("About %d min left.") % minuten if minuten < 90 else t("About %d h left.") % ((minuten + 30) // 60))
			setzen("text_lauf", t("Running: %d of %d pictures checked, %d already there, %d newly loaded.") % (s["fertig"], s["gesamt"], s.get("da", 0), s["neu"]) + rest + ("\n" + t("%d channels, %d titles") % (b.get("sender", 0), b.get("titel", 0)) if b.get("titel") else ""))
		elif b.get("start"):
			self["lauf"].setValue(100 if b.get("ende") else 0)
			setzen("text_lauf", ("%s %s:  %s" % (t("Last run"), wann(b["start"]), t("%d channels, %d titles") % (b.get("sender", 0), b.get("titel", 0))) if b.get("titel") else "%s %s" % (t("Last run"), wann(b["start"]))) + "\n" + ((t("%d new pictures, done at %s") % (b.get("neu", 0), wann(b["ende"]))) if b.get("ende") else t("Not finished: the box was restarted or switched off. It goes on by itself a few minutes after the start.")))
		else:
			self["lauf"].setValue(0)
			setzen("text_lauf", t("No run noted yet. Yellow starts one now."))
		# cleaning
		setzen("titel_raum", t("Cleaning up"))
		if b.get("aufgeraeumt"):
			setzen("text_raum", t("Last removed %s:  %d pictures, %s") % (wann(b["aufgeraeumt"]), b.get("entfernt", 0), gb(b.get("frei", 0))) + ("\n" + t("Last checked %s") % wann(b["geprueft"]) if b.get("geprueft", 0) > b["aufgeraeumt"] else ""))
		elif b.get("geprueft"):
			setzen("text_raum", t("Last checked %s:  nothing to remove.") % wann(b["geprueft"]))
		else:
			setzen("text_raum", t("Not checked yet. It runs after every loading ahead, or with Blue."))

	def werte(self):
		return {k: f.value for k, _, f in self.felder if not k.startswith("_")}

	def ok(self):
		"""OK on the row 'Delete all pictures' asks and deletes; on the other rows it does nothing."""
		try:
			zeile = self.felder[self["config"].getCurrentIndex()][0]
			if zeile == "_clear":
				self.alles_fragen()
			elif zeile == "_bouquets":
				self.vorab_bouquets()
		except Exception as fehler:
			print("[Lumen] picture store", type(fehler).__name__)

	def sichern(self, schliessen=True):
		wahl = optionen.lesen()
		wahl.update(self.werte())
		try:
			from Components.Renderer import LumenPoster
			if wahl["preload"] != "off" and not LumenPoster.vorab_moeglich():
				wahl["preload"] = "off"
				self.felder[0][2].value = "off"
				self["config"].setList(self["config"].getList())
				self["status"].setText(t(OHNE_LAUFWERK))
				schliessen = False
			optionen.schreiben(wahl)
			LumenPoster.platte["zahl_zeit"] = 0  # the new numbers count at once
		except Exception as fehler:
			print("[Lumen] picture store", type(fehler).__name__)
		if schliessen:
			self.close(self.werte())

	def zurueck(self):
		self.close(None)

	def laden(self):
		self.sichern(False)
		anzahl = vorab_laden()
		if anzahl > 0:
			vorab_melden()
		self["status"].setText(t(OHNE_LAUFWERK) if anzahl < 0 else (t("Started: pictures for %d programmes.") % anzahl + "\n" + t("It runs in the background, also when you leave this page. A notice appears when it is done.")) if anzahl else t("Nothing to load: no programme data for this bouquet."))
		self.neu_lesen()

	def raeumen(self):
		self.sichern(False)
		self["status"].setText(t("Cleaning up …"))
		from threading import Thread

		def lauf():
			try:
				from Components.Renderer import LumenPoster
				entfernt, frei = LumenPoster.aufraeumen()
				self.ergebnis = (t("Removed: %d pictures, %d MB") % (entfernt, frei // 1048576)) if entfernt else t("Nothing to remove: every picture was needed in the time set, and the store is below its limit.")
			except Exception as fehler:
				self.ergebnis = type(fehler).__name__
		self.ergebnis = None
		Thread(target=lauf, daemon=True).start()
		from enigma import eTimer
		self.pruef = eTimer()
		self.pruef.callback.append(self.geraeumt)
		self.pruef.start(500, False)
		self.onClose.append(self.pruef.stop)

	def alles_fragen(self):
		"""MENU: empty the store, but only after a clear yes. The answer defaults to no."""
		try:
			from Components.Renderer import LumenPoster
			s = LumenPoster.ablage_stand()
		except Exception as fehler:
			print("[Lumen] picture store", type(fehler).__name__)
			return
		if not s.get("bilder"):
			self["status"].setText(t("Nothing to remove: every picture was needed in the time set, and the store is below its limit.").split(":")[0] + ".")
			return
		groesse = "%d MB" % (s.get("bytes", 0) // 1048576)
		self.session.openWithCallback(self.alles_loeschen, MessageBox, t("Delete all %d pictures of the store (%s)? They are fetched again when they are needed.") % (s["bilder"], groesse), MessageBox.TYPE_YESNO, default=False)

	def alles_loeschen(self, ja):
		if not ja:
			return
		self["status"].setText(t("Deleting …"))
		from threading import Thread

		def lauf():
			try:
				from Components.Renderer import LumenPoster
				entfernt, frei = LumenPoster.alles_loeschen()
				self.ergebnis = t("Removed: %d pictures, %d MB") % (entfernt, frei // 1048576)
			except Exception as fehler:
				self.ergebnis = type(fehler).__name__
		self.ergebnis = None
		Thread(target=lauf, daemon=True).start()
		from enigma import eTimer
		self.pruef = eTimer()
		self.pruef.callback.append(self.geraeumt)
		self.pruef.start(500, False)
		self.onClose.append(self.pruef.stop)

	def geraeumt(self):
		if self.ergebnis is not None:
			self.pruef.stop()
			self["status"].setText(self.ergebnis)
			self.neu_lesen()


def optionen_tag():
	"""The day loading ahead last ran by the clock, so the page can say whether today's run is still to come."""
	return vorab_tag.get("tag", "")


ERKLAERT = {  # one sentence per row of the settings, shown beside the list
	"colour": "The accent colour of bars, marks and buttons. The picture shows where it appears.",
	"resolution": "The size the skin is drawn in. 2560x1440 is sharper; 1920x1080 is for boxes that do not start with the large size.",
	"glass": "How much of the TV picture shows through the panels.",
	"infobar": "The bar that appears when you zap or press OK.",
	"progress": "How the infobar shows how far the programme is: as a thin bar, as a tinted area or both.",
	"secondinfobar": "The second page of the infobar, on pressing OK twice.",
	"eventview": "The page with the full description of a programme.",
	"epg": "The programme list of one channel.",
	"channellist": "The channel list with what is on now.",
	"folders": "What the right side shows while a folder is marked in the channel list.",
	"_elements": "Which parts the infobar shows: weather, rating, channel number, decryption line and more. OK opens the list.",
	"mainmenu": "Puts an entry for these settings into the main menu of the receiver.",
	"updates": "Lumen looks for a new version once a day and tells you. Nothing is installed without you.",
	"posters": "Where posters and backdrops are kept, so they are there right after a restart. OK opens the picture store.",
	"preload": "At this hour Lumen fetches the pictures of the coming programmes, so they are there when you zap.",
	"preloaddays": "How often that run happens. Less often means it reads further ahead in the EPG at once.",
}
GRUPPEN = {"colour": "Appearance", "infobar": "Views", "posters": "Pictures", "updates": "Skin"}  # heading above the row named
FAKTEN = ["decke", "platz_text", "platz_zahl", "platz", "wahl_marke"] + ["%s_%s" % (a, b) for a in ("kachel", "kopf", "zahl", "unter") for b in "abc"] + ["wahl_%s%d" % (a, i) for a in ("", "n_", "t_") for i in range(5)]


class LumenSettings(OrtWahl, ConfigListScreen, Screen):
	skin = """
	<screen name="LumenSettings" position="center,center" size="2400,1080" resolution="2560,1440" title="Lumen" flags="wfNoBorder" backgroundColor="#00101117">
		<eLabel position="0,0" size="2400,1080" backgroundColor="#00191b24" cornerRadius="30" zPosition="-2" />
		<widget source="Title" render="Label" position="56,32" size="2288,84" font="Regular;56" foregroundColor="#00f6efe4" backgroundColor="#00191b24" transparent="1" zPosition="1" />
		<widget name="config" position="56,140" size="1224,560" itemHeight="80" font="Regular;40" scrollbarMode="showOnDemand" backgroundColor="#00191b24" zPosition="1" />
		<eLabel position="56,724" size="2288,2" backgroundColor="#0027272c" />
		<widget source="status" render="Label" position="56,744" size="2288,72" font="Regular;34" foregroundColor="#00ffb36b" backgroundColor="#00191b24" transparent="1" zPosition="1" />
		<widget source="hint" render="Label" position="56,820" size="2288,140" font="Regular;30" foregroundColor="#00a39d95" backgroundColor="#00191b24" transparent="1" zPosition="1" />
		<eLabel position="1312,136" size="1040,585" backgroundColor="#00101117" cornerRadius="16" zPosition="-1" />
		<widget name="preview" position="1312,136" size="1040,585" alphatest="on" zPosition="1" />
		<eLabel position="56,1002" size="16,16" backgroundColor="#00ef4458" cornerRadius="8" />
		<widget source="key_red" render="Label" position="84,988" size="380,44" font="Regular;32" foregroundColor="#00f6efe4" backgroundColor="#00191b24" transparent="1" zPosition="1" />
		<eLabel position="476,1002" size="16,16" backgroundColor="#005ee08a" cornerRadius="8" />
		<widget source="key_green" render="Label" position="504,988" size="380,44" font="Regular;32" foregroundColor="#00f6efe4" backgroundColor="#00191b24" transparent="1" zPosition="1" />
		<eLabel position="896,1002" size="16,16" backgroundColor="#00ffd23f" cornerRadius="8" />
		<widget source="key_yellow" render="Label" position="924,988" size="380,44" font="Regular;32" foregroundColor="#00f6efe4" backgroundColor="#00191b24" transparent="1" zPosition="1" />
		<eLabel position="1316,1002" size="16,16" backgroundColor="#004ea3ff" cornerRadius="8" />
		<widget source="key_blue" render="Label" position="1344,988" size="380,44" font="Regular;32" foregroundColor="#00f6efe4" backgroundColor="#00191b24" transparent="1" zPosition="1" />
	</screen>"""

	def __init__(self, session):
		Screen.__init__(self, session)
		self.setTitle(t("Lumen settings") + "  " + optionen.version())
		wahl = optionen.lesen()
		A = t("Standard")
		ablagen, self.ablage_text = laufwerke(wahl.get("posters", "auto"))
		self.ablagen = list(ablagen)
		self.felder = [
			("colour", t("Colour"), ConfigSelection(default=wahl["colour"], choices=[("amber", t("Amber")), ("blue", t("Blue")), ("mint", t("Mint")), ("violet", t("Violet")), ("coral", t("Coral")), ("turquoise", t("Turquoise")), ("ice", t("Ice grey")), ("rose", t("Rosé")), ("lime", t("Lime")), ("lucia", "Lucia"), ("jason", "Jason")])),
			("resolution", t("Resolution"), ConfigSelection(default=wahl.get("resolution", "1440"), choices=([("1440", t("2560x1440, as drawn"))] if optionen.darf_1440() else []) + [("1080", t("1920x1080, scaled down"))])),
			("glass", t("Glass"), ConfigSelection(default=wahl["glass"], choices=[("light", t("Light")), ("medium", t("Medium")), ("strong", t("Opaque"))])),
			("infobar", t("Infobar"), ConfigSelection(default=wahl["infobar"], choices=infoleisten())),
			("_elements", t("Elements of the infobar"), ConfigSelection(default="x", choices=[("x", t("OK opens the list"))])),
			("progress", t("Progress in the infobar"), ConfigSelection(default=wahl.get("progress", "bar"), choices=[("bar", t("Thin bar")), ("area", t("Tinted area")), ("both", t("Area and bar"))])),
			("secondinfobar", t("Second infobar"), ConfigSelection(default=wahl["secondinfobar"], choices=[("A", A), ("B", t("With posters")), ("C", t("With backdrop")), ("D", t("Tall, with backdrop and guide")), ("E", t("Poster page at the right edge"))])),
			("eventview", t("Programme details"), ConfigSelection(default=wahl["eventview"], choices=[("A", A), ("B", t("Text only")), ("C", t("With backdrop"))])),
			("epg", t("EPG of one channel"), ConfigSelection(default=wahl["epg"], choices=[("A", A), ("B", t("Wide list without image")), ("C", t("Portrait poster")), ("D", t("With backdrop"))])),
			("channellist", t("Channel list"), ConfigSelection(default=wahl["channellist"], choices=[("A", A), ("B", t("Without poster")), ("C", t("Only the list")), ("D", t("With live TV"))])),
			("folders", t("Marked folder"), ConfigSelection(default=wahl["folders"], choices=[("list", t("Only the list")), ("content", t("With its channels"))])),
			("posters", t("Poster storage"), ConfigSelection(default=wahl.get("posters", "auto"), choices=ablagen)),
			("preload", t("Load pictures ahead"), ConfigSelection(default=wahl.get("preload", "off"), choices=[("off", t("Off"))] + [(str(h), t("Daily at %s") % ("%02d:00" % h)) for h in range(24)])),
			("preloaddays", t("Load ahead how often"), ConfigSelection(default=wahl.get("preloaddays", "3"), choices=[("1", t("Every day")), ("3", t("Every %s days") % 3), ("7", t("Once a week"))])),
			("updates", t("Look for updates by itself"), ConfigYesNo(default=wahl["updates"])),
			("mainmenu", t("Show Lumen in the main menu"), ConfigYesNo(default=wahl["mainmenu"])),
		]
		self.elemente = {k: wahl.get(k, optionen.VORGABE[k]) for k in ELEMENTE}  # set in a list of their own, saved with the rest
		self.ablage = {k: wahl.get(k, optionen.VORGABE[k]) for k in ("keep", "storelimit")}  # set on the page of the picture store
		standard_zeigen(self.felder)
		liste = []
		for art, name, feld in self.felder:
			if art in GRUPPEN:
				liste.append((t(GRUPPEN[art]).upper(),))  # a heading: the marker never rests on it
			liste.append(getConfigListEntry(name, feld))
		ConfigListScreen.__init__(self, liste, session=session)
		self["zeile"] = Label("")
		self["wert"] = Label("")
		self["keys"] = StaticText("")
		for name in FAKTEN:
			self[name] = ProgressBar() if name == "platz" else Label("")
		self.letzte = 1
		self["key_red"] = StaticText(t("Close"))
		self["key_green"] = StaticText(t("Save"))
		self["key_yellow"] = StaticText(t("Update"))
		self["key_blue"] = StaticText(t("More"))
		self["status"] = StaticText("")
		self["hint"] = StaticText("")
		self["actions"] = ActionMap(["SetupActions", "ColorActions"], {
			"cancel": self.schliessen, "red": self.schliessen, "green": self.speichern,
			"yellow": self.update, "blue": self.mehr, "save": self.speichern, "ok": self.ok,
		}, -2)
		self["preview"] = Pixmap()
		self.laeuft = False
		self.ausgabe = []
		self.zeigen()
		self["config"].onSelectionChanged.append(self.vorschau)
		if hasattr(self, "onChangedEntry"):
			self.onChangedEntry.append(self.vorschau)
		self.onLayoutFinish.append(self.vorschau)
		# The poster search runs in the background: its line here has to move by itself
		from enigma import eTimer
		self.such_lief = False
		self.such_takt = eTimer()
		self.such_takt.callback.append(self.such_stand)
		self.such_takt.start(2000)
		self.onClose.append(self.such_takt.stop)

	def ok(self):
		art = self.zeile()[0]
		if not self.laeuft and art in ("posters", "preload", "preloaddays"):
			self.session.openWithCallback(self.ablage_fertig, LumenAblage)
			return
		if not self.laeuft and art == "_elements":
			leiste = next(f for k, _, f in self.felder if k == "infobar")
			self.session.openWithCallback(self.elemente_gewaehlt, LumenElemente, self.elemente, leiste.value, leiste.getText().split("   (")[0])

	def elemente_gewaehlt(self, werte):
		if werte:
			self.elemente = werte
			self["status"].setText(t("The elements take effect after saving."))

	def zeile(self):
		"""(key, name, field) of the marked row; three empty values on a heading."""
		jetzt = self["config"].getCurrent()
		if isinstance(jetzt, tuple) and len(jetzt) >= 2:
			for eintrag in self.felder:
				if eintrag[2] is jetzt[1]:
					return eintrag
		return "", "", None

	def vorschau(self):
		"""The right side for the marked row: its name, the choice as a pill, a picture of the view or the facts, one sentence."""
		try:
			if self["wert"].instance is None:  # called before the window is laid out
				return
			art, name, feld = self.zeile()
			nr = self["config"].getCurrentIndex()
			if feld is None:  # a heading: on to the next row in the direction of travel
				ende = len(self["config"].getList()) - 1
				self["config"].setCurrentIndex(ende if nr == 0 and self.letzte == 1 else nr + 1 if nr >= self.letzte or nr == 0 else nr - 1)
				return
			self.letzte = nr
			wert = feld.value
			if isinstance(wert, bool):
				wert = "on" if wert else "off"
			self["zeile"].setText(name)
			self.pille("" if art == "_elements" else (t("On") if feld.value else t("Off")) if isinstance(feld.value, bool) else feld.getText().split("   (")[0])
			self["hint"].setText(t(ERKLAERT.get(art, "")))
			bild = BILDER + ("infobar_%s.jpg" % next(f for k, _, f in self.felder if k == "infobar").value if art == "_elements" else "%s_%s.jpg" % (art, wert))
			if art in ("infobar", "_elements"):  # the chosen infobar with the elements chosen for it
				bild = leiste_bild(next(f for k, _, f in self.felder if k == "infobar").value, self.elemente) or bild
			fakten = self.fakten(art, feld)
			for n in FAKTEN:
				self[n].hide()
			if fakten:
				self["preview"].hide()
				self["decke"].show()
				for b, (kopf, zahl, unter) in zip("abc", fakten["kacheln"]):
					for n, text in (("kachel", ""), ("kopf", kopf.upper()), ("zahl", zahl), ("unter", unter)):
						self["%s_%s" % (n, b)].setText(text)
						self["%s_%s" % (n, b)].show()
				if "platz" in fakten:
					self["platz_text"].setText(t("Space in the store"))
					self["platz_zahl"].setText("%d %%" % fakten["platz"])
					self["platz"].setValue(fakten["platz"])
					for n in ("platz_text", "platz_zahl", "platz"):
						self[n].show()
				from enigma import ePoint
				if not hasattr(self, "wahl_orte"):
					self.wahl_orte = {w % i: (self[w % i].instance.position().x(), self[w % i].instance.position().y()) for w in ("wahl_%d", "wahl_n_%d", "wahl_t_%d") for i in range(5)}
					self.wahl_hub = self.wahl_orte["wahl_0"][1] - self["platz_text"].instance.position().y()
					self.wahl_oben = self.wahl_orte["wahl_0"][1] - self["kachel_a"].instance.position().y()
				hub = 0 if "platz" in fakten else self.wahl_hub if fakten["kacheln"] else self.wahl_oben  # no fill level: the lines move up into its place
				for n, (x, y) in self.wahl_orte.items():
					self[n].instance.move(ePoint(x, y - hub))
				for i, (n, text, an) in enumerate(fakten.get("wahl", ())[:5]):
					self["wahl_n_%d" % i].setText(n)
					self["wahl_t_%d" % i].setText(text)
					for w in ("wahl_%d", "wahl_n_%d", "wahl_t_%d"):
						self[w % i].show()
					if an:
						ort, hoch = self["wahl_%d" % i].instance.position(), self["wahl_%d" % i].instance.size().height()
						marke = self["wahl_marke"].instance
						marke.move(ePoint(ort.x() + marke.size().width(), ort.y() + (hoch - marke.size().height()) // 2))
						self["wahl_marke"].show()
			elif os.path.exists(bild):
				self["preview"].instance.setPixmap(LoadPixmap(bild))
				self["preview"].show()
			else:
				self["preview"].hide()
		except Exception as fehler:
			print("[Lumen] preview", type(fehler).__name__, fehler)

	def pille(self, text):
		"""The chosen value on the accent colour, as wide as its words, at the right edge."""
		from enigma import ePoint, eSize
		feld = self["wert"].instance
		if not hasattr(self, "pillen_ort"):
			self.pillen_ort = (feld.position().x() + feld.size().width(), feld.position().y(), feld.size().width(), feld.size().height())
		rechts, oben, breit, hoch = self.pillen_ort
		feld.resize(eSize(breit, hoch))
		self["wert"].setText(text)
		if not (text or "").strip():  # a row without a value of its own shows no empty pill
			self["wert"].hide()
			self["zeile"].instance.resize(eSize(max(10, rechts - self["zeile"].instance.position().x()), self["zeile"].instance.size().height()))
			ueberschrift_passend(self["zeile"])
			return
		self["wert"].show()
		weite = min(breit, feld.calculateSize().width() + hoch)
		feld.resize(eSize(weite, hoch))
		feld.move(ePoint(rechts - weite, oben))
		name = self["zeile"].instance  # the row's name gets all the room left of the pill
		name.resize(eSize(max(10, rechts - weite - hoch // 2 - name.position().x()), name.size().height()))
		ueberschrift_passend(self["zeile"])

	def fakten(self, art, feld):
		"""Rows without a picture of their own get figures: None, or tiles (heading, figure, line below), a fill level, the choices."""
		from time import localtime, strftime
		if art == "updates":
			return {"kacheln": [(t("Installed"), optionen.version(), "Lumen"), (t("Search"), t("On") if feld.value else t("Off"), t("daily") if feld.value else "")],
				"wahl": [(t("Yellow"), t("looks for a new version now"), False)]}
		if art == "_elements":  # what the chosen infobar shows now, in place of a picture
			leiste = next(f for k, _, f in self.felder if k == "infobar").value
			namen = {"number": "Channel number", "corner": "Position of the number", "logo": "Channel logo", "nextcard": "Card of the next programme", "ecmbar": "Technical bar", "clock": "Clock and date", "facts": "Technical facts", "artwork": "Pictures of the programme", "weather": "Weather in the infobars", "badges": "Picture and sound marks", "rating": "Rating and age at the title"}
			werte = {"pill": "Under the logo", "picture": "With picture", "bar": "In the bar above", "card": "Card in the corner", "line": "Large with a line", "off": "Off", "top": "Above the infobar", "bottom": "Below the infobar", "backdrop": "Backdrop", "poster": "Poster instead of the logo", "both": "Backdrop and poster", "columns": "In columns", "icons": "Symbols", "pills": "Text pills", True: "On", False: "Off"}
			zeilen = [(t(namen[k]), t({"top": "In the card", "bottom": "In the infobar", "right": "Top right", "left": "Top left", "below": "Bottom left, above the infobar"}[self.elemente.get(k)] if k in ("logo", "corner") else werte.get(self.elemente.get(k), str(self.elemente.get(k)))), False) for k in ELEMENTE if k in namen and self.elemente.get("number") in {"logo": ("card",), "corner": ("card", "line")}.get(k, (self.elemente.get("number"),)) and leiste in (NUMMER_IN.get(self.elemente.get(k), "") if k == "number" else ELEMENT_IN.get(k, ""))]
			return {"kacheln": [], "wahl": zeilen} if zeilen and not os.path.exists(BILDER + "infobar_%s.jpg" % leiste) else None
		if art not in ("posters", "preload", "preloaddays"):
			return None
		try:
			from Components.Renderer import LumenPoster
			s = LumenPoster.ablage_stand()
		except Exception as fehler:
			print("[Lumen] facts", type(fehler).__name__)
			return None
		komma = lambda text: text.replace(".", "." if t("OFF") == "OFF" else ",")
		gb = lambda b: komma("%.1f GB" % (b / 1024 ** 3)) if b >= 1024 ** 3 else "%d MB" % (b // 1048576)
		heute = strftime("%d.%m.")
		wann = lambda z: (strftime("%H:%M", localtime(z)) if strftime("%d.%m.", localtime(z)) == heute else strftime("%d.%m. %H:%M", localtime(z))) if z else t("never")
		bilder = (t("Pictures"), str(s["bilder"]) if s["ordner"] else "–", s["ordner"].replace("/lumen-skin/images/", "") if s["ordner"] else t("no drive"))
		belegt = (t("Used"), gb(s["bytes"]) if s["ordner"] else "–", ("%s %s" % (t("of"), gb(s["grenze"]))) if s["ordner"] and s["grenze"] else "")
		if art == "posters":
			namen = dict(self.ablagen)
			kurz = lambda w: self.ablage_text.get(w, "").split(":  ", 1)[-1] if w == "auto" else self.ablage_text.get(w, "").split("  ·  ", 1)[-1] if "  ·  " in self.ablage_text.get(w, "") else self.ablage_text.get(w, "").split(", ", 1)[-1] if w == "off" else ""
			werte = [w for w, _ in self.ablagen]
			ab = max(0, min(werte.index(feld.value) - 2, len(werte) - 5)) if feld.value in werte else 0
			lang = self.ablage_text.get(feld.value, "").split(":  ", 1)[-1].split("  ·  ")[0]  # what this choice stores on: "Hard disk /media/hdd"
			laufwerk = (t("Drive"), lang.split(" /")[0], "/" + lang.split(" /", 1)[1]) if " /" in lang else (t("Drive"), "Flash" if feld.value == "internal" else "RAM", kurz(feld.value).split("  ·  ")[0])
			return {"kacheln": [laufwerk, belegt, bilder],
				"platz": min(100, s["bytes"] * 100 // s["grenze"]) if s["grenze"] else 0,
				"wahl": [(namen[w], kurz(w), w == feld.value) for w in werte[ab:ab + 5]]}
		b = s["bericht"]
		stunde = next(f for k, _, f in self.felder if k == "preload").value
		naechster = (t("Next run"), t("Off"), "") if stunde == "off" else (t("Next run"), "%02d:00" % int(stunde), t("today") if localtime().tm_hour < int(stunde) and optionen_tag() != strftime("%Y-%m-%d") else t("tomorrow"))
		letzter = (t("Last run"), wann(b.get("ende") or b.get("start")), ("%d %s" % (b.get("neu", 0), t("newly loaded"))) if b.get("start") else "")
		zeilen = [(t("Used"), " ".join(belegt[1:]), False)] if s["ordner"] else []
		if b.get("start"):
			zeilen.insert(0, (t("Last run"), ("%s  ·  %s" % (wann(b["start"]), t("%d channels, %d titles") % (b.get("sender", 0), b.get("titel", 0)))) if b.get("titel") else wann(b["start"]), False))
		zeilen.append((t("Picture store"), t("OK opens it: clean up, size, start a run"), False))
		return {"kacheln": [naechster, letzter, bilder], "wahl": zeilen}

	def such_stand(self):
		try:
			from Components.Renderer import LumenPoster
			laeuft = LumenPoster.nachsuche["laeuft"]
			if laeuft or self.such_lief:  # once more at the end, for the result
				self.zeigen()
			self.such_lief = laeuft
		except Exception as fehler:
			print("[Lumen] search line", type(fehler).__name__)

	def zeigen(self, text=""):
		quellen = "\nMetadata provided by TheTVDB (thetvdb.com)" if schluessel_gesetzt(SCHLUESSEL_TVDB) else ""  # their terms ask for this line
		stand = "   ·   ".join("%s: %s" % (name, t("set") if schluessel_gesetzt(ziel) else t("not set")) for name, ziel in (("TMDB", SCHLUESSEL), ("TheTVDB", SCHLUESSEL_TVDB), ("fanart.tv", SCHLUESSEL_FANART)))
		self["keys"].setText(stand + quellen)
		self["status"].setText(text or self.nachsuche_text() or "")

	def nachsuche_text(self):
		"""How far the search for missing posters is, or its result for ten minutes after the end."""
		try:
			from time import time
			from Components.Renderer import LumenPoster
			n = LumenPoster.nachsuche
			if n["laeuft"]:
				return t("Poster search: %d of %d titles, %d found so far") % (n["fertig"], n["gesamt"], n["gefunden"])
			if n["ende"] and time() - n["ende"] < 600:
				return t("Poster search finished: %d of %d titles have a picture now") % (n["gefunden"], n["gesamt"])
		except Exception as fehler:
			print("[Lumen] search state", type(fehler).__name__)
		return ""

	# A new value shows its picture at once. onChangedEntry alone does not fire on every image.
	def keyLeft(self):
		ConfigListScreen.keyLeft(self)
		self.vorschau()

	def keyRight(self):
		ConfigListScreen.keyRight(self)
		self.vorschau()

	def schliessen(self):
		if not self.laeuft:
			self.close()

	def speichern(self):
		if self.laeuft:
			return
		wahl = {k: f.value for k, _, f in self.felder if not k.startswith("_")}
		wahl.update(self.elemente)
		wahl.update(self.ablage)
		if wahl == optionen.lesen() and os.path.exists(optionen.DATEI):
			self.close()
			return
		alt = optionen.lesen()
		optionen.schreiben(wahl)
		if wahl.get("preload", "off") != "off":  # only with a drive: hundreds of images must not land in the box's flash
			try:
				from Components.Renderer import LumenPoster
				if not LumenPoster.vorab_moeglich():
					wahl["preload"] = "off"
					optionen.schreiben(wahl)
					self.session.open(MessageBox, t(OHNE_LAUFWERK), MessageBox.TYPE_INFO, timeout=12)
			except Exception as fehler:
				print("[Lumen] loading ahead", type(fehler).__name__)
		senderliste_ansicht(wahl["channellist"], alt.get("channellist"))
		if wahl["secondinfobar"] != alt.get("secondinfobar"):
			zweite_infobar_zeigen()
		if os.path.exists(LUMEN + "skin_base.lumen.xml") and all(wahl[k] == alt.get(k) for k in wahl if k not in optionen.OHNE_BAU):
			self.close()  # only the update search or the poster store changed: nothing to build
			return
		self.laeuft = True
		self.zeigen(t("Applying, this takes about a minute ..."))
		self.ausgabe = []
		self.bau = eConsoleAppContainer()
		self.bau.dataAvail.append(lambda d: self.ausgabe.append(d.decode(errors="replace") if isinstance(d, bytes) else d))
		self.bau.appClosed.append(self.gebaut)
		self.bau.execute("python3 " + LUMEN + "tools/build.py")

	def gebaut(self, code):
		self.laeuft = False
		if code:
			zeilen = "".join(self.ausgabe).strip().splitlines()[-4:]
			self.session.open(MessageBox, t("The skin could not be built, nothing was changed:") + "\n" + "\n".join(zeilen), MessageBox.TYPE_ERROR)
			self.zeigen()
			return
		# No question any more: with a timeout the box stayed hidden until the screen closed, so nothing seemed to happen.
		# TryQuitMainloop asks by itself if a recording is running.
		self.session.open(TryQuitMainloop, 3)

	def neustart(self, ja):
		if ja:
			self.session.open(TryQuitMainloop, 3)
		else:
			self.close()

	def tmdb(self, ziel=SCHLUESSEL):
		if self.laeuft:
			return
		# a key that is set is shown shortened: start and end, the middle hidden. Left unchanged, nothing is saved.
		self.verdeckt, self.schluessel_ziel = "", ziel
		try:
			alt = open(ziel, encoding="utf-8-sig").read().strip()
			if len(alt) > 10:
				self.verdeckt = alt[:4] + "********" + alt[-4:]
		except OSError:
			pass
		titel = t("A key is set. Type a new one to replace it.") if self.verdeckt else t({SCHLUESSEL: "Key from themoviedb.org (API key v3)", SCHLUESSEL_FANART: "Key from fanart.tv (personal API key)"}.get(ziel, "Key from thetvdb.com (API key v4)"))
		self.session.openWithCallback(self.tmdb_fertig, VirtualKeyBoard, title=titel, text=self.verdeckt)

	def tmdb_fertig(self, text):
		if (text or "").strip() == getattr(self, "verdeckt", "") or not schluessel_pruefen(text):
			return
		schluessel_speichern(schluessel_pruefen(text), getattr(self, "schluessel_ziel", SCHLUESSEL))
		self.vergessen(still=True)
		self.zeigen()

	def vorab_bouquets(self, stelle=0):
		"""Which bouquets are loaded ahead: the one on screen, all, or a choice. A bouquet is ticked with OK, the list
		comes back at the same place until "Done"."""
		wahl = vorab_wahl()
		punkte = [(t("Done"), "fertig"), (("[x]  " if not wahl else "[  ]  ") + t("Only the bouquet on screen"), "aktuell"), (("[x]  " if "*" in wahl else "[  ]  ") + t("All bouquets"), "alle")]
		try:
			punkte += [(("[x]  " if datei in wahl else "[  ]  ") + name, datei) for datei, name, _ in tv_bouquets()]
		except Exception as fehler:
			print("[Lumen] bouquets", type(fehler).__name__)
		self.session.openWithCallback(self.vorab_bouquet_gewaehlt, ChoiceBox, title=t("Bouquets for loading ahead"), list=punkte, selection=min(stelle, len(punkte) - 1))

	def vorab_bouquet_gewaehlt(self, punkt):
		if not punkt or punkt[1] == "fertig":
			return
		wahl = [w for w in vorab_wahl() if w != "*"]
		if punkt[1] == "aktuell":
			wahl = []
		elif punkt[1] == "alle":
			wahl = ["*"]
		elif punkt[1] in wahl:
			wahl.remove(punkt[1])
		else:
			wahl.append(punkt[1])
		vorab_wahl_speichern(wahl)
		try:
			stelle = 3 + [b[0] for b in tv_bouquets()].index(punkt[1])
		except (ValueError, Exception):
			stelle = 0
		if punkt[1] in ("aktuell", "alle"):
			return
		self.vorab_bouquets(stelle)

	def update(self):
		if self.laeuft:
			return
		self.zeigen("...")
		im_hintergrund(neueste, self.verglichen)

	def ablage_fertig(self, werte=None):
		"""The page of the picture store saves by itself; here its values are taken over so that saving these settings keeps them."""
		wahl = optionen.lesen()
		self.ablage = {k: wahl[k] for k in ("keep", "storelimit")}
		for k, _, feld in self.felder:
			if k in ("preload", "preloaddays"):
				feld.value = wahl.get(k, optionen.VORGABE[k])
		self["config"].invalidateCurrent()

	def mehr(self):
		if self.laeuft:
			return
		punkte = [(t("Tonight at 20:15"), "abend"), (t("Setup assistant"), "assistent"), (t("Picture store"), "ablage"), (t("Load pictures ahead now"), "vorab"), (t("Bouquets for loading ahead"), "vorab_wahl"), (t("Weather place") + ((":  " + ort_gesetzt()) if ort_gesetzt() else ""), "wetter"), (t("TMDB key") + ((":  " + t("set")) if schluessel_gesetzt() else ""), "tmdb"), (t("TheTVDB key") + ((":  " + t("set")) if schluessel_gesetzt(SCHLUESSEL_TVDB) else ""), "tvdb"), (t("Search again for posters not found"), "poster"), (t("Back up the settings now"), "sichern")]
		if optionen.laufwerk() and os.path.isfile(optionen.laufwerk() + "lumen.json"):
			punkte.append((t("Load the backed-up settings"), "laden"))
		if schluessel_gesetzt():
			punkte.append((t("Remove the TMDB key"), "ohne"))
		punkte.insert(6, (t("fanart.tv key") + ((":  " + t("set")) if schluessel_gesetzt(SCHLUESSEL_FANART) else ""), "fanart"))
		if schluessel_gesetzt(SCHLUESSEL_TVDB):
			punkte.append((t("Remove the TheTVDB key"), "ohne_tvdb"))
		if schluessel_gesetzt(SCHLUESSEL_FANART):
			punkte.append((t("Remove the fanart.tv key"), "ohne_fanart"))
		self.session.openWithCallback(self.gewaehlt, ChoiceBox, title=t("More"), list=punkte)

	def ort_fertig(self, name):
		if name:
			self.zeigen(t("Weather for %s") % name)

	def gewaehlt(self, punkt):
		if not punkt:
			return
		if punkt[1] == "wetter":
			return self.ort_fragen()
		if punkt[1] == "abend":
			heute_abend(self.session)
		elif punkt[1] == "assistent":  # it reads the saved settings, so leave these first
			from .wizard import LumenWizard
			self.session.open(LumenWizard)
			self.close()
		elif punkt[1] == "vorab_wahl":
			self.vorab_bouquets()
		elif punkt[1] == "ablage":
			self.session.openWithCallback(self.ablage_fertig, LumenAblage)
		elif punkt[1] == "vorab":
			anzahl = vorab_laden()
			if anzahl > 0:
				vorab_melden()
			if anzahl < 0:
				self.session.open(MessageBox, t(OHNE_LAUFWERK), MessageBox.TYPE_INFO, timeout=12)
			else:
				self.session.open(MessageBox, (t("Pictures for %d programmes are loaded in the background. That can take a while.") % anzahl) if anzahl else t("Nothing to load: no programme data for this bouquet."), MessageBox.TYPE_INFO, timeout=8)
		elif punkt[1] == "tmdb":
			self.tmdb()
		elif punkt[1] == "tvdb":
			self.tmdb(SCHLUESSEL_TVDB)
		elif punkt[1] == "fanart":
			self.tmdb(SCHLUESSEL_FANART)
		elif punkt[1] == "ohne_fanart":
			try:
				os.remove(SCHLUESSEL_FANART)
			except OSError:
				pass
			self.zeigen()
		elif punkt[1] == "ohne_tvdb":
			try:
				os.remove(SCHLUESSEL_TVDB)
			except OSError:
				pass
			self.zeigen()
		elif punkt[1] == "update":
			self.update()
		elif punkt[1] == "poster":
			self.vergessen()
		elif punkt[1] == "sichern":
			gut = optionen.sichern_extern()
			self.session.open(MessageBox, t("Settings backed up on the hard disk or USB stick. After a new image Lumen takes them back by itself." if gut else "No hard disk or USB stick found."), MessageBox.TYPE_INFO if gut else MessageBox.TYPE_ERROR, timeout=8)
		elif punkt[1] == "laden":
			optionen.zurueckholen(immer=True)
			wahl = optionen.lesen()
			for k, _, f in self.felder:
				if not k.startswith("_"):
					f.value = wahl[k]
			self.elemente = {k: wahl.get(k, optionen.VORGABE[k]) for k in ELEMENTE}
			self["config"].list = self["config"].list  # show the loaded values; green applies them
			self.zeigen()
			self.vorschau()
		elif punkt[1] == "ohne":
			try:
				os.remove(SCHLUESSEL)
			except OSError:
				pass
			self.zeigen()

	def verglichen(self, neu):
		self.zeigen()
		alt = optionen.version()
		if not isinstance(neu, str):
			self.session.open(MessageBox, t("No connection to GitHub."), MessageBox.TYPE_ERROR, timeout=8)
		elif zahlen(neu) > zahlen(alt):
			self.session.openWithCallback(lambda ja: ja and installieren(), MessageBox, t("Lumen %s is available, you have %s. Install it now? The interface restarts.") % (neu, alt), MessageBox.TYPE_YESNO)
		else:
			self.session.open(MessageBox, t("Lumen %s is up to date.") % alt, MessageBox.TYPE_INFO, timeout=8)

	def vergessen(self, still=False):
		try:
			from Components.Renderer import LumenPoster
			if still:
				LumenPoster.vergessen()
				return
			lief = LumenPoster.nachsuche["laeuft"]
			zahl = LumenPoster.neu_suchen()
		except Exception as fehler:
			print("[Lumen] forget", type(fehler).__name__)
			return
		if lief or zahl:
			self.session.open(SuchFenster)
		else:
			self.session.open(MessageBox, t("No title is missing a picture."), MessageBox.TYPE_INFO, timeout=10)
		self.zeigen()


# ---------- update search at start ----------
def gesehen():
	try:
		return open(GESEHEN).read().strip()
	except OSError:
		return ""


def nach_start(neu):
	alt = optionen.version()
	if not isinstance(neu, str) or zahlen(neu) <= zahlen(alt) or neu == gesehen():
		return
	try:
		with open(GESEHEN, "w") as datei:
			datei.write(neu)
	except OSError:
		pass
	Notifications.AddNotificationWithCallback(lambda ja: ja and installieren(), MessageBox, t("Lumen %s is available, you have %s. Install it now? The interface restarts.") % (neu, alt), MessageBox.TYPE_YESNO, timeout=60)


def fortschritt_ruhig():
	"""OpenATV resizes and moves its progress window for every text. With Lumen's larger window that is a visible jump.
	The window is tall enough for three lines, so under Lumen only the text changes."""
	try:
		from Components.config import config
		if not config.skin.primary_skin.value.startswith("Lumen/"):
			return
		from Screens.Processing import ProcessingScreen

		def nur_text(self, description):
			self["description"].setText(description)
			self.description = description
		ProcessingScreen.setDescription = nur_text
	except Exception as fehler:
		print("[Lumen] progress window", type(fehler).__name__)


def schnellstart_bilder():
	"""The quick launch menu takes its symbols from OpenATV's own folder /usr/share/enigma2/icons, not from the skin.
	Under Lumen it gets the skin's symbols of the same name instead, where the skin has one. No file of OpenATV is touched."""
	try:
		from Components.config import config
		if not config.skin.primary_skin.value.startswith("Lumen/"):
			return
		import Screens.QuickMenu as menue
		original = menue.resolveFilename

		def aus_dem_skin(scope, base="", *args, **kwargs):
			if isinstance(base, str) and base.startswith("icons/") and os.path.isfile(LUMEN + "graphics/lists/" + base[6:]):
				return LUMEN + "graphics/lists/" + base[6:]
			return original(scope, base, *args, **kwargs)
		menue.resolveFilename = aus_dem_skin
	except Exception as fehler:
		print("[Lumen] quick launch menu", type(fehler).__name__)


def senderliste_ansicht(neu, alt=None):
	"""The list with live TV is a screen of its own, chosen by OpenATV's "Channel Selection Screen". Lumen sets that
	setting when its own choice changes to or from live TV, so nobody has to look for it. Other choices there stay."""
	try:
		if neu == alt or "D" not in (neu, alt):
			return
		from Components.config import config, configfile
		stil = config.channelSelection.screenStyle
		ziel = "ChannelSelectionPIG" if neu == "D" else "ChannelSelectionDefault"
		if stil.value != ziel and ziel in [c[0] if isinstance(c, tuple) else c for c in stil.choices.choices]:
			stil.value = ziel
			stil.save()
			configfile.save()
	except Exception as fehler:
		print("[Lumen] channel list view", type(fehler).__name__)


def zweite_infobar_zeigen():
	"""Newer OpenATV opens the programme details on the second OK ("Second InfoBar: Event Info"), so the second infobar
	chosen in Lumen would never be seen. Whoever picks a view for it gets OpenATV set to "2nd InfoBar INFO". A choice
	of "Off" or the ECM bar there stays."""
	try:
		from Components.config import config, configfile
		art = config.usage.show_second_infobar
		if art.value == "1" and "2" in [c[0] if isinstance(c, tuple) else c for c in art.choices.choices]:
			art.value = "2"
			art.save()
			configfile.save()
	except Exception as fehler:
		print("[Lumen] second infobar", type(fehler).__name__)


def zweite_infobar_einmal():
	"""Once per box: under Lumen the second OK shows Lumen's second infobar. Afterwards OpenATV's setting is the user's."""
	marke = optionen.ETC + "/lumen-secondinfobar"
	try:
		from Components.config import config
		if os.path.exists(marke) or not config.skin.primary_skin.value.startswith("Lumen/"):
			return
		zweite_infobar_zeigen()
		open(marke, "w").close()
	except Exception as fehler:
		print("[Lumen] second infobar", type(fehler).__name__)


def ohne_skin_setup():
	"""OpenATV's AtileHD plugin adds "Setup - <skin>" with "Enable <skin> pro" to the system menu for every skin it does not
	know. Lumen has no such parts, so the entry does nothing. Under Lumen the skin joins the plugin's own list of exceptions."""
	try:
		from Components.config import config
		if not config.skin.primary_skin.value.startswith("Lumen/"):
			return
		from Plugins.Extensions.AtileHD.plugin import atileHelper
		atileHelper.EXCLUDED_SKINS = set(atileHelper.EXCLUDED_SKINS) | {config.skin.primary_skin.value}
	except Exception as fehler:
		print("[Lumen] skin setup entry", type(fehler).__name__)


OHNE_LAUFWERK = "Loading pictures ahead needs a hard disk, SSD or USB stick as poster storage. The memory of the box is too small for several hundred pictures and would wear out. Connect a drive and choose it under Poster storage."
VORAB_STUNDEN = 12   # how far ahead the programme is read
VORAB_SENDER = 6000  # at most this many channels, a guard against endless lists
vorab_tag = {"tag": ""}


def bouquet_text():
	"""What loading ahead covers, in a few words for the row of the picture store."""
	wahl = vorab_wahl()
	if not wahl:
		return t("The current one")
	if "*" in wahl:
		return t("All")
	return t("%d chosen") % len(wahl)


LumenAblage.vorab_bouquets = LumenSettings.vorab_bouquets  # the same chooser as under "More" in the settings
LumenAblage.vorab_bouquet_gewaehlt = LumenSettings.vorab_bouquet_gewaehlt

VORAB_WAHL = "/etc/enigma2/lumen_ahead.json"  # [] = the bouquet on screen, ["*"] = all, otherwise the file names of the chosen bouquets


def vorab_wahl():
	"""The bouquets chosen for loading ahead. A bouquet that was deleted or renamed since (new settings, a scan) is
	forgotten here, for the list, its counter and the run alike: it would be counted, but it could neither be loaded
	nor unticked. With none left the bouquet on screen is taken."""
	try:
		with open(VORAB_WAHL, encoding="utf-8") as datei:
			wahl = json.load(datei)
		wahl = [w for w in wahl if isinstance(w, str)] if isinstance(wahl, list) else []
	except (OSError, ValueError):
		return []
	try:
		vorhanden = {datei for datei, _, _ in tv_bouquets()}
	except Exception:
		vorhanden = set()
	if not vorhanden:  # the channel lists are not readable right now: leave the choice alone
		return wahl
	da = [w for w in wahl if w == "*" or w in vorhanden]
	if len(da) < len(wahl):
		print("[Lumen] loading ahead: %d chosen bouquets no longer exist and were dropped" % (len(wahl) - len(da)))
		try:
			vorab_wahl_speichern(da)
		except Exception:
			pass
	return da


def vorab_wahl_speichern(wahl):
	with open(VORAB_WAHL + ".new", "w", encoding="utf-8") as datei:
		json.dump(wahl, datei)
	os.replace(VORAB_WAHL + ".new", VORAB_WAHL)
	try:
		optionen.sichern_extern()
	except Exception as fehler:
		print("[Lumen] ahead backup", type(fehler).__name__)


def bouquet_datei(ref):
	fund = re.search(r'FROM BOUQUET "([^"]+)"', ref.toString())
	return fund.group(1) if fund else ""


def tv_bouquets():
	"""[(file name, name, reference)] of the TV bouquets, in the order of the channel list."""
	from enigma import eServiceCenter, eServiceReference
	zentrale = eServiceCenter.getInstance()
	liste = zentrale.list(eServiceReference('1:7:1:0:0:0:0:0:0:0:FROM BOUQUET "bouquets.tv" ORDER BY bouquet'))
	fertig = []
	for b in (liste.getContent("R", True) if liste else []):
		if b.flags & 1 and bouquet_datei(b):
			info = zentrale.info(b)
			fertig.append((bouquet_datei(b), (info and info.getName(b) or bouquet_datei(b)).strip(), b))
	return fertig


def vorab_laden():
	"""Loading ahead: reads the programme of the bouquets the user chose (Lumen settings, More), by default only the
	bouquet on screen, and hands the titles to the poster renderer, which fetches them in the background.
	Channels without EPG cost nothing. Returns the number of titles."""
	try:
		from time import time
		from enigma import eEPGCache, eServiceCenter
		from Screens.InfoBar import InfoBar
		from Components.Renderer import LumenPoster
		if not LumenPoster.vorab_moeglich():
			return -1
		sender, gesehen = [], set()

		def inhalt(wurzel):
			dienste = eServiceCenter.getInstance().list(wurzel)
			return dienste.getContent("R", True) if dienste else []

		def dazu(wurzel):
			for s in inhalt(wurzel):
				name = s.toString()
				if not s.flags & 65 and name not in gesehen and len(sender) < VORAB_SENDER:  # no folders, no markers
					gesehen.add(name)
					sender.append(s)
		wahl = vorab_wahl()
		if not wahl or "*" in wahl:
			dazu(InfoBar.instance.servicelist.getRoot())  # what the user is looking at comes first
		for datei, name, bouquet in (tv_bouquets() if wahl else []):
			if "*" in wahl or datei in wahl:
				dazu(bouquet)
		epg, jetzt, sendungen = eEPGCache.getInstance(), int(time()), []
		tage = int(optionen.lesen().get("preloaddays", "3"))
		stunden = VORAB_STUNDEN if tage == 1 else tage * 24  # a run every few days has to reach as far as the next one
		for s in sender:
			for eintrag in epg.lookupEvent(["TBSE", (s.toString(), 0, jetzt, stunden * 60)]) or []:
				titel, beginn, kurz, lang = eintrag
				sendungen.append((titel, "%s %s" % (kurz or "", (lang or "")[:300]), beginn or 0))
		anzahl = LumenPoster.vorab_planen(sendungen, len(sender))
		print("[Lumen] loading ahead: %d channels, %d titles" % (len(sender), anzahl))
		return anzahl
	except Exception as fehler:
		print("[Lumen] loading ahead", type(fehler).__name__)
		return 0


melder = {"takt": None}


def vorab_fertig():
	try:
		from Components.Renderer import LumenPoster
		if LumenPoster.stand["vorab"]:
			return
		melder["takt"].stop()
		Notifications.AddPopup(t("Loading ahead is done: %d new pictures.") % LumenPoster.stand.get("vorab_neu", 0), MessageBox.TYPE_INFO, 8, "LumenVorab")
	except Exception as fehler:
		print("[Lumen] loading ahead", type(fehler).__name__)
		melder["takt"].stop()


def vorab_melden():
	"""After a run started by hand: a small notice when it is done, wherever the user is by then. The nightly run stays silent."""
	from enigma import eTimer
	if melder["takt"] is None:
		melder["takt"] = eTimer()
		melder["takt"].callback.append(vorab_fertig)
	melder["takt"].start(10000, False)


def vorab_fortsetzen():
	"""Once after every start: a run that the restart or switching off cut short goes on. The pictures it already made are in the
	store and the titles it already searched are noted, so going through the list again only costs the rest."""
	if vorab_tag.get("geprueft"):
		return
	vorab_tag["geprueft"] = True
	try:
		from time import time
		from Components.Renderer import LumenPoster
		b = LumenPoster.bericht_lesen()
		if not b.get("start") or b.get("ende") or time() - b["start"] > 2 * 86400 or LumenPoster.stand["vorab"]:
			return
		schon = int(b.get("neu", 0))
		if vorab_laden() > 0:
			LumenPoster.stand["vorab_neu"] = schon
			LumenPoster.berichten(start=b["start"], neu=schon, fortgesetzt=int(time()))
			print("[Lumen] loading ahead: unfinished run goes on")
	except Exception as fehler:
		print("[Lumen] loading ahead", type(fehler).__name__)


def vorab_uhr():
	"""Every few minutes: is it the hour set for loading ahead, and has it not run today?"""
	vorab_fortsetzen()
	try:
		from time import localtime, strftime, time
		wahl = optionen.lesen()
		stunde = wahl.get("preload", "off")
		heute = strftime("%Y-%m-%d")
		if stunde != "off" and int(stunde) == localtime().tm_hour and vorab_tag["tag"] != heute:
			vorab_tag["tag"] = heute
			from Components.Renderer import LumenPoster
			# every 3 days or once a week: the day of the last run lies beside the pictures, so it outlasts a restart
			if int(time()) - LumenPoster.bericht_lesen().get("geplant", 0) < int(wahl.get("preloaddays", "3")) * 86400 - 7200:
				return
			LumenPoster.berichten(geplant=int(time()))
			vorab_laden()
	except Exception as fehler:
		print("[Lumen] loading ahead", type(fehler).__name__)


def logos_in_listen():
	"""Channel list: a stream without a picon borrows the picon of the DVB channel with the same name
	(Components/Renderer/LumenPicon.py). The list asks this module function for every row, so it is wrapped here once."""
	try:
		from Components.config import config
		if "Lumen" not in config.skin.primary_skin.value:
			return
		import Components.ServiceList as liste
		from Components.Renderer.LumenPicon import logo
		bisher = liste.getChannelSelectionPiconName
		if getattr(bisher, "lumen", False):
			return

		def suche(ref):
			try:
				return logo(ref, "channelselection")
			except Exception:
				return bisher(ref)

		suche.lumen = True
		liste.getChannelSelectionPiconName = suche
	except Exception as fehler:
		print("[Lumen] logos:", type(fehler).__name__)


logos_in_listen()


def autostart(reason, session=None, **kwargs):
	if reason == 0 and session is not None:
		from enigma import eTimer
		global vorab_takt
		vorab_takt = eTimer()
		vorab_takt.callback.append(vorab_uhr)
		vorab_takt.start(300000)
		fortschritt_ruhig()
		schnellstart_bilder()
		ohne_skin_setup()
		zweite_infobar_einmal()
		try:
			from .epgzeilen import einrichten
			einrichten()
		except Exception as fehler:
			print("[Lumen] guide rows", type(fehler).__name__, fehler)
		try:
			from .einstellzeilen import einrichten as zeilen_einrichten
			zeilen_einrichten()
		except Exception as fehler:
			print("[Lumen] setting rows", type(fehler).__name__, fehler)
	if reason == 0 and session is not None and os.path.exists(ERSTMALS):  # once after the first installation
		try:
			os.remove(ERSTMALS)
			from .wizard import LumenWizard
			Notifications.AddNotification(LumenWizard, erstmals=True)
		except Exception as fehler:
			print("[Lumen] assistant", type(fehler).__name__)
	if reason == 0 and session is not None and optionen.lesen()["updates"] and optionen.version():
		from enigma import eTimer
		global warten
		warten = eTimer()
		warten.callback.append(lambda: im_hintergrund(neueste, nach_start))
		warten.start(90000, True)  # not while the box is still starting


def main(session, **kwargs):
	session.open(LumenSettings)


def heute_abend(session, **kwargs):
	from .tonight import LumenTonight
	session.open(LumenTonight)


def poster_suchen(session, service=None, **kwargs):
	"""Channel list, MENU: search the pictures of the programme that runs on the marked channel again."""
	try:
		from enigma import eServiceCenter
		from Components.Renderer import LumenPoster
		info = service and eServiceCenter.getInstance().info(service)
		ereignis = info and info.getEvent(service)
		titel = ((ereignis and ereignis.getEventName()) or "").strip()
		if not titel:
			Notifications.AddPopup(t("This channel has no programme data, so there is nothing to search for."), MessageBox.TYPE_INFO, 6, "LumenPoster")
			return
		LumenPoster.titel_neu_suchen(titel)
		Notifications.AddPopup(t("Searching pictures again for: %s") % titel, MessageBox.TYPE_INFO, 5, "LumenPoster")
	except Exception as fehler:
		print("[Lumen] poster search", type(fehler).__name__)


def hauptmenue(menuid, **kwargs):
	"""Entry in the main menu, only when switched on in the settings; read each time the menu opens."""
	if menuid != "mainmenu" or not optionen.lesen()["mainmenu"]:
		return []
	return [("Lumen", main, "lumen", 45)]


def Plugins(**kwargs):
	return [
		PluginDescriptor(name=t("Lumen: search poster again"), description="Lumen", where=PluginDescriptor.WHERE_CHANNEL_CONTEXT_MENU, fnc=poster_suchen),
		PluginDescriptor(name="Lumen", description=t("Lumen settings"), where=PluginDescriptor.WHERE_PLUGINMENU, icon="plugin.png", fnc=main),
		PluginDescriptor(name=t("Tonight at 20:15"), description="Lumen", where=[PluginDescriptor.WHERE_PLUGINMENU, PluginDescriptor.WHERE_EVENTINFO], icon="plugin.png", fnc=heute_abend),
		PluginDescriptor(name="Lumen", description=t("Lumen settings"), where=PluginDescriptor.WHERE_MENU, fnc=hauptmenue),
		PluginDescriptor(where=PluginDescriptor.WHERE_SESSIONSTART, fnc=autostart),
	]

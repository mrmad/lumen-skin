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
from Components.Language import language
from Components.Pixmap import Pixmap
from Components.Sources.StaticText import StaticText
from Plugins.Plugin import PluginDescriptor
from Screens.ChoiceBox import ChoiceBox
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Screens.Standby import TryQuitMainloop
from Screens.VirtualKeyBoard import VirtualKeyBoard
from Tools import Notifications
from Tools.LoadPixmap import LoadPixmap

LUMEN = "/usr/share/enigma2/Lumen/"
sys.path.insert(0, LUMEN + "tools")
import optionen  # noqa: E402

ROH = "https://raw.githubusercontent.com/mrmad/lumen-skin/main/"
SCHLUESSEL = "/etc/enigma2/lumen_tmdb.txt"
SCHLUESSEL_TVDB = "/etc/enigma2/lumen_tvdb.txt"  # optional: thetvdb.com knows more daily shows than TMDB
GESEHEN = optionen.ETC + "/lumen_update_seen.txt"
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
	"Load pictures ahead now": ("Bilder jetzt vorab laden", "Carica ora le immagini in anticipo", "Cargar ahora las imágenes por adelantado", "Charger les images à l’avance maintenant", "Загрузить картинки заранее сейчас", "تحميل الصور مسبقًا الآن"),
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
	"Use xtraEvent pictures too": ("Auch Bilder von xtraEvent nutzen", "Usa anche le immagini di xtraEvent", "Usar también imágenes de xtraEvent", "Utiliser aussi les images de xtraEvent", "Также картинки xtraEvent", "استخدام صور xtraEvent أيضا"),
	"With live TV": ("Mit Live-Bild", "Con TV in diretta", "Con TV en directo", "Avec TV en direct", "С живым ТВ", "مع بث مباشر"),
	"Only the list": ("Nur die Liste", "Solo la lista", "Solo la lista", "Liste seule", "Только список", "القائمة فقط"),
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
	"TheTVDB key": ("TheTVDB-Schlüssel", "Chiave TheTVDB", "Clave TheTVDB", "Clé TheTVDB", "Ключ TheTVDB", "مفتاح TheTVDB"),
	"Remove the TheTVDB key": ("TheTVDB-Schlüssel entfernen", "Rimuovi chiave TheTVDB", "Quitar clave TheTVDB", "Supprimer la clé TheTVDB", "Удалить ключ TheTVDB", "إزالة مفتاح TheTVDB"),
	"Key from thetvdb.com (API key v4)": ("Schlüssel von thetvdb.com (API-Schlüssel v4)", "Chiave da thetvdb.com (API v4)", "Clave de thetvdb.com (API v4)", "Clé de thetvdb.com (API v4)", "Ключ thetvdb.com (API v4)", "مفتاح من thetvdb.com"),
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
	"Key from themoviedb.org (API key v3)": ("Schlüssel von themoviedb.org (API-Schlüssel v3)", "Chiave da themoviedb.org (API v3)", "Clave de themoviedb.org (API v3)", "Clé de themoviedb.org (API v3)", "Ключ themoviedb.org (API v3)", "مفتاح من themoviedb.org"),
	"The views take effect after saving. Posters: without a TMDB key Lumen finds series (TVmaze) and the public channels (ARD guide), films only with the key.": (
		"Die Ansichten gelten nach dem Speichern. Poster: Ohne TMDB-Schlüssel findet Lumen Serien (TVmaze) und die Öffentlich-Rechtlichen (ARD-Programm), Filme nur mit Schlüssel.",
		"Le viste valgono dopo il salvataggio. Locandine: senza chiave TMDB solo serie (TVmaze) e canali ARD.",
		"Las vistas se aplican al guardar. Pósteres: sin clave TMDB solo series (TVmaze) y canales ARD.",
		"Les vues s'appliquent après l'enregistrement. Affiches : sans clé TMDB, séries (TVmaze) et chaînes ARD seulement.",
		"Виды применяются после сохранения. Без ключа TMDB только сериалы (TVmaze) и каналы ARD.",
		"تُطبَّق العروض بعد الحفظ. بدون مفتاح TMDB: المسلسلات وقنوات ARD فقط."),
}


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
		return len(open(ziel).read().strip()) > 10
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
		self.felder = [
			("colour", t("Colour"), ConfigSelection(default=wahl["colour"], choices=[("amber", t("Amber")), ("blue", t("Blue")), ("mint", t("Mint")), ("violet", t("Violet")), ("coral", t("Coral")), ("turquoise", t("Turquoise")), ("ice", t("Ice grey")), ("rose", t("Rosé")), ("lime", t("Lime")), ("lucia", "Lucia"), ("jason", "Jason")])),
			("resolution", t("Resolution"), ConfigSelection(default=wahl.get("resolution", "1440"), choices=([("1440", t("2560x1440, as drawn"))] if optionen.darf_1440() else []) + [("1080", t("1920x1080, scaled down"))])),
			("glass", t("Glass"), ConfigSelection(default=wahl["glass"], choices=[("light", t("Light")), ("medium", t("Medium")), ("strong", t("Opaque"))])),
			("infobar", t("Infobar"), ConfigSelection(default=wahl["infobar"], choices=[("A", A), ("B", t("Compact, one bar")), ("C", t("With poster and short text"))] + [("D", t("Standard with backdrop")), ("E", t("Backdrop, clock on the left")), ("F", t("Compact with backdrop"))])),
			("progress", t("Progress in the infobar"), ConfigSelection(default=wahl.get("progress", "bar"), choices=[("bar", t("Thin bar")), ("area", t("Tinted area")), ("both", t("Area and bar"))])),
			("secondinfobar", t("Second infobar"), ConfigSelection(default=wahl["secondinfobar"], choices=[("A", A), ("B", t("With posters")), ("C", t("With backdrop"))])),
			("eventview", t("Programme details"), ConfigSelection(default=wahl["eventview"], choices=[("A", A), ("B", t("Text only")), ("C", t("With backdrop"))])),
			("epg", t("EPG of one channel"), ConfigSelection(default=wahl["epg"], choices=[("A", A), ("B", t("Wide list without image")), ("C", t("Portrait poster")), ("D", t("With backdrop"))])),
			("channellist", t("Channel list"), ConfigSelection(default=wahl["channellist"], choices=[("A", A), ("B", t("Without poster")), ("C", t("Only the list")), ("D", t("With live TV"))])),
			("folders", t("Marked folder"), ConfigSelection(default=wahl["folders"], choices=[("list", t("Only the list")), ("content", t("With its channels"))])),
			("picons", t("Picons"), ConfigSelection(default=wahl["picons"], choices=[("free", t("Free")), ("tile", t("On a light tile"))])),
			("badges", t("Picture and sound marks"), ConfigSelection(default=wahl["badges"], choices=[("icons", t("Symbols")), ("pills", t("Text pills"))])),
			("rating", t("Rating and age at the title"), ConfigYesNo(default=wahl["rating"])),
			("updates", t("Look for updates by itself"), ConfigYesNo(default=wahl["updates"])),
			("xtra", t("Use xtraEvent pictures too"), ConfigYesNo(default=wahl.get("xtra", False))),
			("posters", t("Poster storage"), ConfigSelection(default=wahl.get("posters", "auto"), choices=ablagen)),
			("preload", t("Load pictures ahead"), ConfigSelection(default=wahl.get("preload", "off"), choices=[("off", t("Off"))] + [(str(h), t("Daily at %s") % ("%02d:00" % h)) for h in range(24)])),
		]
		ConfigListScreen.__init__(self, [getConfigListEntry(name, feld) for _, name, feld in self.felder], session=session)
		self["key_red"] = StaticText(t("Close"))
		self["key_green"] = StaticText(t("Save"))
		self["key_yellow"] = StaticText(t("Update"))
		self["key_blue"] = StaticText(t("More"))
		self["status"] = StaticText("")
		self["hint"] = StaticText(t("The views take effect after saving. Posters: without a TMDB key Lumen finds series (TVmaze) and the public channels (ARD guide), films only with the key."))
		self["actions"] = ActionMap(["SetupActions", "ColorActions"], {
			"cancel": self.schliessen, "red": self.schliessen, "green": self.speichern,
			"yellow": self.update, "blue": self.mehr, "save": self.speichern,
		}, -2)
		self["preview"] = Pixmap()
		self.laeuft = False
		self.ausgabe = []
		self.zeigen()
		self["config"].onSelectionChanged.append(self.vorschau)
		if hasattr(self, "onChangedEntry"):
			self.onChangedEntry.append(self.vorschau)
		self.onLayoutFinish.append(self.vorschau)

	def vorschau(self):
		"""Picture of the chosen view; the colour is shown on the infobar."""
		try:
			art, _, feld = self.felder[self["config"].getCurrentIndex()]
			wert = feld.value
			if isinstance(wert, bool):
				wert = "on" if wert else "off"
			datei = BILDER + "%s_%s.jpg" % (art, wert)
			if os.path.exists(datei):
				self["preview"].instance.setPixmap(LoadPixmap(datei))
				self["preview"].show()
			else:
				self["preview"].hide()
			if art == "posters":  # say where the posters go: kind of drive, path, free space
				self["status"].setText(self.ablage_text.get(wert, wert))
				self.bei_ablage = True
			elif getattr(self, "bei_ablage", False):
				self.bei_ablage = False
				self.zeigen()
		except Exception as fehler:
			print("[Lumen] preview", type(fehler).__name__)

	def zeigen(self, text=""):
		quellen = "   ·   Metadata provided by TheTVDB (thetvdb.com)" if schluessel_gesetzt(SCHLUESSEL_TVDB) else ""  # their terms ask for this line
		self["status"].setText(text or t("TMDB key") + ": " + (t("set") if schluessel_gesetzt() else t("not set, series via TVmaze only")) + quellen)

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
		wahl = {k: f.value for k, _, f in self.felder}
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
		if wahl.get("xtra") != alt.get("xtra"):
			try:
				from Components.Renderer import LumenPoster
				LumenPoster.xtra["gefragt"] = 0
				LumenPoster.vergessen()  # images already drawn from the other source go
			except Exception as fehler:
				print("[Lumen] xtra", type(fehler).__name__)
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
			alt = open(ziel).read().strip()
			if len(alt) > 10:
				self.verdeckt = alt[:4] + "********" + alt[-4:]
		except OSError:
			pass
		titel = t("A key is set. Type a new one to replace it.") if self.verdeckt else t("Key from themoviedb.org (API key v3)" if ziel == SCHLUESSEL else "Key from thetvdb.com (API key v4)")
		self.session.openWithCallback(self.tmdb_fertig, VirtualKeyBoard, title=titel, text=self.verdeckt)

	def tmdb_fertig(self, text):
		if (text or "").strip() == getattr(self, "verdeckt", "") or not schluessel_pruefen(text):
			return
		schluessel_speichern(schluessel_pruefen(text), getattr(self, "schluessel_ziel", SCHLUESSEL))
		self.vergessen(still=True)
		self.zeigen()

	def update(self):
		if self.laeuft:
			return
		self.zeigen("...")
		im_hintergrund(neueste, self.verglichen)

	def mehr(self):
		if self.laeuft:
			return
		punkte = [(t("Tonight at 20:15"), "abend"), (t("Setup assistant"), "assistent"), (t("Load pictures ahead now"), "vorab"), (t("Weather place") + ((":  " + ort_gesetzt()) if ort_gesetzt() else ""), "wetter"), (t("TMDB key"), "tmdb"), (t("TheTVDB key") + ((":  " + t("set")) if schluessel_gesetzt(SCHLUESSEL_TVDB) else ""), "tvdb"), (t("Search again for posters not found"), "poster"), (t("Back up the settings now"), "sichern")]
		if optionen.laufwerk() and os.path.isfile(optionen.laufwerk() + "lumen.json"):
			punkte.append((t("Load the backed-up settings"), "laden"))
		if schluessel_gesetzt():
			punkte.append((t("Remove the TMDB key"), "ohne"))
		if schluessel_gesetzt(SCHLUESSEL_TVDB):
			punkte.append((t("Remove the TheTVDB key"), "ohne_tvdb"))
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
		elif punkt[1] == "vorab":
			anzahl = vorab_laden()
			if anzahl < 0:
				self.session.open(MessageBox, t(OHNE_LAUFWERK), MessageBox.TYPE_INFO, timeout=12)
			else:
				self.session.open(MessageBox, (t("Pictures for %d programmes are loaded in the background. That can take a while.") % anzahl) if anzahl else t("Nothing to load: no programme data for this bouquet."), MessageBox.TYPE_INFO, timeout=8)
		elif punkt[1] == "tmdb":
			self.tmdb()
		elif punkt[1] == "tvdb":
			self.tmdb(SCHLUESSEL_TVDB)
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
				f.value = wahl[k]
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
			zahl = LumenPoster.vergessen()
		except Exception as fehler:
			print("[Lumen] forget", type(fehler).__name__)
			return
		if not still:
			self.session.open(MessageBox, t("%d searches without result forgotten. The posters are looked for again.") % zahl, MessageBox.TYPE_INFO, timeout=8)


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
VORAB_SENDER = 150   # at most this many channels of the bouquet
vorab_tag = {"tag": ""}


def vorab_laden():
	"""Loading ahead: reads the programme of the bouquet the channel list is in and hands its titles to the poster
	renderer, which fetches them in the background. Returns the number of titles."""
	try:
		from time import time
		from enigma import eEPGCache, eServiceCenter
		from Screens.InfoBar import InfoBar
		from Components.Renderer import LumenPoster
		if not LumenPoster.vorab_moeglich():
			return -1
		wurzel = InfoBar.instance.servicelist.getRoot()
		dienste = eServiceCenter.getInstance().list(wurzel)
		sender = [s for s in (dienste.getContent("R", True) if dienste else []) if not s.flags & 65][:VORAB_SENDER]
		epg, jetzt, sendungen = eEPGCache.getInstance(), int(time()), []
		for s in sender:
			for eintrag in epg.lookupEvent(["TBSE", (s.toString(), 0, jetzt, VORAB_STUNDEN * 60)]) or []:
				titel, beginn, kurz, lang = eintrag
				sendungen.append((titel, "%s %s" % (kurz or "", (lang or "")[:300]), beginn or 0))
		anzahl = LumenPoster.vorab_planen(sendungen)
		print("[Lumen] loading ahead: %d channels, %d titles" % (len(sender), anzahl))
		return anzahl
	except Exception as fehler:
		print("[Lumen] loading ahead", type(fehler).__name__)
		return 0


def vorab_uhr():
	"""Every few minutes: is it the hour set for loading ahead, and has it not run today?"""
	try:
		from time import localtime, strftime
		stunde = optionen.lesen().get("preload", "off")
		heute = strftime("%Y-%m-%d")
		if stunde != "off" and int(stunde) == localtime().tm_hour and vorab_tag["tag"] != heute:
			vorab_tag["tag"] = heute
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


def Plugins(**kwargs):
	return [
		PluginDescriptor(name="Lumen", description=t("Lumen settings"), where=PluginDescriptor.WHERE_PLUGINMENU, icon="plugin.png", fnc=main),
		PluginDescriptor(name=t("Tonight at 20:15"), description="Lumen", where=[PluginDescriptor.WHERE_PLUGINMENU, PluginDescriptor.WHERE_EVENTINFO], icon="plugin.png", fnc=heute_abend),
		PluginDescriptor(where=PluginDescriptor.WHERE_SESSIONSTART, fnc=autostart),
	]

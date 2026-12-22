# Lumen settings: colour, views of four screens, update search, TMDB key, forgotten posters.
# Saving writes /etc/enigma2/lumen.json and builds the skin again (tools/build.py), then the interface restarts.
import os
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
	"Infobar": ("Infoleiste", "Barra info", "Barra de info", "Barre d'infos", "Инфопанель", "شريط المعلومات"),
	"Programme details": ("Sendungsinfo", "Dettagli programma", "Detalles del programa", "Détails de l'émission", "О передаче", "تفاصيل البرنامج"),
	"EPG of one channel": ("EPG eines Senders", "EPG di un canale", "EPG de un canal", "EPG d'une chaîne", "EPG канала", "دليل قناة واحدة"),
	"Channel list": ("Senderliste", "Lista canali", "Lista de canales", "Liste des chaînes", "Список каналов", "قائمة القنوات"),
	"Standard": ("Standard", "Standard", "Estándar", "Standard", "Стандарт", "قياسي"),
	"Compact, one bar": ("Kompakt, eine Leiste", "Compatta, una barra", "Compacta, una barra", "Compacte, une barre", "Компактно", "مضغوط"),
	"With poster and short text": ("Mit Poster und Kurztext", "Con locandina e testo", "Con póster y texto", "Avec affiche et texte", "С постером и текстом", "مع ملصق ونص"),
	"Text only": ("Nur Text", "Solo testo", "Solo texto", "Texte seul", "Только текст", "نص فقط"),
	"Wide list without image": ("Breite Liste ohne Bild", "Lista larga senza immagine", "Lista ancha sin imagen", "Liste large sans image", "Широкий список", "قائمة عريضة"),
	"Portrait poster": ("Hochformat-Poster", "Locandina verticale", "Póster vertical", "Affiche portrait", "Вертикальный постер", "ملصق عمودي"),
	"Marked folder": ("Markierter Ordner", "Cartella selezionata", "Carpeta marcada", "Dossier sélectionné", "Выбранная папка", "المجلد المحدد"),
	"With its channels": ("Mit seinen Sendern", "Con i suoi canali", "Con sus canales", "Avec ses chaînes", "С каналами", "مع قنواته"),
	"Set up Lumen": ("Lumen einrichten", "Configura Lumen", "Configurar Lumen", "Configurer Lumen", "Настройка Lumen", "إعداد Lumen"),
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
	"Only the list": ("Nur die Liste", "Solo la lista", "Solo la lista", "Liste seule", "Только список", "القائمة فقط"),
	"Look for updates by itself": ("Selbst nach Updates suchen", "Cerca aggiornamenti", "Buscar actualizaciones", "Chercher les mises à jour", "Искать обновления", "البحث عن تحديثات"),
	"Glass": ("Glas", "Vetro", "Cristal", "Verre", "Стекло", "الزجاج"),
	"Light": ("Leicht", "Leggero", "Ligero", "Léger", "Лёгкое", "خفيف"),
	"Medium": ("Mittel", "Medio", "Medio", "Moyen", "Среднее", "متوسط"),
	"Opaque": ("Deckend", "Coprente", "Opaco", "Opaque", "Непрозрачное", "معتم"),
	"Second infobar": ("Zweite Infoleiste", "Seconda barra info", "Segunda barra de info", "Seconde barre d'infos", "Вторая инфопанель", "شريط المعلومات الثاني"),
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


def schluessel_gesetzt():
	try:
		return len(open(SCHLUESSEL).read().strip()) > 10
	except OSError:
		return False


class LumenSettings(ConfigListScreen, Screen):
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
		self.felder = [
			("colour", t("Colour"), ConfigSelection(default=wahl["colour"], choices=[("amber", t("Amber")), ("blue", t("Blue")), ("mint", t("Mint")), ("violet", t("Violet"))])),
			("glass", t("Glass"), ConfigSelection(default=wahl["glass"], choices=[("light", t("Light")), ("medium", t("Medium")), ("strong", t("Opaque"))])),
			("infobar", t("Infobar"), ConfigSelection(default=wahl["infobar"], choices=[("A", A), ("B", t("Compact, one bar")), ("C", t("With poster and short text"))])),
			("secondinfobar", t("Second infobar"), ConfigSelection(default=wahl["secondinfobar"], choices=[("A", A), ("B", t("With posters"))])),
			("eventview", t("Programme details"), ConfigSelection(default=wahl["eventview"], choices=[("A", A), ("B", t("Text only"))])),
			("epg", t("EPG of one channel"), ConfigSelection(default=wahl["epg"], choices=[("A", A), ("B", t("Wide list without image")), ("C", t("Portrait poster"))])),
			("channellist", t("Channel list"), ConfigSelection(default=wahl["channellist"], choices=[("A", A), ("B", t("Without poster")), ("C", t("Only the list"))])),
			("folders", t("Marked folder"), ConfigSelection(default=wahl["folders"], choices=[("list", t("Only the list")), ("content", t("With its channels"))])),
			("picons", t("Picons"), ConfigSelection(default=wahl["picons"], choices=[("free", t("Free")), ("tile", t("On a light tile"))])),
			("badges", t("Picture and sound marks"), ConfigSelection(default=wahl["badges"], choices=[("icons", t("Symbols")), ("pills", t("Text pills"))])),
			("rating", t("Rating and age at the title"), ConfigYesNo(default=wahl["rating"])),
			("updates", t("Look for updates by itself"), ConfigYesNo(default=wahl["updates"])),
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
		except Exception as fehler:
			print("[Lumen] preview", type(fehler).__name__)

	def zeigen(self, text=""):
		self["status"].setText(text or t("TMDB key") + ": " + (t("set") if schluessel_gesetzt() else t("not set, series via TVmaze only")))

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
		optionen.schreiben(wahl)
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
		self.session.openWithCallback(self.neustart, MessageBox, t("Done. Restart the interface now?"), MessageBox.TYPE_YESNO)

	def neustart(self, ja):
		if ja:
			self.session.open(TryQuitMainloop, 3)
		else:
			self.close()

	def tmdb(self):
		if self.laeuft:
			return
		# a key that is set is shown shortened: start and end, the middle hidden. Left unchanged, nothing is saved.
		self.verdeckt = ""
		try:
			alt = open(SCHLUESSEL).read().strip()
			if len(alt) > 10:
				self.verdeckt = alt[:4] + "********" + alt[-4:]
		except OSError:
			pass
		titel = t("A key is set. Type a new one to replace it.") if self.verdeckt else t("Key from themoviedb.org (API key v3)")
		self.session.openWithCallback(self.tmdb_fertig, VirtualKeyBoard, title=titel, text=self.verdeckt)

	def tmdb_fertig(self, text):
		text = (text or "").strip()
		if text == getattr(self, "verdeckt", "") or len(text) < 16 or not text.replace(".", "").replace("-", "").replace("_", "").isalnum():
			return
		with open(SCHLUESSEL + ".new", "w") as datei:
			datei.write(text + "\n")
		os.chmod(SCHLUESSEL + ".new", 0o600)
		os.replace(SCHLUESSEL + ".new", SCHLUESSEL)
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
		punkte = [(t("Tonight at 20:15"), "abend"), (t("Setup assistant"), "assistent"), (t("TMDB key"), "tmdb"), (t("Search again for posters not found"), "poster"), (t("Back up the settings now"), "sichern")]
		if optionen.laufwerk() and os.path.isfile(optionen.laufwerk() + "lumen.json"):
			punkte.append((t("Load the backed-up settings"), "laden"))
		if schluessel_gesetzt():
			punkte.append((t("Remove the TMDB key"), "ohne"))
		self.session.openWithCallback(self.gewaehlt, ChoiceBox, title=t("More"), list=punkte)

	def gewaehlt(self, punkt):
		if not punkt:
			return
		if punkt[1] == "abend":
			heute_abend(self.session)
		elif punkt[1] == "assistent":  # it reads the saved settings, so leave these first
			from .wizard import LumenWizard
			self.session.open(LumenWizard)
			self.close()
		elif punkt[1] == "tmdb":
			self.tmdb()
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


def autostart(reason, session=None, **kwargs):
	if reason == 0 and session is not None and os.path.exists(ERSTMALS):  # once after the first installation
		try:
			os.remove(ERSTMALS)
			from .wizard import LumenWizard
			Notifications.AddNotification(LumenWizard)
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

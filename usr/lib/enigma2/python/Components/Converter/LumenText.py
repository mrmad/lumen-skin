# Lumen: the words of the skin in seven languages. Everything else is translated by OpenATV itself.
# In the skin: <convert type="LumenText">Programme</convert>, in modules: t("Programme"). Other languages get English.
try:
	from Components.Converter.Converter import Converter
	from Components.Element import cached
except ImportError:  # test on a computer
	Converter, cached = object, lambda f: f

SPRACHEN = ("de", "it", "es", "fr", "ru", "ar")
WORTE = {
	# English: German, Italian, Spanish, French, Russian, Arabic
	"ON NOW": ("LÄUFT GERADE", "IN ONDA ORA", "EN EMISIÓN", "EN CE MOMENT", "СЕЙЧАС В ЭФИРЕ", "يُعرض الآن"),
	"Channels": ("Sender", "canali", "canales", "chaînes", "каналов", "قناة"),
	"Folders": ("Ordner", "cartelle", "carpetas", "dossiers", "папок", "مجلدات"),
	"NOW": ("JETZT", "ORA", "AHORA", "ACTUEL", "СЕЙЧАС", "الآن"),
	"again": ("nochmal", "di nuovo", "otra vez", "à nouveau", "снова", "مجددا"),
	"now": ("jetzt", "ora", "ahora", "maintenant", "сейчас", "الآن"),
	"With": ("Mit", "Con", "Con", "Avec", "В ролях:", "مع"),
	"season": ("Staffel", "stagione", "temporada", "saison", "сезон", "موسم"),
	"seasons": ("Staffeln", "stagioni", "temporadas", "saisons", "сезонов", "مواسم"),
	"TODAY": ("HEUTE", "OGGI", "HOY", "CE SOIR", "СЕГОДНЯ", "اليوم"),
	"TOMORROW": ("MORGEN", "DOMANI", "MAÑANA", "DEMAIN", "ЗАВТРА", "غدا"),
	"SOUND": ("TON", "AUDIO", "AUDIO", "SON", "ЗВУК", "الصوت"),
	"of": ("von", "di", "de", "sur", "из", "من"),
	"LEFT": ("NOCH MINUTEN", "MINUTI RIMASTI", "MINUTOS RESTANTES", "MINUTES RESTANTES", "ОСТАЛОСЬ МИНУТ", "دقائق متبقية"),
	"ends": ("endet", "finisce", "termina", "fin", "до", "ينتهي"),
	"PICTURE": ("BILD", "VIDEO", "IMAGEN", "IMAGE", "ВИДЕО", "صورة"),
	"SOUND": ("TON", "AUDIO", "SONIDO", "SON", "ЗВУК", "صوت"),
	"ACCESS": ("ZUGANG", "ACCESSO", "ACCESO", "ACCÈS", "ДОСТУП", "وصول"),
	"NETWORK": ("NETZ", "RETE", "RED", "RÉSEAU", "СЕТЬ", "شبكة"),
	"NEXT": ("DANACH", "DOPO", "DESPUÉS", "ENSUITE", "ДАЛЕЕ", "التالي"),
	"TONIGHT": ("HEUTE ABEND", "STASERA", "ESTA NOCHE", "CE SOIR", "ВЕЧЕРОМ", "الليلة"),
	"Now": ("Jetzt", "Ora", "Ahora", "En cours", "Сейчас", "الآن"),
	"Next": ("Danach", "Dopo", "Después", "Ensuite", "Далее", "التالي"),
	"Later": ("Später", "Più tardi", "Más tarde", "Plus tard", "Позже", "لاحقًا"),
	"SIGNAL": ("SIGNAL", "SEGN.", "SEÑAL", "SIGNAL", "СИГНАЛ", "الإشارة"),
	"Programme": ("Sendung", "Programma", "Programa", "Émission", "Передача", "البرنامج"),
	"‹  ›   previous and next programme": ("‹  ›   vorige und nächste Sendung", "‹  ›   programma precedente e successivo", "‹  ›   programa anterior y siguiente", "‹  ›   émission précédente et suivante", "‹  ›   предыдущая и следующая", "‹  ›   البرنامج السابق والتالي"),
	"Close": ("Beenden", "Chiudi", "Cerrar", "Fermer", "Закрыть", "إغلاق"),
	"Home": ("Startseite", "Home", "Inicio", "Accueil", "Главная", "الرئيسية"),
	"MENU  Settings": ("MENU  Einstellungen", "MENU  Impostazioni", "MENU  Ajustes", "MENU  Réglages", "MENU  Настройки", "MENU  الإعدادات"),
	"Speed test": ("Geschwindigkeitstest", "Test di velocità", "Prueba de velocidad", "Test de débit", "Тест скорости", "اختبار السرعة"),
	"Banners": ("Banner", "Banner", "Banners", "Bannières", "Баннеры", "لافتات"),
	"Backdrops": ("Backdrops", "Sfondi", "Fondos", "Fonds", "Фоны", "خلفيات"),
	"Cast": ("Darsteller", "Attori", "Reparto", "Acteurs", "Актёры", "الممثلون"),
	"Posters": ("Poster", "Locandine", "Pósteres", "Affiches", "Постеры", "ملصقات"),
	"Info": ("Infos", "Info", "Info", "Infos", "Описания", "معلومات"),
	"Logos": ("Logos", "Loghi", "Logos", "Logos", "Логотипы", "شعارات"),
	"Wind": ("Wind", "Vento", "Viento", "Vent", "Ветер", "الرياح"),
	"Humidity": ("Feuchte", "Umidità", "Humedad", "Humidité", "Влажность", "الرطوبة"),
	"Station": ("Station", "Stazione", "Estación", "Station", "Станция", "المحطة"),
	"Your address": ("Deine Adresse", "Il tuo indirizzo", "Tu dirección", "Votre adresse", "Ваш адрес", "عنوانك"),
	"Test server": ("Testserver", "Server di test", "Servidor de prueba", "Serveur de test", "Тестовый сервер", "خادم الاختبار"),
	# Title cards (LumenPoster)
	"News": ("Nachrichten", "Notizie", "Noticias", "Infos", "Новости", "أخبار"),
	"Sport": ("Sport", "Sport", "Deportes", "Sport", "Спорт", "رياضة"),
	"Film": ("Film", "Film", "Cine", "Film", "Фильм", "فيلم"),
	"Series": ("Serie", "Serie", "Serie", "Série", "Сериал", "مسلسل"),
	"Documentary": ("Doku", "Documentario", "Documental", "Documentaire", "Документальный", "وثائقي"),
	"Kids": ("Kinder", "Bambini", "Infantil", "Jeunesse", "Детям", "أطفال"),
	"Music": ("Musik", "Musica", "Música", "Musique", "Музыка", "موسيقى"),
	"Cooking": ("Kochen", "Cucina", "Cocina", "Cuisine", "Кулинария", "طبخ"),
	"Show": ("Show", "Show", "Show", "Divertissement", "Шоу", "عرض"),
	# Reception (LumenEcm)
	"Free to air": ("Frei empfangbar", "In chiaro", "En abierto", "En clair", "Открытый канал", "قناة مفتوحة"),
	"IPTV stream": ("IPTV-Stream", "Stream IPTV", "Stream IPTV", "Flux IPTV", "Поток IPTV", "بث IPTV"),
	"Descrambling …": ("Wird entschlüsselt …", "Decodifica …", "Descifrando …", "Décryptage …", "Декодирование …", "جارٍ فك التشفير …"),
	"Not descrambled": ("Keine Entschlüsselung", "Non decodificato", "Sin descifrar", "Non décrypté", "Не декодируется", "لم يتم فك التشفير"),
	"Descrambled": ("Entschlüsselt", "Decodificato", "Descodificado", "Décrypté", "Раскодировано", "تم فك التشفير"),
	"Scrambled, no ECM data": ("Verschlüsselt, keine ECM-Daten", "Criptato, nessun dato ECM", "Cifrado, sin datos ECM", "Crypté, pas de données ECM", "Закодирован, нет данных ECM", "مشفر، لا توجد بيانات ECM"),
	"Stream": ("Stream", "Stream", "Stream", "Flux", "Поток", "بث"),
	"Free": ("Frei", "In chiaro", "Abierto", "En clair", "Открыт", "مفتوح"),
	"Wait …": ("Moment …", "Attendi …", "Espera …", "Patientez …", "Минуту …", "لحظة …"),
	"Locked": ("Gesperrt", "Bloccato", "Bloqueado", "Verrouillé", "Закрыт", "مغلق"),
	"local card": ("Lokale Karte", "scheda locale", "tarjeta local", "carte locale", "местная карта", "بطاقة محلية"),
	"CI module": ("CI-Modul", "modulo CI", "módulo CI", "module CI", "CI-модуль", "وحدة CI"),
	"Server": ("Server", "Server", "Servidor", "Serveur", "Сервер", "خادم"),
	"E": ("Ost", "E", "E", "E", "в.д.", "شرقًا"),
	"W": ("West", "O", "O", "O", "з.д.", "غربًا"),
	"German": ("Deutsch", "Tedesco", "Alemán", "Allemand", "Немецкий", "الألمانية"),
	"English": ("Englisch", "Inglese", "Inglés", "Anglais", "Английский", "الإنجليزية"),
	"Italian": ("Italienisch", "Italiano", "Italiano", "Italien", "Итальянский", "الإيطالية"),
	"Spanish": ("Spanisch", "Spagnolo", "Español", "Espagnol", "Испанский", "الإسبانية"),
	"French": ("Französisch", "Francese", "Francés", "Français", "Французский", "الفرنسية"),
	"Russian": ("Russisch", "Russo", "Ruso", "Russe", "Русский", "الروسية"),
	"Arabic": ("Arabisch", "Arabo", "Árabe", "Arabe", "Арабский", "العربية"),
	"Turkish": ("Türkisch", "Turco", "Turco", "Turc", "Турецкий", "التركية"),
	"Multilingual": ("Mehrsprachig", "Multilingue", "Multilingüe", "Multilingue", "Многоязычный", "متعدد اللغات"),
	"Original": ("Original", "Originale", "Original", "Original", "Оригинал", "الأصلية"),
	# Network (LumenNetwork)
	"checking": ("wird geprüft", "verifica", "comprobando", "vérification", "проверка", "جارٍ الفحص"),
	"unknown": ("unbekannt", "sconosciuto", "desconocido", "inconnu", "неизвестно", "غير معروف"),
	"OFF": ("AUS", "OFF", "OFF", "NON", "ВЫКЛ", "متوقف"),
	# Weather (LumenWeather)
	"Sunny": ("Sonnig", "Soleggiato", "Soleado", "Ensoleillé", "Солнечно", "مشمس"),
	"Clear": ("Klar", "Sereno", "Despejado", "Dégagé", "Ясно", "صافٍ"),
	"Fair": ("Heiter", "Schiarite", "Claros", "Éclaircies", "Малообл.", "غائم جزئيًا"),
	"Cloudy": ("Wolkig", "Nuvoloso", "Nuboso", "Nuageux", "Облачно", "غائم"),
	"Overcast": ("Bewölkt", "Coperto", "Cubierto", "Couvert", "Пасмурно", "ملبد بالغيوم"),
	"Fog": ("Nebel", "Nebbia", "Niebla", "Brouillard", "Туман", "ضباب"),
	"Icy rain": ("Eisregen", "Gelicidio", "Aguanieve", "Verglas", "Гололёд", "مطر متجمد"),
	"Snow": ("Schnee", "Neve", "Nieve", "Neige", "Снег", "ثلج"),
	"Storm": ("Gewitter", "Temporale", "Tormenta", "Orage", "Гроза", "عاصفة رعدية"),
	"Drizzle": ("Niesel", "Pioviggine", "Llovizna", "Bruine", "Морось", "رذاذ"),
	"Showers": ("Schauer", "Rovesci", "Chubascos", "Averses", "Ливень", "زخات"),
	"Rain": ("Regen", "Pioggia", "Lluvia", "Pluie", "Дождь", "مطر"),
	"Mon,Tue,Wed,Thu,Fri,Sat,Sun": ("Mo,Di,Mi,Do,Fr,Sa,So", "Lun,Mar,Mer,Gio,Ven,Sab,Dom", "Lun,Mar,Mié,Jue,Vie,Sáb,Dom", "Lun,Mar,Mer,Jeu,Ven,Sam,Dim", "Пн,Вт,Ср,Чт,Пт,Сб,Вс", "الإثنين,الثلاثاء,الأربعاء,الخميس,الجمعة,السبت,الأحد"),
}


def language():
	"""Code of the language set in OpenATV, for example "de"."""
	try:
		from Components.International import international
		kurz = (international.getLocale() or "")[:2].lower()
		if kurz:
			return kurz
	except Exception:
		pass
	try:
		from Components.config import config
		return str(config.misc.locale.value)[:2].lower()
	except Exception:
		return "en"


def t(wort, kurz=None):
	kurz = kurz or language()
	return WORTE[wort][SPRACHEN.index(kurz)] if wort in WORTE and kurz in SPRACHEN else wort


class LumenText(Converter):
	def __init__(self, token):
		Converter.__init__(self, token)
		self.wort = t(token)

	def changed(self, what, *rest):
		if what[0] != self.CHANGED_POLL:  # the clock as source reports every second, the text stays the same
			Converter.changed(self, what, *rest)

	@cached
	def getText(self):
		return self.wort

	text = property(getText)

// Контент страницы «Блог» (#blogPageView) на 8 языках интерфейса (RU / EN / DE / ES / UK / TR / HE / AR)

export const BLOG_CATEGORIES = ['all', 'gameplay', 'audio', 'learning'];

export const BLOG_VOICE_DEMOS = [
  { lang: 'de', flag: '🇩🇪', word: 'der Alltag', label: 'DE' },
  { lang: 'en', flag: '🇬🇧', word: 'opportunity', label: 'EN' },
  { lang: 'es', flag: '🇪🇸', word: 'la oportunidad', label: 'ES' },
  { lang: 'he', flag: '🇮🇱', word: 'התחלה', label: 'HE' }
];

export const BLOG_CONTENT = {
  ru: {
    kicker: 'БОРТОВОЙ ЖУРНАЛ LEXORIFT',
    heroTitle: 'Блог и обновления',
    heroSubtitle: 'Рассказываем о скрытых механиках аркады, арсенале космического корабля, профессиональной озвучке и эффективных способах учить слова.',
    metricsLabels: { posts: 'статей', weapons: 'пушек', languages: 'языков' },
    categories: {
      all: 'Все статьи',
      gameplay: '🚀 Оружие и геймплей',
      audio: '🎙️ Озвучка',
      learning: '🧠 Память и Anki'
    },
    readMore: 'Читать полностью',
    collapse: 'Свернуть',
    tryBattleCta: '🚀 Проверить в бою',
    voiceDemoHeading: 'Послушайте прямо сейчас (нажмите на слово):',
    weaponUnlockedBadge: '✓ Открыто',
    weaponLockedBadge: (rem) => `Ещё ${rem} сл.`,
    weaponTestSoundBtn: '🔊 Звук',
    weaponEquipBtn: 'Выбрать',
    weaponEquippedBtn: '✓ Выбрано',
    surveyBannerKicker: 'ВАШЕ МНЕНИЕ ВАЖНО',
    surveyBannerTitle: 'Помогите сделать LEXORIFT ещё круче',
    surveyBannerText: 'Пройдите короткий опрос за 45 секунд: расскажите, что вам нравится, что стоит поправить и какие функции добавить следующими.',
    surveyBannerBtn: '💬 Пройти опрос',
    posts: [
      {
        id: 'weapons-arsenal',
        category: 'gameplay',
        tone: 'cyan',
        icon: '🚀',
        date: 'Ноябрь 2026',
        readTime: '3 мин',
        badge: 'АРСЕНАЛ ПИЛОТА',
        title: 'Выбирай новое оружие по мере прохождения курсов — у каждой пушки свой эффект!',
        excerpt: 'В LEXORIFT выученные слова — это не просто цифры в статистике. Каждая новая веха открывает уникальную космическую пушку со своей физикой, визуальным эффектом и звуком выстрела.',
        showWeaponsShowcase: true,
        paragraphs: [
          'Многие игроки начинают с базовой ⚡ Плазмы и даже не подозревают, что на борту корабля уже ждёт целый арсенал из 6 совершенно разных орудий. Новые пушки открываются автоматически по мере того, как вы сбиваете и запоминаете слова в любых курсах и своих колодах Anki.',
          'У каждого оружия — собственный боевой эффект, анимация и процедурный саунд-дизайн. Например, 🌀 Грави-волна (открывается уже за 8 слов!) при уничтожении слова создаёт антигравитационный импульс и отбрасывает остальные падающие слова обратно вверх экрана — идеальный вариант, если экран начал быстро заполняться. 🔴 Рельсотрон бьёт гиперлучом с мощной басовой отдачей, 🚀 Ракеты выпускают самонаводящийся рой, 🌩️ Тесла поражает цели ветвящимися молниями, а 🎵 Неон-Синт превращает каждую набранную букву в мелодичную ноту Synthwave!',
          'Переключать открытое оружие можно в любой момент: в профиле/настройках, перед стартом миссии или прямо во время боя клавишами 1–6 и кликом в левой панели. Нажмите «🔊 Звук» на любой карточке ниже, чтобы услышать, как звучит пушка!'
        ],
        highlights: [
          '6 уникальных видов оружия открываются бесплатно за выученные слова (от 0 до 70 слов)',
          'У каждой пушки — своя физика отдачи, визуальные спецэффекты и синтезированный звук',
          'Мгновенное переключение прямо в бою (клавиши 1–6) или в настройках профиля'
        ]
      },
      {
        id: 'studio-voice',
        category: 'audio',
        tone: 'violet',
        icon: '🎙️',
        date: 'Ноябрь 2026',
        readTime: '2 мин',
        badge: 'СТУДИЙНОЕ КАЧЕСТВО',
        title: 'Профессиональная живая озвучка: естественное произношение без «роботов»',
        excerpt: 'Мы заменили механический синтез на живой студийный мужской голос с чистой дикцией носителя — работает мгновенно для всех 8 языков обучения.',
        showVoiceDemo: true,
        paragraphs: [
          'Когда учишь иностранный язык, мозгу критически важно слышать правильную живую интонацию, ударение и естественную мелодику слова. Стандартные «роботизированные» голоса браузера часто искажают звуки и быстро утомляют слух.',
          'В LEXORIFT каждое слово озвучивается профессиональным студийным мужским голосом в качестве 24 kHz с чёткой дикцией носителя на всех 8 языках — от немецкого (с артиклями der/die/das) и английского до испанского, иврита и арабского.',
          'Чтобы звук не отставал от вашей скорости печати, слова предзагружаются в фоне ещё пока падают к кораблю и кэшируются прямо в браузере и в облачной библиотеке. В момент взрыва слова произношение стартует мгновенно — без пауз и задержек. А в режиме «Слушать» можно тренировать восприятие на слух ещё до того, как вы увидите слово!'
        ],
        highlights: [
          'Живой мужской дикторский голос студийного качества (24 kHz) без металлического акцента',
          'Умная предзагрузка и постоянное кэширование — мгновенное произношение при попадании',
          'Полноценная поддержка всех 8 изучаемых языков и режима тренировки на слух'
        ]
      },
      {
        id: 'memory-fsrs-anki',
        category: 'learning',
        tone: 'emerald',
        icon: '🧠',
        date: 'Ноябрь 2026',
        readTime: '2 мин',
        badge: 'МЕТОДИКА ОБУЧЕНИЯ',
        title: 'Как запоминать слова навсегда: цветные артикли, FSRS-5 и свои колоды Anki',
        excerpt: 'Почему сочетание аркадного драйва, цветовой памяти для рода существительных и научного алгоритма интервального повторения работает лучше скучной зубрёжки.',
        paragraphs: [
          'В немецком и испанском одна из главных сложностей — запомнить род существительного. В LEXORIFT артикли подсвечены цветом прямо в полёте (голубой der/el, розовый die/la, изумрудный das), поэтому визуальная память фиксирует род автоматически вместе со словом.',
          'После каждого выстрела встроенный алгоритм FSRS-5 рассчитывает индивидуальный интервал повторения: слова, где вы ошибались или которые отметили звёздочкой ⭐, вернутся ровно в тот момент, когда память начинает их забывать.',
          'А если вы уже готовитесь по учебнику или своим спискам — просто перетащите файл Anki (.apkg) в раздел «Мои колоды», и ваши карточки за секунду превратятся в полноценную космическую миссию с озвучкой и блиц-тестами.'
        ],
        highlights: [
          'Цветовое кодирование артиклей помогает запоминать род интуитивно',
          'Алгоритм FSRS-5 подстраивает график повторений под вашу реальную точность',
          'Прямой импорт колод Anki (.apkg, .colpkg, .tsv) прямо в браузере'
        ]
      }
    ]
  },

  en: {
    kicker: 'LEXORIFT FLIGHT LOG',
    heroTitle: 'Blog & Updates',
    heroSubtitle: 'Deep dives into arcade mechanics, unlockable ship weapons, studio voice pronunciation, and smarter ways to retain vocabulary.',
    metricsLabels: { posts: 'articles', weapons: 'weapons', languages: 'languages' },
    categories: {
      all: 'All posts',
      gameplay: '🚀 Weapons & Gameplay',
      audio: '🎙️ Studio Voice',
      learning: '🧠 Memory & Anki'
    },
    readMore: 'Read full post',
    collapse: 'Collapse',
    tryBattleCta: '🚀 Try it in Battle',
    voiceDemoHeading: 'Listen right now (click any word):',
    weaponUnlockedBadge: '✓ Unlocked',
    weaponLockedBadge: (rem) => `${rem} more wds`,
    weaponTestSoundBtn: '🔊 Sound',
    weaponEquipBtn: 'Equip',
    weaponEquippedBtn: '✓ Equipped',
    surveyBannerKicker: 'YOUR VOICE SHAPES LEXORIFT',
    surveyBannerTitle: 'Help us make LEXORIFT even better',
    surveyBannerText: 'Take our 45-second player survey: tell us what you love, what needs polish, and what features you want next.',
    surveyBannerBtn: '💬 Take the Survey',
    posts: [
      {
        id: 'weapons-arsenal',
        category: 'gameplay',
        tone: 'cyan',
        icon: '🚀',
        date: 'November 2026',
        readTime: '3 min',
        badge: 'PILOT ARSENAL',
        title: 'Unlock & switch 6 cosmic weapons as you clear courses — each with its own effect!',
        excerpt: 'Every word you learn moves you toward unlocking a brand-new starfighter weapon with custom physics, visual effects, and synthesized audio.',
        showWeaponsShowcase: true,
        paragraphs: [
          'Many players start with the default ⚡ Plasma cannon and don’t realize there is a full 6-weapon arsenal waiting on board. New weapons unlock automatically as you destroy and learn words across official courses or your own Anki decks.',
          'Each weapon has its own tactical effect, VFX, and procedural audio signature. 🌀 Gravity Wave (unlocked at just 8 words!) blasts nearby falling words back up to the top of the screen on every kill. 🔴 Railgun fires a hyper-velocity sonic beam, 🚀 Missiles launch a homing swarm, 🌩️ Tesla Coil arcs high-voltage lightning, and 🎵 Neon Synth turns every typed letter into a Synthwave musical note!',
          'You can swap weapons anytime in Profile/Settings, before launching a mission, or mid-battle via keys 1–6. Tap "🔊 Sound" on any card below to preview it live!'
        ],
        highlights: [
          '6 distinct weapons unlocked free through vocabulary milestones (0 to 70 words)',
          'Custom recoil physics, particle VFX, and unique synthesized weapon sound per cannon',
          'Instant switching mid-flight (keys 1–6) or from the sidebar & Settings'
        ]
      },
      {
        id: 'studio-voice',
        category: 'audio',
        tone: 'violet',
        icon: '🎙️',
        date: 'November 2026',
        readTime: '2 min',
        badge: 'PRO AUDIO',
        title: 'Professional studio pronunciation: natural native voice, zero robotic speech',
        excerpt: 'We upgraded word audio to a warm, articulate studio male narrator across all 8 languages — cached for instant zero-lag playback.',
        showVoiceDemo: true,
        paragraphs: [
          'Training your ear matters just as much as spelling. Standard robotic browser voices flatten stress, clip syllables, and make real native speech harder to recognize later.',
          'LEXORIFT now pronounces vocabulary with a clear, natural studio male voice in crisp 24 kHz quality across all 8 target languages — including German articles (der/die/das), English, Spanish, Russian, Ukrainian, Turkish, Hebrew, and Arabic.',
          'Audio is smartly pre-fetched and decoded while words descend, and stored in our permanent cloud library + your local browser cache so every hit plays instantaneously with zero lag.'
        ],
        highlights: [
          'Natural studio-grade 24 kHz male narrator voice with authentic native cadence',
          'Smart background pre-decoding + permanent cloud cache for instant 0 ms hit playback',
          'Works seamlessly across all 8 languages and Listening training mode'
        ]
      },
      {
        id: 'memory-fsrs-anki',
        category: 'learning',
        tone: 'emerald',
        icon: '🧠',
        date: 'November 2026',
        readTime: '2 min',
        badge: 'LEARNING SCIENCE',
        title: 'Remember vocabulary long-term: color-coded articles, FSRS-5 & Anki decks',
        excerpt: 'Why pairing arcade focus, visual gender colors, and modern FSRS-5 spaced repetition beats boring flashcard fatigue.',
        paragraphs: [
          'Visual color-coding makes grammatical gender intuitive: masculine, feminine, and neuter articles glow in distinct colors while falling, anchoring the right article automatically.',
          'Behind every mission, the FSRS-5 memory algorithm tracks your accuracy and brings tricky or starred ⭐ words back right before you forget them.',
          'Already studying with Anki? Drop any .apkg file into My Decks to turn your personal flashcards into a voiced space mission in seconds.'
        ],
        highlights: [
          'Color-coded articles reinforce noun gender visually in flight',
          'FSRS-5 adapts review intervals to your real typing & blitz performance',
          'Client-side Anki (.apkg / .colpkg / .tsv) import directly in the browser'
        ]
      }
    ]
  },

  de: {
    kicker: 'LEXORIFT LOGBUCH',
    heroTitle: 'Blog & Neuigkeiten',
    heroSubtitle: 'Tipps zu freischaltbaren Schiffswaffen, professioneller Studio-Aussprache und effektivem Vokabeltraining mit FSRS-5 & Anki.',
    metricsLabels: { posts: 'Artikel', weapons: 'Waffen', languages: 'Sprachen' },
    categories: {
      all: 'Alle Beiträge',
      gameplay: '🚀 Waffen & Gameplay',
      audio: '🎙️ Studio-Stimme',
      learning: '🧠 Lernen & Anki'
    },
    readMore: 'Vollständig lesen',
    collapse: 'Einklappen',
    tryBattleCta: '🚀 Im Gefecht testen',
    voiceDemoHeading: 'Direkt anhören (Wort anklicken):',
    weaponUnlockedBadge: '✓ Freigeschaltet',
    weaponLockedBadge: (rem) => `Noch ${rem} W.`,
    weaponTestSoundBtn: '🔊 Sound',
    weaponEquipBtn: 'Ausrüsten',
    weaponEquippedBtn: '✓ Aktiv',
    surveyBannerKicker: 'DEIN FEEDBACK ZÄHLT',
    surveyBannerTitle: 'Hilf uns, LEXORIFT noch besser zu machen',
    surveyBannerText: 'Mach unsere kurze 45-Sekunden-Umfrage: Was gefällt dir, was stört und welche Features wünschst du dir als Nächstes?',
    surveyBannerBtn: '💬 Zur Umfrage',
    posts: [
      {
        id: 'weapons-arsenal',
        category: 'gameplay',
        tone: 'cyan',
        icon: '🚀',
        date: 'November 2026',
        readTime: '3 Min.',
        badge: 'PILOTEN-ARSENAL',
        title: '6 einzigartige Waffen im Kursverlauf freischalten — jede mit eigenem Effekt!',
        excerpt: 'Jedes gelernte Wort bringt dich näher an neue Raumschiff-Waffen mit eigener Physik, Effekten und Sound.',
        showWeaponsShowcase: true,
        paragraphs: [
          'Du startest mit der ⚡ Plasma-Kanone, aber im Verlauf deiner Kurse schaltest du automatisch 6 völlig verschiedene Waffen frei — ganz kostenlos durch deinen Lernfortschritt.',
          'Jede Waffe hat einen spürbaren Effekt: Die 🌀 Gravitationswelle (ab 8 Wörtern) schleudert herabfallende Wörter zurück nach oben, die 🔴 Railgun feuert mit mächtigem Rückstoß, 🚀 Raketen suchen ihr Ziel selbst, die 🌩️ Tesla-Spule erzeugt Blitzbögen und 🎵 Neon-Synth verwandelt jeden Buchstaben in eine Synthwave-Note!',
          'Wechsle deine Waffe jederzeit mit den Tasten 1–6 oder in den Einstellungen. Teste den Sound jeder Waffe direkt unten!'
        ],
        highlights: [
          '6 Waffen werden automatisch durch gelernte Wörter freigeschaltet (0 bis 70 Wörter)',
          'Eigene Rückstoß-Physik, Partikeleffekte und individueller Sound pro Kanone',
          'Sofortiger Wechsel im Flug (Tasten 1–6) oder im Profil'
        ]
      },
      {
        id: 'studio-voice',
        category: 'audio',
        tone: 'violet',
        icon: '🎙️',
        date: 'November 2026',
        readTime: '2 Min.',
        badge: 'STUDIO-AUDIO',
        title: 'Professionelle Studio-Aussprache: natürliche Stimme statt Roboter',
        excerpt: 'Klare, warme männliche Sprecherstimme in 24 kHz Studioqualität für alle 8 Lernsprachen — sofort und ohne Verzögerung.',
        showVoiceDemo: true,
        paragraphs: [
          'Für echtes Sprachgefühl braucht das Gehör authentische Betonung und natürliche Melodie statt monotoner Roboterstimmen.',
          'LEXORIFT nutzt eine professionelle männliche Studio-Stimme in 24 kHz für alle 8 Sprachen — inklusive sauberer Artikel-Aussprache (der/die/das).',
          'Durch schlaues Vorladen während des Spiels und dauerhaftes Cloud- & Browser-Caching ertönt jedes Wort sofort beim Treffer ohne Verzögerung.'
        ],
        highlights: [
          'Natürliche männliche Studio-Sprecherstimme (24 kHz) für alle 8 Sprachen',
          'Intelligentes Vorladen & dauerhaftes Caching für 0-ms-Wiedergabe beim Treffer',
          'Ideal auch für den Hör-Trainingsmodus'
        ]
      },
      {
        id: 'memory-fsrs-anki',
        category: 'learning',
        tone: 'emerald',
        icon: '🧠',
        date: 'November 2026',
        readTime: '2 Min.',
        badge: 'LERNSYSTEM',
        title: 'Wörter dauerhaft merken: farbige Artikel, FSRS-5 & eigene Anki-Decks',
        excerpt: 'Warum die Kombination aus Arcade-Fokus, Farbcodierung und FSRS-5-Algorithmus nachhaltiger wirkt als klassisches Pauken.',
        paragraphs: [
          'Farbige Artikel (der, die, das) verknüpfen das grammatikalische Geschlecht direkt visuell beim Tippen.',
          'Der FSRS-5-Algorithmus plant Wiederholungen exakt dann ein, wenn ein Wort droht in Vergessenheit zu geraten.',
          'Eigene Anki-Dateien (.apkg) lassen sich direkt im Browser importieren und sofort als spielbare Mission starten.'
        ],
        highlights: [
          'Intuitive Artikel-Farben im Flug',
          'Wissenschaftliches FSRS-5 Intervall-Lernen',
          'Direkter Anki-Import (.apkg) ohne Zusatzsoftware'
        ]
      }
    ]
  },

  es: {
    kicker: 'BITÁCORA DE LEXORIFT',
    heroTitle: 'Blog y novedades',
    heroSubtitle: 'Descubre las 6 armas desbloqueables de tu nave, nuestra voz profesional de estudio y cómo memorizar vocabulario más rápido.',
    metricsLabels: { posts: 'artículos', weapons: 'armas', languages: 'idiomas' },
    categories: {
      all: 'Todos',
      gameplay: '🚀 Armas y juego',
      audio: '🎙️ Voz profesional',
      learning: '🧠 Memoria y Anki'
    },
    readMore: 'Leer completo',
    collapse: 'Contraer',
    tryBattleCta: '🚀 Probar en combate',
    voiceDemoHeading: 'Escucha ahora (toca una palabra):',
    weaponUnlockedBadge: '✓ Desbloqueada',
    weaponLockedBadge: (rem) => `Faltan ${rem} pal.`,
    weaponTestSoundBtn: '🔊 Sonido',
    weaponEquipBtn: 'Equipar',
    weaponEquippedBtn: '✓ Equipada',
    surveyBannerKicker: 'TU OPINIÓN CUENTA',
    surveyBannerTitle: 'Ayúdanos a mejorar LEXORIFT',
    surveyBannerText: 'Responde nuestra encuesta de 45 segundos: cuéntanos qué te encanta, qué mejorar y qué funciones añadir.',
    surveyBannerBtn: '💬 Ir a la encuesta',
    posts: [
      {
        id: 'weapons-arsenal',
        category: 'gameplay',
        tone: 'cyan',
        icon: '🚀',
        date: 'Noviembre 2026',
        readTime: '3 min',
        badge: 'ARSENAL ESPACIAL',
        title: 'Elige nuevas armas al avanzar en los cursos: ¡cada una tiene su propio efecto!',
        excerpt: 'Cada palabra aprendida desbloquea nuevas armas espaciales con física, efectos visuales y sonido propios.',
        showWeaponsShowcase: true,
        paragraphs: [
          'Al completar lecciones no solo amplías tu vocabulario: desbloqueas automáticamente 6 armas únicas para tu nave.',
          'Cada arma cambia la sensación del combate: 🌀 Onda Gravitatoria empuja las palabras hacia arriba, 🔴 Cañón de Riel dispara un rayo sónico potente, 🚀 Misiles lanza un enjambre guiado, 🌩️ Bobina Tesla descarga rayos y 🎵 Neón Synth convierte cada letra en una nota musical.',
          'Puedes cambiar de arma en cualquier momento con las teclas 1–6 o desde Ajustes. ¡Prueba el sonido de cada una abajo!'
        ],
        highlights: [
          '6 armas desbloqueables gratis al aprender palabras (de 0 a 70 palabras)',
          'Efectos visuales, física y sonido sintetizado únicos para cada arma',
          'Cambio instantáneo en combate (teclas 1–6)'
        ]
      },
      {
        id: 'studio-voice',
        category: 'audio',
        tone: 'violet',
        icon: '🎙️',
        date: 'Noviembre 2026',
        readTime: '2 min',
        badge: 'VOZ DE ESTUDIO',
        title: 'Pronunciación profesional de estudio: voz natural en lugar de robots',
        excerpt: 'Voz masculina cálida y nítida en calidad de estudio de 24 kHz para los 8 idiomas, con reproducción instantánea.',
        showVoiceDemo: true,
        paragraphs: [
          'Escuchar una entonación real y clara es esencial para dominar un idioma. Las voces robóticas cansan el oído y confunden los acentos.',
          'LEXORIFT ofrece una voz masculina profesional de estudio en 24 kHz en los 8 idiomas de aprendizaje, con dicción natural.',
          'Gracias a la precarga inteligente y al almacenamiento permanente en la nube, cada palabra suena al instante al acertar.'
        ],
        highlights: [
          'Voz masculina natural de estudio (24 kHz) sin tono robótico',
          'Precarga inteligente y caché permanente para reproducción inmediata',
          'Compatible con los 8 idiomas y el modo Escuchar'
        ]
      },
      {
        id: 'memory-fsrs-anki',
        category: 'learning',
        tone: 'emerald',
        icon: '🧠',
        date: 'Noviembre 2026',
        readTime: '2 min',
        badge: 'MÉTODO FSRS-5',
        title: 'Memoriza vocabulario para siempre: artículos por color, FSRS-5 y mazos Anki',
        excerpt: 'Combina el ritmo arcade con repetición espaciada científica y tus propias tarjetas Anki (.apkg).',
        paragraphs: [
          'Los colores de los artículos fijan el género gramatical de forma visual mientras juegas.',
          'El algoritmo FSRS-5 programa cada repaso justo antes de que olvides una palabra difícil.',
          'Importa tus mazos Anki (.apkg) en segundos y practica tu propio temario con voz de estudio.'
        ],
        highlights: [
          'Artículos codificados por color en pantalla',
          'Repetición espaciada adaptativa FSRS-5',
          'Importación directa de archivos Anki (.apkg)'
        ]
      }
    ]
  },

  uk: {
    kicker: 'БОРТОВИЙ ЖУРНАЛ LEXORIFT',
    heroTitle: 'Блог і оновлення',
    heroSubtitle: 'Розповідаємо про арсенал із 6 видів зброї, професійне живе озвучення слів та розумне запам’ятовування з FSRS-5 і Anki.',
    metricsLabels: { posts: 'статей', weapons: 'гармат', languages: 'мов' },
    categories: {
      all: 'Усі статті',
      gameplay: '🚀 Зброя і геймплей',
      audio: '🎙️ Озвучення',
      learning: '🧠 Пам’ять і Anki'
    },
    readMore: 'Читати повністю',
    collapse: 'Згорнути',
    tryBattleCta: '🚀 Перевірити в бою',
    voiceDemoHeading: 'Послухайте просто зараз (натисніть слово):',
    weaponUnlockedBadge: '✓ Відкрито',
    weaponLockedBadge: (rem) => `Ще ${rem} сл.`,
    weaponTestSoundBtn: '🔊 Звук',
    weaponEquipBtn: 'Обрати',
    weaponEquippedBtn: '✓ Обрано',
    surveyBannerKicker: 'ВАША ДУМКА ВАЖЛИВА',
    surveyBannerTitle: 'Допоможіть зробити LEXORIFT ще кращим',
    surveyBannerText: 'Пройдіть коротке опитування за 45 секунд: що подобається, що виправити і які функції додати далі.',
    surveyBannerBtn: '💬 Пройти опитування',
    posts: [
      {
        id: 'weapons-arsenal',
        category: 'gameplay',
        tone: 'cyan',
        icon: '🚀',
        date: 'Листопад 2026',
        readTime: '3 хв',
        badge: 'АРСЕНАЛ ПІЛОТА',
        title: 'Обирайте нову зброю під час проходження курсів — кожна гармата має власний ефект!',
        excerpt: 'Вивчені слова автоматично відкривають 6 унікальних видів космічної зброї зі своєю фізикою, спецефектами та звуком.',
        showWeaponsShowcase: true,
        paragraphs: [
          'Починаючи з базової ⚡ Плазми, ви поступово відкриваєте цілий арсенал із 6 різних гармат — просто вивчаючи слова у курсах чи власних колодах Anki.',
          'Кожна зброя має унікальний ефект: 🌀 Граві-хвиля (вже за 8 слів!) відкидає слова назад догори, 🔴 Рейкотрон б’є гіперпроменем, 🚀 Ракети випускають самонавідний рій, 🌩️ Тесла вражає блискавками, а 🎵 Неон-Синт перетворює кожну літеру на мелодійну ноту Synthwave!',
          'Перемикайте зброю будь-коли клавішами 1–6 або в налаштуваннях. Натисніть «🔊 Звук» нижче, щоб почути постріл!'
        ],
        highlights: [
          '6 унікальних гармат відкриваються безкоштовно за вивчені слова (0–70 слів)',
          'Власна фізика, візуальні ефекти та унікальний звук для кожної зброї',
          'Миттєве перемикання в бою клавішами 1–6'
        ]
      },
      {
        id: 'studio-voice',
        category: 'audio',
        tone: 'violet',
        icon: '🎙️',
        date: 'Листопад 2026',
        readTime: '2 хв',
        badge: 'СТУДІЙНА ЯКІСТЬ',
        title: 'Професійне живе озвучення: природна вимова без «роботів»',
        excerpt: 'Студійний чоловічий голос із чистою дикцією носія у якості 24 kHz для всіх 8 мов — миттєво і без затримок.',
        showVoiceDemo: true,
        paragraphs: [
          'Для вивчення мови критично важливо чути природні інтонації та правильні наголоси замість механічного голосу браузера.',
          'У LEXORIFT кожне слово озвучується професійним студійним чоловічим голосом у якості 24 kHz для всіх 8 мов навчання.',
          'Завдяки завчасному предзавантаженню та постійному кешу в хмарі й браузері слово звучить миттєво в момент вибуху.'
        ],
        highlights: [
          'Живий студійний чоловічий голос (24 kHz) для всіх 8 мов',
          'Миттєве відтворення без затримок завдяки кешуванню',
          'Ідеально працює в режимі тренування на слух'
        ]
      },
      {
        id: 'memory-fsrs-anki',
        category: 'learning',
        tone: 'emerald',
        icon: '🧠',
        date: 'Листопад 2026',
        readTime: '2 хв',
        badge: 'МЕТОДИКА FSRS-5',
        title: 'Як запам’ятовувати слова назавжди: кольорові артиклі, FSRS-5 та Anki',
        excerpt: 'Поєднання ігрового драйву, кольорового кодування роду та наукового інтервального повторення.',
        paragraphs: [
          'Кольорові артиклі допомагають інтуїтивно фіксувати рід іменників прямо під час гри.',
          'Алгоритм FSRS-5 повертає складні слова рівно тоді, коли пам’ять починає їх забувати.',
          'Імпортуйте власні колоди Anki (.apkg) за секунду просто у браузері.'
        ],
        highlights: [
          'Візуальне підсвічування артиклів у польоті',
          'Адаптивний графік повторень FSRS-5',
          'Прямий імпорт колод Anki (.apkg)'
        ]
      }
    ]
  },

  tr: {
    kicker: 'LEXORIFT UÇUŞ GÜNLÜĞÜ',
    heroTitle: 'Blog ve Yenilikler',
    heroSubtitle: 'Açılabilir 6 uzay silahı, profesyonel stüdyo seslendirmesi ve FSRS-5 ile kalıcı kelime öğrenme rehberi.',
    metricsLabels: { posts: 'yazı', weapons: 'silah', languages: 'dil' },
    categories: {
      all: 'Tümü',
      gameplay: '🚀 Silahlar ve Oyun',
      audio: '🎙️ Stüdyo Sesi',
      learning: '🧠 Hafıza ve Anki'
    },
    readMore: 'Tamamını oku',
    collapse: 'Daralt',
    tryBattleCta: '🚀 Savaşta dene',
    voiceDemoHeading: 'Hemen dinle (bir kelimeye tıkla):',
    weaponUnlockedBadge: '✓ Açık',
    weaponLockedBadge: (rem) => `${rem} kelime kaldı`,
    weaponTestSoundBtn: '🔊 Ses',
    weaponEquipBtn: 'Seç',
    weaponEquippedBtn: '✓ Seçili',
    surveyBannerKicker: 'GÖRÜŞÜN ÖNEMLİ',
    surveyBannerTitle: 'LEXORIFT’i birlikte geliştirelim',
    surveyBannerText: '45 saniyelik ankete katıl: neleri sevdiğini, nelerin gelişmesi gerektiğini ve yeni fikirlerini paylaş.',
    surveyBannerBtn: '💬 Ankete katıl',
    posts: [
      {
        id: 'weapons-arsenal',
        category: 'gameplay',
        tone: 'cyan',
        icon: '🚀',
        date: 'Kasım 2026',
        readTime: '3 dk',
        badge: 'PİLOT CEPHANELİĞİ',
        title: 'Kursları geçtikçe 6 yeni silah aç — her birinin kendine özgü efekti var!',
        excerpt: 'Öğrendiğin her kelime seni farklı fizik, görsel efekt ve sese sahip yeni uzay silahlarına yaklaştırır.',
        showWeaponsShowcase: true,
        paragraphs: [
          '⚡ Plazma ile başlarsın, ancak kelimeleri öğrendikçe 6 farklı uzay silahı otomatik olarak açılır.',
          '🌀 Çekim Dalgası (8 kelimede!) kelimeleri yukarı iter, 🔴 Raylı Top güçlü şok dalgası atar, 🚀 Füzeler hedefi takip eder, 🌩️ Tesla Bobini şimşek çakar, 🎵 Neon Synth ise her harfte Synthwave notası çalar!',
          'Savaş sırasında 1–6 tuşlarıyla silahını anında değiştirebilirsin. Aşağıdaki kartlardan sesleri hemen dene!'
        ],
        highlights: [
          '0–70 kelime arasında ücretsiz açılan 6 özgün silah',
          'Her silah için ayrı efekt, fizik ve sentezlenmiş ses',
          '1–6 tuşlarıyla anında geçiş'
        ]
      },
      {
        id: 'studio-voice',
        category: 'audio',
        tone: 'violet',
        icon: '🎙️',
        date: 'Kasım 2026',
        readTime: '2 dk',
        badge: 'STÜDYO SESİ',
        title: 'Profesyonel stüdyo seslendirme: robotik sesler yerine doğal telaffuz',
        excerpt: '8 dilin tamamında 24 kHz stüdyo kalitesinde doğal erkek spiker sesi ve anında gecikmesiz oynatma.',
        showVoiceDemo: true,
        paragraphs: [
          'Yabancı dil öğrenirken doğal vurgu ve tonlamayı duymak çok önemlidir.',
          'LEXORIFT tüm 8 dilde 24 kHz kalitesinde sıcak ve net bir profesyonel erkek ses kullanır.',
          'Akıllı ön yükleme ve kalıcı bulut önbelleği sayesinde kelime patladığı anda ses sıfır gecikmeyle başlar.'
        ],
        highlights: [
          '24 kHz stüdyo kalitesinde doğal erkek seslendirme',
          'Anında oynatma için akıllı ön yükleme ve kalıcı önbellek',
          '8 dil ve Dinleme modu ile tam uyum'
        ]
      },
      {
        id: 'memory-fsrs-anki',
        category: 'learning',
        tone: 'emerald',
        icon: '🧠',
        date: 'Kasım 2026',
        readTime: '2 dk',
        badge: 'FSRS-5 & ANKİ',
        title: 'Kelimeleri kalıcı öğren: renkli artikeller, FSRS-5 ve Anki desteleri',
        excerpt: 'Arcade odaklanması, görsel artikel renkleri ve bilimsel aralıklı tekrar bir arada.',
        paragraphs: [
          'Renkli artikeller (der/die/das) kelime cinsiyetini görsel hafızaya doğrudan kazır.',
          'FSRS-5 algoritması zorlandığın kelimeleri unutmadan hemen önce tekrar karşına getirir.',
          'Kendi Anki (.apkg) destelerini tarayıcıdan saniyeler içinde yükleyebilirsin.'
        ],
        highlights: [
          'Görsel artikel renklendirmesi',
          'Akıllı FSRS-5 tekrar planı',
          'Doğrudan Anki (.apkg) içe aktarma'
        ]
      }
    ]
  },

  he: {
    kicker: 'יומן הטיסה של LEXORIFT',
    heroTitle: 'בלוג ועדכונים',
    heroSubtitle: 'הצצה לנשקי החללית שנפתחים לאורך הקורסים, לקריינות האולפן המקצועית ולשיטת הזיכרון FSRS-5.',
    metricsLabels: { posts: 'כתבות', weapons: 'כלי נשק', languages: 'שפות' },
    categories: {
      all: 'הכול',
      gameplay: '🚀 נשק ומשחקיות',
      audio: '🎙️ קריינות אולפן',
      learning: '🧠 זיכרון ו-Anki'
    },
    readMore: 'לקריאה מלאה',
    collapse: 'סגירה',
    tryBattleCta: '🚀 לנסות בקרב',
    voiceDemoHeading: 'האזינו עכשיו (לחצו על מילה):',
    weaponUnlockedBadge: '✓ פתוח',
    weaponLockedBadge: (rem) => `עוד ${rem} מילים`,
    weaponTestSoundBtn: '🔊 צליל',
    weaponEquipBtn: 'בחר',
    weaponEquippedBtn: '✓ נבחר',
    surveyBannerKicker: 'הדעה שלכם חשובה',
    surveyBannerTitle: 'עזרו לנו לשפר את LEXORIFT',
    surveyBannerText: 'ענו על סקר קצר של 45 שניות: מה אהבתם, מה כדאי לשפר ואילו תכונות תרצו שנוסיף.',
    surveyBannerBtn: '💬 למילוי הסקר',
    posts: [
      {
        id: 'weapons-arsenal',
        category: 'gameplay',
        tone: 'cyan',
        icon: '🚀',
        date: 'נובמבר 2026',
        readTime: '3 דק׳',
        badge: 'ארסנל הטייס',
        title: 'פותחים ומחליפים 6 כלי נשק תוך כדי הקורס — לכל נשק אפקט ייחודי!',
        excerpt: 'כל מילה שלומדים מקרבת אתכם לנשק חלל חדש עם פיזיקה, אפקטים חזותיים וצליל ירי משלו.',
        showWeaponsShowcase: true,
        paragraphs: [
          'מתחילים עם ⚡ פלזמה, אבל תוך כדי התקדמות בקורסים נפתחים אוטומטית 6 כלי נשק שונים לגמרי — בחינם, רק בזכות המילים שלמדתם.',
          'לכל נשק אפקט משלו: 🌀 גל כבידה (כבר ב-8 מילים!) דוחף את שאר המילים למעלה, 🔴 תותח מסילה יורה קרן על-קולית, 🚀 טילים משגרים נחיל מתביית, 🌩️ טסלה יורה ברקים, ו-🎵 סינת׳ווייב מנגן תו מוזיקלי בכל אות!',
          'ניתן להחליף נשק בכל רגע במקשים 1–6 או בהגדרות. לחצו על «🔊 צליל» למטה לשמיעת הדגמה!'
        ],
        highlights: [
          '6 כלי נשק ייחודיים נפתחים אוטומטית בין 0 ל-70 מילים',
          'פיזיקת הדף, אפקטים חזותיים וצליל ייחודי לכל נשק',
          'החלפה מיידית תוך כדי קרב (מקשים 1–6)'
        ]
      },
      {
        id: 'studio-voice',
        category: 'audio',
        tone: 'violet',
        icon: '🎙️',
        date: 'נובמבר 2026',
        readTime: '2 דק׳',
        badge: 'קריינות אולפן',
        title: 'קריינות מקצועית וטבעית: קול חי במקום קול רובוטי',
        excerpt: 'קריין גברי טבעי וצלול באיכות אולפן 24 kHz לכל 8 השפות — עם השמעה מיידית ללא השהיה.',
        showVoiceDemo: true,
        paragraphs: [
          'כשלומדים שפה חדשה, קריטי לשמוע הגייה טבעית והטעמה נכונה במקום קול רובוטי שטוח.',
          'ב-LEXORIFT כל מילה מוקראת בקול גברי מקצועי באיכות אולפן 24 kHz בכל 8 השפות.',
          'טעינה מוקדמת חכמה ושמירה קבועה בענן ובדפדפן מאפשרות השמעה מיידית ברגע הפגיעה.'
        ],
        highlights: [
          'קול קריינות גברי טבעי באיכות אולפן 24 kHz',
          'טעינה מוקדמת ושמירה קבועה להשמעה מיידית ללא השהיה',
          'תמיכה מלאה בכל 8 השפות ובמצב האזנה'
        ]
      },
      {
        id: 'memory-fsrs-anki',
        category: 'learning',
        tone: 'emerald',
        icon: '🧠',
        date: 'נובמבר 2026',
        readTime: '2 דק׳',
        badge: 'שיטת FSRS-5',
        title: 'איך זוכרים מילים לתמיד: צבעי יידוע, FSRS-5 וחפיסות Anki',
        excerpt: 'שילוב של משחק ארקייד, זיכרון חזותי בצבעים ואלגוריתם חזרה מרווחת מתקדם.',
        paragraphs: [
          'צבעי התוויות (der/die/das) עוזרים למוח לקלוט את מין המילה באופן טבעי תוך כדי משחק.',
          'אלגוריתם FSRS-5 מחזיר מילים מאתגרות בדיוק לפני שהן נשכחות.',
          'אפשר לייבא קובצי Anki (.apkg) ישירות בדפדפן ולהפוך אותם למשימת חלל מלאה.'
        ],
        highlights: [
          'קידוד צבע חכם לשמות עצם ותוויות',
          'חזרה מרווחת חכמה לפי FSRS-5',
          'ייבוא חפיסות Anki (.apkg) בלחיצה'
        ]
      }
    ]
  },

  ar: {
    kicker: 'مدونة LEXORIFT',
    heroTitle: 'المدونة والتحديثات',
    heroSubtitle: 'تعرّف على أسلحة السفينة الستة القابلة للفتح، والنطق الاحترافي بجودة الاستوديو، وأذكى طرق ترسيخ المفردات.',
    metricsLabels: { posts: 'مقالات', weapons: 'أسلحة', languages: 'لغات' },
    categories: {
      all: 'الكل',
      gameplay: '🚀 الأسلحة واللعب',
      audio: '🎙️ النطق الاحترافي',
      learning: '🧠 الذاكرة وAnki'
    },
    readMore: 'اقرأ المقال كاملاً',
    collapse: 'طي',
    tryBattleCta: '🚀 جرّب في المعركة',
    voiceDemoHeading: 'استمع الآن (اضغط على أي كلمة):',
    weaponUnlockedBadge: '✓ مفتوح',
    weaponLockedBadge: (rem) => `متبقي ${rem} ك.`,
    weaponTestSoundBtn: '🔊 صوت',
    weaponEquipBtn: 'اختيار',
    weaponEquippedBtn: '✓ مُختار',
    surveyBannerKicker: 'رأيك يهمنا',
    surveyBannerTitle: 'ساعدنا في تطوير LEXORIFT',
    surveyBannerText: 'شارك في استبيان قصير (45 ثانية): أخبرنا بما يعجبك، وما يحتاج لتحسين، وما الميزات التي تود إضافتها.',
    surveyBannerBtn: '💬 ابدأ الاستبيان',
    posts: [
      {
        id: 'weapons-arsenal',
        category: 'gameplay',
        tone: 'cyan',
        icon: '🚀',
        date: 'نوفمبر 2026',
        readTime: '3 د',
        badge: 'ترسانة الطيار',
        title: 'افتح واختر من بين 6 أسلحة فضائية أثناء التقدم — لكل سلاح تأثيره الخاص!',
        excerpt: 'كل كلمة تتعلمها تقرّبك من فتح سلاح جديد بفيزياء ومؤثرات بصرية وصوتية فريدة.',
        showWeaponsShowcase: true,
        paragraphs: [
          'تبدأ بمدفع ⚡ البلازما، ومع تقدمك في الدورات تُفتح تلقائياً 6 أسلحة مختلفة تماماً مجاناً عبر الكلمات التي تتعلمها.',
          'لكل سلاح تأثير فريد: 🌀 موجة الجاذبية (عند 8 كلمات!) تدفع الكلمات للأعلى، 🔴 المدفع الكهرومغناطيسي يطلق شعاعاً قوياً، 🚀 الصواريخ تتبع الأهداف، 🌩️ ملف تسلا يطلق صواعق برق، و🎵 نيون سينث يعزف نغمة موسيقية مع كل حرف!',
          'يمكنك تبديل السلاح في أي لحظة بالمفاتيح 1–6 أو من الإعدادات. جرّب صوت كل سلاح أدناه!'
        ],
        highlights: [
          '6 أسلحة فريدة تُفتح مجاناً بين 0 و70 كلمة',
          'فيزياء ومؤثرات بصرية وصوت خاص بكل سلاح',
          'تبديل فوري أثناء اللعب عبر المفاتيح 1–6'
        ]
      },
      {
        id: 'studio-voice',
        category: 'audio',
        tone: 'violet',
        icon: '🎙️',
        date: 'نوفمبر 2026',
        readTime: '2 د',
        badge: 'صوت استوديو',
        title: 'نطق احترافي طبيعي بجودة الاستوديو بدلاً من الأصوات الآلية',
        excerpt: 'صوت ذكوري واضح وطبيعي بجودة 24 kHz لجميع اللغات الثماني مع تشغيل فوري دون تأخير.',
        showVoiceDemo: true,
        paragraphs: [
          'سماع النطق الحقيقي والنبرة الصحيحة أساسي لإتقان أي لغة، بعيداً عن الأصوات الآلية الرتيبة.',
          'تستخدم LEXORIFT صوتاً ذكورياً احترافياً بجودة 24 kHz لجميع اللغات الثماني بوضوح فائق.',
          'بفضل التحميل المسبق الذكي والتخزين السحابي الدائم، يُنطق كل مصطلح فوراً لحظة الإصابة.'
        ],
        highlights: [
          'صوت ذكوري طبيعي بجودة الاستوديو (24 kHz) لجميع اللغات الثماني',
          'تحميل مسبق ذكي وتخزين دائم لتشغيل فوري دون تأخير',
          'دعم كامل لوضع الاستماع'
        ]
      },
      {
        id: 'memory-fsrs-anki',
        category: 'learning',
        tone: 'emerald',
        icon: '🧠',
        date: 'نوفمبر 2026',
        readTime: '2 د',
        badge: 'خوارزمية FSRS-5',
        title: 'كيف تحفظ الكلمات للأبد: ألوان الأدوات، FSRS-5 ومجموعات Anki',
        excerpt: 'مزيج من متعة الأركيد والتكرار المتباعد العلمي وبطاقات Anki الخاصة بك.',
        paragraphs: [
          'تلوين أدوات التعريف يرسّخ جنس الكلمة بصرياً بشكل تلقائي أثناء اللعب.',
          'تحسب خوارزمية FSRS-5 الموعد المثالي لمراجعة الكلمات الصعبة قبل نسيانها.',
          'استورد ملفات Anki (.apkg) مباشرة في المتصفح وحوّلها إلى مهمة فضائية ناطقة.'
        ],
        highlights: [
          'تمييز بصري لأدوات التعريف',
          'مراجعة متباعدة ذكية وفق FSRS-5',
          'استيراد مباشر لملفات Anki (.apkg)'
        ]
      }
    ]
  }
};

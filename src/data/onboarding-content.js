// Контент и локализация 5-шагового мастера быстрого старта LEXORIFT на 8 языках (SRP)

export const ONBOARDING_LEVEL_META = [
  { id: 'A1', code: 'A1', accent: 'emerald' },
  { id: 'A2', code: 'A2', accent: 'sky' },
  { id: 'B1', code: 'B1', accent: 'indigo' },
  { id: 'B2', code: 'B2', accent: 'violet' }
];

export const ONBOARDING_CONTENT = {
  ru: {
    stepOf: (cur, total) => `Шаг ${cur} из ${total}`,
    skipBtn: 'Пропустить',
    backBtn: 'Назад',
    nextBtn: 'Далее',
    startBtn: 'Начать игру',
    openMenuLink: 'Или перейти в полное меню',
    tagline: 'Простое начало в игре-изучении языков',

    langTitle: 'Выберите языки',
    langSub: 'Сначала выберите удобный язык меню и язык, который хотите учить',
    nativeLangLabel: 'Язык интерфейса',
    targetLangLabel: 'Изучаемый язык',
    tapToChange: 'Нажмите, чтобы выбрать',

    levelTitle: 'Выберите уровень',
    levelSub: 'Начните с подходящего уровня — поменять можно в любой момент',
    levels: {
      A1: { sub: 'С нуля', hint: 'Самые простые и нужные слова' },
      A2: { sub: 'Базовый', hint: 'Общение на каждый день' },
      B1: { sub: 'Средний', hint: 'Работа, учёба и жизнь' },
      B2: { sub: 'Продвинутый', hint: 'Сложные темы и нюансы' }
    },

    diffTitle: 'Выберите сложность',
    diffSub: 'Спокойный ритм или настоящий космический драйв',
    diffHint: 'Можно изменить позже в настройках',
    difficulties: [
      { id: 'novice', name: 'Новичок', badge: '1 слово', desc: 'По одному слову, очень спокойно · 5 щитов' },
      { id: 'learner', name: 'Ученик', badge: '1–2 слова', desc: 'Мягкий темп без спешки · 4 щита' },
      { id: 'medium', name: 'Средний', badge: '2–3 слова', desc: 'Сбалансированная аркада · 4 щита' },
      { id: 'smart', name: 'Умник', badge: 'до 5 слов', desc: 'Быстрый ритм с ускорением · 3 щита' },
      { id: 'nerd', name: 'Ботан', badge: 'до 6 слов', desc: 'Максимум скорости как в Тетрисе · 3 щита' }
    ],

    topicTitle: 'Выберите тему',
    topicSub: 'С какой темы начнём первый раунд?',
    wordsUnit: (n) => `${n} сл.`,

    readyTitle: 'Всё готово!',
    readySub: 'Нажмите большую зелёную кнопку — и сразу начнётся первый спокойный раунд',
    summaryNative: 'Язык интерфейса',
    summaryTarget: 'Учим',
    summaryLevel: 'Уровень',
    summaryDiff: 'Сложность',
    summaryTopic: 'Тема'
  },

  en: {
    stepOf: (cur, total) => `Step ${cur} of ${total}`,
    skipBtn: 'Skip',
    backBtn: 'Back',
    nextBtn: 'Next',
    startBtn: 'Start Playing',
    openMenuLink: 'Or go to full dashboard',
    tagline: 'A simple, welcoming start to learning languages by playing',

    langTitle: 'Choose Languages',
    langSub: 'Pick your menu language and the language you want to learn',
    nativeLangLabel: 'Interface language',
    targetLangLabel: 'Language to learn',
    tapToChange: 'Tap to change',

    levelTitle: 'Choose Your Level',
    levelSub: 'Start where you feel comfortable — you can change anytime',
    levels: {
      A1: { sub: 'From scratch', hint: 'Essential everyday first words' },
      A2: { sub: 'Elementary', hint: 'Simple daily conversations' },
      B1: { sub: 'Intermediate', hint: 'Work, travel & real life' },
      B2: { sub: 'Upper-Int.', hint: 'Advanced topics & nuance' }
    },

    diffTitle: 'Choose Difficulty',
    diffSub: 'Relaxed one-word pace or full arcade rush',
    diffHint: 'You can change this later in Settings',
    difficulties: [
      { id: 'novice', name: 'Beginner', badge: '1 word', desc: 'One word at a time, super calm · 5 shields' },
      { id: 'learner', name: 'Learner', badge: '1–2 words', desc: 'Gentle pace, no rush · 4 shields' },
      { id: 'medium', name: 'Medium', badge: '2–3 words', desc: 'Balanced classic arcade · 4 shields' },
      { id: 'smart', name: 'Clever', badge: 'up to 5', desc: 'Brisk rhythm with speed-up · 3 shields' },
      { id: 'nerd', name: 'Pro Nerd', badge: 'up to 6', desc: 'Maximum Tetris-style rush · 3 shields' }
    ],

    topicTitle: 'Pick a Topic',
    topicSub: 'Which topic sounds fun for your first round?',
    wordsUnit: (n) => `${n} w.`,

    readyTitle: 'All Set!',
    readySub: 'Press the big green button to launch right into your first round',
    summaryNative: 'Interface',
    summaryTarget: 'Learning',
    summaryLevel: 'Level',
    summaryDiff: 'Difficulty',
    summaryTopic: 'Topic'
  },

  de: {
    stepOf: (cur, total) => `Schritt ${cur} von ${total}`,
    skipBtn: 'Überspringen',
    backBtn: 'Zurück',
    nextBtn: 'Weiter',
    startBtn: 'Spiel starten',
    openMenuLink: 'Oder zum vollständigen Menü',
    tagline: 'Einfacher Einstieg ins spielerische Sprachenlernen',

    langTitle: 'Sprachen wählen',
    langSub: 'Wähle zuerst deine Menüsprache und die Sprache, die du lernen möchtest',
    nativeLangLabel: 'Menüsprache',
    targetLangLabel: 'Lernsprache',
    tapToChange: 'Zum Ändern tippen',

    levelTitle: 'Niveau wählen',
    levelSub: 'Starte auf dem passenden Niveau — jederzeit änderbar',
    levels: {
      A1: { sub: 'Anfänger', hint: 'Die wichtigsten Grundwörter' },
      A2: { sub: 'Grundlagen', hint: 'Alltag und kurze Gespräche' },
      B1: { sub: 'Mittelstufe', hint: 'Beruf, Reisen und Alltag' },
      B2: { sub: 'Fortgeschr.', hint: 'Anspruchsvolle Themen' }
    },

    diffTitle: 'Schwierigkeit wählen',
    diffSub: 'Ganz entspannt oder rasantes Arcade-Tempo',
    diffHint: 'Kann später in den Einstellungen geändert werden',
    difficulties: [
      { id: 'novice', name: 'Neuling', badge: '1 Wort', desc: 'Immer nur ein Wort, sehr ruhig · 5 Schilde' },
      { id: 'learner', name: 'Lernender', badge: '1–2 Wörter', desc: 'Sanftes Tempo ohne Hektik · 4 Schilde' },
      { id: 'medium', name: 'Mittel', badge: '2–3 Wörter', desc: 'Ausgewogene Arcade-Runde · 4 Schilde' },
      { id: 'smart', name: 'Schlaukopf', badge: 'bis 5', desc: 'Flotter Rhythmus mit Steigerung · 3 Schilde' },
      { id: 'nerd', name: 'Profi-Nerd', badge: 'bis 6', desc: 'Maximales Tetris-Tempo · 3 Schilde' }
    ],

    topicTitle: 'Thema wählen',
    topicSub: 'Mit welchem Thema möchtest du starten?',
    wordsUnit: (n) => `${n} W.`,

    readyTitle: 'Alles bereit!',
    readySub: 'Drücke auf den großen grünen Knopf für deine erste Runde',
    summaryNative: 'Menüsprache',
    summaryTarget: 'Lernsprache',
    summaryLevel: 'Niveau',
    summaryDiff: 'Schwierigkeit',
    summaryTopic: 'Thema'
  },

  es: {
    stepOf: (cur, total) => `Paso ${cur} de ${total}`,
    skipBtn: 'Omitir',
    backBtn: 'Atrás',
    nextBtn: 'Siguiente',
    startBtn: 'Empezar a jugar',
    openMenuLink: 'O ir al menú completo',
    tagline: 'Un comienzo fácil para aprender idiomas jugando',

    langTitle: 'Elige los idiomas',
    langSub: 'Selecciona el idioma del menú y el idioma que quieres aprender',
    nativeLangLabel: 'Idioma de la interfaz',
    targetLangLabel: 'Idioma a aprender',
    tapToChange: 'Toca para cambiar',

    levelTitle: 'Elige tu nivel',
    levelSub: 'Empieza donde te sientas cómodo — puedes cambiar después',
    levels: {
      A1: { sub: 'Desde cero', hint: 'Palabras básicas esenciales' },
      A2: { sub: 'Básico', hint: 'Conversaciones cotidianas' },
      B1: { sub: 'Intermedio', hint: 'Trabajo, viajes y día a día' },
      B2: { sub: 'Avanzado', hint: 'Temas complejos y matices' }
    },

    diffTitle: 'Elige la dificultad',
    diffSub: 'Ritmo tranquilo palabra por palabra o máxima velocidad',
    diffHint: 'Puedes cambiarlo luego en Ajustes',
    difficulties: [
      { id: 'novice', name: 'Novato', badge: '1 palabra', desc: 'Solo una palabra a la vez · 5 escudos' },
      { id: 'learner', name: 'Aprendiz', badge: '1–2 palabras', desc: 'Ritmo suave sin prisa · 4 escudos' },
      { id: 'medium', name: 'Medio', badge: '2–3 palabras', desc: 'Arcade equilibrado · 4 escudos' },
      { id: 'smart', name: 'Listo', badge: 'hasta 5', desc: 'Ritmo rápido con aceleración · 3 escudos' },
      { id: 'nerd', name: 'Cerebrito', badge: 'hasta 6', desc: 'Velocidad máxima tipo Tetris · 3 escudos' }
    ],

    topicTitle: 'Elige un tema',
    topicSub: '¿Con qué tema quieres empezar?',
    wordsUnit: (n) => `${n} pal.`,

    readyTitle: '¡Todo listo!',
    readySub: 'Pulsa el botón verde para empezar tu primera partida',
    summaryNative: 'Interfaz',
    summaryTarget: 'Aprendiendo',
    summaryLevel: 'Nivel',
    summaryDiff: 'Dificultad',
    summaryTopic: 'Tema'
  },

  uk: {
    stepOf: (cur, total) => `Крок ${cur} із ${total}`,
    skipBtn: 'Пропустити',
    backBtn: 'Назад',
    nextBtn: 'Далі',
    startBtn: 'Почати гру',
    openMenuLink: 'Або перейти до повного меню',
    tagline: 'Простий старт у грі для вивчення мов',

    langTitle: 'Оберіть мови',
    langSub: 'Спочатку виберіть зручну мову меню та мову, яку хочете вивчати',
    nativeLangLabel: 'Мова інтерфейсу',
    targetLangLabel: 'Мова вивчення',
    tapToChange: 'Натисніть, щоб змінити',

    levelTitle: 'Оберіть рівень',
    levelSub: 'Почніть із комфортного рівня — його можна змінити пізніше',
    levels: {
      A1: { sub: 'З нуля', hint: 'Найпростіші базові слова' },
      A2: { sub: 'Базовий', hint: 'Спілкування на щодень' },
      B1: { sub: 'Середній', hint: 'Робота, навчання та життя' },
      B2: { sub: 'Просунутий', hint: 'Складні теми та нюанси' }
    },

    diffTitle: 'Оберіть складність',
    diffSub: 'Спокійний темп або справжній космічний драйв',
    diffHint: 'Можна змінити пізніше в налаштуваннях',
    difficulties: [
      { id: 'novice', name: 'Новачок', badge: '1 слово', desc: 'По одному слову, дуже спокійно · 5 щитів' },
      { id: 'learner', name: 'Учень', badge: '1–2 слова', desc: 'М’який темп без поспіху · 4 щити' },
      { id: 'medium', name: 'Середній', badge: '2–3 слова', desc: 'Збалансована аркада · 4 щити' },
      { id: 'smart', name: 'Розумник', badge: 'до 5 слів', desc: 'Швидкий ритм із прискоренням · 3 щити' },
      { id: 'nerd', name: 'Ботан', badge: 'до 6 слів', desc: 'Максимум швидкості як у Тетрісі · 3 щити' }
    ],

    topicTitle: 'Оберіть тему',
    topicSub: 'З якої теми почнемо перший раунд?',
    wordsUnit: (n) => `${n} сл.`,

    readyTitle: 'Усе готово!',
    readySub: 'Натисніть велику зелену кнопку — і відразу почнеться перший раунд',
    summaryNative: 'Мова інтерфейсу',
    summaryTarget: 'Вивчаємо',
    summaryLevel: 'Рівень',
    summaryDiff: 'Складність',
    summaryTopic: 'Тема'
  },

  tr: {
    stepOf: (cur, total) => `Adım ${cur} / ${total}`,
    skipBtn: 'Atla',
    backBtn: 'Geri',
    nextBtn: 'İleri',
    startBtn: 'Oyuna Başla',
    openMenuLink: 'Veya tam menüye geç',
    tagline: 'Oyunla dil öğrenmeye kolay bir başlangıç',

    langTitle: 'Dilleri Seç',
    langSub: 'Menü dilini ve öğrenmek istediğin dili seç',
    nativeLangLabel: 'Arayüz dili',
    targetLangLabel: 'Öğrenilecek dil',
    tapToChange: 'Değiştirmek için dokun',

    levelTitle: 'Seviyeni Seç',
    levelSub: 'Sana uygun seviyeyle başla — istediğin zaman değiştir',
    levels: {
      A1: { sub: 'Sıfırdan', hint: 'En temel günlük kelimeler' },
      A2: { sub: 'Temel', hint: 'Günlük basit konuşmalar' },
      B1: { sub: 'Orta', hint: 'İş, seyahat ve günlük yaşam' },
      B2: { sub: 'İleri', hint: 'Derin konular ve ifadeler' }
    },

    diffTitle: 'Zorluğu Seç',
    diffSub: 'Sakin tek kelime temposu veya tam arcade hızı',
    diffHint: 'Daha sonra Ayarlar’dan değiştirilebilir',
    difficulties: [
      { id: 'novice', name: 'Acemi', badge: '1 kelime', desc: 'Aynı anda tek kelime, çok sakin · 5 kalkan' },
      { id: 'learner', name: 'Öğrenci', badge: '1–2 kelime', desc: 'Acelesiz yumuşak tempo · 4 kalkan' },
      { id: 'medium', name: 'Orta', badge: '2–3 kelime', desc: 'Dengeli klasik arcade · 4 kalkan' },
      { id: 'smart', name: 'Zeki', badge: '5’e kadar', desc: 'Hızlanan canlı ritim · 3 kalkan' },
      { id: 'nerd', name: 'İnek', badge: '6’ya kadar', desc: 'Tetris gibi maksimum hız · 3 kalkan' }
    ],

    topicTitle: 'Bir Konu Seç',
    topicSub: 'İlk tur için hangi konuyla başlayalım?',
    wordsUnit: (n) => `${n} kel.`,

    readyTitle: 'Her Şey Hazır!',
    readySub: 'İlk turunu başlatmak için büyük yeşil düğmeye bas',
    summaryNative: 'Arayüz',
    summaryTarget: 'Öğrenilen',
    summaryLevel: 'Seviye',
    summaryDiff: 'Zorluk',
    summaryTopic: 'Konu'
  },

  he: {
    stepOf: (cur, total) => `שלב ${cur} מתוך ${total}`,
    skipBtn: 'דלג',
    backBtn: 'חזרה',
    nextBtn: 'הבא',
    startBtn: 'התחל לשחק',
    openMenuLink: 'או עבור לתפריט המלא',
    tagline: 'התחלה פשוטה ונוחה ללימוד שפות במשחק',

    langTitle: 'בחרו שפות',
    langSub: 'בחרו את שפת התפריט ואת השפה שתרצו ללמוד',
    nativeLangLabel: 'שפת הממשק',
    targetLangLabel: 'השפה הנלמדת',
    tapToChange: 'לחצו לשינוי',

    levelTitle: 'בחרו רמה',
    levelSub: 'התחילו מהרמה שנוחה לכם — תמיד אפשר לשנות',
    levels: {
      A1: { sub: 'מאפס', hint: 'המילים הבסיסיות והחשובות ביותר' },
      A2: { sub: 'בסיסי', hint: 'שיחות יומיומיות פשוטות' },
      B1: { sub: 'בינוני', hint: 'עבודה, טיולים וחיי יומיום' },
      B2: { sub: 'מתקדם', hint: 'נושאים מורכבים וניואנסים' }
    },

    diffTitle: 'בחרו רמת קושי',
    diffSub: 'קצב רגוע של מילה אחת או אקשן מהיר',
    diffHint: 'אפשר לשנות בכל עת בהגדרות',
    difficulties: [
      { id: 'novice', name: 'מתחיל', badge: 'מילה 1', desc: 'מילה אחת בכל פעם, רגוע מאוד · 5 מגנים' },
      { id: 'learner', name: 'לומד', badge: '1–2 מילים', desc: 'קצב עדין בלי לחץ · 4 מגנים' },
      { id: 'medium', name: 'בינוני', badge: '2–3 מילים', desc: 'ארקייד מאוזן · 4 מגנים' },
      { id: 'smart', name: 'חכם', badge: 'עד 5', desc: 'קצב מהיר עם האצה · 3 מגנים' },
      { id: 'nerd', name: 'גאון', badge: 'עד 6', desc: 'מהירות שיא כמו בטטריס · 3 מגנים' }
    ],

    topicTitle: 'בחרו נושא',
    topicSub: 'מאיזה נושא נתחיל את הסיבוב הראשון?',
    wordsUnit: (n) => `${n} מ׳`,

    readyTitle: 'הכול מוכן!',
    readySub: 'לחצו על הכפתור הירוק הגדול כדי להתחיל את הסיבוב הראשון',
    summaryNative: 'שפת הממשק',
    summaryTarget: 'לומדים',
    summaryLevel: 'רמה',
    summaryDiff: 'רמת קושי',
    summaryTopic: 'נושא'
  },

  ar: {
    stepOf: (cur, total) => `الخطوة ${cur} من ${total}`,
    skipBtn: 'تخطي',
    backBtn: 'رجوع',
    nextBtn: 'التالي',
    startBtn: 'ابدأ اللعب',
    openMenuLink: 'أو الانتقال إلى القائمة الكاملة',
    tagline: 'بداية سهلة ومريحة لتعلّم اللغات باللعب',

    langTitle: 'اختر اللغات',
    langSub: 'اختر أولاً لغة الواجهة واللغة التي تريد تعلّمها',
    nativeLangLabel: 'لغة الواجهة',
    targetLangLabel: 'اللغة التي تتعلّمها',
    tapToChange: 'اضغط للتغيير',

    levelTitle: 'اختر مستواك',
    levelSub: 'ابدأ بالمستوى المناسب لك — يمكنك التغيير لاحقاً',
    levels: {
      A1: { sub: 'من الصفر', hint: 'أبسط وأهم الكلمات اليومية' },
      A2: { sub: 'أساسي', hint: 'محادثات يومية بسيطة' },
      B1: { sub: 'متوسط', hint: 'العمل والسفر والحياة اليومية' },
      B2: { sub: 'متقدم', hint: 'مواضيع متقدمة وتفاصيل دقيقة' }
    },

    diffTitle: 'اختر مستوى الصعوبة',
    diffSub: 'إيقاع هادئ كلمة بكلمة أو سرعة حماسية',
    diffHint: 'يمكنك تغييره لاحقاً من الإعدادات',
    difficulties: [
      { id: 'novice', name: 'مبتدئ', badge: 'كلمة واحدة', desc: 'كلمة واحدة في كل مرة بهدوء · 5 دروع' },
      { id: 'learner', name: 'متعلّم', badge: '1–2 كلمة', desc: 'إيقاع لطيف دون استعجال · 4 دروع' },
      { id: 'medium', name: 'متوسط', badge: '2–3 كلمات', desc: 'أركيد متوازن وممتع · 4 دروع' },
      { id: 'smart', name: 'ذكي', badge: 'حتى 5', desc: 'إيقاع سريع مع تسارع تدريجي · 3 دروع' },
      { id: 'nerd', name: 'عبقري', badge: 'حتى 6', desc: 'أقصى سرعة مثل تتريس · 3 دروع' }
    ],

    topicTitle: 'اختر موضوعاً',
    topicSub: 'بأي موضوع نبدأ جولتك الأولى؟',
    wordsUnit: (n) => `${n} ك.`,

    readyTitle: 'كل شيء جاهز!',
    readySub: 'اضغط على الزر الأخضر الكبير لبدء جولتك الأولى فوراً',
    summaryNative: 'لغة الواجهة',
    summaryTarget: 'نتعلّم',
    summaryLevel: 'المستوى',
    summaryDiff: 'الصعوبة',
    summaryTopic: 'الموضوع'
  }
};

export function getOnboardingContent(lang = 'ru') {
  return ONBOARDING_CONTENT[lang] || ONBOARDING_CONTENT.en;
}

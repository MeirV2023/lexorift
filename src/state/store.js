// Центральное реактивное хранилище состояния игры и прогресса пилота (SRP / DIP)
// Изменения прогресса публикуются через EventBus, не связывая стор с конкретными UI-компонентами.

import { bus } from '../core/events.js';
import {
  AUTH_PROFILE_KEY,
  PINNED_STORAGE_KEY,
  FAV_DECKS_KEY,
  LEARNED_STORAGE_KEY,
  DAILY_PROGRESS_KEY,
  RECENT_DECKS_LS_KEY,
  getLocalIsoDateString,
  loadJsonStorage,
  saveJsonStorage,
  loadSavedSettings,
  saveSettingsPatch,
  detectBrowserNativeLanguage,
  detectDefaultTargetLanguage
} from '../core/storage.js';
import { ALL_LANG_CODES, TARGET_LANG_META } from '../config/constants.js';
import { WEAPONS } from '../config/weapons.js';
import { UI_TEXT } from '../i18n/index.js';
import { sound } from '../services/sound-engine.js';

const initialSave = loadSavedSettings();

// Восстановление выученных слов (для прокачки оружия)
const savedLearnedArr = loadJsonStorage(LEARNED_STORAGE_KEY, []);
export const learnedWordsSet = new Set(Array.isArray(savedLearnedArr) ? savedLearnedArr : []);

// Восстановление слов со звёздочкой ⭐ («Повторить ещё раз») и избранных колод
const savedPinnedObj = loadJsonStorage(PINNED_STORAGE_KEY, {});
export const pinnedWordsMap = new Map(Object.entries(savedPinnedObj || {}));
const savedFavDecksArr = loadJsonStorage(FAV_DECKS_KEY, []);
export const favoriteDeckIds = new Set(Array.isArray(savedFavDecksArr) ? savedFavDecksArr : []);

const rawRecentDecks = loadJsonStorage(RECENT_DECKS_LS_KEY, []);
const recentDeckActivity = Array.isArray(rawRecentDecks)
  ? rawRecentDecks
      .filter(x => x && typeof x.courseId === 'string' && x.courseId)
      .slice(0, 15)
  : [];

export function recordDeckActivity(courseId, action = 'open') {
  if (!courseId) return;
  const idx = recentDeckActivity.findIndex(x => x.courseId === courseId);
  const entry = {
    courseId,
    ts: Date.now(),
    action: action || 'open'
  };
  if (idx !== -1) {
    recentDeckActivity.splice(idx, 1);
  }
  recentDeckActivity.unshift(entry);
  if (recentDeckActivity.length > 15) {
    recentDeckActivity.length = 15;
  }
  saveJsonStorage(RECENT_DECKS_LS_KEY, recentDeckActivity);
}

export function getRecentDeckActivity() {
  return recentDeckActivity.slice();
}

// Ударная серия дней подряд (🔥 Streak) и счётчик выученных за сегодня слов
export const dailyProgress = (() => {
  const today = getLocalIsoDateString();
  const saved = loadJsonStorage(DAILY_PROGRESS_KEY, {
    lastActiveDate: '',
    streakDays: 1,
    bestStreakDays: 1,
    todayDate: today,
    todayWords: []
  });
  let streak = Math.max(1, Number(saved.streakDays) || 1);
  let bestStreak = Math.max(streak, Number(saved.bestStreakDays) || 1);
  const lastDate = String(saved.lastActiveDate || '');

  if (!lastDate) {
    streak = 1;
  } else if (lastDate !== today) {
    const dPrev = new Date(`${lastDate}T00:00:00`);
    const dNow = new Date(`${today}T00:00:00`);
    const diffDays = Math.round((dNow - dPrev) / 86400000);
    if (diffDays === 1) {
      streak += 1;
    } else if (diffDays > 1) {
      streak = 1;
    }
  }
  bestStreak = Math.max(bestStreak, streak);
  const todayWords = saved.todayDate === today && Array.isArray(saved.todayWords)
    ? saved.todayWords
    : [];

  const normalized = {
    lastActiveDate: today,
    streakDays: streak,
    bestStreakDays: bestStreak,
    todayDate: today,
    todayWords
  };
  saveJsonStorage(DAILY_PROGRESS_KEY, normalized);
  return normalized;
})();

export const todayLearnedSet = new Set(dailyProgress.todayWords || []);

export function recordTodayWord(wordKey) {
  const today = getLocalIsoDateString();
  if (dailyProgress.todayDate !== today) {
    dailyProgress.todayDate = today;
    dailyProgress.lastActiveDate = today;
    todayLearnedSet.clear();
  }
  if (!todayLearnedSet.has(wordKey)) {
    todayLearnedSet.add(wordKey);
    dailyProgress.todayWords = Array.from(todayLearnedSet);
    saveJsonStorage(DAILY_PROGRESS_KEY, dailyProgress);
  }
}

function determineInitialNativeLang() {
  if (initialSave.nativeLang && UI_TEXT[initialSave.nativeLang]) {
    return initialSave.nativeLang;
  }
  if (initialSave.translationLang === 'he') return 'he';
  if (initialSave.translationLang === 'ru') return 'ru';
  return detectBrowserNativeLanguage();
}

const initialNativeLang = determineInitialNativeLang();
let initialTargetLang = (initialSave.targetLang && TARGET_LANG_META[initialSave.targetLang])
  ? initialSave.targetLang
  : detectDefaultTargetLanguage();
if (initialTargetLang === initialNativeLang) {
  initialTargetLang = initialNativeLang === 'de' ? 'en' : 'de';
}

export const DAILY_GOAL_WORDS = 20;

function createEmptyAdminCoursesMap(rawCourses = null) {
  const map = {};
  for (const lg of ALL_LANG_CODES) {
    map[lg] = (rawCourses && Array.isArray(rawCourses[lg])) ? rawCourses[lg] : [];
  }
  return map;
}

export const state = {
  screenMode: 'title', // 'title' | 'play'
  running: false,
  paused: false,
  gameOver: false,
  overlayMode: 'pause', // 'intro' | 'complete' | 'gameover' | 'pause'
  activeQuiz: null,
  overlaySelfCheckMode: false,
  overlaySelfCheckRevealed: new Set(),
  overlaySelfCheckKnown: new Set(),

  // Два независимых языковых фильтра (8 языков в обе стороны)
  targetLang: initialTargetLang,
  nativeLang: initialNativeLang,
  nativeLangModes: [
    { id: 'ru', short: '🇷🇺 RU' },
    { id: 'en', short: '🇬🇧 EN' },
    { id: 'de', short: '🇩🇪 DE' },
    { id: 'es', short: '🇪🇸 ES' },
    { id: 'uk', short: '🇺🇦 UK' },
    { id: 'tr', short: '🇹🇷 TR' },
    { id: 'he', short: '🇮🇱 עברית' },
    { id: 'ar', short: '🇸🇦 العربية' }
  ],

  // Режим обучения в Академии ('type' | 'listen' | 'translate') и клавиатура ПК
  studyMode: (initialSave.studyMode === 'listen' || initialSave.studyMode === 'translate')
    ? initialSave.studyMode
    : 'type',
  desktopKbdOpen: Boolean(initialSave.desktopKbdOpen),
  lastSpotlightEntry: null,
  lastSpotlightIsHit: false,
  lastKilledPreview: null,
  lastPromoRect: null,

  // Трёхступенчатый выбор курса -> модуля -> урока + полноэкранная страница «Мои колоды» + Студия Супер-Админа
  userCourses: [],
  adminCatalog: (() => {
    try {
      const raw = localStorage.getItem('lexorift_admin_catalog_v1');
      const parsed = raw ? JSON.parse(raw) : null;
      if (parsed && typeof parsed === 'object') {
        return {
          version: 1,
          updatedAt: parsed.updatedAt || '',
          categories: Array.isArray(parsed.categories) ? parsed.categories : [],
          courses: createEmptyAdminCoursesMap(parsed.courses),
          courseOverrides: (parsed.courseOverrides && typeof parsed.courseOverrides === 'object')
            ? parsed.courseOverrides
            : {},
          deletedCourseIds: Array.isArray(parsed.deletedCourseIds) ? parsed.deletedCourseIds : []
        };
      }
    } catch (_) {}
    return {
      version: 1,
      updatedAt: '',
      categories: [],
      courses: createEmptyAdminCoursesMap(),
      courseOverrides: {},
      deletedCourseIds: []
    };
  })(),
  adminOrgLang: initialTargetLang,
  adminAiPreviewResult: null,
  adminTitleManuallyEdited: false,
  catalogSourceFilter: 'all', // 'all' | 'official' | 'user'
  decksOnlyFavorites: false,
  decksOnlyRecent: false,
  homeSubView: 'home', // 'home' | 'decks' | 'admin' | 'about' | 'auth' | 'blog' | 'survey'
  aboutActiveTab: 'story', // 'story' | 'guide' | 'fsrs' | 'roadmap' | 'legal' | 'contact'
  blogActiveCategory: 'all', // 'all' | 'gameplay' | 'audio' | 'learning'
  authUser: loadJsonStorage(AUTH_PROFILE_KEY, null),
  decksViewMode: 'grid', // 'grid' | 'list'
  decksCategoryFilter: 'all',
  decksLevelFilter: 'all',
  homeLevelFilter: 'all',
  decksSearchQuery: '',
  openedDeckId: '',
  openedDeckEditMode: false,
  openedDeckSubdeckFilter: 'all',
  openedDeckWordQuery: '',
  openedDeckWordsLimit: 120,
  decksOpenedFromPlay: false,
  ankiManualOverride: false,
  activeCourseId: initialSave.activeCourseId || '',
  activeModuleIndex: Number(initialSave.activeModuleIndex) || 0,
  activeLessonIndex: Number(initialSave.activeLessonIndex) || 0,
  completedLessonIds: new Set(Array.isArray(initialSave.completedLessonIds) ? initialSave.completedLessonIds : []),
  activeCustomRoundTitle: '',

  // Арсенал и прогресс прокачки за выученные слова
  weaponId: 'plasma',
  missileAlternateSide: 1,
  weaponBannerText: '',
  weaponBannerColor: '',
  weaponBannerTimer: 0,

  // Прохождение 5-шагового мастера быстрого старта при первом входе
  onboardingDone: Boolean(initialSave.onboardingDone),

  // 5 уровней сложности и тетрис-скорости (Новичок → Ботан) и режим ввода артикля
  typeWithArticle: Boolean(initialSave.typeWithArticle),
  speedPresetIndex: (() => {
    if (typeof initialSave.speedPresetIndex === 'number' && initialSave.speedPresetIndex >= 0 && initialSave.speedPresetIndex <= 4) {
      return Math.floor(initialSave.speedPresetIndex);
    }
    if (typeof initialSave.speedMult === 'number') {
      const mults = [0.35, 0.55, 0.80, 1.05, 1.35];
      let bestIdx = 0;
      let bestDist = Infinity;
      mults.forEach((m, i) => {
        const d = Math.abs(m - initialSave.speedMult);
        if (d < bestDist) {
          bestDist = d;
          bestIdx = i;
        }
      });
      return bestIdx;
    }
    return 0; // По умолчанию 🌱 Новичок (1 слово за раз — максимально комфортно)
  })(),
  speedPresets: [
    {
      id: 'novice',
      icon: '🌱',
      mult: 0.35,
      maxRamp: 0.0,
      minWords: 1,
      maxWordsMob: 1,
      maxWordsDesk: 1,
      spawnIntervalSec: 0.9,
      soloPauseSec: 0.85,
      secondWordMinY: 0,
      shields: 5,
      wordScale: 1.85,
      label: '🌱 0.35x'
    },
    {
      id: 'learner',
      icon: '🎓',
      mult: 0.55,
      maxRamp: 0.06,
      minWords: 1,
      maxWordsMob: 2,
      maxWordsDesk: 2,
      spawnIntervalSec: 5.4,
      soloPauseSec: 0.55,
      secondWordMinY: 0.42,
      shields: 4,
      wordScale: 1.32,
      label: '🎓 0.55x'
    },
    {
      id: 'medium',
      icon: '⭐',
      mult: 0.80,
      maxRamp: 0.12,
      minWords: 2,
      maxWordsMob: 3,
      maxWordsDesk: 3,
      spawnIntervalSec: 3.5,
      soloPauseSec: 0.45,
      secondWordMinY: 0,
      shields: 4,
      wordScale: 1.0,
      label: '⭐ 0.80x'
    },
    {
      id: 'smart',
      icon: '🏆',
      mult: 1.05,
      maxRamp: 0.18,
      minWords: 3,
      maxWordsMob: 4,
      maxWordsDesk: 5,
      spawnIntervalSec: 2.45,
      soloPauseSec: 0.35,
      secondWordMinY: 0,
      shields: 3,
      wordScale: 0.84,
      label: '🏆 1.05x'
    },
    {
      id: 'nerd',
      icon: '💎',
      mult: 1.35,
      maxRamp: 0.26,
      minWords: 4,
      maxWordsMob: 5,
      maxWordsDesk: 6,
      spawnIntervalSec: 1.8,
      soloPauseSec: 0.25,
      secondWordMinY: 0,
      shields: 3,
      wordScale: 0.72,
      label: '💎 1.35x'
    }
  ],

  // Очки и боевые показатели
  score: 0,
  highScore: Number(initialSave.highScore) || 0,
  combo: 1,
  maxCombo: 1,
  shotsFired: 0,
  shotsHit: 0,
  shields: 5,
  maxShields: 5,
  empCharges: 2,

  warpTimer: 0,
  demoWords: [],
  demoSpawnTimer: 0.35,
  demoFireTimer: 0.25,
  demoTargetId: null,

  wordQueue: [],
  currentRoundPool: [],
  totalWordsInLevel: 0,
  wordsDestroyedInLevel: 0,
  spawnTimer: 0,
  mistakeWordsMap: new Map(),
  killHistory: [],
  dictOnlyPinned: false,

  // Состояние диалога импорта Anki .apkg
  importTargetLang: initialTargetLang,
  parsedAnkiData: null,

  activeWords: [],
  lockedWordId: null,
  lastAbsorbedUmlautE: false,
  lastAbsorbedEszettS: false,

  lasers: [],
  missiles: [],
  repulsorWaves: [],
  gravityEquipCooldown: 0,
  particles: [],
  shockwaves: [],
  floatingTranslations: [],
  stars: [],
  nebulae: [],
  layoutWarningTimer: 0,

  ship: {
    x: 0,
    y: 0,
    targetY: 0,
    angle: -Math.PI / 2,
    targetAngle: -Math.PI / 2,
    recoil: 0
  }
};


export function isWeaponUnlocked(weaponObj) {
  return learnedWordsSet.size >= (weaponObj.unlockWords || 0);
}

if (
  initialSave.weaponId &&
  WEAPONS.some(w => w.id === initialSave.weaponId && isWeaponUnlocked(w))
) {
  state.weaponId = initialSave.weaponId;
} else {
  state.weaponId = 'plasma';
}

export function getNextLockedWeapon() {
  return WEAPONS.find(w => !isWeaponUnlocked(w)) || null;
}

export function makeWordKey(targetLang, entry) {
  return `${targetLang}::${String(entry.word || entry.raw || '').trim().toLowerCase()}`;
}

export function isEntryPinned(entry, targetLang = state.targetLang) {
  if (!entry) return false;
  return pinnedWordsMap.has(makeWordKey(targetLang, entry));
}

export function getPinnedEntriesForTargetLang(targetLang = state.targetLang) {
  const prefix = `${targetLang}::`;
  const list = [];
  for (const [k, val] of pinnedWordsMap.entries()) {
    if (k.startsWith(prefix) && val && val.word) {
      list.push(val);
    }
  }
  return list;
}


export function togglePinWord(entry, targetLang = state.targetLang) {
  if (!entry) return false;
  const key = makeWordKey(targetLang, entry);
  const nowPinned = !pinnedWordsMap.has(key);
  if (nowPinned) {
    pinnedWordsMap.set(key, entry);
  } else {
    pinnedWordsMap.delete(key);
  }
  saveJsonStorage(PINNED_STORAGE_KEY, Object.fromEntries(pinnedWordsMap.entries()));
  sound.playStarChime(nowPinned);

  const tr = t();
  state.weaponBannerText = nowPinned ? tr.pinAddedBanner(entry.word) : tr.pinRemovedBanner(entry.word);
  state.weaponBannerColor = '#fde047';
  state.weaponBannerTimer = 1.65;

  bus.emit('pins:changed', { entry, targetLang, nowPinned });
  return nowPinned;
}

export function recordWordLearned(entry, targetLang = state.targetLang) {
  if (!entry) return;
  const prevCount = learnedWordsSet.size;
  const key = makeWordKey(targetLang, entry);
  recordTodayWord(key);
  if (state.activeCourseId) {
    recordDeckActivity(state.activeCourseId, 'study');
  }

  if (learnedWordsSet.has(key)) {
    bus.emit('learned:updated', { entry, targetLang, newlyUnlocked: null, alreadyKnown: true });
    return;
  }

  learnedWordsSet.add(key);
  saveJsonStorage(LEARNED_STORAGE_KEY, Array.from(learnedWordsSet));
  const newCount = learnedWordsSet.size;

  const newlyUnlocked = WEAPONS.find(w => w.unlockWords > prevCount && w.unlockWords <= newCount) || null;
  if (newlyUnlocked) {
    sound.playUnlockFanfare();
    state.weaponBannerText = t().unlockedWeaponBanner(newlyUnlocked.icon, getWeaponName(newlyUnlocked));
    state.weaponBannerColor = '#fde047';
    state.weaponBannerTimer = 3.2;
  }

  bus.emit('learned:updated', { entry, targetLang, newlyUnlocked, alreadyKnown: false });
}

export function mergeLocalProgressFromCloud(cloudProgress) {
  if (!cloudProgress || typeof cloudProgress !== 'object') return false;
  let changed = false;

  if (Array.isArray(cloudProgress.learnedWords)) {
    const prevSize = learnedWordsSet.size;
    for (const key of cloudProgress.learnedWords) {
      if (typeof key === 'string' && key) learnedWordsSet.add(key);
    }
    if (learnedWordsSet.size !== prevSize) {
      saveJsonStorage(LEARNED_STORAGE_KEY, Array.from(learnedWordsSet));
      changed = true;
    }
  }

  if (cloudProgress.pinnedWords && typeof cloudProgress.pinnedWords === 'object') {
    let pinnedChanged = false;
    for (const [k, val] of Object.entries(cloudProgress.pinnedWords)) {
      if (k && val && !pinnedWordsMap.has(k)) {
        pinnedWordsMap.set(k, val);
        pinnedChanged = true;
      }
    }
    if (pinnedChanged) {
      saveJsonStorage(PINNED_STORAGE_KEY, Object.fromEntries(pinnedWordsMap.entries()));
      changed = true;
      bus.emit('pins:changed', { syncedFromCloud: true });
    }
  }

  if (cloudProgress.settings && typeof cloudProgress.settings === 'object') {
    const remoteHigh = Number(cloudProgress.settings.highScore) || 0;
    if (remoteHigh > state.highScore) {
      state.highScore = remoteHigh;
      changed = true;
    }
    if (Array.isArray(cloudProgress.settings.completedLessonIds)) {
      const prevLen = state.completedLessonIds.size;
      for (const lid of cloudProgress.settings.completedLessonIds) {
        if (typeof lid === 'string' && lid) state.completedLessonIds.add(lid);
      }
      if (state.completedLessonIds.size !== prevLen) changed = true;
    }
    if (changed) {
      saveSettingsPatch({
        highScore: state.highScore,
        completedLessonIds: Array.from(state.completedLessonIds)
      });
    }
  }

  if (cloudProgress.dailyProgress && typeof cloudProgress.dailyProgress === 'object') {
    const rBest = Number(cloudProgress.dailyProgress.bestStreakDays) || 0;
    if (rBest > dailyProgress.bestStreakDays) {
      dailyProgress.bestStreakDays = rBest;
      saveJsonStorage(DAILY_PROGRESS_KEY, dailyProgress);
      changed = true;
    }
  }

  if (changed) {
    bus.emit('learned:updated', { syncedFromCloud: true, alreadyKnown: false });
  }
  return changed;
}

export function toggleDeckFavorite(courseId) {
  if (!courseId) return false;
  const nowFav = !favoriteDeckIds.has(courseId);
  if (nowFav) {
    favoriteDeckIds.add(courseId);
  } else {
    favoriteDeckIds.delete(courseId);
  }
  saveJsonStorage(FAV_DECKS_KEY, Array.from(favoriteDeckIds));
  sound.init();
  sound.playStarChime(nowFav);
  bus.emit('favorites:changed', { courseId, nowFav });
  return nowFav;
}

export function isRtlUI() {
  return state.nativeLang === 'he' || state.nativeLang === 'ar';
}

export function isHebrewUI() {
  return isRtlUI();
}

export function isRtlTargetLang(lang = state.targetLang) {
  return lang === 'he' || lang === 'ar';
}

export function isRtlText(str) {
  return /[\u0590-\u05FF\u0600-\u06FF]/.test(String(str || ''));
}

export function t() {
  return UI_TEXT[state.nativeLang] || UI_TEXT.ru;
}

export function getLocalizedField(obj, fieldName = 'titles') {
  if (!obj) return '';
  const map = obj[fieldName];
  if (map && typeof map === 'object') {
    return map[state.nativeLang] || map.en || map.ru || map.de || map.he || '';
  }
  return '';
}

export function getCurrentWeapon() {
  return WEAPONS.find(w => w.id === state.weaponId) || WEAPONS[0];
}

export function getWeaponName(w) {
  return (w.names && (w.names[state.nativeLang] || w.names.en)) || w.id;
}

export function getWeaponDesc(w) {
  return (w.descs && (w.descs[state.nativeLang] || w.descs.en)) || '';
}

export function getWordTranslation(entry) {
  if (!entry) return '';
  if (entry.translations && typeof entry.translations === 'object') {
    return entry.translations[state.nativeLang] || entry.translations.en || entry.translations.ru || entry.translations.de || entry.translations.he || '';
  }
  if (state.nativeLang === 'he') return entry.he || entry.ru || '';
  return entry.ru || entry.he || '';
}

export function isRtlTranslation(entry) {
  const txt = getWordTranslation(entry);
  return isRtlUI() || isRtlText(txt);
}

function pickSlavicNoun(count, one, few, many) {
  const mod100 = count % 100;
  const mod10 = count % 10;
  if (mod100 >= 11 && mod100 <= 14) return many;
  if (mod10 === 1) return one;
  if (mod10 >= 2 && mod10 <= 4) return few;
  return many;
}

export function formatDeckWordsCountFull(n) {
  const count = Math.max(0, Number(n) || 0);
  switch (state.nativeLang) {
    case 'ru':
      return `${count.toLocaleString('ru-RU')} ${pickSlavicNoun(count, 'слово', 'слова', 'слов')}`;
    case 'uk':
      return `${count.toLocaleString('uk-UA')} ${pickSlavicNoun(count, 'слово', 'слова', 'слів')}`;
    case 'de':
      return `${count.toLocaleString('de-DE')} ${count === 1 ? 'Wort' : 'Wörter'}`;
    case 'es':
      return `${count.toLocaleString('es-ES')} ${count === 1 ? 'palabra' : 'palabras'}`;
    case 'tr':
      return `${count.toLocaleString('tr-TR')} kelime`;
    case 'he':
      return `${count.toLocaleString('he-IL')} מילים`;
    case 'ar':
      return `${count.toLocaleString('en-US')} ${count === 1 ? 'كلمة' : (count <= 10 ? 'كلمات' : 'كلمة')}`;
    default:
      return `${count.toLocaleString('en-US')} ${count === 1 ? 'word' : 'words'}`;
  }
}

export function formatDeckLessonsCountFull(n) {
  const count = Math.max(0, Number(n) || 0);
  switch (state.nativeLang) {
    case 'ru':
      return `${count.toLocaleString('ru-RU')} ${pickSlavicNoun(count, 'урок', 'урока', 'уроков')}`;
    case 'uk':
      return `${count.toLocaleString('uk-UA')} ${pickSlavicNoun(count, 'урок', 'уроки', 'уроків')}`;
    case 'de':
      return `${count.toLocaleString('de-DE')} ${count === 1 ? 'Lektion' : 'Lektionen'}`;
    case 'es':
      return `${count.toLocaleString('es-ES')} ${count === 1 ? 'lección' : 'lecciones'}`;
    case 'tr':
      return `${count.toLocaleString('tr-TR')} ders`;
    case 'he':
      return `${count.toLocaleString('he-IL')} שלבים`;
    case 'ar':
      return `${count.toLocaleString('en-US')} ${count === 1 ? 'درس' : (count <= 10 ? 'دروس' : 'درسًا')}`;
    default:
      return `${count.toLocaleString('en-US')} ${count === 1 ? 'lesson' : 'lessons'}`;
  }
}

export function getActiveDifficultyPreset() {
  return state.speedPresets[state.speedPresetIndex] || state.speedPresets[0];
}

export function getDifficultyDisplayLabel(presetOrIndex = state.speedPresetIndex) {
  const idx = typeof presetOrIndex === 'number'
    ? presetOrIndex
    : state.speedPresets.indexOf(presetOrIndex);
  const safeIdx = (idx >= 0 && idx < state.speedPresets.length) ? idx : 0;
  const preset = state.speedPresets[safeIdx];
  const tr = t();
  const localName = tr && Array.isArray(tr.difficultyNames) && tr.difficultyNames[safeIdx];
  if (localName) {
    return `${preset.icon} ${localName}`;
  }
  return preset.label;
}

// Синхронизируем стартовое число щитов с выбранной сложностью
const _initDiffPreset = getActiveDifficultyPreset();
state.maxShields = _initDiffPreset.shields || 4;
state.shields = state.maxShields;

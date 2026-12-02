// Адаптер локального хранилища (localStorage) и авто-определение локали браузера (SRP)

// --- Сохранение прогресса, выученных слов и слов со звёздочкой (localStorage) ---
export const STORAGE_KEY = 'lexorift_save_v1';
export const PINNED_STORAGE_KEY = 'lexorift_pinned_words_v1';
export const FAV_DECKS_KEY = 'lexorift_fav_decks_v1';
export const LEARNED_STORAGE_KEY = 'lexorift_learned_words_v1';
export const DAILY_PROGRESS_KEY = 'lexorift_daily_progress_v1';
export const FSRS_STORAGE_KEY = 'lexorift_fsrs_cards_v1';
export const COOKIE_CONSENT_KEY = 'lexorift_cookie_consent_v1';
export const AUTH_PROFILE_KEY = 'lexorift_auth_profile_v1';
export const ATTRIBUTION_STORAGE_KEY = 'lexorift_attribution_v1';
export const AUTH_NUDGE_STORAGE_KEY = 'lexorift_auth_nudge_v1';
export const KEY_STORAGE_NAME = 'lexorift_gemini_api_key';

export function getLocalIsoDateString(dateObj = new Date()) {
  const y = dateObj.getFullYear();
  const m = String(dateObj.getMonth() + 1).padStart(2, '0');
  const d = String(dateObj.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

export function loadJsonStorage(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch (_) {
    return fallback;
  }
}

export function saveJsonStorage(key, val) {
  try {
    localStorage.setItem(key, JSON.stringify(val));
  } catch (_) {}
}

export function loadSavedSettings() {
  return loadJsonStorage(STORAGE_KEY, {});
}

export function saveSettingsPatch(patch) {
  const prev = loadSavedSettings();
  saveJsonStorage(STORAGE_KEY, { ...prev, ...patch });
}

// Авто-определение языка интерфейса и перевода по navigator.language при первом входе!
export function detectBrowserNativeLanguage() {
  const candidates = Array.isArray(navigator.languages) && navigator.languages.length > 0
    ? navigator.languages
    : [navigator.language || 'en'];
  for (const rawTag of candidates) {
    const tag = String(rawTag || '').toLowerCase();
    if (/^uk/.test(tag)) return 'uk';
    if (/^(ru|be|kk)/.test(tag)) return 'ru';
    if (/^tr/.test(tag)) return 'tr';
    if (/^ar/.test(tag)) return 'ar';
    if (/^(he|iw)/.test(tag)) return 'he';
    if (/^de/.test(tag)) return 'de';
    if (/^es/.test(tag)) return 'es';
    if (/^en/.test(tag)) return 'en';
  }
  const primary = String(candidates[0] || '').toLowerCase();
  if (/^uk/.test(primary)) return 'uk';
  if (/^(ru|be|kk)/.test(primary)) return 'ru';
  if (/^tr/.test(primary)) return 'tr';
  if (/^ar/.test(primary)) return 'ar';
  if (/^(he|iw)/.test(primary)) return 'he';
  if (/^de/.test(primary)) return 'de';
  if (/^es/.test(primary)) return 'es';
  return 'en';
}

export function detectDefaultTargetLanguage() {
  const primary = String(navigator.language || '').toLowerCase();
  // Если браузер немецкий — по умолчанию предложим учить английский, иначе немецкий (с 1-клик переключателем над кнопкой старта)
  if (primary.startsWith('de')) return 'en';
  return 'de';
}

export const ADMIN_CATALOG_LS_KEY = 'lexorift_admin_catalog_v1';
export const ADMIN_GH_TOKEN_LS_KEY = 'lexorift_admin_gh_token';
export const ADMIN_PASSWORD_LS_KEY = 'lexorift_admin_password';
export const ADMIN_UNLOCKED_LS_KEY = 'lexorift_admin_unlocked_v1';
export const RECENT_DECKS_LS_KEY = 'lexorift_recent_decks_v1';

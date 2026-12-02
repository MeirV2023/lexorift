// 5-шаговый игровой мастер быстрого старта LEXORIFT для новичков и пользователей 60+ (SRP)
import { actions } from '../core/events.js';
import { saveSettingsPatch } from '../core/storage.js';
import { escapeHtml } from '../core/utils.js';
import { ALL_LANG_CODES, TARGET_LANG_META } from '../config/constants.js';
import { ONBOARDING_LEVEL_META, getOnboardingContent } from '../data/onboarding-content.js';
import { trackFunnelEvent } from '../services/analytics-service.js';
import { sound } from '../services/sound-engine.js';
import {
  getLocalizedField,
  isRtlUI,
  learnedWordsSet,
  state
} from '../state/store.js';
import {
  courseMatchesLevelFilter,
  getAllWordsInCourse,
  getCoursesForTargetLang
} from '../domain/catalog-service.js';
import { applySpeedPresetByIndex } from '../engine/gameplay.js';
import { resizeCanvas } from '../engine/arena-physics.js';
import { seedTitleDemoWords } from '../engine/promo-autopilot.js';
import { getLangFlagSvg } from './hud-widgets.js';
import { onboardingOverlay } from './dom.js';

const TOTAL_STEPS = 5;

const NATIVE_ORDER = ['ru', 'en', 'de', 'es', 'uk', 'tr', 'he', 'ar'];

const NATIVE_ENDONYMS = {
  ru: 'Русский',
  en: 'English',
  de: 'Deutsch',
  es: 'Español',
  uk: 'Українська',
  tr: 'Türkçe',
  he: 'עברית',
  ar: 'العربية'
};

const LEVEL_ICONS = {
  A1: '🌱',
  A2: '📘',
  B1: '🧭',
  B2: '🚀'
};

const CHECK_SVG = `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.2 8.4l3.1 3.1 6.5-6.6"/></svg>`;
const CHEVRON_SVG = `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg>`;

const CHAT_BUBBLES_SVG = `
  <svg class="onb-hero-art-svg onb-art-chat" viewBox="0 0 160 88" fill="none" aria-hidden="true">
    <defs>
      <linearGradient id="onbBub1" x1="18" y1="12" x2="92" y2="66" gradientUnits="userSpaceOnUse">
        <stop stop-color="#38bdf8"/>
        <stop offset="1" stop-color="#2563eb"/>
      </linearGradient>
      <linearGradient id="onbBub2" x1="76" y1="26" x2="144" y2="76" gradientUnits="userSpaceOnUse">
        <stop stop-color="#34d399"/>
        <stop offset="1" stop-color="#059669"/>
      </linearGradient>
    </defs>
    <ellipse cx="80" cy="80" rx="64" ry="8" fill="#38bdf8" fill-opacity="0.16"/>
    <path d="M24 22c0-7.7 6.3-14 14-14h42c7.7 0 14 6.3 14 14v20c0 7.7-6.3 14-14 14H50l-16 11v-11h-2c-4.4 0-8-3.6-8-8V22Z" fill="url(#onbBub1)"/>
    <circle cx="46" cy="32" r="3.6" fill="#e0f2fe"/>
    <circle cx="59" cy="32" r="3.6" fill="#e0f2fe"/>
    <circle cx="72" cy="32" r="3.6" fill="#e0f2fe"/>
    <path d="M74 40c0-6.6 5.4-12 12-12h36c6.6 0 12 5.4 12 12v16c0 6.6-5.4 12-12 12h-4v9l-14-9H86c-6.6 0-12-5.4-12-12V40Z" fill="url(#onbBub2)" stroke="#061428" stroke-width="2.5"/>
    <path d="M90 46h28M90 54h19" stroke="#ecfdf5" stroke-width="3.2" stroke-linecap="round"/>
  </svg>
`;

const ROCKET_ART_SVG = `
  <svg class="onb-hero-art-svg onb-art-rocket" viewBox="0 0 150 76" fill="none" aria-hidden="true">
    <defs>
      <linearGradient id="onbRocketBody" x1="48" y1="16" x2="112" y2="54" gradientUnits="userSpaceOnUse">
        <stop stop-color="#f8fafc"/>
        <stop offset="1" stop-color="#93c5fd"/>
      </linearGradient>
      <linearGradient id="onbRocketFlame" x1="20" y1="54" x2="54" y2="42" gradientUnits="userSpaceOnUse">
        <stop stop-color="#f97316"/>
        <stop offset="0.55" stop-color="#facc15"/>
        <stop offset="1" stop-color="#38bdf8"/>
      </linearGradient>
    </defs>
    <ellipse cx="78" cy="68" rx="56" ry="7" fill="#38bdf8" fill-opacity="0.16"/>
    <path d="M22 52c10-9 22-11 32-9l-6 14c-9 2-19 1-26-5Z" fill="url(#onbRocketFlame)"/>
    <path d="M52 46c11-16 32-28 60-30-6 23-20 40-41 47L52 46Z" fill="url(#onbRocketBody)" stroke="#bae6fd" stroke-width="1.6"/>
    <path d="M54 34l-14 4 10 10" fill="#6366f1"/>
    <path d="M74 58l-3 13-11-10" fill="#6366f1"/>
    <circle cx="84" cy="36" r="8" fill="#0f172a" stroke="#38bdf8" stroke-width="2.4"/>
    <circle cx="86" cy="34" r="2.6" fill="#7dd3fc"/>
  </svg>
`;

const MASCOT_ROBOT_SVG = `
  <svg class="onb-mascot-svg" viewBox="0 0 132 118" fill="none" aria-hidden="true">
    <defs>
      <radialGradient id="onbAura" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.45"/>
        <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="onbHelm" x1="34" y1="16" x2="98" y2="86" gradientUnits="userSpaceOnUse">
        <stop stop-color="#f8fafc"/>
        <stop offset="1" stop-color="#cbd5e1"/>
      </linearGradient>
      <linearGradient id="onbVisor" x1="40" y1="36" x2="92" y2="66" gradientUnits="userSpaceOnUse">
        <stop stop-color="#0f172a"/>
        <stop offset="1" stop-color="#1e293b"/>
      </linearGradient>
    </defs>
    <circle cx="66" cy="58" r="52" fill="url(#onbAura)"/>
    <path d="M66 10v10" stroke="#7dd3fc" stroke-width="3" stroke-linecap="round"/>
    <circle cx="66" cy="9" r="4.5" fill="#34d399"/>
    <rect x="26" y="42" width="10" height="22" rx="5" fill="#fbbf24"/>
    <rect x="96" y="42" width="10" height="22" rx="5" fill="#fbbf24"/>
    <rect x="33" y="21" width="66" height="58" rx="28" fill="url(#onbHelm)" stroke="#7dd3fc" stroke-width="2"/>
    <rect x="41" y="34" width="50" height="32" rx="14" fill="url(#onbVisor)" stroke="#38bdf8" stroke-width="1.8"/>
    <path d="M51 48c2.2-3.2 6.8-3.2 9 0" stroke="#34d399" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M72 48c2.2-3.2 6.8-3.2 9 0" stroke="#34d399" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M59 57c3.6 3.2 10.4 3.2 14 0" stroke="#38bdf8" stroke-width="2.6" stroke-linecap="round"/>
    <rect x="44" y="82" width="44" height="22" rx="11" fill="#1e3a8a" stroke="#60a5fa" stroke-width="2"/>
    <circle cx="66" cy="93" r="4.5" fill="#34d399"/>
    <path d="M26 76c-4-4-2-11 3-12 3 0 5 2 6 5l4 10-8 4-5-7Z" fill="#f8fafc" stroke="#93c5fd" stroke-width="1.6"/>
    <circle cx="24" cy="26" r="2.2" fill="#facc15"/>
    <circle cx="109" cy="24" r="2.6" fill="#34d399"/>
    <path d="M18 39l6 3M114 39l-6 3" stroke="#facc15" stroke-width="2.4" stroke-linecap="round"/>
  </svg>
`;

const _draft = {
  step: 1,
  nativeLang: 'ru',
  targetLang: 'de',
  openPicker: '',
  level: 'A1',
  difficultyIndex: 0,
  courseId: '',
  openedFromSettings: false
};

let _eventsBound = false;

function getLevelCourses(targetLang, level) {
  const all = getCoursesForTargetLang(targetLang).filter(c => !c.isUserCustom);
  const byLevel = all.filter(c => courseMatchesLevelFilter(c, level));
  return byLevel.length > 0 ? byLevel : all;
}

function ensureValidDraftCourse() {
  const list = getLevelCourses(_draft.targetLang, _draft.level);
  if (list.length === 0) {
    _draft.courseId = '';
    return list;
  }
  const exists = list.some(c => c.id === _draft.courseId);
  if (!exists) {
    _draft.courseId = list[0].id;
  }
  return list;
}

export function shouldShowFirstTimeOnboarding() {
  try {
    const params = new URLSearchParams(window.location.search || '');
    if (params.get('onboarding') === '1' || params.get('welcome') === '1') {
      return true;
    }
  } catch (_) {}

  if (state.onboardingDone) return false;
  if (learnedWordsSet.size > 0) return false;
  if (state.completedLessonIds && state.completedLessonIds.size > 0) return false;
  if (state.highScore > 0) return false;
  if (state.authUser) return false;
  return true;
}

function initDraftFromState(options = {}) {
  const fromSettings = Boolean(options.fromSettings);
  _draft.openedFromSettings = fromSettings;
  _draft.step = Math.max(1, Math.min(TOTAL_STEPS, Number(options.initialStep) || 1));
  _draft.openPicker = '';
  _draft.nativeLang = state.nativeLang || 'ru';
  _draft.targetLang = state.targetLang || (_draft.nativeLang === 'de' ? 'en' : 'de');
  if (_draft.targetLang === _draft.nativeLang) {
    _draft.targetLang = _draft.nativeLang === 'de' ? 'en' : 'de';
  }

  if (fromSettings) {
    const validLvl = ['A1', 'A2', 'B1', 'B2'].includes(state.homeLevelFilter) ? state.homeLevelFilter : 'A1';
    _draft.level = validLvl;
    _draft.difficultyIndex = state.speedPresetIndex;
    _draft.courseId = state.activeCourseId || '';
  } else {
    _draft.level = 'A1';
    _draft.difficultyIndex = 0; // По умолчанию 🌱 Новичок (строго 1 слово за раз!)
    _draft.courseId = '';
  }
  ensureValidDraftCourse();
}

export function openOnboardingWizard(options = {}) {
  if (!onboardingOverlay) return;
  initDraftFromState(options);
  document.body.classList.add('onboarding-active');
  onboardingOverlay.classList.remove('hidden');
  renderOnboardingWizard();
  resizeCanvas();
}

export function closeOnboardingWizard({ markDone = true, launchGame = false, applyChoices = false } = {}) {
  if (applyChoices || launchGame) {
    commitDraftToState(markDone);
  } else if (markDone) {
    state.onboardingDone = true;
    saveSettingsPatch({ onboardingDone: true });
  }

  trackFunnelEvent(
    launchGame ? 'lexorift_onboarding_complete' : 'lexorift_onboarding_skip',
    {
      native_lang: _draft.nativeLang || state.nativeLang,
      target_lang: _draft.targetLang || state.targetLang,
      level: _draft.level || state.homeLevelFilter,
      step_reached: _draft.step || 1,
      launched_game: Boolean(launchGame)
    }
  );

  document.body.classList.remove('onboarding-active');
  if (onboardingOverlay) {
    onboardingOverlay.classList.add('hidden');
  }

  if (launchGame) {
    actions.launchFromTitleScreen();
  } else {
    actions.applyStaticUILocalization();
    resizeCanvas();
    requestAnimationFrame(() => {
      resizeCanvas();
      seedTitleDemoWords();
    });
  }
}

function commitDraftToState(markDone = true) {
  if (_draft.nativeLang !== state.nativeLang) {
    actions.setNativeLanguage(_draft.nativeLang);
  }
  if (_draft.targetLang !== state.targetLang) {
    actions.setTargetLanguage(_draft.targetLang);
  }

  state.homeLevelFilter = _draft.level;
  applySpeedPresetByIndex(_draft.difficultyIndex);

  if (_draft.difficultyIndex <= 1 && !_draft.openedFromSettings) {
    state.typeWithArticle = false;
    saveSettingsPatch({ typeWithArticle: false });
  }

  const list = ensureValidDraftCourse();
  const chosenCourse = list.find(c => c.id === _draft.courseId) || list[0];
  if (chosenCourse) {
    actions.selectCourseLesson(chosenCourse.id, 0, 0, false);
  }

  if (markDone) {
    state.onboardingDone = true;
    saveSettingsPatch({ onboardingDone: true });
  }
}

function renderProgressNodes(step) {
  let html = '';
  for (let i = 1; i <= TOTAL_STEPS; i++) {
    const cls = i < step ? 'is-done' : (i === step ? 'is-current' : '');
    html += `<span class="onb-dot ${cls}" aria-hidden="true"></span>`;
    if (i < TOTAL_STEPS) {
      html += `<span class="onb-dot-line ${i < step ? 'is-done' : ''}" aria-hidden="true"></span>`;
    }
  }
  return html;
}

function renderStep1Languages(copy) {
  const nativeName = NATIVE_ENDONYMS[_draft.nativeLang] || _draft.nativeLang.toUpperCase();
  const targetMeta = TARGET_LANG_META[_draft.targetLang] || TARGET_LANG_META.de;
  const targetName = (targetMeta.names && (targetMeta.names[_draft.nativeLang] || targetMeta.names.en)) || _draft.targetLang.toUpperCase();

  const nativeOpen = _draft.openPicker === 'native';
  const targetOpen = _draft.openPicker === 'target';

  const nativeGridHtml = NATIVE_ORDER.map(code => {
    const active = code === _draft.nativeLang;
    const itemDir = (code === 'he' || code === 'ar') ? 'rtl' : 'ltr';
    return `
      <button type="button" class="onb-lang-opt ${active ? 'active' : ''}" data-onb-native="${code}">
        <span class="onb-opt-flag">${getLangFlagSvg(code)}</span>
        <span class="onb-opt-name" dir="${itemDir}">${escapeHtml(NATIVE_ENDONYMS[code] || code.toUpperCase())}</span>
        ${active ? `<span class="onb-opt-check">${CHECK_SVG}</span>` : ''}
      </button>
    `;
  }).join('');

  const targetGridHtml = ALL_LANG_CODES.map(code => {
    const active = code === _draft.targetLang;
    const meta = TARGET_LANG_META[code];
    const label = (meta && (meta.names[_draft.nativeLang] || meta.names.en)) || code.toUpperCase();
    return `
      <button type="button" class="onb-lang-opt ${active ? 'active' : ''}" data-onb-target="${code}">
        <span class="onb-opt-flag">${getLangFlagSvg(code)}</span>
        <span class="onb-opt-name">${escapeHtml(label)}</span>
        ${active ? `<span class="onb-opt-check">${CHECK_SVG}</span>` : ''}
      </button>
    `;
  }).join('');

  return `
    <div class="onb-step-body is-step-anim">
      <h1 class="onb-title">${escapeHtml(copy.langTitle)}</h1>
      <p class="onb-subtitle">${escapeHtml(copy.langSub)}</p>

      <div class="onb-lang-cards">
        <div class="onb-lang-field ${nativeOpen ? 'is-open' : ''}">
          <button type="button" class="onb-lang-trigger" data-onb-toggle-picker="native" aria-expanded="${nativeOpen ? 'true' : 'false'}">
            <span class="onb-lang-flag-lg">${getLangFlagSvg(_draft.nativeLang)}</span>
            <span class="onb-lang-trigger-meta">
              <span class="onb-lang-trigger-cap">${escapeHtml(copy.nativeLangLabel)}</span>
              <span class="onb-lang-trigger-val">${escapeHtml(nativeName)}</span>
            </span>
            <span class="onb-lang-trigger-chev">${CHEVRON_SVG}</span>
          </button>
          ${nativeOpen ? `<div class="onb-lang-grid">${nativeGridHtml}</div>` : ''}
        </div>

        <div class="onb-lang-field ${targetOpen ? 'is-open' : ''}">
          <button type="button" class="onb-lang-trigger" data-onb-toggle-picker="target" aria-expanded="${targetOpen ? 'true' : 'false'}">
            <span class="onb-lang-flag-lg">${getLangFlagSvg(_draft.targetLang)}</span>
            <span class="onb-lang-trigger-meta">
              <span class="onb-lang-trigger-cap">${escapeHtml(copy.targetLangLabel)}</span>
              <span class="onb-lang-trigger-val">${escapeHtml(targetName)}</span>
            </span>
            <span class="onb-lang-trigger-chev">${CHEVRON_SVG}</span>
          </button>
          ${targetOpen ? `<div class="onb-lang-grid">${targetGridHtml}</div>` : ''}
        </div>
      </div>

      ${(!nativeOpen && !targetOpen) ? `<div class="onb-art-stage">${CHAT_BUBBLES_SVG}</div>` : ''}
    </div>
  `;
}

function renderStep2Level(copy) {
  const tilesHtml = ONBOARDING_LEVEL_META.map(lvl => {
    const active = _draft.level === lvl.id;
    const info = (copy.levels && copy.levels[lvl.id]) || { sub: lvl.id, hint: '' };
    return `
      <button type="button" class="onb-level-tile tone-${lvl.accent} ${active ? 'active' : ''}" data-onb-level="${lvl.id}" aria-pressed="${active ? 'true' : 'false'}">
        ${active ? `<span class="onb-check-badge" aria-hidden="true">${CHECK_SVG}</span>` : ''}
        <span class="onb-level-code">${escapeHtml(lvl.code)}</span>
        <span class="onb-level-sub">${escapeHtml(info.sub)}</span>
        <span class="onb-level-hint">${escapeHtml(info.hint)}</span>
      </button>
    `;
  }).join('');

  return `
    <div class="onb-step-body is-step-anim">
      <h1 class="onb-title">${escapeHtml(copy.levelTitle)}</h1>
      <p class="onb-subtitle">${escapeHtml(copy.levelSub)}</p>

      <div class="onb-level-grid">${tilesHtml}</div>

      <div class="onb-art-stage">${ROCKET_ART_SVG}</div>
    </div>
  `;
}

function renderStep3Difficulty(copy) {
  const rowsHtml = state.speedPresets.map((preset, idx) => {
    const active = _draft.difficultyIndex === idx;
    const dCopy = (copy.difficulties && copy.difficulties[idx]) || {
      name: preset.id,
      badge: `${preset.maxWordsDesk}`,
      desc: ''
    };
    return `
      <button type="button" class="onb-diff-row ${active ? 'active' : ''}" data-onb-diff="${idx}" aria-pressed="${active ? 'true' : 'false'}">
        <span class="onb-diff-icon" aria-hidden="true">${preset.icon}</span>
        <span class="onb-diff-meta">
          <span class="onb-diff-name-line">
            <span class="onb-diff-name">${escapeHtml(dCopy.name)}</span>
            <span class="onb-diff-badge">${escapeHtml(dCopy.badge)}</span>
          </span>
          <span class="onb-diff-desc">${escapeHtml(dCopy.desc)}</span>
        </span>
        <span class="onb-diff-radio ${active ? 'active' : ''}" aria-hidden="true">
          ${active ? CHECK_SVG : ''}
        </span>
      </button>
    `;
  }).join('');

  return `
    <div class="onb-step-body is-step-anim">
      <h1 class="onb-title">${escapeHtml(copy.diffTitle)}</h1>
      <p class="onb-subtitle">${escapeHtml(copy.diffSub)}</p>

      <div class="onb-diff-list">${rowsHtml}</div>
      <div class="onb-footnote">
        <span class="onb-footnote-i" aria-hidden="true">i</span>
        <span>${escapeHtml(copy.diffHint)}</span>
      </div>
    </div>
  `;
}

function renderStep4Topic(copy) {
  const courses = ensureValidDraftCourse();
  const tilesHtml = courses.map(course => {
    const active = course.id === _draft.courseId;
    const title = getLocalizedField(course, 'titles');
    const wordsCount = getAllWordsInCourse(course).length;
    return `
      <button type="button" class="onb-topic-tile ${active ? 'active' : ''}" data-onb-course="${escapeHtml(course.id)}" aria-pressed="${active ? 'true' : 'false'}">
        ${active ? `<span class="onb-check-badge" aria-hidden="true">${CHECK_SVG}</span>` : ''}
        <span class="onb-topic-icon" aria-hidden="true">${escapeHtml(course.icon || '📚')}</span>
        <span class="onb-topic-name">${escapeHtml(title)}</span>
        <span class="onb-topic-count">${escapeHtml(copy.wordsUnit(wordsCount))}</span>
      </button>
    `;
  }).join('');

  return `
    <div class="onb-step-body is-step-anim">
      <h1 class="onb-title">${escapeHtml(copy.topicTitle)}</h1>
      <p class="onb-subtitle">${escapeHtml(copy.topicSub)}</p>

      <div class="onb-topic-grid">${tilesHtml}</div>
    </div>
  `;
}

function renderStep5Ready(copy) {
  const nativeName = NATIVE_ENDONYMS[_draft.nativeLang] || _draft.nativeLang.toUpperCase();
  const targetMeta = TARGET_LANG_META[_draft.targetLang] || TARGET_LANG_META.de;
  const targetName = (targetMeta.names && (targetMeta.names[_draft.nativeLang] || targetMeta.names.en)) || _draft.targetLang.toUpperCase();
  const lvlInfo = (copy.levels && copy.levels[_draft.level]) || { sub: '' };
  const preset = state.speedPresets[_draft.difficultyIndex] || state.speedPresets[0];
  const dCopy = (copy.difficulties && copy.difficulties[_draft.difficultyIndex]) || { name: preset.id, badge: '' };
  const courses = ensureValidDraftCourse();
  const course = courses.find(c => c.id === _draft.courseId) || courses[0];
  const topicTitle = course ? getLocalizedField(course, 'titles') : '—';
  const topicIcon = (course && course.icon) || '📚';

  return `
    <div class="onb-step-body is-step-anim is-ready-step">
      <div class="onb-mascot-wrap">${MASCOT_ROBOT_SVG}</div>
      <h1 class="onb-title onb-ready-title">${escapeHtml(copy.readyTitle)}</h1>
      <p class="onb-subtitle onb-ready-sub">${escapeHtml(copy.readySub)}</p>

      <div class="onb-summary-card">
        <div class="onb-summary-row">
          <span class="onb-sum-icon">${getLangFlagSvg(_draft.nativeLang)}</span>
          <span class="onb-sum-label">${escapeHtml(copy.summaryNative)}:</span>
          <strong class="onb-sum-val">${escapeHtml(nativeName)}</strong>
        </div>
        <div class="onb-summary-row">
          <span class="onb-sum-icon">${getLangFlagSvg(_draft.targetLang)}</span>
          <span class="onb-sum-label">${escapeHtml(copy.summaryTarget)}:</span>
          <strong class="onb-sum-val">${escapeHtml(targetName)}</strong>
        </div>
        <div class="onb-summary-row">
          <span class="onb-sum-icon is-emoji">${LEVEL_ICONS[_draft.level] || '📊'}</span>
          <span class="onb-sum-label">${escapeHtml(copy.summaryLevel)}:</span>
          <strong class="onb-sum-val">${escapeHtml(_draft.level)}${lvlInfo.sub ? ` · ${escapeHtml(lvlInfo.sub)}` : ''}</strong>
        </div>
        <div class="onb-summary-row">
          <span class="onb-sum-icon is-emoji">${preset.icon}</span>
          <span class="onb-sum-label">${escapeHtml(copy.summaryDiff)}:</span>
          <strong class="onb-sum-val">${escapeHtml(dCopy.name)}${dCopy.badge ? ` (${escapeHtml(dCopy.badge)})` : ''}</strong>
        </div>
        <div class="onb-summary-row">
          <span class="onb-sum-icon is-emoji">${escapeHtml(topicIcon)}</span>
          <span class="onb-sum-label">${escapeHtml(copy.summaryTopic)}:</span>
          <strong class="onb-sum-val">${escapeHtml(topicTitle)}</strong>
        </div>
      </div>
    </div>
  `;
}

export function renderOnboardingWizard() {
  if (!onboardingOverlay) return;
  const copy = getOnboardingContent(_draft.nativeLang);
  const rtl = _draft.nativeLang === 'he' || _draft.nativeLang === 'ar' || isRtlUI();
  onboardingOverlay.dir = rtl ? 'rtl' : 'ltr';

  let stepHtml = '';
  if (_draft.step === 1) stepHtml = renderStep1Languages(copy);
  else if (_draft.step === 2) stepHtml = renderStep2Level(copy);
  else if (_draft.step === 3) stepHtml = renderStep3Difficulty(copy);
  else if (_draft.step === 4) stepHtml = renderStep4Topic(copy);
  else stepHtml = renderStep5Ready(copy);

  const isFirst = _draft.step === 1;
  const isLast = _draft.step === TOTAL_STEPS;

  onboardingOverlay.innerHTML = `
    <div class="onb-planet-horizon" aria-hidden="true"></div>
    <div class="onb-shell">
      <div class="onb-card">
        <div class="onb-topbar">
          <div class="onb-brand">
            <picture class="brand-logo-picture">
              <source srcset="image/logo-nav.webp" type="image/webp" />
              <img src="image/logo-nav.png" alt="LEXORIFT" class="onb-logo-img" />
            </picture>
          </div>

          <div class="onb-progress-wrap">
            <span class="onb-step-pill">${escapeHtml(copy.stepOf(_draft.step, TOTAL_STEPS))}</span>
            <div class="onb-dots-track">${renderProgressNodes(_draft.step)}</div>
          </div>

          <button type="button" class="onb-skip-btn" data-onb-skip="1">${escapeHtml(copy.skipBtn)}</button>
        </div>

        <div class="onb-content-area">
          ${stepHtml}
        </div>

        <div class="onb-footer">
          <div class="onb-actions-row ${isFirst ? 'is-single' : ''}">
            ${!isFirst ? `
              <button type="button" class="onb-back-btn" data-onb-prev="1">
                <span class="dir-arrow" aria-hidden="true">‹</span>
                <span>${escapeHtml(copy.backBtn)}</span>
              </button>
            ` : ''}

            ${isLast ? `
              <button type="button" class="onb-primary-btn is-start" data-onb-start="1">
                <span class="onb-play-tri" aria-hidden="true">▶</span>
                <span>${escapeHtml(copy.startBtn)}</span>
              </button>
            ` : `
              <button type="button" class="onb-primary-btn" data-onb-next="1">
                <span>${escapeHtml(copy.nextBtn)}</span>
                <span class="dir-arrow" aria-hidden="true">›</span>
              </button>
            `}
          </div>

          ${isLast ? `
            <button type="button" class="onb-dashboard-link" data-onb-to-dashboard="1">
              ${escapeHtml(copy.openMenuLink)}
            </button>
          ` : ''}
        </div>
      </div>
    </div>
  `;
}

export function bindOnboardingWizardEvents() {
  if (_eventsBound || !onboardingOverlay) return;
  _eventsBound = true;

  onboardingOverlay.addEventListener('click', (e) => {
    const target = e.target;
    if (!target || !target.closest) return;

    const skipBtn = target.closest('[data-onb-skip]');
    if (skipBtn) {
      sound.init();
      closeOnboardingWizard({ markDone: true, launchGame: false, applyChoices: _draft.step > 1 });
      return;
    }

    const toDashBtn = target.closest('[data-onb-to-dashboard]');
    if (toDashBtn) {
      sound.init();
      closeOnboardingWizard({ markDone: true, launchGame: false, applyChoices: true });
      return;
    }

    const togglePicker = target.closest('[data-onb-toggle-picker]');
    if (togglePicker) {
      sound.init();
      const which = togglePicker.getAttribute('data-onb-toggle-picker');
      _draft.openPicker = _draft.openPicker === which ? '' : which;
      renderOnboardingWizard();
      return;
    }

    const nativeOpt = target.closest('[data-onb-native]');
    if (nativeOpt) {
      sound.init();
      sound.playStarChime(true);
      const code = nativeOpt.getAttribute('data-onb-native');
      if (code && NATIVE_ENDONYMS[code]) {
        const prevNative = _draft.nativeLang;
        _draft.nativeLang = code;
        if (_draft.targetLang === code) {
          _draft.targetLang = (prevNative && prevNative !== code) ? prevNative : (code === 'de' ? 'en' : 'de');
          ensureValidDraftCourse();
        }
        _draft.openPicker = '';
        actions.setNativeLanguage(code);
        renderOnboardingWizard();
      }
      return;
    }

    const targetOpt = target.closest('[data-onb-target]');
    if (targetOpt) {
      sound.init();
      sound.playStarChime(true);
      const code = targetOpt.getAttribute('data-onb-target');
      if (code && TARGET_LANG_META[code]) {
        const prevTarget = _draft.targetLang;
        _draft.targetLang = code;
        if (_draft.nativeLang === code) {
          _draft.nativeLang = (prevTarget && prevTarget !== code) ? prevTarget : (code === 'ru' ? 'en' : 'ru');
          actions.setNativeLanguage(_draft.nativeLang);
        }
        _draft.openPicker = '';
        _draft.courseId = '';
        ensureValidDraftCourse();
        renderOnboardingWizard();
      }
      return;
    }

    const levelTile = target.closest('[data-onb-level]');
    if (levelTile) {
      sound.init();
      sound.playStarChime(true);
      const lvl = levelTile.getAttribute('data-onb-level');
      if (lvl) {
        _draft.level = lvl;
        _draft.courseId = '';
        ensureValidDraftCourse();
        renderOnboardingWizard();
      }
      return;
    }

    const diffRow = target.closest('[data-onb-diff]');
    if (diffRow) {
      sound.init();
      sound.playStarChime(true);
      const idx = Number(diffRow.getAttribute('data-onb-diff'));
      if (Number.isFinite(idx) && idx >= 0 && idx < state.speedPresets.length) {
        _draft.difficultyIndex = idx;
        renderOnboardingWizard();
      }
      return;
    }

    const courseTile = target.closest('[data-onb-course]');
    if (courseTile) {
      sound.init();
      sound.playStarChime(true);
      const cid = courseTile.getAttribute('data-onb-course');
      if (cid) {
        _draft.courseId = cid;
        renderOnboardingWizard();
      }
      return;
    }

    const prevBtn = target.closest('[data-onb-prev]');
    if (prevBtn) {
      sound.init();
      if (_draft.step > 1) {
        _draft.step -= 1;
        _draft.openPicker = '';
        renderOnboardingWizard();
      }
      return;
    }

    const nextBtn = target.closest('[data-onb-next]');
    if (nextBtn) {
      sound.init();
      sound.playStarChime(true);
      if (_draft.step < TOTAL_STEPS) {
        _draft.step += 1;
        _draft.openPicker = '';
        if (_draft.step === 4) ensureValidDraftCourse();
        renderOnboardingWizard();
      }
      return;
    }

    const startBtn = target.closest('[data-onb-start]');
    if (startBtn) {
      sound.init();
      closeOnboardingWizard({ markDone: true, launchGame: true, applyChoices: true });
    }
  });

  window.addEventListener('keydown', (e) => {
    if (!document.body.classList.contains('onboarding-active')) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      if (_draft.openPicker) {
        _draft.openPicker = '';
        renderOnboardingWizard();
      } else if (_draft.step > 1) {
        _draft.step -= 1;
        renderOnboardingWizard();
      } else {
        closeOnboardingWizard({ markDone: true, launchGame: false, applyChoices: false });
      }
    }
  });
}

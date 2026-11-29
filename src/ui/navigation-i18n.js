// Навигация экранов, мобильный нижний док и реактивная локализация RU / EN / HE (SRP)
import { saveSettingsPatch } from '../core/storage.js';
import { escapeHtml } from '../core/utils.js';
import { ALL_LANG_CODES, TARGET_LANG_META } from '../config/constants.js';
import { UI_TEXT } from '../i18n/index.js';
import { sound } from '../services/sound-engine.js';
import {
  getLocalizedField,
  isRtlUI,
  state,
  t
} from '../state/store.js';
import {
  courseMatchesLevelFilter,
  ensureValidCourseSelection,
  getActiveSelection,
  getAllWordsInCourse,
  getCoursesForTargetLang,
  resolveLessonBaseWords
} from '../domain/catalog-service.js';
import {
  aboutPageView,
  adminStudioView,
  ankiDropSub,
  ankiDropTitle,
  ankiManualColsSummary,
  arcadeLogoMain,
  arcadeLogoSub,
  arcadeTitleScreen,
  arenaWavePill,
  authPageView,
  btnAdminLockMode,
  btnArticleMode,
  btnDecksLevelAll,
  btnDecksReturnBattle,
  btnDownloadSampleApkg,
  btnFooterAboutFsrs,
  btnHudLangPair,
  btnHomeFsrsReview,
  btnHomeThemeDropdown,
  btnLangMode,
  btnMissionDailyGoal,
  btnMissionLaunch,
  btnMobNavAbout,
  btnMobNavDecks,
  btnMobNavHome,
  btnMobNavPlay,
  btnMobNavStats,
  btnNavAbout,
  btnFooterBlog,
  btnFooterSurvey,
  btnNavAdmin,
  btnNavAuth,
  btnNavBlog,
  btnNavDecks,
  btnNavHome,
  btnNavLangToggle,
  btnNavLeaderboard,
  btnNavMoreToggle,
  btnNavPlay,
  btnNavStats,
  btnNavSurvey,
  blogPageView,
  surveyPageView,
  navMoreDropdownWrap,
  labelNavMore,
  navMoreDropdownMenu,
  mobileMoreBackdrop,
  mobileMoreSheet,
  mobileMoreSheetTitle,
  btnCloseMobMoreSheet,
  btnMobSheetBlog,
  labelMobSheetBlog,
  btnMobSheetSurvey,
  labelMobSheetSurvey,
  btnMobSheetLeaderboard,
  labelMobSheetLeaderboard,
  btnMobSheetAbout,
  labelMobSheetAbout,
  btnMobSheetSettings,
  labelMobSheetSettings,
  btnOpenCookiePrefs,
  btnSaveAnkiToDecks,
  btnSaveCustomWords,
  btnSidebarCatalog,
  btnSpeedMode,
  btnTargetLangDropdown,
  btnTargetLangHud,
  catalogDialogBody,
  catalogDialogTitle,
  centerOverlay,
  cookiePrefsDialog,
  courseBrowserDialog,
  customDialogBody,
  customDialogHint,
  customDialogTitle,
  customWordsDialog,
  decksCompactLangPills,
  decksHeroSubtitle,
  decksHeroSubtitleMobile,
  decksHeroTitle,
  decksPageView,
  decksSearchInput,
  dictDialog,
  dictDialogBody,
  dictDialogTitle,
  dictSearchInput,
  gameSettingsDialog,
  gameSettingsDialogBody,
  homeBrandLogo,
  homeBrandSub,
  homeDashboardView,
  homeHeroTitleAccent,
  homeHeroTitleTop,
  homeLevelPills,
  homeThemeDropdownMenu,
  homeThemeDropdownWrap,
  homeStepItem1,
  homeStepItem2,
  homeStepItem3,
  hudLangPairText,
  hudLevelTitle,
  importTargetLangLabel,
  labelAcademySub,
  labelAnkiBack,
  labelAnkiDeckName,
  labelAnkiFront,
  labelArcadeLaunch,
  labelCatalogHud,
  labelCombo,
  labelCustomBtn,
  labelDecksAllHeading,
  labelDecksContinueHeading,
  labelDecksCreateBtn,
  labelDecksFiltersTitle,
  labelDecksImportAnkiBtn,
  labelDecksLangHeader,
  labelDecksLevelHeader,
  labelDecksOpenAdmin,
  labelDecksRecentTitle,
  labelDecksReturnBattle,
  labelDecksStatLearned,
  labelDecksStatStreak,
  labelDecksStatTotal,
  labelDesktopFilterAll,
  labelDesktopFilterFav,
  labelDesktopFilterRecent,
  labelDesktopTabCourses,
  labelDesktopTabUser,
  labelQuickFilterAll,
  labelQuickFilterCourses,
  labelQuickFilterFav,
  labelQuickFilterUser,
  labelDictPinnedFilter,
  labelFeatAnki,
  labelFeatCourses,
  labelFeatSettings,
  labelFeatVoice,
  labelHitBanner,
  labelHitKnow,
  labelHomeProgressTitle,
  labelHomeTopTitle,
  labelHowItWorks,
  labelImportFromCatalog,
  labelLearnedHud,
  labelLessonsDrawerSummary,
  labelMetricDecks,
  labelMetricLearned,
  labelMetricStreak,
  labelMobLives,
  labelMobNavDecks,
  labelMobNavHome,
  labelMobNavPlay,
  labelMobNavStats,
  labelMobNavAbout,
  labelMobStep1,
  labelMobStep2,
  labelMobStep3,
  labelModeListen,
  labelModeTranslate,
  labelModeType,
  labelNativeFilter,
  labelOverlayBackMenu,
  labelOverlayCatalog,
  labelNavAbout,
  labelNavAdmin,
  labelNavBlog,
  labelNavDecks,
  labelNavHome,
  labelNavLeaderboard,
  labelNavPlay,
  labelNavStats,
  labelNavSurvey,
  labelOpenCatalogTitle,
  labelPause,
  labelPerkAnki,
  labelPerkMemory,
  labelPerkPlay,
  labelQuickAnkiBtn,
  labelQuickStartTitle,
  labelScore,
  labelSeeAllTop,
  labelShield,
  labelSidebarAnkiBtn,
  labelSidebarDecksHeader,
  labelSidebarGameSettings,
  labelSidebarWeaponsHeader,
  labelStep1,
  labelStep2,
  labelStep3,
  labelStudyModeHeader,
  labelTargetFilter,
  labelTitleCustom,
  labelTitleDict,
  labelTodayCaption,
  leaderboardDialog,
  leaderboardDialogBody,
  legendDas,
  legendDer,
  legendDie,
  legendVerb,
  levelQuizBox,
  linkFooterCookies,
  linkFooterPrivacy,
  linkFooterTerms,
  btnCloseMobLangPicker,
  btnMobHomeNativeLang,
  btnMobHomeTargetLang,
  btnMobLangMoreCustom,
  labelMobLangLearnPrefix,
  labelMobLangMoreCustom,
  labelMobLangUiPrefix,
  mobileHeroArtArticle,
  mobileHeroArtWord,
  mobileHomeLangBar,
  mobileLangPickerDialog,
  mobHomeNativeLangVal,
  mobHomeTargetLangFlag,
  mobHomeTargetLangVal,
  mobHudWaveText,
  mobLangPickerBody,
  mobLangPickerIcon,
  mobLangPickerList,
  mobLangPickerSub,
  mobLangPickerTitle,
  navLangCode,
  navLangDropdownMenu,
  navLangDropdownWrap,
  navLangFlag,
  overlayCard,
  overlayWeaponTitle,
  promoLiveLabel,
  promoMonitorBadge,
  quizHeaderTitle,
  sidebarKillsTitle,
  statsDialog,
  statsDialogBody,
  tabImportAnki,
  tabImportManual,
  tabSourceAll,
  tabSourceOfficial,
  tabSourceUser,
  targetLangDropdownFlag,
  targetLangDropdownMenu,
  targetLangDropdownName,
  targetLangDropdownWrap,
  titleArsenalLabel,
  titleTagline,
  titleTaglineMobile
} from './dom.js';
import { resizeCanvas } from '../engine/arena-physics.js';
import { renderWeaponSelectors, updateHudWeaponBtn } from '../engine/weapon-vfx.js';
import {
  getLangFlagSvg,
  refreshHitSpotlightPinState,
  renderDesktopLevelPills,
  renderDesktopThemeDropdown,
  renderHomeDashboardWidgets,
  renderHomeQuickStartGrid,
  renderLevelSidebar,
  rerenderKillFeed,
  updateBottomTargetUI,
  updateHitSpotlightCard,
  updateLearnedProgressUI,
  updatePilotRankUI,
  updatePinnedCountUI,
  updateStudyModeButtonsUI
} from './hud-widgets.js';
import { launchFromTitleScreen, returnToTitleScreen, seedTitleDemoWords } from '../engine/promo-autopilot.js';
import {
  launchFsrsReviewDrill,
  refreshOverlayContent,
  renderCurrentQuizQuestion,
  renderTouchKeyboard,
  selectCourseLesson,
  showLevelIntroOverlay
} from '../engine/gameplay.js';
import { openDecksPage, renderCourseBrowserModal, renderDecksPage } from './decks-page.js';
import {
  onTtsStatusChanged,
  openCustomWordsModal,
  openGameSettingsModal,
  openLeaderboardModal,
  openStatsModal,
  renderFullDictionary,
  renderGameSettingsModal,
  renderLeaderboardModal,
  renderStatsModal
} from './modals.js';
import { renderAdminStudio } from './admin-studio.js';
import { openAboutPage, renderAboutPage } from './about-page.js';
import { openAuthPage, renderAuthPage, updateAuthNavButton } from './auth-page.js';
import { openBlogPage, renderBlogPage } from './blog-page.js';
import { openSurveyPage, renderSurveyPage } from './survey-page.js';
import { applyCookieConsentLocalization, openCookiePrefsModal } from './cookie-consent.js';

let _resizeBound = false;
let _mobLangPickerMode = 'native';

const NATIVE_ENDONYMS = {
  en: 'English',
  de: 'Deutsch',
  ru: 'Русский',
  es: 'Español',
  uk: 'Українська',
  tr: 'Türkçe',
  he: 'עברית',
  ar: 'العربية'
};

const NATIVE_PICKER_ORDER = ['en', 'de', 'ru', 'es', 'uk', 'tr', 'he', 'ar'];

const MOB_PICKER_MONITOR_SVG = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4.5" width="18" height="12.5" rx="2.2"/><path d="M8.5 20h7M12 17v3"/></svg>`;
const MOB_PICKER_GRADCAP_SVG = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 10L12 5 2 10l10 5 10-5Z"/><path d="M6 12.2v4.3c0 1.6 2.7 3 6 3s6-1.4 6-3v-4.3"/><path d="M22 10v5"/></svg>`;
const MOB_PICKER_CHECK_SVG = `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 8.4l3 3 6-6.2"/></svg>`;

function renderMobileLangPicker(mode = _mobLangPickerMode) {
  if (!mobileLangPickerDialog || !mobLangPickerList) return;
  const isNative = mode !== 'target';
  _mobLangPickerMode = isNative ? 'native' : 'target';
  const tr = t();

  if (mobLangPickerBody) {
    mobLangPickerBody.dir = isRtlUI() ? 'rtl' : 'ltr';
  }
  if (mobLangPickerIcon) {
    mobLangPickerIcon.innerHTML = isNative ? MOB_PICKER_MONITOR_SVG : MOB_PICKER_GRADCAP_SVG;
  }
  if (mobLangPickerTitle) {
    mobLangPickerTitle.textContent = isNative
      ? (tr.mobLangUiModalTitle || 'Interface Language')
      : (tr.mobLangTargetModalTitle || 'Language to Learn');
  }
  if (mobLangPickerSub) {
    mobLangPickerSub.textContent = isNative
      ? (tr.mobLangUiModalSub || '')
      : (tr.mobLangTargetModalSub || '');
  }
  if (btnMobLangMoreCustom) {
    btnMobLangMoreCustom.classList.toggle('hidden', isNative);
  }
  if (labelMobLangMoreCustom && tr.mobLangMoreCustom) {
    labelMobLangMoreCustom.textContent = tr.mobLangMoreCustom;
  }

  const codes = isNative ? NATIVE_PICKER_ORDER : ALL_LANG_CODES;
  const activeCode = isNative ? state.nativeLang : state.targetLang;

  mobLangPickerList.innerHTML = '';
  codes.forEach(code => {
    const isSelected = code === activeCode;
    const tMeta = TARGET_LANG_META[code];
    const displayName = isNative
      ? (NATIVE_ENDONYMS[code] || code.toUpperCase())
      : ((tMeta && (tMeta.names[state.nativeLang] || tMeta.names.en)) || code.toUpperCase());
    const itemDir = isNative
      ? (code === 'he' || code === 'ar' ? 'rtl' : 'ltr')
      : (isRtlUI() ? 'rtl' : 'ltr');

    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'mob-lang-option' + (isSelected ? ' active' : '');
    btn.setAttribute('role', 'option');
    btn.setAttribute('aria-selected', isSelected ? 'true' : 'false');
    btn.dataset.langCode = code;
    btn.innerHTML = `
      <span class="mob-lang-opt-left">
        <span class="mob-lang-opt-flag" aria-hidden="true">${getLangFlagSvg(code)}</span>
        <span class="mob-lang-opt-name" lang="${escapeHtml(isNative ? code : state.nativeLang)}" dir="${itemDir}">${escapeHtml(displayName)}</span>
      </span>
      <span class="mob-lang-opt-check" aria-hidden="true">${MOB_PICKER_CHECK_SVG}</span>
    `;
    btn.addEventListener('click', () => {
      sound.init();
      if (mobileLangPickerDialog.open) {
        mobileLangPickerDialog.close();
      }
      if (isNative) {
        setNativeLanguage(code);
      } else {
        setTargetLanguage(code);
      }
    });
    mobLangPickerList.appendChild(btn);
  });
}

function openMobileLangPicker(mode) {
  if (!mobileLangPickerDialog) return;
  closeAllHomeDropdowns();
  renderMobileLangPicker(mode);
  if (!mobileLangPickerDialog.open) {
    mobileLangPickerDialog.showModal();
  }
  requestAnimationFrame(() => {
    const activeBtn = mobLangPickerList && mobLangPickerList.querySelector('.mob-lang-option.active');
    if (activeBtn && activeBtn.scrollIntoView) {
      activeBtn.scrollIntoView({ block: 'nearest' });
    }
  });
}

function closeMobileMoreSheet() {
  if (mobileMoreSheet) {
    mobileMoreSheet.classList.add('hidden');
  }
  if (mobileMoreBackdrop) {
    mobileMoreBackdrop.classList.add('hidden');
  }
  if (btnMobNavAbout) {
    btnMobNavAbout.setAttribute('aria-expanded', 'false');
  }
}

function openMobileMoreSheet() {
  if (!mobileMoreSheet) return;
  closeAllHomeDropdowns();
  mobileMoreSheet.dir = isRtlUI() ? 'rtl' : 'ltr';
  mobileMoreSheet.classList.remove('hidden');
  if (mobileMoreBackdrop) {
    mobileMoreBackdrop.classList.remove('hidden');
  }
  if (btnMobNavAbout) {
    btnMobNavAbout.setAttribute('aria-expanded', 'true');
  }
  syncMobileBottomNavUI('about');
}

function toggleMobileMoreSheet() {
  if (!mobileMoreSheet) return;
  const isHidden = mobileMoreSheet.classList.contains('hidden');
  if (isHidden) {
    openMobileMoreSheet();
  } else {
    closeMobileMoreSheet();
    syncMobileBottomNavUI();
  }
}

function closeAllHomeDropdowns() {
  if (navLangDropdownMenu) {
    navLangDropdownMenu.classList.add('hidden');
  }
  if (btnNavLangToggle) {
    btnNavLangToggle.setAttribute('aria-expanded', 'false');
  }
  if (navMoreDropdownMenu) {
    navMoreDropdownMenu.classList.add('hidden');
  }
  if (btnNavMoreToggle) {
    btnNavMoreToggle.setAttribute('aria-expanded', 'false');
  }
  closeMobileMoreSheet();
  if (targetLangDropdownMenu) {
    targetLangDropdownMenu.classList.add('hidden');
  }
  if (btnTargetLangDropdown) {
    btnTargetLangDropdown.setAttribute('aria-expanded', 'false');
  }
  if (homeThemeDropdownMenu) {
    homeThemeDropdownMenu.classList.add('hidden');
  }
  if (btnHomeThemeDropdown) {
    btnHomeThemeDropdown.setAttribute('aria-expanded', 'false');
  }
  const langCard = (targetLangDropdownWrap && targetLangDropdownWrap.closest('.home-lang-card'))
    || (homeThemeDropdownWrap && homeThemeDropdownWrap.closest('.home-lang-card'));
  if (langCard) {
    langCard.classList.remove('dropdown-open');
  }
}

function syncDropdownTriggerLabels() {
  if (navLangFlag) {
    navLangFlag.innerHTML = getLangFlagSvg(state.nativeLang);
  }
  if (navLangCode) {
    navLangCode.textContent = state.nativeLang.toUpperCase();
  }
  if (navLangDropdownMenu) {
    navLangDropdownMenu.querySelectorAll('.native-lang-btn').forEach(btn => {
      const code = btn.dataset.nativeLang;
      const labels = {
        ru: 'RU · Русский',
        en: 'EN · English',
        de: 'DE · Deutsch',
        es: 'ES · Español',
        uk: 'UK · Українська',
        tr: 'TR · Türkçe',
        he: 'HE · עברית',
        ar: 'AR · العربية'
      };
      btn.innerHTML = `${getLangFlagSvg(code)}<span>${escapeHtml(labels[code] || code.toUpperCase())}</span>`;
    });
  }

  const targetMeta = TARGET_LANG_META[state.targetLang] || TARGET_LANG_META.de;
  if (targetLangDropdownFlag) {
    targetLangDropdownFlag.innerHTML = getLangFlagSvg(state.targetLang);
  }
  if (targetLangDropdownName) {
    targetLangDropdownName.textContent = targetMeta.names[state.nativeLang] || targetMeta.names.en;
  }
  if (targetLangDropdownMenu) {
    targetLangDropdownMenu.querySelectorAll('.target-lang-pill').forEach(btn => {
      const code = btn.dataset.targetLang;
      const flagEl = btn.querySelector('.home-lang-flag');
      if (flagEl) {
        flagEl.innerHTML = getLangFlagSvg(code);
      }
    });
  }
  if (decksCompactLangPills) {
    decksCompactLangPills.querySelectorAll('.target-lang-pill').forEach(btn => {
      const code = btn.dataset.targetLang;
      const flagEl = btn.querySelector('.decks-lang-flag');
      if (flagEl) {
        flagEl.innerHTML = getLangFlagSvg(code);
      }
    });
  }

  // Мобильная панель быстрого выбора языков на главном экране
  const tr = t();
  const nativeEndonym = NATIVE_ENDONYMS[state.nativeLang] || state.nativeLang.toUpperCase();
  const targetDisplayName = targetMeta.names[state.nativeLang] || targetMeta.names.en;
  if (mobileHomeLangBar && tr.mobLangBarAria) {
    mobileHomeLangBar.setAttribute('aria-label', tr.mobLangBarAria);
  }
  if (labelMobLangUiPrefix && tr.mobLangUiPrefix) {
    labelMobLangUiPrefix.textContent = tr.mobLangUiPrefix;
  }
  if (mobHomeNativeLangVal) {
    mobHomeNativeLangVal.textContent = nativeEndonym;
  }
  if (btnMobHomeNativeLang) {
    btnMobHomeNativeLang.setAttribute('aria-label', `${tr.mobLangUiModalTitle || 'UI'}: ${nativeEndonym}`);
  }
  if (mobHomeTargetLangFlag) {
    mobHomeTargetLangFlag.innerHTML = getLangFlagSvg(state.targetLang);
  }
  if (labelMobLangLearnPrefix && tr.mobLangLearnPrefix) {
    labelMobLangLearnPrefix.textContent = tr.mobLangLearnPrefix;
  }
  if (mobHomeTargetLangVal) {
    mobHomeTargetLangVal.textContent = targetDisplayName;
  }
  if (btnMobHomeTargetLang) {
    btnMobHomeTargetLang.setAttribute('aria-label', `${tr.mobLangTargetModalTitle || 'Learn'}: ${targetDisplayName}`);
  }
  if (mobileLangPickerDialog && mobileLangPickerDialog.open) {
    renderMobileLangPicker(_mobLangPickerMode);
  }
}

export function setNativeLanguage(langId) {
  if (!UI_TEXT[langId]) return;
  const prevNative = state.nativeLang;
  state.nativeLang = langId;
  let swappedTarget = false;

  if (state.targetLang === langId) {
    const fallbackTarget = (prevNative && prevNative !== langId && TARGET_LANG_META[prevNative])
      ? prevNative
      : (langId === 'de' ? 'en' : 'de');
    state.targetLang = fallbackTarget;
    swappedTarget = true;
    saveSettingsPatch({ nativeLang: langId, targetLang: fallbackTarget });
    document.querySelectorAll('.target-lang-pill').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.targetLang === fallbackTarget);
    });
    const tMeta = TARGET_LANG_META[fallbackTarget];
    if (btnTargetLangHud && tMeta) {
      btnTargetLangHud.textContent = `${tMeta.flag} ${tMeta.code}`;
    }
    ensureValidCourseSelection();
    renderTouchKeyboard();
    state.homeLevelFilter = 'all';
    state.demoWords = [];
    state.demoTargetId = null;
    state.killHistory = [];
  } else {
    saveSettingsPatch({ nativeLang: langId });
  }
  document.documentElement.lang = langId;

  const modeObj = state.nativeLangModes.find(m => m.id === langId) || state.nativeLangModes[0];
  if (btnLangMode) btnLangMode.textContent = modeObj.short;

  document.querySelectorAll('.native-lang-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.nativeLang === langId);
  });

  closeAllHomeDropdowns();
  applyStaticUILocalization();
  renderWeaponSelectors();
  updateHudWeaponBtn();
  renderLevelSidebar();
  refreshOverlayContent();
  onTtsStatusChanged();
  updatePilotRankUI();
  updateLearnedProgressUI();
  updatePinnedCountUI();

  if (swappedTarget) {
    const sel = getActiveSelection();
    if (sel.course && sel.mod && sel.lesson) {
      const lWords = resolveLessonBaseWords(sel.course, sel.mod, sel.lesson, state.activeLessonIndex);
      if (lWords.length > 0) updateHitSpotlightCard(lWords[0], false);
    }
    if (state.screenMode === 'title') {
      requestAnimationFrame(() => seedTitleDemoWords());
    }
  } else if (state.lastSpotlightEntry) {
    updateHitSpotlightCard(state.lastSpotlightEntry, false);
  }
  if (courseBrowserDialog && courseBrowserDialog.open) {
    renderCourseBrowserModal();
  }
  if (gameSettingsDialog && gameSettingsDialog.open) {
    renderGameSettingsModal();
  }
  if (statsDialog && statsDialog.open) {
    renderStatsModal();
  }
  if (leaderboardDialog && leaderboardDialog.open) {
    renderLeaderboardModal();
  }
  if (state.activeQuiz && levelQuizBox.style.display !== 'none') {
    renderCurrentQuizQuestion(false);
  }
  if (dictDialog && dictDialog.open) {
    renderFullDictionary(dictSearchInput.value);
  }
  rerenderKillFeed();
  updateBottomTargetUI();
}

export function setTargetLanguage(targetLangId) {
  if (!TARGET_LANG_META[targetLangId]) return;
  const prevTarget = state.targetLang;
  const changed = prevTarget !== targetLangId;
  state.targetLang = targetLangId;

  if (state.nativeLang === targetLangId) {
    const fallbackNative = (prevTarget && prevTarget !== targetLangId && UI_TEXT[prevTarget])
      ? prevTarget
      : (targetLangId === 'ru' ? 'en' : 'ru');
    state.nativeLang = fallbackNative;
    saveSettingsPatch({ targetLang: targetLangId, nativeLang: fallbackNative });
    document.documentElement.lang = fallbackNative;
    const modeObj = state.nativeLangModes.find(m => m.id === fallbackNative) || state.nativeLangModes[0];
    if (btnLangMode && modeObj) btnLangMode.textContent = modeObj.short;
    document.querySelectorAll('.native-lang-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.nativeLang === fallbackNative);
    });
  } else {
    saveSettingsPatch({ targetLang: targetLangId });
  }

  document.querySelectorAll('.target-lang-pill').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.targetLang === targetLangId);
  });

  const meta = TARGET_LANG_META[targetLangId];
  if (btnTargetLangHud) {
    btnTargetLangHud.textContent = `${meta.flag} ${meta.code}`;
  }

  ensureValidCourseSelection();
  renderTouchKeyboard();

  if (changed) {
    state.homeLevelFilter = 'all';
    state.demoWords = [];
    state.demoTargetId = null;
    state.killHistory = [];
    const sel = getActiveSelection();
    if (sel.course && sel.mod && sel.lesson) {
      const lWords = resolveLessonBaseWords(sel.course, sel.mod, sel.lesson, state.activeLessonIndex);
      if (lWords.length > 0) {
        updateHitSpotlightCard(lWords[0], false);
      }
    }
  }

  closeAllHomeDropdowns();
  applyStaticUILocalization();
  renderWeaponSelectors();
  updateHudWeaponBtn();
  renderLevelSidebar();
  refreshOverlayContent();
  onTtsStatusChanged();
  updatePilotRankUI();
  updateLearnedProgressUI();
  updatePinnedCountUI();
  rerenderKillFeed();
  updateBottomTargetUI();

  if (changed && state.screenMode === 'title') {
    requestAnimationFrame(() => seedTitleDemoWords());
  }

  if (courseBrowserDialog && courseBrowserDialog.open) {
    renderCourseBrowserModal();
  }
}

export function applyStaticUILocalization() {
  const tr = t();
  const isRtl = isRtlUI();
  const targetMeta = TARGET_LANG_META[state.targetLang] || TARGET_LANG_META.de;
  const targetLangLocalName = targetMeta.names[state.nativeLang] || targetMeta.names.en;
  const nativeLangLocalName = (tr.nativeLangNames && tr.nativeLangNames[state.nativeLang]) || state.nativeLang.toUpperCase();

  if (arcadeTitleScreen) arcadeTitleScreen.dir = isRtl ? 'rtl' : 'ltr';
  if (decksPageView) decksPageView.dir = isRtl ? 'rtl' : 'ltr';
  if (adminStudioView) adminStudioView.dir = isRtl ? 'rtl' : 'ltr';
  if (aboutPageView) aboutPageView.dir = isRtl ? 'rtl' : 'ltr';
  if (blogPageView) blogPageView.dir = isRtl ? 'rtl' : 'ltr';
  if (surveyPageView) surveyPageView.dir = isRtl ? 'rtl' : 'ltr';
  if (navMoreDropdownMenu) navMoreDropdownMenu.dir = isRtl ? 'rtl' : 'ltr';
  if (mobileMoreSheet) mobileMoreSheet.dir = isRtl ? 'rtl' : 'ltr';
  if (overlayCard) overlayCard.dir = isRtl ? 'rtl' : 'ltr';
  if (catalogDialogBody) catalogDialogBody.dir = isRtl ? 'rtl' : 'ltr';
  if (customDialogBody) customDialogBody.dir = isRtl ? 'rtl' : 'ltr';
  if (dictDialogBody) dictDialogBody.dir = isRtl ? 'rtl' : 'ltr';
  if (gameSettingsDialogBody) gameSettingsDialogBody.dir = isRtl ? 'rtl' : 'ltr';
  if (statsDialogBody) statsDialogBody.dir = isRtl ? 'rtl' : 'ltr';
  if (leaderboardDialogBody) leaderboardDialogBody.dir = isRtl ? 'rtl' : 'ltr';
  if (mobLangPickerBody) mobLangPickerBody.dir = isRtl ? 'rtl' : 'ltr';

  if (labelNativeFilter) labelNativeFilter.textContent = tr.nativeFilterLabel;
  if (labelTargetFilter) labelTargetFilter.textContent = tr.chooseLangTitle;

  document.querySelectorAll('[data-tlang-name]').forEach(span => {
    const code = span.getAttribute('data-tlang-name');
    if (TARGET_LANG_META[code]) {
      span.textContent = TARGET_LANG_META[code].names[state.nativeLang] || TARGET_LANG_META[code].names.en;
    }
  });

  // LEXORIFT: Навбар Главной страницы
  if (arcadeLogoMain) arcadeLogoMain.textContent = 'LEXORIFT';
  if (homeBrandSub) homeBrandSub.textContent = tr.homeBrandSub;
  if (labelNavHome) labelNavHome.textContent = tr.navHome;
  if (labelNavPlay) labelNavPlay.textContent = tr.navPlay;
  if (labelNavDecks) labelNavDecks.textContent = tr.navDecks;
  if (labelNavStats) labelNavStats.textContent = tr.navStats;
  if (labelNavLeaderboard) labelNavLeaderboard.textContent = tr.navLeaderboard;
  if (labelNavBlog && tr.navBlog) labelNavBlog.textContent = tr.navBlog;
  if (labelNavSurvey && tr.navSurvey) labelNavSurvey.textContent = tr.navSurvey;
  if (labelNavMore && tr.navMore) labelNavMore.textContent = tr.navMore;
  if (labelNavAbout && tr.navAbout) labelNavAbout.textContent = tr.navAbout;
  if (labelNavAdmin) labelNavAdmin.textContent = tr.navAdmin;
  if (btnAdminLockMode && tr.adminLockBtn) btnAdminLockMode.textContent = tr.adminLockBtn;

  // Hero-блок и рамка живого промо-боя
  const { course, mod, lesson } = getActiveSelection();
  if (homeHeroTitleTop) homeHeroTitleTop.textContent = tr.heroTitleTop;
  if (homeHeroTitleAccent) homeHeroTitleAccent.textContent = tr.heroTitleAccent;
  if (titleTagline) titleTagline.textContent = tr.titleTagline(targetLangLocalName);
  if (titleTaglineMobile) titleTaglineMobile.textContent = tr.mobileHeroTagline || tr.titleTagline(targetLangLocalName);
  if (labelPerkPlay) labelPerkPlay.textContent = tr.perkPlay;
  if (labelPerkMemory) labelPerkMemory.textContent = tr.perkMemory;
  if (labelPerkAnki) labelPerkAnki.textContent = tr.perkAnki;
  if (labelArcadeLaunch) labelArcadeLaunch.textContent = tr.launchFreeBtn;

  const heroArtSamples = {
    de: { art: 'der', word: 'Start' },
    en: { art: 'Noun', word: 'Opportunity' },
    es: { art: 'la', word: 'Oportunidad' },
    ru: { art: 'Сущ.', word: 'Возможность' },
    uk: { art: 'Імен.', word: 'Можливість' },
    tr: { art: 'İsim', word: 'Başlangıç' },
    he: { art: 'ש״ע', word: 'התחלה' },
    ar: { art: 'اسم', word: 'البداية' }
  };
  const hSample = heroArtSamples[state.targetLang] || heroArtSamples.de;
  if (mobileHeroArtArticle) mobileHeroArtArticle.textContent = hSample.art;
  if (mobileHeroArtWord) mobileHeroArtWord.textContent = hSample.word;

  if (arcadeLogoSub && course) {
    const lNum = state.activeLessonIndex + 1;
    const cTitle = getLocalizedField(course, 'titles');
    arcadeLogoSub.innerHTML = `<span class="course-pill-name">${escapeHtml(course.icon || '🚀')} ${escapeHtml(cTitle)}</span><span class="course-pill-lnum"> · #${lNum}</span> <span class="course-pill-caret">▾</span>`;
  }
  if (promoLiveLabel && tr.livePreviewBadge) {
    promoLiveLabel.textContent = tr.livePreviewBadge;
  }
  if (promoMonitorBadge && course) {
    promoMonitorBadge.textContent = tr.promoMonitorBadge(
      state.activeLessonIndex + 1,
      getLocalizedField(course, 'titles').toUpperCase()
    );
  }

  // Полоса 3 шагов и мобильная навигация
  if (labelHowItWorks && tr.howItWorksTitle) labelHowItWorks.textContent = tr.howItWorksTitle;
  if (labelStep1) labelStep1.textContent = tr.step1;
  if (labelStep2) labelStep2.textContent = tr.step2;
  if (labelStep3) labelStep3.textContent = tr.step3;
  if (labelMobStep1 && tr.mobStep1) labelMobStep1.textContent = tr.mobStep1;
  if (labelMobStep2 && tr.mobStep2) labelMobStep2.textContent = tr.mobStep2;
  if (labelMobStep3 && tr.mobStep3) labelMobStep3.textContent = tr.mobStep3;

  if (labelMobNavHome && tr.mobNavHome) labelMobNavHome.textContent = tr.mobNavHome;
  if (labelMobNavPlay && tr.mobNavPlay) labelMobNavPlay.textContent = tr.mobNavPlay;
  if (labelMobNavDecks && tr.mobNavDecks) labelMobNavDecks.textContent = tr.mobNavDecks;
  if (labelMobNavStats && tr.mobNavStats) labelMobNavStats.textContent = tr.mobNavStats;
  if (labelMobNavAbout && tr.mobNavAbout) labelMobNavAbout.textContent = tr.mobNavAbout;
  if (mobileMoreSheetTitle && tr.mobMoreMenuTitle) mobileMoreSheetTitle.textContent = tr.mobMoreMenuTitle;
  if (labelMobSheetBlog && tr.navBlog) labelMobSheetBlog.textContent = tr.navBlog;
  if (labelMobSheetSurvey && tr.navSurvey) labelMobSheetSurvey.textContent = tr.navSurvey;
  if (labelMobSheetLeaderboard && tr.navLeaderboard) labelMobSheetLeaderboard.textContent = tr.navLeaderboard;
  if (labelMobSheetAbout && tr.navAbout) labelMobSheetAbout.textContent = tr.navAbout;
  if (labelMobSheetSettings && tr.mobSheetSettings) labelMobSheetSettings.textContent = tr.mobSheetSettings;

  if (labelQuickStartTitle) labelQuickStartTitle.textContent = tr.popularCoursesTitle || tr.quickStartTitle;
  if (labelQuickAnkiBtn) labelQuickAnkiBtn.textContent = tr.quickAnkiBtn;
  if (labelOpenCatalogTitle) labelOpenCatalogTitle.textContent = tr.allCoursesBtn;
  if (titleArsenalLabel) titleArsenalLabel.textContent = tr.titleArsenalLabel;

  if (labelHomeProgressTitle) labelHomeProgressTitle.textContent = tr.myProgressTitle || tr.homeProgressTitle;
  if (labelMetricLearned) labelMetricLearned.textContent = tr.metricCourseLearned || tr.metricLearned;
  if (labelMetricDecks) labelMetricDecks.textContent = tr.metricCourseTotal || tr.metricDecks;
  if (labelMetricStreak) labelMetricStreak.textContent = tr.metricDailyGoal || tr.metricStreak;
  if (labelHomeTopTitle) labelHomeTopTitle.textContent = tr.homeTopTitle;
  if (labelSeeAllTop) labelSeeAllTop.textContent = tr.seeAllTop;
  syncDropdownTriggerLabels();

  const courseWords = course ? getAllWordsInCourse(course) : [];
  const preset = state.speedPresets[state.speedPresetIndex] || state.speedPresets[0];

  // Нижняя полоса возможностей (сохраняем дочерние иконки .feat-icon!)
  if (labelFeatCourses) labelFeatCourses.textContent = tr.featCourses;
  if (labelFeatAnki) labelFeatAnki.textContent = tr.featAnki;
  if (labelFeatSettings) labelFeatSettings.textContent = tr.featSpeed(preset.label);
  if (labelFeatVoice) labelFeatVoice.textContent = tr.featVoice;
  if (labelTitleDict) labelTitleDict.textContent = tr.titleDictLink(courseWords.length);
  if (labelTitleCustom) labelTitleCustom.textContent = tr.titleCustomLink;

  // Боевой экран Академии LEXORIFT
  if (labelAcademySub) labelAcademySub.textContent = tr.academySub;
  const nativeModeObj = state.nativeLangModes.find(m => m.id === state.nativeLang);
  const nativeFlag = (nativeModeObj && nativeModeObj.short.split(' ')[0]) || '';
  if (hudLangPairText) {
    hudLangPairText.textContent = `${nativeFlag} ${nativeLangLocalName} → ${targetMeta.flag} ${targetLangLocalName}`;
  }
  if (labelCatalogHud) labelCatalogHud.textContent = tr.coursesHudBtn;
  if (btnSidebarCatalog) btnSidebarCatalog.textContent = `${tr.seeAllTop} ▾`;
  if (labelOverlayCatalog) labelOverlayCatalog.textContent = tr.allCoursesBtn;
  if (overlayWeaponTitle) {
    overlayWeaponTitle.textContent = state.overlayMode === 'complete'
      ? (tr.ovArsenalShortLabel || tr.overlayWeaponTitle)
      : tr.overlayWeaponTitle;
  }
  if (labelOverlayBackMenu) labelOverlayBackMenu.textContent = tr.ovMenuShortLabel || tr.backToMenuBtn;

  if (labelSidebarDecksHeader) labelSidebarDecksHeader.textContent = tr.sidebarDecksHeader;
  if (labelLessonsDrawerSummary) labelLessonsDrawerSummary.textContent = tr.lessonsDrawerSummary;
  if (labelSidebarAnkiBtn) labelSidebarAnkiBtn.textContent = tr.quickAnkiBtn;
  if (labelStudyModeHeader) labelStudyModeHeader.textContent = tr.studyModeHeader;
  if (labelModeType) labelModeType.textContent = tr.modeType;
  if (labelModeListen) labelModeListen.textContent = tr.modeListen;
  if (labelModeTranslate) labelModeTranslate.textContent = tr.modeTranslate;
  if (labelSidebarWeaponsHeader) labelSidebarWeaponsHeader.textContent = tr.sidebarWeaponsHeader;
  if (labelSidebarGameSettings) labelSidebarGameSettings.textContent = tr.sidebarGameSettings;

  if (labelHitBanner) {
    labelHitBanner.textContent = state.lastSpotlightIsHit ? tr.hitBanner : tr.hitReadyBanner;
  }
  if (labelHitKnow) labelHitKnow.textContent = tr.hitKnowBtn;
  if (labelTodayCaption) labelTodayCaption.textContent = tr.todayCaption;

  if (labelPause) labelPause.textContent = tr.pause;
  if (labelScore) labelScore.textContent = tr.score;
  if (labelCombo) labelCombo.textContent = tr.combo;
  if (labelLearnedHud) labelLearnedHud.textContent = tr.learnedHud;
  if (labelShield) labelShield.textContent = tr.shield;

  if (btnArticleMode) {
    btnArticleMode.textContent = state.typeWithArticle ? tr.articleMode : tr.badgeMode;
    btnArticleMode.classList.toggle('active', state.typeWithArticle);
  }
  if (labelCustomBtn) labelCustomBtn.textContent = tr.customBtn;
  if (sidebarKillsTitle) sidebarKillsTitle.textContent = tr.sidebarKills;

  const leg = tr.legends[state.targetLang] || tr.legends.de;
  if (legendDer) legendDer.textContent = leg[0];
  if (legendDie) legendDie.textContent = leg[1];
  if (legendDas) legendDas.textContent = leg[2];
  if (legendVerb) legendVerb.textContent = leg[3];

  if (quizHeaderTitle) quizHeaderTitle.textContent = tr.ovQuickBlitzTitle || tr.quizHeader;
  if (dictDialogTitle && course) {
    dictDialogTitle.textContent = tr.dictTitle(getLocalizedField(course, 'titles'), courseWords.length);
  }
  if (dictSearchInput) dictSearchInput.placeholder = tr.dictSearchPlaceholder;
  if (labelDictPinnedFilter) labelDictPinnedFilter.textContent = tr.dictPinnedFilter;

  // Каталог и окно Anki
  if (catalogDialogTitle) catalogDialogTitle.textContent = tr.catalogTitle;
  if (tabSourceAll) tabSourceAll.textContent = tr.tabAll;
  if (tabSourceOfficial) tabSourceOfficial.textContent = tr.tabOfficial;
  if (tabSourceUser) tabSourceUser.textContent = tr.tabUser;
  if (labelImportFromCatalog) labelImportFromCatalog.textContent = tr.importAnkiBtn;

  if (customDialogTitle) customDialogTitle.textContent = tr.customTitle;
  if (tabImportAnki) tabImportAnki.textContent = tr.tabImportAnki;
  if (tabImportManual) tabImportManual.textContent = tr.tabImportManual;
  if (importTargetLangLabel) importTargetLangLabel.textContent = tr.importLangLabel;
  if (ankiDropTitle) ankiDropTitle.textContent = tr.ankiDropTitle;
  if (ankiDropSub) ankiDropSub.textContent = tr.ankiDropSub;
  if (btnDownloadSampleApkg) btnDownloadSampleApkg.textContent = tr.sampleApkgBtn;
  if (labelAnkiDeckName) labelAnkiDeckName.textContent = tr.ankiDeckNameLabel;
  if (ankiManualColsSummary) ankiManualColsSummary.textContent = tr.ankiManualColsSummary;
  if (labelAnkiFront) labelAnkiFront.textContent = tr.ankiFrontLabel;
  if (labelAnkiBack) labelAnkiBack.textContent = tr.ankiBackLabel;
  if (btnSaveAnkiToDecks) btnSaveAnkiToDecks.textContent = tr.ankiSaveToDecksBtn;
  if (customDialogHint) customDialogHint.innerHTML = tr.customHint;
  if (btnSaveCustomWords) btnSaveCustomWords.textContent = tr.customSaveBtn;

  // Полноэкранная страница «Мои колоды» / «Курсы»
  if (labelDecksFiltersTitle) labelDecksFiltersTitle.textContent = tr.decksQuickFiltersTitle || tr.decksFiltersTitle;
  if (labelDecksLangHeader) labelDecksLangHeader.textContent = tr.decksLangHeader;
  if (labelDecksLevelHeader) labelDecksLevelHeader.textContent = tr.decksLevelHeader;
  if (btnDecksLevelAll) btnDecksLevelAll.textContent = tr.decksLevelAll;
  if (labelDecksOpenAdmin) labelDecksOpenAdmin.textContent = tr.decksAdminBtn;
  if (labelDesktopTabCourses && tr.decksTabCourses) labelDesktopTabCourses.textContent = tr.decksTabCourses;
  if (labelDesktopTabUser && tr.decksTabUser) labelDesktopTabUser.textContent = tr.decksTabUser;
  if (labelDesktopFilterAll && tr.decksPillAll) labelDesktopFilterAll.textContent = tr.decksPillAll;
  if (labelDesktopFilterRecent && tr.decksPillRecent) labelDesktopFilterRecent.textContent = tr.decksPillRecent;
  if (labelDesktopFilterFav && tr.decksPillFav) labelDesktopFilterFav.textContent = tr.decksPillFav;
  if (labelQuickFilterAll && tr.decksQuickAll) labelQuickFilterAll.textContent = tr.decksQuickAll;
  if (labelQuickFilterCourses && tr.decksTabCourses) labelQuickFilterCourses.textContent = tr.decksTabCourses;
  if (labelQuickFilterUser && tr.decksTabUser) labelQuickFilterUser.textContent = tr.decksTabUser;
  if (labelQuickFilterFav && tr.decksPillFav) labelQuickFilterFav.textContent = tr.decksPillFav;
  if (labelDecksRecentTitle && tr.decksRecentActivityTitle) labelDecksRecentTitle.textContent = tr.decksRecentActivityTitle;
  if (decksHeroTitle) {
    decksHeroTitle.textContent = tr.decksHeroTitleMy;
  }
  if (decksHeroSubtitle) decksHeroSubtitle.textContent = tr.decksHeroSub;
  if (decksHeroSubtitleMobile && tr.decksHeroSubMobile) {
    decksHeroSubtitleMobile.textContent = tr.decksHeroSubMobile;
  }
  if (decksSearchInput) {
    decksSearchInput.placeholder = (window.innerWidth <= 768 && tr.decksSearchPlaceholderMobile)
      ? tr.decksSearchPlaceholderMobile
      : tr.decksSearchPlaceholder;
  }
  if (labelDecksImportAnkiBtn) labelDecksImportAnkiBtn.textContent = tr.decksImportAnkiBtn;
  if (labelDecksCreateBtn) labelDecksCreateBtn.textContent = tr.decksCreateBtn;
  if (labelDecksStatTotal) labelDecksStatTotal.textContent = tr.decksStatTotal;
  if (labelDecksStatLearned) labelDecksStatLearned.textContent = tr.decksStatLearned;
  if (labelDecksStatStreak) labelDecksStatStreak.textContent = tr.decksStatStreak;
  if (labelDecksReturnBattle) labelDecksReturnBattle.textContent = tr.decksReturnBattle;
  if (labelDecksContinueHeading) labelDecksContinueHeading.textContent = tr.decksContinueHeading;
  if (labelDecksAllHeading) labelDecksAllHeading.textContent = tr.decksAllHeading;

  if (btnSpeedMode) btnSpeedMode.textContent = preset.label;
  if (btnTargetLangHud) btnTargetLangHud.textContent = `${targetMeta.flag} ${targetMeta.code}`;

  if (course && hudLevelTitle) {
    hudLevelTitle.textContent = state.activeCustomRoundTitle
      ? state.activeCustomRoundTitle
      : `${course.icon || '🚀'} ${getLocalizedField(course, 'titles')}`;
  }
  if (arenaWavePill || mobHudWaveText) {
    const waveNum = Math.max(1, Math.ceil((state.wordsDestroyedInLevel + 1) / 4));
    const wText = tr.arenaWaveLabel(state.activeLessonIndex + 1, waveNum);
    if (arenaWavePill) arenaWavePill.textContent = wText;
    if (mobHudWaveText) mobHudWaveText.textContent = wText;
  }
  if (labelMobLives && tr.mobLivesLabel) {
    labelMobLives.textContent = tr.mobLivesLabel;
  }

  updatePilotRankUI();
  updateLearnedProgressUI();
  updatePinnedCountUI();
  updateStudyModeButtonsUI();
  renderHomeDashboardWidgets();
  if (state.homeSubView === 'decks') {
    renderDecksPage();
  } else if (state.homeSubView === 'admin') {
    renderAdminStudio();
  } else if (state.homeSubView === 'about') {
    renderAboutPage();
  } else if (state.homeSubView === 'auth') {
    renderAuthPage();
  } else if (state.homeSubView === 'blog') {
    renderBlogPage();
  } else if (state.homeSubView === 'survey') {
    renderSurveyPage();
  }
  updateAuthNavButton();
  refreshHitSpotlightPinState();
  onTtsStatusChanged();

  if (btnFooterBlog && tr.footerBlog) btnFooterBlog.textContent = `📰 ${tr.footerBlog}`;
  if (btnFooterSurvey && tr.footerSurvey) btnFooterSurvey.textContent = `💬 ${tr.footerSurvey}`;

  if (linkFooterPrivacy && tr.footerPrivacy) linkFooterPrivacy.textContent = tr.footerPrivacy;
  if (linkFooterCookies && tr.footerCookies) linkFooterCookies.textContent = tr.footerCookies;
  if (linkFooterTerms && tr.footerTerms) linkFooterTerms.textContent = tr.footerTerms;
  if (btnOpenCookiePrefs && tr.footerCookieSettings) btnOpenCookiePrefs.textContent = tr.footerCookieSettings;
  if (btnFooterAboutFsrs && tr.footerFsrsAbout) btnFooterAboutFsrs.textContent = `🧠 ${tr.footerFsrsAbout}`;
  applyCookieConsentLocalization();
}

export function syncMobileBottomNavUI(overrideTab = '') {
  const sheetOpen = Boolean(mobileMoreSheet && !mobileMoreSheet.classList.contains('hidden'));
  let activeTab = overrideTab;
  if (!activeTab) {
    if (sheetOpen) {
      activeTab = 'about';
    } else if ((statsDialog && statsDialog.open) || (leaderboardDialog && leaderboardDialog.open)) {
      activeTab = 'stats';
    } else if (state.homeSubView === 'decks') {
      activeTab = 'decks';
    } else if (state.homeSubView === 'about' || state.homeSubView === 'blog' || state.homeSubView === 'survey') {
      activeTab = 'about';
    } else if (state.homeSubView === 'admin') {
      activeTab = 'profile';
    } else {
      activeTab = 'home';
    }
  }
  if (btnMobNavHome) btnMobNavHome.classList.toggle('active', activeTab === 'home');
  if (btnMobNavPlay) btnMobNavPlay.classList.toggle('active', activeTab === 'play');
  if (btnMobNavDecks) btnMobNavDecks.classList.toggle('active', activeTab === 'decks');
  if (btnMobNavStats) btnMobNavStats.classList.toggle('active', activeTab === 'stats');
  if (btnMobNavAbout) btnMobNavAbout.classList.toggle('active', activeTab === 'about');

  if (btnMobSheetBlog) btnMobSheetBlog.classList.toggle('active', state.homeSubView === 'blog');
  if (btnMobSheetSurvey) btnMobSheetSurvey.classList.toggle('active', state.homeSubView === 'survey');
  if (btnMobSheetAbout) btnMobSheetAbout.classList.toggle('active', state.homeSubView === 'about');

  if (btnNavMoreToggle) {
    const moreActive = (
      state.homeSubView === 'about' ||
      state.homeSubView === 'admin' ||
      Boolean(statsDialog && statsDialog.open) ||
      Boolean(leaderboardDialog && leaderboardDialog.open)
    );
    btnNavMoreToggle.classList.toggle('active', moreActive);
  }
}

export function switchHomeSubView(subView) {
  closeAllHomeDropdowns();
  state.homeSubView = (
    subView === 'decks' ||
    subView === 'admin' ||
    subView === 'about' ||
    subView === 'auth' ||
    subView === 'blog' ||
    subView === 'survey'
  ) ? subView : 'home';
  const onHome = state.homeSubView === 'home';
  const onDecks = state.homeSubView === 'decks';
  const onAdmin = state.homeSubView === 'admin';
  const onAbout = state.homeSubView === 'about';
  const onAuth = state.homeSubView === 'auth';
  const onBlog = state.homeSubView === 'blog';
  const onSurvey = state.homeSubView === 'survey';

  if (homeDashboardView) homeDashboardView.classList.toggle('hidden', !onHome);
  if (decksPageView) decksPageView.classList.toggle('hidden', !onDecks);
  if (adminStudioView) adminStudioView.classList.toggle('hidden', !onAdmin);
  if (aboutPageView) aboutPageView.classList.toggle('hidden', !onAbout);
  if (authPageView) authPageView.classList.toggle('hidden', !onAuth);
  if (blogPageView) blogPageView.classList.toggle('hidden', !onBlog);
  if (surveyPageView) surveyPageView.classList.toggle('hidden', !onSurvey);

  if (btnNavHome) btnNavHome.classList.toggle('active', onHome);
  if (btnNavDecks) btnNavDecks.classList.toggle('active', onDecks);
  if (btnNavAdmin) btnNavAdmin.classList.toggle('active', onAdmin);
  if (btnNavAbout) btnNavAbout.classList.toggle('active', onAbout);
  if (btnNavAuth) btnNavAuth.classList.toggle('active', onAuth);
  if (btnNavBlog) btnNavBlog.classList.toggle('active', onBlog);
  if (btnNavSurvey) btnNavSurvey.classList.toggle('active', onSurvey);
  if (btnNavMoreToggle) btnNavMoreToggle.classList.toggle('active', onAbout || onAdmin);
  syncMobileBottomNavUI();

  if (btnDecksReturnBattle) {
    btnDecksReturnBattle.classList.toggle('hidden', !state.decksOpenedFromPlay);
  }

  if (arcadeTitleScreen) {
    arcadeTitleScreen.scrollTo({ top: 0, behavior: 'smooth' });
  }

  if (onDecks) {
    state.demoWords = [];
    state.demoTargetId = null;
    renderDecksPage();
  } else if (onAdmin) {
    state.demoWords = [];
    state.demoTargetId = null;
    renderAdminStudio();
  } else if (onAbout) {
    state.demoWords = [];
    state.demoTargetId = null;
    renderAboutPage();
  } else if (onAuth) {
    state.demoWords = [];
    state.demoTargetId = null;
    renderAuthPage();
  } else if (onBlog) {
    state.demoWords = [];
    state.demoTargetId = null;
    renderBlogPage();
  } else if (onSurvey) {
    state.demoWords = [];
    state.demoTargetId = null;
    renderSurveyPage();
  } else if (state.screenMode === 'title') {
    resizeCanvas();
    requestAnimationFrame(() => {
      resizeCanvas();
      seedTitleDemoWords();
    });
  }
}

export function resumePlayIfAllDialogsClosed() {
  const anyOpen = (
    (courseBrowserDialog && courseBrowserDialog.open) ||
    (customWordsDialog && customWordsDialog.open) ||
    (dictDialog && dictDialog.open) ||
    (gameSettingsDialog && gameSettingsDialog.open) ||
    (statsDialog && statsDialog.open) ||
    (leaderboardDialog && leaderboardDialog.open) ||
    (cookiePrefsDialog && cookiePrefsDialog.open) ||
    (mobileLangPickerDialog && mobileLangPickerDialog.open)
  );
  syncMobileBottomNavUI();
  if (!anyOpen && state.screenMode === 'play' && state.running && centerOverlay.classList.contains('hidden')) {
    state.paused = false;
  }
}

export function closeAllTopDialogs() {
  [
    courseBrowserDialog,
    customWordsDialog,
    dictDialog,
    gameSettingsDialog,
    statsDialog,
    leaderboardDialog,
    cookiePrefsDialog,
    mobileLangPickerDialog
  ].forEach(dlg => {
    if (dlg && dlg.open) dlg.close();
  });
}

export function bindInteractiveStep(el, handler) {
  if (!el) return;
  el.addEventListener('click', () => {
    sound.init();
    handler();
  });
  el.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      sound.init();
      handler();
    }
  });
}

export function bindNavigationEvents() {
  if (!_resizeBound) {
    window.addEventListener('resize', resizeCanvas);
    document.addEventListener('click', (e) => {
      const target = e.target;
      if (!target || !target.closest) return;
      const inMoreMenu = Boolean(navMoreDropdownWrap && navMoreDropdownWrap.contains(target));
      const inMobileSheet = Boolean(target.closest('#mobileMoreSheet') || target.closest('#btnMobNavAbout'));
      if (
        !target.closest('#navLangDropdownWrap') &&
        !inMoreMenu &&
        !inMobileSheet &&
        !target.closest('#targetLangDropdownWrap') &&
        !target.closest('#homeThemeDropdownWrap')
      ) {
        const sheetWasOpen = Boolean(mobileMoreSheet && !mobileMoreSheet.classList.contains('hidden'));
        closeAllHomeDropdowns();
        if (sheetWasOpen) syncMobileBottomNavUI();
      }
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        const sheetWasOpen = Boolean(mobileMoreSheet && !mobileMoreSheet.classList.contains('hidden'));
        closeAllHomeDropdowns();
        if (sheetWasOpen) syncMobileBottomNavUI();
      }
    });
    _resizeBound = true;
  }

  if (btnNavMoreToggle && navMoreDropdownMenu) {
    btnNavMoreToggle.addEventListener('click', (e) => {
      e.stopPropagation();
      const willOpen = navMoreDropdownMenu.classList.contains('hidden');
      closeAllHomeDropdowns();
      if (willOpen) {
        navMoreDropdownMenu.dir = isRtlUI() ? 'rtl' : 'ltr';
        navMoreDropdownMenu.classList.remove('hidden');
        btnNavMoreToggle.setAttribute('aria-expanded', 'true');
      }
    });
  }

  [btnNavStats, btnNavLeaderboard, btnNavAdmin].forEach(el => {
    if (!el) return;
    el.addEventListener('click', () => {
      closeAllHomeDropdowns();
      requestAnimationFrame(() => syncMobileBottomNavUI());
    });
  });

  if (btnNavLangToggle && navLangDropdownMenu) {
    btnNavLangToggle.addEventListener('click', (e) => {
      e.stopPropagation();
      const willOpen = navLangDropdownMenu.classList.contains('hidden');
      closeAllHomeDropdowns();
      if (willOpen) {
        navLangDropdownMenu.classList.remove('hidden');
        btnNavLangToggle.setAttribute('aria-expanded', 'true');
      }
    });
  }

  if (btnTargetLangDropdown && targetLangDropdownMenu) {
    btnTargetLangDropdown.addEventListener('click', (e) => {
      e.stopPropagation();
      const willOpen = targetLangDropdownMenu.classList.contains('hidden');
      closeAllHomeDropdowns();
      if (willOpen) {
        targetLangDropdownMenu.classList.remove('hidden');
        btnTargetLangDropdown.setAttribute('aria-expanded', 'true');
        const langCard = targetLangDropdownWrap && targetLangDropdownWrap.closest('.home-lang-card');
        if (langCard) langCard.classList.add('dropdown-open');
      }
    });
  }

  if (btnHomeThemeDropdown && homeThemeDropdownMenu) {
    btnHomeThemeDropdown.addEventListener('click', (e) => {
      e.stopPropagation();
      const willOpen = homeThemeDropdownMenu.classList.contains('hidden');
      closeAllHomeDropdowns();
      if (willOpen) {
        homeThemeDropdownMenu.classList.remove('hidden');
        btnHomeThemeDropdown.setAttribute('aria-expanded', 'true');
        const langCard = homeThemeDropdownWrap && homeThemeDropdownWrap.closest('.home-lang-card');
        if (langCard) langCard.classList.add('dropdown-open');
      }
    });
  }

  if (homeLevelPills) {
    homeLevelPills.addEventListener('click', (e) => {
      const btn = e.target && e.target.closest && e.target.closest('[data-home-level]');
      if (!btn) return;
      const lvl = btn.dataset.homeLevel;
      state.homeLevelFilter = state.homeLevelFilter === lvl ? 'all' : lvl;
      if (state.homeLevelFilter !== 'all') {
        const allCourses = getCoursesForTargetLang(state.targetLang);
        const matched = allCourses.filter(c => courseMatchesLevelFilter(c, state.homeLevelFilter));
        const { course: activeCourse } = getActiveSelection();
        if (matched.length > 0 && (!activeCourse || !courseMatchesLevelFilter(activeCourse, state.homeLevelFilter))) {
          selectCourseLesson(matched[0].id, 0, 0, false);
        }
      }
      renderDesktopLevelPills();
      renderDesktopThemeDropdown();
      renderHomeQuickStartGrid();
      btn.blur();
    });
  }

  if (btnMissionLaunch) {
    btnMissionLaunch.addEventListener('click', () => {
      launchFromTitleScreen();
      btnMissionLaunch.blur();
    });
  }

  if (btnMissionDailyGoal) {
    btnMissionDailyGoal.addEventListener('click', () => {
      sound.init();
      openStatsModal();
      btnMissionDailyGoal.blur();
    });
  }
  btnLangMode.addEventListener('click', () => {
    const idx = state.nativeLangModes.findIndex(m => m.id === state.nativeLang);
    const nextMode = state.nativeLangModes[(idx + 1) % state.nativeLangModes.length];
    setNativeLanguage(nextMode.id);
    btnLangMode.blur();
  });

  document.querySelectorAll('.native-lang-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      setNativeLanguage(btn.dataset.nativeLang);
      btn.blur();
    });
  });

  // Переключение Фильтра 1 (Я учу)
  document.querySelectorAll('.target-lang-pill').forEach(btn => {
    btn.addEventListener('click', () => {
      setTargetLanguage(btn.dataset.targetLang);
      btn.blur();
    });
  });

  if (btnTargetLangHud) {
    btnTargetLangHud.addEventListener('click', () => {
      const order = ALL_LANG_CODES;
      const next = order[(order.indexOf(state.targetLang) + 1) % order.length];
      setTargetLanguage(next);
      if (state.screenMode === 'play') {
        showLevelIntroOverlay();
      }
      btnTargetLangHud.blur();
    });
  }

  [homeBrandLogo, btnNavHome].forEach(el => {
    if (!el) return;
    el.addEventListener('click', () => {
      if (state.decksOpenedFromPlay) {
        returnToTitleScreen();
      } else if (state.homeSubView !== 'home') {
        switchHomeSubView('home');
      } else if (arcadeTitleScreen) {
        arcadeTitleScreen.scrollTo({ top: 0, behavior: 'smooth' });
      }
      if (el.blur) el.blur();
    });
  });

  if (btnNavPlay) {
    btnNavPlay.addEventListener('click', () => {
      closeAllHomeDropdowns();
      launchFromTitleScreen();
      btnNavPlay.blur();
    });
  }

  if (btnNavAbout) {
    btnNavAbout.addEventListener('click', () => {
      sound.init();
      closeAllTopDialogs();
      switchHomeSubView('about');
      btnNavAbout.blur();
    });
  }

  [btnNavBlog, btnFooterBlog].forEach(el => {
    if (!el) return;
    el.addEventListener('click', () => {
      sound.init();
      closeAllTopDialogs();
      openBlogPage();
      if (el.blur) el.blur();
    });
  });

  [btnNavSurvey, btnFooterSurvey].forEach(el => {
    if (!el) return;
    el.addEventListener('click', () => {
      sound.init();
      closeAllTopDialogs();
      openSurveyPage();
      if (el.blur) el.blur();
    });
  });

  if (btnNavAuth) {
    btnNavAuth.addEventListener('click', () => {
      sound.init();
      closeAllTopDialogs();
      openAuthPage();
      btnNavAuth.blur();
    });
  }

  if (btnHomeFsrsReview) {
    btnHomeFsrsReview.addEventListener('click', () => {
      launchFsrsReviewDrill();
      btnHomeFsrsReview.blur();
    });
  }

  if (btnFooterAboutFsrs) {
    btnFooterAboutFsrs.addEventListener('click', () => {
      sound.init();
      closeAllTopDialogs();
      openAboutPage('fsrs');
      btnFooterAboutFsrs.blur();
    });
  }

  if (btnOpenCookiePrefs) {
    btnOpenCookiePrefs.addEventListener('click', () => {
      openCookiePrefsModal();
      btnOpenCookiePrefs.blur();
    });
  }

  if (btnHudLangPair) {
    btnHudLangPair.addEventListener('click', (e) => {
      sound.init();
      if (e.shiftKey) {
        const order = ALL_LANG_CODES;
        const nextT = order[(order.indexOf(state.targetLang) + 1) % order.length];
        setTargetLanguage(nextT);
        showLevelIntroOverlay();
      } else {
        const idx = state.nativeLangModes.findIndex(m => m.id === state.nativeLang);
        const nextMode = state.nativeLangModes[(idx + 1) % state.nativeLangModes.length];
        setNativeLanguage(nextMode.id);
      }
      btnHudLangPair.blur();
    });
  }

  if (btnMobNavHome) {
    btnMobNavHome.addEventListener('click', () => {
      sound.init();
      closeAllHomeDropdowns();
      closeAllTopDialogs();
      if (state.decksOpenedFromPlay) {
        returnToTitleScreen();
      } else if (state.homeSubView !== 'home') {
        switchHomeSubView('home');
      } else if (arcadeTitleScreen) {
        arcadeTitleScreen.scrollTo({ top: 0, behavior: 'smooth' });
      }
      syncMobileBottomNavUI('home');
      btnMobNavHome.blur();
    });
  }

  if (btnMobNavPlay) {
    btnMobNavPlay.addEventListener('click', () => {
      sound.init();
      closeAllHomeDropdowns();
      closeAllTopDialogs();
      launchFromTitleScreen();
      btnMobNavPlay.blur();
    });
  }

  if (btnMobNavDecks) {
    btnMobNavDecks.addEventListener('click', () => {
      sound.init();
      closeAllHomeDropdowns();
      closeAllTopDialogs();
      openDecksPage({ sourceFilter: 'all', onlyFavorites: false });
      syncMobileBottomNavUI('decks');
      btnMobNavDecks.blur();
    });
  }

  if (btnMobNavStats) {
    btnMobNavStats.addEventListener('click', () => {
      sound.init();
      closeAllHomeDropdowns();
      if (gameSettingsDialog && gameSettingsDialog.open) gameSettingsDialog.close();
      openStatsModal();
      btnMobNavStats.blur();
    });
  }

  if (btnMobNavAbout) {
    btnMobNavAbout.addEventListener('click', (e) => {
      e.stopPropagation();
      sound.init();
      closeAllTopDialogs();
      toggleMobileMoreSheet();
      btnMobNavAbout.blur();
    });
  }

  [mobileMoreBackdrop, btnCloseMobMoreSheet].forEach(el => {
    if (!el) return;
    el.addEventListener('click', () => {
      closeMobileMoreSheet();
      syncMobileBottomNavUI();
    });
  });

  if (btnMobSheetBlog) {
    btnMobSheetBlog.addEventListener('click', () => {
      sound.init();
      closeMobileMoreSheet();
      closeAllTopDialogs();
      openBlogPage();
      btnMobSheetBlog.blur();
    });
  }

  if (btnMobSheetSurvey) {
    btnMobSheetSurvey.addEventListener('click', () => {
      sound.init();
      closeMobileMoreSheet();
      closeAllTopDialogs();
      openSurveyPage();
      btnMobSheetSurvey.blur();
    });
  }

  if (btnMobSheetLeaderboard) {
    btnMobSheetLeaderboard.addEventListener('click', () => {
      sound.init();
      closeMobileMoreSheet();
      closeAllTopDialogs();
      openLeaderboardModal();
      btnMobSheetLeaderboard.blur();
    });
  }

  if (btnMobSheetAbout) {
    btnMobSheetAbout.addEventListener('click', () => {
      sound.init();
      closeMobileMoreSheet();
      closeAllTopDialogs();
      switchHomeSubView('about');
      btnMobSheetAbout.blur();
    });
  }

  if (btnMobSheetSettings) {
    btnMobSheetSettings.addEventListener('click', () => {
      sound.init();
      closeMobileMoreSheet();
      closeAllTopDialogs();
      openGameSettingsModal();
      btnMobSheetSettings.blur();
    });
  }

  bindInteractiveStep(homeStepItem1, () => openDecksPage({ sourceFilter: 'all' }));
  bindInteractiveStep(homeStepItem2, () => launchFromTitleScreen());
  bindInteractiveStep(homeStepItem3, () => openGameSettingsModal());

  // Мобильная панель быстрого выбора языка интерфейса и изучаемого языка
  if (btnMobHomeNativeLang) {
    btnMobHomeNativeLang.addEventListener('click', () => {
      sound.init();
      openMobileLangPicker('native');
      btnMobHomeNativeLang.blur();
    });
  }
  if (btnMobHomeTargetLang) {
    btnMobHomeTargetLang.addEventListener('click', () => {
      sound.init();
      openMobileLangPicker('target');
      btnMobHomeTargetLang.blur();
    });
  }
  if (btnCloseMobLangPicker && mobileLangPickerDialog) {
    btnCloseMobLangPicker.addEventListener('click', () => {
      mobileLangPickerDialog.close();
    });
  }
  if (mobileLangPickerDialog) {
    mobileLangPickerDialog.addEventListener('click', (e) => {
      if (e.target === mobileLangPickerDialog) {
        mobileLangPickerDialog.close();
      }
    });
  }
  if (btnMobLangMoreCustom) {
    btnMobLangMoreCustom.addEventListener('click', () => {
      sound.init();
      if (mobileLangPickerDialog && mobileLangPickerDialog.open) {
        mobileLangPickerDialog.close();
      }
      openCustomWordsModal('anki');
      btnMobLangMoreCustom.blur();
    });
  }

  [
    courseBrowserDialog,
    customWordsDialog,
    dictDialog,
    gameSettingsDialog,
    statsDialog,
    leaderboardDialog,
    mobileLangPickerDialog
  ].forEach(dlg => {
    if (!dlg) return;
    dlg.addEventListener('close', resumePlayIfAllDialogsClosed);
  });
}

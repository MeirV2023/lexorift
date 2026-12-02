// ============================================================================
// LEXORIFT · Composition Root (Точка входа приложения — SOLID / DIP)
// Связывает шину событий EventBus, доменные сервисы, игровой движок и UI-контроллеры.
// ============================================================================

import { bus, registerActions } from './core/events.js';
import { AnkiImporter } from './anki/index.js';
import { state } from './state/store.js';
import {
  ensureValidCourseSelection,
  getActiveSelection,
  resolveLessonBaseWords
} from './domain/catalog-service.js';
import {
  centerOverlay,
  dictDialog,
  dictSearchInput,
  statsDialog
} from './ui/dom.js';
import { resizeCanvas, measureWordCapsule } from './engine/arena-physics.js';
import { renderWeaponSelectors } from './engine/weapon-vfx.js';
import {
  launchFromTitleScreen,
  returnToTitleScreen,
  seedTitleDemoWords
} from './engine/promo-autopilot.js';
import {
  renderTouchKeyboard,
  selectCourseLesson,
  refreshOverlayContent,
  showLevelIntroOverlay,
  startLevelNow,
  launchFsrsReviewDrill,
  spawnNextWord,
  gameLoop,
  bindGameplayEvents
} from './engine/gameplay.js';
import {
  updatePilotRankUI,
  updateTodayLearnedUI,
  renderHomeDashboardWidgets,
  refreshHitSpotlightPinState,
  updateHitSpotlightCard,
  updateLearnedProgressUI,
  updatePinnedCountUI,
  rerenderKillFeed
} from './ui/hud-widgets.js';
import {
  openDecksPage,
  resumeBattleFromDecksPage,
  renderDecksPage,
  openCourseCatalogModal,
  bindDecksPageEvents
} from './ui/decks-page.js';
import {
  onTtsStatusChanged,
  openCustomWordsModal,
  renderFullDictionary,
  openDictionaryModal,
  renderGameSettingsModal,
  openGameSettingsModal,
  renderStatsModal,
  openStatsModal,
  openLeaderboardModal,
  bindModalEvents
} from './ui/modals.js';
import {
  openAdminStudio,
  fetchAndMergeCloudAdminCatalog,
  renderAdminStudio,
  bindAdminStudioEvents
} from './ui/admin-studio.js';
import {
  openAboutPage,
  renderAboutPage,
  bindAboutPageEvents
} from './ui/about-page.js';
import {
  openAuthPage,
  renderAuthPage,
  bindAuthPageEvents,
  updateAuthNavButton
} from './ui/auth-page.js';
import {
  bindAuthNudgeEvents,
  hideAllAuthNudges,
  markRecentUnlockedWeapon,
  renderOverlayAuthNudge,
  showFloatingAuthNudge
} from './ui/auth-nudge.js';
import {
  openBlogPage,
  renderBlogPage,
  bindBlogPageEvents
} from './ui/blog-page.js';
import {
  openSurveyPage,
  renderSurveyPage,
  bindSurveyPageEvents
} from './ui/survey-page.js';
import {
  shouldShowFirstTimeOnboarding,
  openOnboardingWizard,
  renderOnboardingWizard,
  bindOnboardingWizardEvents
} from './ui/onboarding-wizard.js';
import {
  captureLandingAttribution,
  trackFunnelEvent
} from './services/analytics-service.js';
import {
  fetchAuthRuntimeConfig,
  scheduleAuthCloudSync
} from './services/auth-service.js';
import {
  initCookieConsent,
  openCookiePrefsModal
} from './ui/cookie-consent.js';
import {
  setNativeLanguage,
  setTargetLanguage,
  applyStaticUILocalization,
  syncMobileBottomNavUI,
  switchHomeSubView,
  resumePlayIfAllDialogsClosed,
  bindNavigationEvents
} from './ui/navigation-i18n.js';

// 1. Восстанавливаем режим экранной клавиатуры на ПК
if (state.desktopKbdOpen) {
  document.body.classList.add('desktop-kbd-open');
}

// 2. Регистрируем команды межмодульной навигации (устраняет циклические зависимости — DIP)
registerActions({
  spawnNextWord,
  startLevelNow,
  launchFsrsReviewDrill,
  selectCourseLesson,
  launchFromTitleScreen,
  returnToTitleScreen,
  showLevelIntroOverlay,
  openDecksPage,
  renderDecksPage,
  resumeBattleFromDecksPage,
  openCourseCatalogModal,
  openCustomWordsModal,
  openDictionaryModal,
  renderGameSettingsModal,
  openGameSettingsModal,
  openStatsModal,
  openLeaderboardModal,
  openAdminStudio,
  renderAdminStudio,
  openAboutPage,
  renderAboutPage,
  openAuthPage,
  renderAuthPage,
  renderOverlayAuthNudge,
  showFloatingAuthNudge,
  openBlogPage,
  renderBlogPage,
  openSurveyPage,
  renderSurveyPage,
  openOnboardingWizard,
  renderOnboardingWizard,
  openCookiePrefsModal,
  setNativeLanguage,
  setTargetLanguage,
  applyStaticUILocalization,
  syncMobileBottomNavUI,
  switchHomeSubView,
  resumePlayIfAllDialogsClosed
});

// 3. Реактивные подписки UI на события домена и сервисов (OCP)
bus.on('pins:changed', () => {
  updatePinnedCountUI();
  rerenderKillFeed();
  refreshHitSpotlightPinState();
  if (centerOverlay && !centerOverlay.classList.contains('hidden')) {
    refreshOverlayContent();
  }
  if (dictDialog && dictDialog.open) {
    renderFullDictionary(dictSearchInput ? dictSearchInput.value : '');
  }
  if (state.homeSubView === 'decks') {
    renderDecksPage();
  } else if (state.homeSubView === 'blog') {
    renderBlogPage();
  }
});

bus.on('learned:updated', ({ alreadyKnown, newlyUnlocked } = {}) => {
  scheduleAuthCloudSync();
  if (alreadyKnown) {
    updateTodayLearnedUI();
    renderHomeDashboardWidgets();
    if (state.homeSubView === 'decks') renderDecksPage();
    return;
  }
  if (newlyUnlocked) {
    markRecentUnlockedWeapon(newlyUnlocked);
    trackFunnelEvent('lexorift_weapon_unlocked', {
      weapon_id: newlyUnlocked.id || '',
      unlock_words: newlyUnlocked.unlockWords || 0,
      target_lang: state.targetLang,
      is_guest: !state.authUser
    });
  }
  renderWeaponSelectors();
  updateLearnedProgressUI();
  updateTodayLearnedUI();
  updatePilotRankUI();
  renderHomeDashboardWidgets();
  if (state.homeSubView === 'decks') {
    renderDecksPage();
  } else if (state.homeSubView === 'blog') {
    renderBlogPage();
  }
});

bus.on('favorites:changed', () => {
  if (state.homeSubView === 'decks') {
    renderDecksPage();
  } else if (state.homeSubView === 'blog') {
    renderBlogPage();
  }
});

bus.on('tts:status', () => {
  onTtsStatusChanged();
});

bus.on('tts:quota_exceeded', ({ tier } = {}) => {
  trackFunnelEvent('lexorift_tts_quota_hit', {
    tier: tier || 'guest',
    target_lang: state.targetLang
  });
  if (!state.authUser && (tier || 'guest') === 'guest') {
    showFloatingAuthNudge('tts_quota');
  }
});

bus.on('fsrs:changed', () => {
  scheduleAuthCloudSync();
  renderHomeDashboardWidgets();
  if (statsDialog && statsDialog.open) {
    renderStatsModal();
  }
  if (dictDialog && dictDialog.open) {
    renderFullDictionary(dictSearchInput ? dictSearchInput.value : '');
  }
  if (state.homeSubView === 'about') {
    renderAboutPage();
  }
});

bus.on('auth:changed', () => {
  updateAuthNavButton();
  renderHomeDashboardWidgets();
  if (state.authUser) {
    hideAllAuthNudges();
  } else {
    renderOverlayAuthNudge();
  }
  if (state.homeSubView === 'auth') {
    renderAuthPage();
  }
});

// 4. Подключаем обработчики событий всех независимых контроллеров
captureLandingAttribution();
bindGameplayEvents();
bindDecksPageEvents();
bindModalEvents();
bindAdminStudioEvents();
bindAboutPageEvents();
bindAuthPageEvents();
bindAuthNudgeEvents();
bindBlogPageEvents();
bindSurveyPageEvents();
bindOnboardingWizardEvents();
bindNavigationEvents();
initCookieConsent();
updateAuthNavButton();
fetchAuthRuntimeConfig().then(() => {
  updateAuthNavButton();
  if (state.homeSubView === 'auth') renderAuthPage();
});

// 5. Асинхронная инициализация пользовательских колод, облачного каталога и 60 FPS цикла
async function initGame() {
  const showOnboarding = shouldShowFirstTimeOnboarding();
  if (showOnboarding) {
    openOnboardingWizard({ initialStep: 1 });
  }
  resizeCanvas();
  requestAnimationFrame(gameLoop);

  if (AnkiImporter) {
    state.userCourses = await AnkiImporter.loadUserCourses();
  }
  await fetchAndMergeCloudAdminCatalog();
  ensureValidCourseSelection();
  renderTouchKeyboard();
  setTargetLanguage(state.targetLang);
  setNativeLanguage(state.nativeLang);

  const sel = getActiveSelection();
  if (sel.course && sel.mod && sel.lesson) {
    const startWords = resolveLessonBaseWords(sel.course, sel.mod, sel.lesson, state.activeLessonIndex);
    if (startWords.length > 0) {
      updateHitSpotlightCard(startWords[0], false);
    }
  }

  updatePilotRankUI();
  renderHomeDashboardWidgets();

  if (document.body.classList.contains('onboarding-active')) {
    renderOnboardingWizard();
  }

  resizeCanvas();
  requestAnimationFrame(() => {
    resizeCanvas();
    if (!document.body.classList.contains('onboarding-active')) {
      seedTitleDemoWords();
    }
  });

  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => {
      for (const list of [state.activeWords, state.demoWords]) {
        for (const w of list) {
          const dims = measureWordCapsule(w.text, w.entry);
          w.boxW = dims.boxW;
          w.boxH = dims.boxH;
        }
      }
    }).catch(() => {});
  }
}

initGame();

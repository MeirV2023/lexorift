// Контроллеры модальных окон (<dialog>): Anki .apkg, TTS, Словарь, Профиль, Статистика и Рейтинг (SRP)
import { actions } from '../core/events.js';
import { escapeHtml } from '../core/utils.js';
import { TARGET_LANG_META } from '../config/constants.js';
import { WEAPONS } from '../config/weapons.js';
import { AnkiImporter } from '../anki/index.js';
import { trackFunnelEvent } from '../services/analytics-service.js';
import { sound } from '../services/sound-engine.js';
import { ttsManager } from '../services/tts-service.js';
import {
  dailyProgress,
  getDifficultyDisplayLabel,
  getPinnedEntriesForTargetLang,
  getWordTranslation,
  isEntryPinned,
  isRtlTargetLang,
  isRtlTranslation,
  isWeaponUnlocked,
  learnedWordsSet,
  state,
  t,
  todayLearnedSet
} from '../state/store.js';
import {
  getActiveSelection,
  getAllWordsInCourse,
  getAllWordsInTargetLang,
  getMergedLeaderboardEntries
} from '../domain/catalog-service.js';
import { getFsrsSummaryForTargetLang } from '../domain/fsrs-service.js';
import {
  achievementsGrid,
  ankiAutoMapBanner,
  ankiBackSelect,
  ankiDeckTitleInput,
  ankiDropzone,
  ankiFileInput,
  ankiFrontSelect,
  ankiImportPane,
  ankiManualColsDetails,
  ankiParseStatus,
  ankiPreviewBox,
  ankiSampleCards,
  btnCloseCatalog,
  btnCloseCustom,
  btnCloseDict,
  btnCloseGameSettings,
  btnCloseLeaderboardDialog,
  btnCloseStatsDialog,
  btnConfirmAnkiImport,
  btnDecksImportAnki,
  btnDictOnlyPinned,
  btnDownloadSampleApkg,
  btnFooterAnki,
  btnHomeSettings,
  btnHomeStreakChip,
  btnHudGameSettings,
  btnLaunchFsrsFromStats,
  btnMobHudSettings,
  btnNavLeaderboard,
  btnNavStats,
  btnOpenAdminFromSettings,
  btnOpenAnkiFromCatalog,
  btnOpenAnkiFromSettings,
  btnOpenAuthFromSettings,
  btnOpenBlogFromSettings,
  btnOpenCustom,
  btnOpenDictFromSettings,
  btnOpenLeaderboardCard,
  btnOpenLeaderboardFromSettings,
  btnOpenLeaderboardFromStats,
  btnOpenOnboardingFromSettings,
  btnOpenStatsCard,
  btnOpenStatsFromSettings,
  btnOpenSurveyFromSettings,
  btnOpenTtsSettings,
  btnOpenVoiceFromSettings,
  btnQuickStartAnki,
  btnSaveAnkiToDecks,
  btnSaveCustomWords,
  btnSettingsToggleArticle,
  btnSettingsToggleKbd,
  btnSidebarAnki,
  btnSidebarGameSettings,
  btnSwapAnkiCols,
  btnTitleCustom,
  btnTitleDict,
  btnTitleVoice,
  btnAnkiSyncAuthHint,
  centerOverlay,
  courseBrowserDialog,
  customWordsDialog,
  customWordsInput,
  dictDialog,
  dictFullList,
  dictSearchInput,
  gameSettingsDialog,
  gameSettingsDialogTitle,
  labelAchievementsHeading,
  labelLaunchFsrsFromStats,
  labelOpenLeaderFromStats,
  labelSettingArticle,
  labelSettingDesktopKbd,
  labelSettingDictBtn,
  labelSettingNativeLang,
  labelSettingSpeed,
  labelSettingTargetLang,
  labelSettingVoiceStudio,
  labelSettingWeapon,
  labelSettingsAdminBtn,
  labelSettingsAnkiBtn,
  labelSettingsBlogBtn,
  labelSettingsLeaderboardBtn,
  labelSettingsOnboardingBtn,
  labelSettingsStatsBtn,
  labelSettingsSurveyBtn,
  leaderboardDialog,
  leaderboardDialogTitle,
  leaderboardFullList,
  manualDeckTitleInput,
  manualImportPane,
  pilotRankPill,
  settingsPilotRankLabel,
  settingsPilotSubStats,
  settingsSpeedGroup,
  statsDialog,
  statsDialogTitle,
  statsModalGrid,
  tabImportAnki,
  tabImportManual
} from './dom.js';
import { renderWeaponSelectors } from '../engine/weapon-vfx.js';
import { launchFromTitleScreen } from '../engine/promo-autopilot.js';
import {
  applySpeedPresetByIndex,
  renderWordsPreviewList,
  selectCourseLesson,
  startLevelNow,
  toggleArticleTypingMode,
  toggleDesktopKeyboard
} from '../engine/gameplay.js';
import { openDecksPage } from './decks-page.js';

export function onTtsStatusChanged() {
  const tr = t();
  if (btnOpenTtsSettings) {
    btnOpenTtsSettings.classList.toggle('active', ttsManager.enabled);
    btnOpenTtsSettings.setAttribute('aria-pressed', ttsManager.enabled ? 'true' : 'false');
    const cleanTitle = (tr.settingVoiceStudio || tr.featVoice || 'Audio').replace(/:\s*$/, '');
    btnOpenTtsSettings.title = `${cleanTitle}: ${ttsManager.enabled ? tr.ttsOn : tr.ttsOff}`;
    const srText = ttsManager.enabled ? tr.ttsOn : tr.ttsOff;
    btnOpenTtsSettings.innerHTML = `${ttsManager.enabled ? '🔊' : '🔇'}<span class="sr-only" id="hudTtsBadge">${escapeHtml(srText)}</span>`;
  }
  if (btnOpenVoiceFromSettings) {
    btnOpenVoiceFromSettings.textContent = ttsManager.enabled ? tr.ttsOn : tr.ttsOff;
    btnOpenVoiceFromSettings.classList.toggle('active', ttsManager.enabled);
    btnOpenVoiceFromSettings.setAttribute('aria-pressed', ttsManager.enabled ? 'true' : 'false');
  }
}


export function switchImportTab(tabId) {
  const isAnki = tabId === 'anki';
  if (tabImportAnki) tabImportAnki.classList.toggle('active', isAnki);
  if (tabImportManual) tabImportManual.classList.toggle('active', !isAnki);
  if (ankiImportPane) ankiImportPane.classList.toggle('hidden', !isAnki);
  if (manualImportPane) manualImportPane.classList.toggle('hidden', isAnki);
}

export function setImportTargetLang(langCode) {
  if (!TARGET_LANG_META[langCode]) return;
  state.importTargetLang = langCode;
  document.querySelectorAll('.import-tlang-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.importLang === langCode);
  });
  if (state.parsedAnkiData) {
    renderAnkiPreviewCards();
  }
}

export function extractAnkiWordsForCurrentPreview(data) {
  if (!data || !AnkiImporter) return [];
  const frontIdx = Number(ankiFrontSelect ? ankiFrontSelect.value : 0) || 0;
  const backIdx = Number(ankiBackSelect ? ankiBackSelect.value : 1) || 1;
  const manualOverride = state.ankiManualOverride ? { frontIdx, backIdx } : null;
  if (AnkiImporter.extractNormalizedWordsFromParsedDeck) {
    return AnkiImporter.extractNormalizedWordsFromParsedDeck(data, state.importTargetLang, manualOverride);
  }
  return (data.rows || [])
    .map(r => AnkiImporter.normalizeCardToWordEntry(r[frontIdx], r[backIdx], state.importTargetLang, r[2] || ''))
    .filter(Boolean);
}

export function renderAnkiPreviewCards() {
  const data = state.parsedAnkiData;
  if (!data || !ankiSampleCards) return;
  const tr = t();

  const normalizedWords = extractAnkiWordsForCurrentPreview(data);
  const validCount = normalizedWords.length;
  const previewItems = normalizedWords.slice(0, 8);

  if (ankiAutoMapBanner) {
    if (data.autoMapped && !state.ankiManualOverride && validCount > 0) {
      ankiAutoMapBanner.textContent = tr.ankiAutoMappedBanner(
        validCount,
        data.modelCount || 1,
        data.subdeckCount || 1
      );
      ankiAutoMapBanner.classList.remove('hidden');
    } else {
      ankiAutoMapBanner.classList.add('hidden');
    }
  }

  ankiSampleCards.innerHTML = '';
  previewItems.forEach(item => {
    const rowEl = document.createElement('div');
    rowEl.className = 'anki-preview-item';
    const transText = getWordTranslation(item);
    const rtlAttr = isRtlTranslation(item) ? ' dir="rtl"' : ' dir="ltr"';
    const wordDir = isRtlTargetLang(state.importTargetLang) ? 'rtl' : 'ltr';
    rowEl.innerHTML = `
      <strong style="color:#fff; font-family: var(--font-ui);" dir="${wordDir}">${escapeHtml(item.raw)}</strong>
      <span style="color: var(--accent-amber); font-weight: 600;"${rtlAttr}>${escapeHtml(transText)}</span>
    `;
    ankiSampleCards.appendChild(rowEl);
  });

  if (btnConfirmAnkiImport) {
    btnConfirmAnkiImport.textContent = tr.ankiConfirmBtn(validCount);
    btnConfirmAnkiImport.disabled = validCount === 0;
  }
  if (btnSaveAnkiToDecks) {
    btnSaveAnkiToDecks.textContent = tr.ankiSaveToDecksBtn;
    btnSaveAnkiToDecks.disabled = validCount === 0;
  }
}

export async function handleAnkiFileSelected(file) {
  if (!file) return;
  ankiParseStatus.classList.remove('error');
  ankiParseStatus.textContent = '⏳ ...';
  ankiPreviewBox.classList.add('hidden');
  state.ankiManualOverride = false;

  try {
    const parsed = await AnkiImporter.parseUploadedDeckFile(file);
    state.parsedAnkiData = parsed;
    state.ankiManualOverride = false;

    if (parsed.detectedTargetLang && TARGET_LANG_META[parsed.detectedTargetLang]) {
      setImportTargetLang(parsed.detectedTargetLang);
    }

    ankiDeckTitleInput.value = parsed.deckName;
    ankiFrontSelect.innerHTML = '';
    ankiBackSelect.innerHTML = '';

    parsed.fieldNames.forEach((fName, idx) => {
      const opt1 = document.createElement('option');
      opt1.value = String(idx);
      opt1.textContent = `${idx + 1}. ${fName}`;
      ankiFrontSelect.appendChild(opt1);

      const opt2 = document.createElement('option');
      opt2.value = String(idx);
      opt2.textContent = `${idx + 1}. ${fName}`;
      ankiBackSelect.appendChild(opt2);
    });

    const defFront = typeof parsed.detectedFrontIdx === 'number' ? parsed.detectedFrontIdx : 0;
    const defBack = typeof parsed.detectedBackIdx === 'number'
      ? parsed.detectedBackIdx
      : (parsed.fieldNames.length > 1 ? 1 : 0);
    ankiFrontSelect.value = String(defFront);
    ankiBackSelect.value = String(defBack);

    if (ankiManualColsDetails) {
      ankiManualColsDetails.open = !parsed.autoMapped;
    }

    const countNum = Array.isArray(parsed.autoCards) && parsed.autoCards.length > 0
      ? parsed.autoCards.length
      : parsed.rows.length;
    ankiParseStatus.textContent = t().ankiParsedOk(countNum);
    ankiPreviewBox.classList.remove('hidden');
    renderAnkiPreviewCards();
  } catch (err) {
    ankiParseStatus.classList.add('error');
    ankiParseStatus.textContent = `⚠️ ${err && err.message ? err.message : 'Ошибка чтения файла'}`;
  }
}

export function openCustomWordsModal(defaultTab = 'anki') {
  if (state.running && !state.paused) state.paused = true;
  setImportTargetLang(state.targetLang);
  switchImportTab(defaultTab);
  customWordsDialog.showModal();
}

export async function finalizeAndLaunchUserCourse(userCourse, openOnDecksPage = false) {
  await AnkiImporter.saveUserCourse(userCourse);
  state.userCourses = [userCourse, ...state.userCourses.filter(c => c.id !== userCourse.id)];
  customWordsDialog.close();

  const totalImportedWords = getAllWordsInCourse(userCourse).length;
  const importedTitle = (userCourse.titles && (userCourse.titles[state.nativeLang] || userCourse.titles.en || userCourse.titles.ru)) || 'Anki Deck';
  trackFunnelEvent('lexorift_anki_import', {
    origin_type: userCourse.originType || 'custom',
    target_lang: userCourse.targetLang || state.targetLang,
    word_count: totalImportedWords,
    is_guest: !state.authUser
  });

  if (state.targetLang !== userCourse.targetLang) {
    actions.setTargetLanguage(userCourse.targetLang);
  }

  selectCourseLesson(userCourse.id, 0, 0, false);

  if (openOnDecksPage) {
    openDecksPage({
      sourceFilter: 'all',
      navMode: 'decks',
      openCourseId: userCourse.id
    });
    if (!state.authUser) {
      actions.showFloatingAuthNudge('anki_import', { deckTitle: importedTitle });
    }
    return;
  }

  if (state.screenMode === 'title') {
    launchFromTitleScreen();
  } else {
    startLevelNow();
  }
  if (!state.authUser) {
    actions.showFloatingAuthNudge('anki_import', { deckTitle: importedTitle });
  }
}

export async function buildAndImportCurrentAnkiDeck(openOnDecksPage = false) {
  const data = state.parsedAnkiData;
  if (!data) return;
  const words = extractAnkiWordsForCurrentPreview(data);
  if (words.length === 0) return;

  const deckTitle = (ankiDeckTitleInput && ankiDeckTitleInput.value.trim()) || data.deckName || 'Anki Deck';
  const userCourse = AnkiImporter.buildUserCourse({
    title: deckTitle,
    targetLang: state.importTargetLang,
    originType: 'anki',
    levelTag: data.levelTag || undefined,
    words,
    lessonSize: 12
  });

  await finalizeAndLaunchUserCourse(userCourse, openOnDecksPage);
}

export function renderFullDictionary(filterQuery = '') {
  const { course } = getActiveSelection();
  const allWords = course ? getAllWordsInCourse(course) : getAllWordsInTargetLang(state.targetLang);
  const q = filterQuery.trim().toLowerCase();

  const filtered = allWords.filter(item => {
    if (state.dictOnlyPinned && !isEntryPinned(item)) return false;
    if (!q) return true;
    const trObj = item.translations || {};
    if (
      item.raw.toLowerCase().includes(q) ||
      Object.values(trObj).some(val => typeof val === 'string' && val.toLowerCase().includes(q))
    ) {
      return true;
    }
    return false;
  });
  renderWordsPreviewList(filtered, dictFullList);
}

export function openDictionaryModal() {
  if (state.running && !state.paused) state.paused = true;
  renderFullDictionary(dictSearchInput.value);
  dictDialog.showModal();
}

export function renderGameSettingsModal() {
  if (!gameSettingsDialog) return;
  const tr = t();
  if (gameSettingsDialogTitle) gameSettingsDialogTitle.textContent = tr.gameSettingsTitle;
  if (labelSettingTargetLang && tr.settingTargetLang) labelSettingTargetLang.textContent = tr.settingTargetLang;
  if (labelSettingNativeLang && tr.settingNativeLang) labelSettingNativeLang.textContent = tr.settingNativeLang;
  if (labelSettingWeapon && tr.settingWeapon) labelSettingWeapon.textContent = tr.settingWeapon;
  if (labelSettingsLeaderboardBtn && tr.settingsLeaderboardBtn) labelSettingsLeaderboardBtn.textContent = tr.settingsLeaderboardBtn;
  if (labelSettingsStatsBtn && tr.settingsStatsBtn) labelSettingsStatsBtn.textContent = tr.settingsStatsBtn;
  if (labelSettingsBlogBtn && tr.settingsBlogBtn) labelSettingsBlogBtn.textContent = tr.settingsBlogBtn;
  if (labelSettingsSurveyBtn && tr.settingsSurveyBtn) labelSettingsSurveyBtn.textContent = tr.settingsSurveyBtn;
  if (labelSettingsOnboardingBtn && tr.settingsOnboardingBtn) labelSettingsOnboardingBtn.textContent = tr.settingsOnboardingBtn;
  if (labelSettingsAnkiBtn && tr.settingsAnkiBtn) labelSettingsAnkiBtn.textContent = tr.settingsAnkiBtn;
  if (labelSettingsAdminBtn && tr.settingsAdminBtn) labelSettingsAdminBtn.textContent = tr.settingsAdminBtn;

  const learnedCount = learnedWordsSet.size;
  const ranks = tr.ranks || ['КАДЕТ', 'ПИЛОТ', 'ШТУРМАН', 'КОМАНДОР'];
  const rankIdx = learnedCount >= 65 ? 3 : (learnedCount >= 35 ? 2 : (learnedCount >= 12 ? 1 : 0));
  const bestPts = Math.max(state.highScore, state.score);
  const streakStr = tr.streakDays ? tr.streakDays(dailyProgress.streakDays || 1) : `${dailyProgress.streakDays || 1}d`;
  if (settingsPilotRankLabel) {
    settingsPilotRankLabel.textContent = ranks[rankIdx] || ranks[0];
  }
  if (settingsPilotSubStats) {
    settingsPilotSubStats.textContent = `📖 ${tr.wordsShort(learnedCount)} · 🔥 ${streakStr} · 🏆 ${bestPts.toLocaleString()}`;
  }

  renderWeaponSelectors();

  if (labelSettingSpeed) labelSettingSpeed.textContent = tr.settingSpeed;
  if (labelSettingArticle) labelSettingArticle.textContent = tr.settingArticle;
  if (labelSettingDesktopKbd) labelSettingDesktopKbd.textContent = tr.settingDesktopKbd;
  if (labelSettingVoiceStudio) labelSettingVoiceStudio.textContent = tr.settingVoiceStudio;
  if (btnOpenVoiceFromSettings) {
    btnOpenVoiceFromSettings.textContent = ttsManager.enabled ? tr.ttsOn : tr.ttsOff;
    btnOpenVoiceFromSettings.classList.toggle('active', ttsManager.enabled);
    btnOpenVoiceFromSettings.setAttribute('aria-pressed', ttsManager.enabled ? 'true' : 'false');
  }
  if (labelSettingDictBtn) labelSettingDictBtn.textContent = tr.settingDictLabel;
  if (btnOpenDictFromSettings) btnOpenDictFromSettings.textContent = tr.openDictBtn;

  if (btnSettingsToggleArticle) {
    btnSettingsToggleArticle.textContent = state.typeWithArticle ? tr.articleMode : tr.badgeMode;
    btnSettingsToggleArticle.classList.toggle('active', state.typeWithArticle);
  }
  if (btnSettingsToggleKbd) {
    btnSettingsToggleKbd.textContent = state.desktopKbdOpen ? tr.kbdShown : tr.kbdHidden;
    btnSettingsToggleKbd.classList.toggle('active', state.desktopKbdOpen);
  }

  if (settingsSpeedGroup) {
    settingsSpeedGroup.innerHTML = '';
    state.speedPresets.forEach((sp, idx) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'hud-btn' + (idx === state.speedPresetIndex ? ' active' : '');
      b.textContent = getDifficultyDisplayLabel(idx);
      b.addEventListener('click', () => {
        sound.init();
        applySpeedPresetByIndex(idx);
      });
      settingsSpeedGroup.appendChild(b);
    });
  }
}

export function openGameSettingsModal() {
  if (!gameSettingsDialog) return;
  if (state.running && !state.paused) state.paused = true;
  renderGameSettingsModal();
  gameSettingsDialog.showModal();
  actions.syncMobileBottomNavUI('profile');
}

export function renderStatsModal() {
  if (!statsDialog || !statsModalGrid) return;
  const tr = t();
  if (statsDialogTitle) statsDialogTitle.textContent = tr.statsDialogTitle;
  if (labelOpenLeaderFromStats && tr.openLeaderFromStats) {
    labelOpenLeaderFromStats.textContent = tr.openLeaderFromStats;
  }

  const accPct = state.shotsFired > 0
    ? `${Math.round((state.shotsHit / state.shotsFired) * 100)}%`
    : '100%';
  const unlockedCount = WEAPONS.filter(isWeaponUnlocked).length;
  const pinnedCount = getPinnedEntriesForTargetLang(state.targetLang).length;
  const bestPts = Math.max(state.highScore, state.score);
  const fsrs = getFsrsSummaryForTargetLang(state.targetLang);

  const tiles = [
    { icon: '📖', val: learnedWordsSet.size.toLocaleString(), label: tr.statTotalLearned },
    { icon: '🌱', val: tr.todayWordsVal(todayLearnedSet.size), label: tr.statTodayLearned },
    { icon: '🏆', val: bestPts.toLocaleString(), label: tr.statBestScore },
    { icon: '🔥', val: tr.streakDays(dailyProgress.bestStreakDays || 1), label: tr.statBestStreak },
    { icon: '✅', val: String(state.completedLessonIds.size), label: tr.statLessonsDone },
    { icon: '🎯', val: accPct, label: tr.statAccuracy },
    { icon: '🚀', val: `${unlockedCount} / ${WEAPONS.length}`, label: tr.statUnlockedWeapons },
    { icon: '⭐', val: String(pinnedCount), label: tr.statPinnedCount },
    { icon: '🧠', val: String(fsrs.dueNow), label: tr.statFsrsDue || 'FSRS Due' },
    { icon: '🛡️', val: String(fsrs.mastered), label: tr.statFsrsMastered || 'Long-Term (S≥21d)' },
    { icon: '📈', val: `${fsrs.avgRetentionPct}%`, label: tr.statFsrsRetention || 'FSRS Retention' }
  ];

  if (btnLaunchFsrsFromStats) {
    btnLaunchFsrsFromStats.classList.toggle('hidden', fsrs.dueNow <= 0);
    if (labelLaunchFsrsFromStats && tr.fsrsReviewBtn) {
      labelLaunchFsrsFromStats.textContent = tr.fsrsReviewBtn(fsrs.dueNow);
    }
  }

  statsModalGrid.innerHTML = '';
  tiles.forEach(tItem => {
    const card = document.createElement('div');
    card.className = 'stat-tile-card';
    card.innerHTML = `
      <div class="stat-tile-val">${escapeHtml(tItem.icon)} ${escapeHtml(tItem.val)}</div>
      <div class="stat-tile-label">${escapeHtml(tItem.label)}</div>
    `;
    statsModalGrid.appendChild(card);
  });
}

export function openStatsModal() {
  if (!statsDialog) return;
  if (state.running && !state.paused) state.paused = true;
  renderStatsModal();
  statsDialog.showModal();
  actions.syncMobileBottomNavUI('stats');
}

export function renderLeaderboardModal() {
  if (!leaderboardDialog) return;
  const tr = t();
  if (leaderboardDialogTitle) leaderboardDialogTitle.textContent = tr.leaderboardDialogTitle;
  if (labelAchievementsHeading) labelAchievementsHeading.textContent = tr.achievementsHeading;

  if (leaderboardFullList) {
    leaderboardFullList.innerHTML = '';
    const ranked = getMergedLeaderboardEntries();
    ranked.forEach(row => {
      const rankCls = row.rank === 1 ? 'r1' : (row.rank === 2 ? 'r2' : (row.rank === 3 ? 'r3' : ''));
      const div = document.createElement('div');
      div.className = 'mini-leader-row' + (row.isYou ? ' is-you' : '');
      div.innerHTML = `
        <span class="mini-leader-left">
          <span class="leader-rank-badge ${rankCls}">${row.rank}</span>
          <span class="leader-name">${escapeHtml(row.avatar)} ${escapeHtml(row.name)}</span>
        </span>
        <span class="leader-score">${row.score.toLocaleString()}</span>
      `;
      leaderboardFullList.appendChild(div);
    });
  }

  if (achievementsGrid) {
    const learnedCount = learnedWordsSet.size;
    const achItems = [
      { icon: '🌟', meta: tr.achFirstTen, ok: learnedCount >= 10 },
      { icon: '🚀', meta: tr.achArsenalHalf, ok: learnedCount >= 35 },
      { icon: '⚡', meta: tr.achTeslaMaster, ok: learnedCount >= 50 },
      { icon: '🎯', meta: tr.achCombo8, ok: state.maxCombo >= 8 },
      { icon: '🏅', meta: tr.achLesson3, ok: state.completedLessonIds.size >= 3 },
      { icon: '🗂️', meta: tr.achAnkiDeck, ok: state.userCourses.length > 0 }
    ];
    achievementsGrid.innerHTML = '';
    achItems.forEach(a => {
      const div = document.createElement('div');
      div.className = 'ach-card' + (a.ok ? ' unlocked' : '');
      div.innerHTML = `
        <span class="ach-icon">${a.icon}</span>
        <div>
          <div class="ach-title">${escapeHtml(a.meta.title)}</div>
          <div class="ach-desc">${escapeHtml(a.meta.desc)}</div>
        </div>
      `;
      achievementsGrid.appendChild(div);
    });
  }
}

export function openLeaderboardModal() {
  if (!leaderboardDialog) return;
  if (state.running && !state.paused) state.paused = true;
  renderLeaderboardModal();
  leaderboardDialog.showModal();
  actions.syncMobileBottomNavUI('stats');
}

export function bindModalEvents() {
  if (btnCloseCatalog) {
    btnCloseCatalog.addEventListener('click', () => {
      courseBrowserDialog.close();
      actions.resumePlayIfAllDialogsClosed();
    });
  }

  if (btnOpenAnkiFromCatalog) {
    btnOpenAnkiFromCatalog.addEventListener('click', () => {
      courseBrowserDialog.close();
      openCustomWordsModal('anki');
    });
  }

  // Открытие окна импорта Anki .apkg / Своих слов
  [btnSidebarAnki, btnOpenCustom, btnTitleCustom, btnQuickStartAnki, btnFooterAnki, btnDecksImportAnki].forEach(el => {
    if (!el) return;
    el.addEventListener('click', () => {
      openCustomWordsModal('anki');
      el.blur();
    });
  });

  if (tabImportAnki) tabImportAnki.addEventListener('click', () => switchImportTab('anki'));
  if (tabImportManual) tabImportManual.addEventListener('click', () => switchImportTab('manual'));

  document.querySelectorAll('.import-tlang-btn').forEach(btn => {
    btn.addEventListener('click', () => setImportTargetLang(btn.dataset.importLang));
  });

  if (ankiFileInput) {
    ankiFileInput.addEventListener('change', () => {
      if (ankiFileInput.files && ankiFileInput.files[0]) {
        handleAnkiFileSelected(ankiFileInput.files[0]);
      }
    });
  }

  if (ankiDropzone) {
    ['dragenter', 'dragover'].forEach(evName => {
      ankiDropzone.addEventListener(evName, (e) => {
        e.preventDefault();
        ankiDropzone.classList.add('dragover');
      });
    });
    ['dragleave', 'drop'].forEach(evName => {
      ankiDropzone.addEventListener(evName, (e) => {
        e.preventDefault();
        ankiDropzone.classList.remove('dragover');
      });
    });
    ankiDropzone.addEventListener('drop', (e) => {
      const f = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
      if (f) handleAnkiFileSelected(f);
    });
  }

  if (btnDownloadSampleApkg) {
    btnDownloadSampleApkg.addEventListener('click', () => {
      const blob = AnkiImporter.generateSampleApkgBlob(state.importTargetLang);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `lexorift-sample-${state.importTargetLang}.apkg`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 4000);
    });
  }

  if (ankiFrontSelect) {
    ankiFrontSelect.addEventListener('change', () => {
      state.ankiManualOverride = true;
      renderAnkiPreviewCards();
    });
  }
  if (ankiBackSelect) {
    ankiBackSelect.addEventListener('change', () => {
      state.ankiManualOverride = true;
      renderAnkiPreviewCards();
    });
  }
  if (btnSwapAnkiCols) {
    btnSwapAnkiCols.addEventListener('click', () => {
      state.ankiManualOverride = true;
      const tmp = ankiFrontSelect.value;
      ankiFrontSelect.value = ankiBackSelect.value;
      ankiBackSelect.value = tmp;
      renderAnkiPreviewCards();
    });
  }

  if (btnConfirmAnkiImport) {
    btnConfirmAnkiImport.addEventListener('click', () => {
      buildAndImportCurrentAnkiDeck(false);
    });
  }

  if (btnSaveAnkiToDecks) {
    btnSaveAnkiToDecks.addEventListener('click', () => {
      buildAndImportCurrentAnkiDeck(true);
    });
  }

  if (btnSaveCustomWords) {
    btnSaveCustomWords.addEventListener('click', async () => {
      let parsedWords = [];
      let autoDetectedTitle = '';
      if (AnkiImporter && AnkiImporter.parseAdminTextbookBlock) {
        const block = AnkiImporter.parseAdminTextbookBlock(
          customWordsInput.value,
          state.importTargetLang,
          state.nativeLang
        );
        parsedWords = block.words || [];
        autoDetectedTitle = block.detectedTitle || '';
      } else {
        const rawLines = customWordsInput.value.split(/\r?\n/);
        for (const line of rawLines) {
          const trimmed = line.trim();
          if (!trimmed || (!trimmed.includes(';') && !trimmed.includes('\t'))) continue;
          const delim = trimmed.includes(';') ? ';' : '\t';
          const parts = trimmed.split(delim).map(s => s.trim());
          if (parts.length >= 2 && parts[0] && parts[1]) {
            const entry = AnkiImporter.normalizeCardToWordEntry(
              parts[0],
              parts[1],
              state.importTargetLang,
              parts[2] || ''
            );
            if (entry) parsedWords.push(entry);
          }
        }
      }
      if (parsedWords.length === 0) return;

      const userCourse = AnkiImporter.buildUserCourse({
        title: manualDeckTitleInput.value.trim() || autoDetectedTitle || `Мои слова (${parsedWords.length})`,
        targetLang: state.importTargetLang,
        originType: 'custom',
        words: parsedWords,
        lessonSize: 12
      });

      await finalizeAndLaunchUserCourse(userCourse);
    });
  }

  if (btnCloseCustom) {
    btnCloseCustom.addEventListener('click', () => {
      customWordsDialog.close();
      if (state.screenMode === 'play' && state.running && centerOverlay.classList.contains('hidden')) {
        state.paused = false;
      }
    });
  }

  if (btnOpenTtsSettings) {
    btnOpenTtsSettings.addEventListener('click', () => {
      sound.init();
      ttsManager.toggleEnabled();
      btnOpenTtsSettings.blur();
    });
  }
  if (btnTitleVoice) {
    btnTitleVoice.addEventListener('click', () => {
      sound.init();
      ttsManager.toggleEnabled();
      btnTitleVoice.blur();
    });
  }

  if (btnTitleDict) btnTitleDict.addEventListener('click', openDictionaryModal);

  if (btnDictOnlyPinned) {
    btnDictOnlyPinned.addEventListener('click', () => {
      state.dictOnlyPinned = !state.dictOnlyPinned;
      btnDictOnlyPinned.classList.toggle('active', state.dictOnlyPinned);
      renderFullDictionary(dictSearchInput.value);
    });
  }

  btnCloseDict.addEventListener('click', () => {
    dictDialog.close();
    actions.resumePlayIfAllDialogsClosed();
  });

  dictSearchInput.addEventListener('input', () => {
    renderFullDictionary(dictSearchInput.value);
  });

  [btnHomeSettings, btnHudGameSettings, btnMobHudSettings, btnSidebarGameSettings].forEach(el => {
    if (!el) return;
    el.addEventListener('click', () => {
      openGameSettingsModal();
      el.blur();
    });
  });

  if (btnOpenLeaderboardFromSettings) {
    btnOpenLeaderboardFromSettings.addEventListener('click', () => {
      gameSettingsDialog.close();
      openLeaderboardModal();
    });
  }
  if (btnOpenStatsFromSettings) {
    btnOpenStatsFromSettings.addEventListener('click', () => {
      gameSettingsDialog.close();
      openStatsModal();
    });
  }
  if (btnOpenAnkiFromSettings) {
    btnOpenAnkiFromSettings.addEventListener('click', () => {
      gameSettingsDialog.close();
      openCustomWordsModal('anki');
    });
  }
  if (btnOpenAdminFromSettings) {
    btnOpenAdminFromSettings.addEventListener('click', () => {
      gameSettingsDialog.close();
      actions.openAdminStudio(state.targetLang);
    });
  }
  if (btnOpenAuthFromSettings) {
    btnOpenAuthFromSettings.addEventListener('click', () => {
      gameSettingsDialog.close();
      actions.openAuthPage();
    });
  }
  if (btnOpenBlogFromSettings) {
    btnOpenBlogFromSettings.addEventListener('click', () => {
      gameSettingsDialog.close();
      actions.openBlogPage();
    });
  }
  if (btnOpenSurveyFromSettings) {
    btnOpenSurveyFromSettings.addEventListener('click', () => {
      gameSettingsDialog.close();
      actions.openSurveyPage();
    });
  }
  if (btnOpenOnboardingFromSettings) {
    btnOpenOnboardingFromSettings.addEventListener('click', () => {
      gameSettingsDialog.close();
      if (state.screenMode === 'play') {
        actions.returnToTitleScreen();
      }
      actions.openOnboardingWizard({ fromSettings: true, initialStep: 1 });
    });
  }
  if (btnAnkiSyncAuthHint) {
    btnAnkiSyncAuthHint.addEventListener('click', () => {
      if (customWordsDialog && customWordsDialog.open) {
        customWordsDialog.close();
      }
      actions.openAuthPage();
    });
  }

  if (btnSettingsToggleArticle) {
    btnSettingsToggleArticle.addEventListener('click', () => {
      sound.init();
      toggleArticleTypingMode();
    });
  }
  if (btnSettingsToggleKbd) {
    btnSettingsToggleKbd.addEventListener('click', () => {
      sound.init();
      toggleDesktopKeyboard();
    });
  }
  if (btnOpenVoiceFromSettings) {
    btnOpenVoiceFromSettings.addEventListener('click', () => {
      sound.init();
      ttsManager.toggleEnabled();
    });
  }
  if (btnOpenDictFromSettings) {
    btnOpenDictFromSettings.addEventListener('click', () => {
      gameSettingsDialog.close();
      openDictionaryModal();
    });
  }
  if (btnCloseGameSettings) {
    btnCloseGameSettings.addEventListener('click', () => {
      gameSettingsDialog.close();
      actions.resumePlayIfAllDialogsClosed();
    });
  }

  [btnNavStats, btnOpenStatsCard, btnHomeStreakChip].forEach(el => {
    if (!el) return;
    el.addEventListener('click', () => {
      openStatsModal();
      el.blur();
    });
  });

  if (btnLaunchFsrsFromStats) {
    btnLaunchFsrsFromStats.addEventListener('click', () => {
      statsDialog.close();
      actions.launchFsrsReviewDrill();
    });
  }

  if (btnOpenLeaderboardFromStats) {
    btnOpenLeaderboardFromStats.addEventListener('click', () => {
      statsDialog.close();
      openLeaderboardModal();
    });
  }

  if (btnCloseStatsDialog) {
    btnCloseStatsDialog.addEventListener('click', () => {
      statsDialog.close();
      actions.resumePlayIfAllDialogsClosed();
    });
  }

  [btnNavLeaderboard, btnOpenLeaderboardCard, pilotRankPill].forEach(el => {
    if (!el) return;
    el.addEventListener('click', () => {
      openLeaderboardModal();
      el.blur();
    });
  });

  if (btnCloseLeaderboardDialog) {
    btnCloseLeaderboardDialog.addEventListener('click', () => {
      leaderboardDialog.close();
      actions.resumePlayIfAllDialogsClosed();
    });
  }
}

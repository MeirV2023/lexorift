// ============================================================================
// Конверсионный виджет мягкого сохранения прогресса в Google (Aha-моменты) (SRP)
// Показывается ТОЛЬКО гостям (!state.authUser) с умным cooldown, без навязчивости:
// 1. В экране победы урока / при открытии нового оружия (#overlayAuthNudge)
// 2. Во всплывающей плашке после импорта колоды Anki (.apkg) или лимита TTS
// ============================================================================

import { actions } from '../core/events.js';
import {
  AUTH_NUDGE_STORAGE_KEY,
  loadJsonStorage,
  saveJsonStorage
} from '../core/storage.js';
import { escapeHtml } from '../core/utils.js';
import { AUTH_NUDGE_CONTENT } from '../data/auth-content.js';
import {
  setLastAuthTrigger,
  trackFunnelEvent
} from '../services/analytics-service.js';
import {
  getWeaponName,
  learnedWordsSet,
  state
} from '../state/store.js';
import { overlayAuthNudge } from './dom.js';

const DISMISS_COOLDOWN_MS = 24 * 60 * 60 * 1000;
const TOAST_REPEAT_COOLDOWN_MS = 6 * 60 * 60 * 1000;

let _recentUnlockedWeapon = null;
let _overlayNudgeBound = false;
let _floatingToastTimer = null;
let _lastOverlayTrackedKey = '';

function getNudgeCopy() {
  return AUTH_NUDGE_CONTENT[state.nativeLang] || AUTH_NUDGE_CONTENT.en || AUTH_NUDGE_CONTENT.ru;
}

function getGoogleMiniSvg() {
  return `
    <svg class="auth-nudge-g-svg" viewBox="0 0 24 24" aria-hidden="true">
      <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53Z"/>
      <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.1Z"/>
      <path fill="#FBBC05" d="M5.84 14.09a6.97 6.97 0 0 1 0-4.18V7.07H2.18a11 11 0 0 0 0 9.86l3.66-2.84Z"/>
      <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84A11 11 0 0 0 12 23Z"/>
    </svg>
  `;
}

function loadNudgeState() {
  return loadJsonStorage(AUTH_NUDGE_STORAGE_KEY, { dismissedAt: {}, shownAt: {} });
}

function isTriggerOnCooldown(trigger, cooldownMs = DISMISS_COOLDOWN_MS) {
  const rec = loadNudgeState();
  const dismissedTs = Number((rec.dismissedAt && rec.dismissedAt[trigger]) || 0);
  if (dismissedTs && Date.now() - dismissedTs < cooldownMs) return true;
  return false;
}

function markTriggerDismissed(trigger) {
  const rec = loadNudgeState();
  rec.dismissedAt = { ...(rec.dismissedAt || {}), [trigger]: Date.now() };
  saveJsonStorage(AUTH_NUDGE_STORAGE_KEY, rec);
}

function markTriggerShown(trigger) {
  const rec = loadNudgeState();
  rec.shownAt = { ...(rec.shownAt || {}), [trigger]: Date.now() };
  saveJsonStorage(AUTH_NUDGE_STORAGE_KEY, rec);
}

function wasShownRecently(trigger, windowMs) {
  const rec = loadNudgeState();
  const ts = Number((rec.shownAt && rec.shownAt[trigger]) || 0);
  return Boolean(ts && Date.now() - ts < windowMs);
}

export function markRecentUnlockedWeapon(weaponObj) {
  if (weaponObj && weaponObj.id) {
    _recentUnlockedWeapon = weaponObj;
  }
}

export function hideFloatingAuthNudge() {
  if (_floatingToastTimer) {
    clearTimeout(_floatingToastTimer);
    _floatingToastTimer = null;
  }
  const existing = document.getElementById('lexoriftAuthNudgeToast');
  if (existing && existing.parentNode) {
    existing.parentNode.removeChild(existing);
  }
}

export function hideAllAuthNudges() {
  hideFloatingAuthNudge();
  if (overlayAuthNudge) {
    overlayAuthNudge.classList.add('hidden');
    overlayAuthNudge.innerHTML = '';
  }
  _recentUnlockedWeapon = null;
}

export function renderOverlayAuthNudge() {
  if (!overlayAuthNudge) return;

  if (state.authUser || state.overlayMode !== 'complete') {
    overlayAuthNudge.classList.add('hidden');
    overlayAuthNudge.innerHTML = '';
    return;
  }

  const trigger = _recentUnlockedWeapon ? 'weapon_unlock' : 'lesson_complete';
  if (isTriggerOnCooldown('lesson_complete') && !_recentUnlockedWeapon) {
    overlayAuthNudge.classList.add('hidden');
    overlayAuthNudge.innerHTML = '';
    return;
  }

  const copy = getNudgeCopy();
  const learnedTotal = learnedWordsSet.size;
  const heading = _recentUnlockedWeapon
    ? copy.weaponTitle(_recentUnlockedWeapon.icon || '⚡', getWeaponName(_recentUnlockedWeapon))
    : copy.lessonTitle(learnedTotal);

  overlayAuthNudge.dataset.trigger = trigger;
  overlayAuthNudge.innerHTML = `
    <div class="ov-auth-nudge-copy">
      <div class="ov-auth-nudge-badge">${escapeHtml(copy.badge)}</div>
      <div class="ov-auth-nudge-title">${escapeHtml(heading)}</div>
      <div class="ov-auth-nudge-text">${escapeHtml(copy.lessonBody)}</div>
    </div>
    <div class="ov-auth-nudge-actions">
      <button type="button" class="ov-auth-nudge-cta" data-nudge-action="open-auth">
        ${getGoogleMiniSvg()}
        <span>${escapeHtml(copy.ctaBtn)}</span>
      </button>
      <button type="button" class="ov-auth-nudge-dismiss" data-nudge-action="dismiss" aria-label="${escapeHtml(copy.dismissLabel)}">✕</button>
    </div>
  `;
  overlayAuthNudge.classList.remove('hidden');

  const trackKey = `${trigger}:${learnedTotal}:${state.activeLessonIndex}`;
  if (_lastOverlayTrackedKey !== trackKey) {
    _lastOverlayTrackedKey = trackKey;
    markTriggerShown(trigger);
    trackFunnelEvent('lexorift_auth_nudge_shown', {
      trigger,
      learned_count: learnedTotal,
      target_lang: state.targetLang
    });
  }
}

export function showFloatingAuthNudge(trigger, meta = {}) {
  if (typeof document === 'undefined' || state.authUser) return;
  if (isTriggerOnCooldown(trigger, DISMISS_COOLDOWN_MS)) return;
  if (trigger === 'tts_quota' && wasShownRecently('tts_quota', TOAST_REPEAT_COOLDOWN_MS)) return;

  const copy = getNudgeCopy();
  let badge = copy.badge;
  let title = copy.lessonTitle(learnedWordsSet.size);
  let body = copy.lessonBody;

  if (trigger === 'anki_import') {
    badge = copy.ankiBadge;
    title = copy.ankiTitle(String(meta.deckTitle || 'Anki').slice(0, 46));
    body = copy.ankiBody;
  } else if (trigger === 'tts_quota') {
    badge = copy.ttsBadge;
    title = copy.ttsTitle;
    body = copy.ttsBody;
  }

  hideFloatingAuthNudge();

  const toast = document.createElement('aside');
  toast.id = 'lexoriftAuthNudgeToast';
  toast.className = 'floating-auth-nudge';
  toast.setAttribute('role', 'status');
  toast.innerHTML = `
    <div class="floating-auth-nudge-head">
      <span class="ov-auth-nudge-badge">${escapeHtml(badge)}</span>
      <button type="button" class="ov-auth-nudge-dismiss" data-toast-action="dismiss" aria-label="${escapeHtml(copy.dismissLabel)}">✕</button>
    </div>
    <div class="ov-auth-nudge-title">${escapeHtml(title)}</div>
    <div class="ov-auth-nudge-text">${escapeHtml(body)}</div>
    <div class="floating-auth-nudge-foot">
      <button type="button" class="ov-auth-nudge-cta" data-toast-action="open-auth">
        ${getGoogleMiniSvg()}
        <span>${escapeHtml(copy.ctaBtn)}</span>
      </button>
      <button type="button" class="floating-auth-nudge-later" data-toast-action="dismiss">${escapeHtml(copy.dismissLabel)}</button>
    </div>
  `;

  toast.addEventListener('click', (ev) => {
    const btn = ev.target.closest('[data-toast-action]');
    if (!btn) return;
    const act = btn.dataset.toastAction;
    if (act === 'open-auth') {
      trackFunnelEvent('lexorift_auth_nudge_click', {
        trigger,
        learned_count: learnedWordsSet.size,
        target_lang: state.targetLang
      });
      setLastAuthTrigger(trigger);
      hideFloatingAuthNudge();
      actions.openAuthPage();
    } else if (act === 'dismiss') {
      markTriggerDismissed(trigger);
      trackFunnelEvent('lexorift_auth_nudge_dismiss', { trigger });
      hideFloatingAuthNudge();
    }
  });

  document.body.appendChild(toast);
  markTriggerShown(trigger);
  trackFunnelEvent('lexorift_auth_nudge_shown', {
    trigger,
    learned_count: learnedWordsSet.size,
    target_lang: state.targetLang
  });

  _floatingToastTimer = setTimeout(() => {
    hideFloatingAuthNudge();
  }, 15000);
}

export function bindAuthNudgeEvents() {
  if (_overlayNudgeBound || !overlayAuthNudge) return;
  _overlayNudgeBound = true;

  overlayAuthNudge.addEventListener('click', (ev) => {
    const btn = ev.target.closest('[data-nudge-action]');
    if (!btn) return;
    const act = btn.dataset.nudgeAction;
    const trigger = overlayAuthNudge.dataset.trigger || 'lesson_complete';

    if (act === 'open-auth') {
      trackFunnelEvent('lexorift_auth_nudge_click', {
        trigger,
        learned_count: learnedWordsSet.size,
        target_lang: state.targetLang
      });
      setLastAuthTrigger(trigger);
      _recentUnlockedWeapon = null;
      actions.openAuthPage();
    } else if (act === 'dismiss') {
      markTriggerDismissed('lesson_complete');
      _recentUnlockedWeapon = null;
      trackFunnelEvent('lexorift_auth_nudge_dismiss', { trigger });
      overlayAuthNudge.classList.add('hidden');
      overlayAuthNudge.innerHTML = '';
    }
  });
}

// ============================================================================
// Сервис маркетинговой атрибуции (UTM / Referrer) и событий воронки GTM (SRP)
// Фиксирует first-touch и last-touch источники трафика в localStorage
// и обогащает события dataLayer без передачи персональных данных (GDPR-safe).
// ============================================================================

import {
  ATTRIBUTION_STORAGE_KEY,
  loadJsonStorage,
  saveJsonStorage
} from '../core/storage.js';
import { pushAnalyticsEvent } from '../core/utils.js';

let _lastAuthTrigger = 'direct';

function sanitizeTag(raw, maxLen = 80) {
  return String(raw || '')
    .trim()
    .replace(/[^\w.\-:/+@ ]+/g, '')
    .slice(0, maxLen);
}

function extractReferrerHost() {
  if (typeof document === 'undefined' || !document.referrer) return '';
  try {
    const refUrl = new URL(document.referrer);
    const refHost = (refUrl.hostname || '').toLowerCase();
    const curHost = typeof location !== 'undefined' ? (location.hostname || '').toLowerCase() : '';
    if (!refHost || refHost === curHost || refHost.endsWith('.lexorift.com') || refHost === 'lexorift.com') {
      return '';
    }
    return sanitizeTag(refHost, 120);
  } catch (_) {
    return '';
  }
}

export function getDeviceTypeTag() {
  if (typeof window === 'undefined') return 'desktop';
  return window.innerWidth <= 768 ? 'mobile' : 'desktop';
}

export function setLastAuthTrigger(triggerName) {
  const clean = sanitizeTag(triggerName, 48);
  if (clean) {
    _lastAuthTrigger = clean;
  }
}

export function getLastAuthTrigger() {
  return _lastAuthTrigger || 'direct';
}

export function captureLandingAttribution() {
  if (typeof window === 'undefined') return getAttributionSummary();

  const existing = loadJsonStorage(ATTRIBUTION_STORAGE_KEY, null);
  const nowIso = new Date().toISOString();
  const params = new URLSearchParams(window.location.search || '');

  const utmSource = sanitizeTag(params.get('utm_source') || params.get('ref') || '', 64);
  const utmMedium = sanitizeTag(params.get('utm_medium') || '', 64);
  const utmCampaign = sanitizeTag(params.get('utm_campaign') || '', 96);
  const utmContent = sanitizeTag(params.get('utm_content') || '', 96);
  const utmTerm = sanitizeTag(params.get('utm_term') || '', 96);
  const referrerHost = extractReferrerHost();
  const landingPath = sanitizeTag(window.location.pathname || '/', 120);

  const hasIncomingCampaign = Boolean(utmSource || utmMedium || utmCampaign || utmContent || utmTerm || referrerHost);

  const incomingTouch = {
    utmSource: utmSource || (referrerHost ? `ref_${referrerHost.replace(/^www\./, '').split('.')[0]}` : 'direct'),
    utmMedium: utmMedium || (referrerHost ? 'referral' : 'none'),
    utmCampaign: utmCampaign || '',
    utmContent: utmContent || '',
    utmTerm: utmTerm || '',
    referrerHost,
    landingPath,
    capturedAt: nowIso
  };

  const prevVisits = existing && Number.isFinite(Number(existing.visitCount)) ? Number(existing.visitCount) : 0;
  const firstTouch = existing && existing.firstTouch
    ? existing.firstTouch
    : incomingTouch;
  const lastTouch = hasIncomingCampaign
    ? incomingTouch
    : ((existing && existing.lastTouch) || firstTouch);

  const record = {
    version: 1,
    visitCount: prevVisits + 1,
    firstSeenAt: (existing && existing.firstSeenAt) || nowIso,
    lastSeenAt: nowIso,
    firstTouch,
    lastTouch
  };

  saveJsonStorage(ATTRIBUTION_STORAGE_KEY, record);

  const summary = getAttributionSummary();
  pushAnalyticsEvent('lexorift_landing', {
    utm_source: summary.utmSource,
    utm_medium: summary.utmMedium,
    utm_campaign: summary.utmCampaign,
    referrer_host: summary.referrerHost,
    visit_count: record.visitCount,
    is_returning: record.visitCount > 1,
    device_type: getDeviceTypeTag()
  });

  return summary;
}

export function getAttributionSummary() {
  const stored = loadJsonStorage(ATTRIBUTION_STORAGE_KEY, null);
  const first = (stored && stored.firstTouch) || {};
  const last = (stored && stored.lastTouch) || first;

  return {
    utmSource: sanitizeTag(first.utmSource || 'direct', 64),
    utmMedium: sanitizeTag(first.utmMedium || 'none', 64),
    utmCampaign: sanitizeTag(first.utmCampaign || '', 96),
    utmContent: sanitizeTag(first.utmContent || '', 96),
    referrerHost: sanitizeTag(first.referrerHost || '', 120),
    lastUtmSource: sanitizeTag(last.utmSource || first.utmSource || 'direct', 64),
    lastUtmCampaign: sanitizeTag(last.utmCampaign || first.utmCampaign || '', 96),
    visitCount: (stored && Number(stored.visitCount)) || 1,
    firstSeenAt: (stored && stored.firstSeenAt) || ''
  };
}

export function trackFunnelEvent(eventName, params = {}) {
  const attr = getAttributionSummary();
  pushAnalyticsEvent(eventName, {
    utm_source: attr.utmSource,
    utm_campaign: attr.utmCampaign,
    device_type: getDeviceTypeTag(),
    ...params
  });
}

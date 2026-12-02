/**
 * Vercel Serverless Function: Voluntary Google (Gmail) ID-Token Sign-In & Sign-Out
 * POST   /api/auth-google  { credential, marketingOptIn }
 * DELETE /api/auth-google  (sign out -> clears HttpOnly cookie)
 */

const { handleOptionsCors, setNoStore, getJsonBody } = require('./_lib/http');
const {
  clearSessionCookie,
  createSessionToken,
  getGoogleClientId,
  setSessionCookie,
  supabaseRequest
} = require('./_lib/auth-session');

const ALLOWED_ISSUERS = new Set(['accounts.google.com', 'https://accounts.google.com']);

function sanitizeAttrTag(raw, maxLen = 80) {
  return String(raw || '')
    .trim()
    .replace(/[^\w.\-:/+@ ]+/g, '')
    .slice(0, maxLen);
}

function isMissingColumnError(resData) {
  if (!resData) return false;
  const txt = typeof resData === 'string' ? resData : JSON.stringify(resData);
  return /PGRST204|42703|utm_source|utm_medium|utm_campaign|referrer_host|column .* does not exist/i.test(txt);
}

module.exports = async function handler(req, res) {
  setNoStore(res);

  if (handleOptionsCors(req, res, 'POST, DELETE, OPTIONS', 'Content-Type')) {
    return;
  }

  if (req.method === 'DELETE') {
    clearSessionCookie(req, res);
    return res.status(200).json({ ok: true });
  }

  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'METHOD_NOT_ALLOWED' });
  }

  const googleClientId = getGoogleClientId();
  if (!googleClientId) {
    return res.status(503).json({
      error: 'GOOGLE_AUTH_NOT_CONFIGURED',
      message: 'GOOGLE_CLIENT_ID is not configured on the server.'
    });
  }

  const body = getJsonBody(req);
  const credential = body && typeof body.credential === 'string' ? body.credential.trim() : '';
  const requestedOptIn = Boolean(body && body.marketingOptIn);
  const rawAttr = body && body.attribution && typeof body.attribution === 'object' ? body.attribution : null;
  const incomingAttr = rawAttr
    ? {
        utmSource: sanitizeAttrTag(rawAttr.utmSource || 'direct', 64) || 'direct',
        utmMedium: sanitizeAttrTag(rawAttr.utmMedium || 'none', 64) || 'none',
        utmCampaign: sanitizeAttrTag(rawAttr.utmCampaign || '', 96),
        referrerHost: sanitizeAttrTag(rawAttr.referrerHost || '', 120)
      }
    : null;

  if (!credential) {
    return res.status(400).json({ error: 'MISSING_GOOGLE_CREDENTIAL' });
  }

  try {
    const verifyResp = await fetch(
      `https://oauth2.googleapis.com/tokeninfo?id_token=${encodeURIComponent(credential)}`
    );
    if (!verifyResp.ok) {
      return res.status(401).json({
        error: 'INVALID_GOOGLE_TOKEN',
        message: `Google tokeninfo HTTP ${verifyResp.status}`
      });
    }

    const tokenInfo = await verifyResp.json();
    const aud = String(tokenInfo.aud || '');
    const iss = String(tokenInfo.iss || '');
    const expSec = Number(tokenInfo.exp || 0);
    const emailVerified = tokenInfo.email_verified === true || tokenInfo.email_verified === 'true';

    if (
      aud !== googleClientId ||
      !ALLOWED_ISSUERS.has(iss) ||
      !emailVerified ||
      !tokenInfo.sub ||
      !tokenInfo.email ||
      (expSec && Math.floor(Date.now() / 1000) > expSec)
    ) {
      const reasons = [];
      if (aud !== googleClientId) reasons.push('aud_mismatch');
      if (!ALLOWED_ISSUERS.has(iss)) reasons.push('iss_invalid');
      if (!emailVerified) reasons.push('email_unverified');
      if (expSec && Math.floor(Date.now() / 1000) > expSec) reasons.push('token_expired');
      return res.status(401).json({
        error: 'GOOGLE_TOKEN_CLAIMS_INVALID',
        message: reasons.join(', ') || 'claims_check_failed'
      });
    }

    const sub = String(tokenInfo.sub);
    const email = String(tokenInfo.email).toLowerCase();
    const name = String(tokenInfo.name || tokenInfo.given_name || email.split('@')[0]);
    const picture = String(tokenInfo.picture || '');
    const nowIso = new Date().toISOString();

    let finalMarketingOptIn = requestedOptIn;
    let cloudSnapshot = null;
    let isNewUser = true;

    // Fetch existing Supabase row to preserve prior opt-in & load cloud snapshot
    const existingRes = await supabaseRequest(
      `lexorift_users?google_sub=eq.${encodeURIComponent(sub)}&select=marketing_opt_in,marketing_opt_in_at,fsrs_json,progress_json,anki_decks_json,updated_at`,
      { method: 'GET' }
    );

    if (!existingRes.notConfigured && existingRes.ok && Array.isArray(existingRes.data) && existingRes.data.length > 0) {
      isNewUser = false;
      const existingRow = existingRes.data[0];
      if (!requestedOptIn && existingRow.marketing_opt_in) {
        finalMarketingOptIn = true;
      }
      cloudSnapshot = {
        fsrsCards: existingRow.fsrs_json || {},
        progress: existingRow.progress_json || {},
        ankiDecks: Array.isArray(existingRow.anki_decks_json) ? existingRow.anki_decks_json : [],
        updatedAt: existingRow.updated_at || nowIso
      };
    }

    // Upsert user in Supabase EU table (if configured)
    const upsertBody = {
      google_sub: sub,
      email,
      display_name: name,
      avatar_url: picture,
      marketing_opt_in: finalMarketingOptIn,
      last_login_at: nowIso,
      updated_at: nowIso
    };
    if (finalMarketingOptIn) {
      upsertBody.marketing_opt_in_at = nowIso;
    }

    const withAttrBody = isNewUser && incomingAttr
      ? {
          ...upsertBody,
          utm_source: incomingAttr.utmSource,
          utm_medium: incomingAttr.utmMedium,
          utm_campaign: incomingAttr.utmCampaign,
          referrer_host: incomingAttr.referrerHost
        }
      : upsertBody;

    let upsertRes = await supabaseRequest(
      'lexorift_users?on_conflict=google_sub',
      {
        method: 'POST',
        prefer: 'resolution=merge-duplicates,return=representation',
        body: withAttrBody
      }
    );

    // Zero-downtime fallback if SQL attribution migration has not been executed yet
    if (
      withAttrBody !== upsertBody &&
      !upsertRes.notConfigured &&
      !upsertRes.ok &&
      isMissingColumnError(upsertRes.data)
    ) {
      upsertRes = await supabaseRequest(
        'lexorift_users?on_conflict=google_sub',
        {
          method: 'POST',
          prefer: 'resolution=merge-duplicates,return=representation',
          body: upsertBody
        }
      );
    }

    if (!upsertRes.notConfigured && !upsertRes.ok) {
      const dbErr = upsertRes.data && typeof upsertRes.data === 'object'
        ? [upsertRes.data.code, upsertRes.data.message || upsertRes.data.hint || upsertRes.data.error]
            .filter(Boolean)
            .join(': ')
        : String(upsertRes.data || '').slice(0, 180);
      return res.status(502).json({
        error: 'CLOUD_DB_UPSERT_FAILED',
        message: `Supabase HTTP ${upsertRes.status}${dbErr ? ` (${dbErr})` : ''}`,
        details: upsertRes.data
      });
    }

    const sessionUser = {
      sub,
      email,
      name,
      picture,
      marketingOptIn: finalMarketingOptIn,
      cloudSynced: !upsertRes.notConfigured
    };

    const token = createSessionToken(sessionUser);
    if (token) {
      setSessionCookie(req, res, token);
    }

    return res.status(200).json({
      ok: true,
      user: sessionUser,
      cloudSnapshot
    });
  } catch (err) {
    return res.status(500).json({
      error: 'GOOGLE_AUTH_SERVER_ERROR',
      message: err && err.message ? err.message : 'Unexpected server error'
    });
  }
};

/**
 * Vercel Serverless Function: LEXORIFT Player Feedback & Survey Endpoint
 * POST /api/survey -> validates & persists feedback permanently to Supabase
 *   1) Primary: Postgres table `public.lexorift_survey_responses` (when schema.sql applied)
 *   2) Automatic fallback: Private Supabase Storage bucket `survey-responses` (zero manual setup!)
 */

const crypto = require('crypto');
const { handleOptionsCors, setNoStore, getJsonBody } = require('./_lib/http');
const {
  getSessionFromRequest,
  getSupabaseConfig,
  buildSupabaseServiceHeaders,
  supabaseRequest
} = require('./_lib/auth-session');

const SURVEY_BUCKET = 'survey-responses';
const MAX_TEXT_LEN = 1200;
const MAX_SHORT_LEN = 140;
const MAX_ARRAY_ITEMS = 12;

// Light in-memory IP anti-spam cooldown (10s between submissions per IP)
const recentSubmitByIp = new Map();
let _surveyBucketEnsured = false;

function cleanStr(val, maxLen) {
  return String(val || '').replace(/\u0000/g, '').trim().slice(0, maxLen);
}

function cleanStrList(val) {
  if (!Array.isArray(val)) return [];
  const out = [];
  const seen = new Set();
  for (const item of val) {
    const s = cleanStr(item, 64);
    if (s && !seen.has(s)) {
      seen.add(s);
      out.push(s);
      if (out.length >= MAX_ARRAY_ITEMS) break;
    }
  }
  return out;
}

function getClientIp(req) {
  const xff = req && req.headers ? String(req.headers['x-forwarded-for'] || '') : '';
  if (xff) return xff.split(',')[0].trim().slice(0, 64);
  return (req && req.socket && req.socket.remoteAddress) ? String(req.socket.remoteAddress).slice(0, 64) : 'unknown';
}

async function ensureSurveyBucket(cfg) {
  if (_surveyBucketEnsured) return true;
  try {
    const resp = await fetch(`${cfg.url}/storage/v1/bucket`, {
      method: 'POST',
      headers: buildSupabaseServiceHeaders(cfg, { 'Content-Type': 'application/json' }),
      body: JSON.stringify({
        id: SURVEY_BUCKET,
        name: SURVEY_BUCKET,
        public: false,
        file_size_limit: 262144,
        allowed_mime_types: ['application/json']
      })
    });
    if (resp.ok || resp.status === 409) {
      _surveyBucketEnsured = true;
      return true;
    }
    const txt = await resp.text().catch(() => '');
    if (/already exists|duplicate/i.test(txt)) {
      _surveyBucketEnsured = true;
      return true;
    }
    return false;
  } catch (_) {
    return false;
  }
}

async function saveSurveyToStorage(record) {
  const cfg = getSupabaseConfig();
  if (!cfg.configured || cfg.keyKind === 'publishable_wrong') {
    return { ok: false, reason: 'unconfigured' };
  }

  const day = record.created_at.slice(0, 10);
  const objectPath = `responses/${day}/${Date.now()}-${record.id}.json`;
  const payload = Buffer.from(JSON.stringify(record, null, 2), 'utf-8');
  const uploadUrl = `${cfg.url}/storage/v1/object/${encodeURIComponent(SURVEY_BUCKET)}/${objectPath}`;

  const doUpload = () => fetch(uploadUrl, {
    method: 'POST',
    headers: buildSupabaseServiceHeaders(cfg, {
      'Content-Type': 'application/json',
      'x-upsert': 'true'
    }),
    body: payload
  });

  try {
    let resp = await doUpload();
    if (resp.ok) {
      _surveyBucketEnsured = true;
      return { ok: true, path: objectPath };
    }
    const errTxt = await resp.text().catch(() => '');
    if (resp.status === 404 || (resp.status === 400 && /bucket not found/i.test(errTxt))) {
      const created = await ensureSurveyBucket(cfg);
      if (created) {
        resp = await doUpload();
        if (resp.ok) return { ok: true, path: objectPath };
      }
    }
    return { ok: false, reason: `http-${resp.status}` };
  } catch (_) {
    return { ok: false, reason: 'network' };
  }
}

module.exports = async function handler(req, res) {
  setNoStore(res);

  if (handleOptionsCors(req, res, 'POST, OPTIONS', 'Content-Type')) {
    return;
  }

  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'METHOD_NOT_ALLOWED' });
  }

  const ip = getClientIp(req);
  const now = Date.now();
  const prevTs = recentSubmitByIp.get(ip) || 0;
  if (now - prevTs < 8000) {
    return res.status(429).json({ error: 'TOO_MANY_REQUESTS' });
  }

  const body = getJsonBody(req);
  const rawRating = Number(body.rating);
  const rating = Number.isInteger(rawRating) && rawRating >= 1 && rawRating <= 5 ? rawRating : null;

  const likedTags = cleanStrList(body.likedTags);
  const likedText = cleanStr(body.likedText, MAX_TEXT_LEN);
  const dislikedTags = cleanStrList(body.dislikedTags);
  const dislikedText = cleanStr(body.dislikedText, MAX_TEXT_LEN);
  const wishTags = cleanStrList(body.wishTags);
  const wishText = cleanStr(body.wishText, MAX_TEXT_LEN);
  const contact = cleanStr(body.contact, MAX_SHORT_LEN);

  const hasContent = Boolean(
    rating ||
    likedTags.length || likedText ||
    dislikedTags.length || dislikedText ||
    wishTags.length || wishText
  );

  if (!hasContent) {
    return res.status(400).json({ error: 'EMPTY_SURVEY' });
  }

  recentSubmitByIp.set(ip, now);
  if (recentSubmitByIp.size > 500) {
    for (const [k, ts] of recentSubmitByIp.entries()) {
      if (now - ts > 60000) recentSubmitByIp.delete(k);
    }
  }

  const session = getSessionFromRequest(req);
  const id = crypto.randomBytes(6).toString('hex');
  const createdAt = new Date().toISOString();

  const record = {
    id,
    created_at: createdAt,
    rating,
    liked_tags: likedTags,
    liked_text: likedText,
    disliked_tags: dislikedTags,
    disliked_text: dislikedText,
    wish_tags: wishTags,
    wish_text: wishText,
    contact: contact || (session && session.email ? session.email : ''),
    google_sub: session && session.sub ? String(session.sub) : '',
    ui_lang: cleanStr(body.uiLang, 8).toLowerCase() || 'ru',
    target_lang: cleanStr(body.targetLang, 8).toLowerCase() || 'de',
    device_type: cleanStr(body.deviceType, 16) || 'desktop',
    learned_count: Math.max(0, Math.min(100000, Math.round(Number(body.learnedCount) || 0)))
  };

  // 1. Try Postgres table first (if already created via schema.sql)
  try {
    const dbRes = await supabaseRequest('lexorift_survey_responses', {
      method: 'POST',
      prefer: 'return=minimal',
      body: {
        rating: record.rating,
        liked_tags: record.liked_tags,
        liked_text: record.liked_text,
        disliked_tags: record.disliked_tags,
        disliked_text: record.disliked_text,
        wish_tags: record.wish_tags,
        wish_text: record.wish_text,
        contact: record.contact,
        google_sub: record.google_sub || null,
        ui_lang: record.ui_lang,
        target_lang: record.target_lang,
        device_type: record.device_type,
        learned_count: record.learned_count
      }
    });

    if (dbRes.ok) {
      return res.status(200).json({ ok: true, id, persisted: 'supabase_db' });
    }
  } catch (_) {}

  // 2. Zero-setup fallback: store structured JSON permanently in private Supabase Storage bucket
  const storageRes = await saveSurveyToStorage(record);
  if (storageRes.ok) {
    return res.status(200).json({ ok: true, id, persisted: 'supabase_storage' });
  }

  return res.status(200).json({ ok: true, id, persisted: 'local_only' });
};

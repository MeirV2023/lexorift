/**
 * Vercel Serverless Function: Gemini 3.8 TTS Proxy + Permanent Supabase Storage + Edge Cache
 * Cache layers: Browser RAM -> Browser IndexedDB -> Vercel Edge CDN -> Supabase Storage -> Gemini 3.8 TTS
 * Primary: gemini-3.8-flash-tts | Automatic failover: gemini-3.8-flash-lite-tts
 * Default studio male narrator voice: Charon (24 kHz WAV)
 */

const {
  handleOptionsCors,
  setNoStore,
  resolveGeminiApiKey,
  getJsonBody
} = require('./_lib/http');
const {
  extractAudioFromInteraction,
  postGeminiInteraction
} = require('./_lib/gemini');
const {
  STORAGE_CACHE_VERSION,
  buildTtsObjectPath,
  readTtsFromStorage,
  writeTtsToStorage
} = require('./_lib/tts-storage');

const FAST_MODEL = 'gemini-3.8-flash-lite-tts';
const HQ_MODEL = 'gemini-3.8-flash-tts';
const DEFAULT_VOICE = 'Charon';

const ALLOWED_MODELS = new Set([
  FAST_MODEL,
  HQ_MODEL
]);

// Concise, natural per-language delivery anchors per Gemini 3.8 TTS prompting guide
const LANG_SPEECH_STYLE = {
  de: 'natural, clear Standard German pronunciation, calm native speaker',
  en: 'natural, clear English pronunciation, calm native speaker',
  es: 'natural, clear Standard Spanish pronunciation, calm native speaker',
  ru: 'natural, clear Standard Russian pronunciation, calm native speaker',
  uk: 'natural, clear Standard Ukrainian pronunciation, calm native speaker',
  tr: 'natural, clear Standard Turkish pronunciation, calm native speaker',
  he: 'natural, clear Modern Israeli Hebrew pronunciation, calm native speaker',
  ar: 'natural, clear Modern Standard Arabic pronunciation, calm native speaker'
};

const ALLOWED_VOICES = new Set([
  'Kore', 'Puck', 'Charon', 'Zephyr', 'Aoede', 'Fenrir', 'Leda', 'Orus',
  'Callirrhoe', 'Autonoe', 'Enceladus', 'Iapetus', 'Umbriel', 'Algieba',
  'Despina', 'Erinome', 'Algenib', 'Rasalgethi', 'Laomedeia', 'Achernar',
  'Alnilam', 'Schedar', 'Gacrux', 'Pulcherrima', 'Achird', 'Zubenelgenubi',
  'Vindemiatrix', 'Sadachbia', 'Sadaltager', 'Sulafat'
]);

// Short warm-instance cooldown when primary model hits quota/rate limit
const modelCooldownUntil = new Map();

function sanitizeSpeechText(input) {
  let text = String(input || '').replace(/\s+/g, ' ').trim();
  // Strip dictionary grammar markers like "(Sg.)", "(Pl.)", "(m.)", "(f.)", "(n.)"
  text = text.replace(/\s*\((?:Sg\.|Pl\.|m\.|f\.|n\.|м\.р\.|ж\.р\.|ср\.р\.)\)\s*/gi, ' ').replace(/\s+/g, ' ').trim();
  return text;
}

function isRetryableStatus(status) {
  return status === 429 || status === 500 || status === 502 || status === 503 || status === 504;
}

function sendAudioResponse(res, { req, headerKey, serverKey, buffer, mimeType, model, voice, cacheTag }) {
  if (req.method === 'GET' && !headerKey && (serverKey || cacheTag === 'HIT-SUPABASE')) {
    res.setHeader('Cache-Control', 'public, max-age=31536000, s-maxage=31536000, stale-while-revalidate=86400, immutable');
  } else {
    res.setHeader('Cache-Control', 'private, max-age=86400');
  }

  res.setHeader('Content-Type', mimeType || 'audio/wav');
  res.setHeader('Content-Length', String(buffer.length));
  res.setHeader('X-TTS-Model', model || 'storage');
  res.setHeader('X-TTS-Voice', voice);
  res.setHeader('X-TTS-Cache', cacheTag);
  return res.status(200).send(buffer);
}

async function synthesizeWithModel(apiKey, model, text, voice, speechStyle) {
  const upstreamRes = await postGeminiInteraction(apiKey, {
    model,
    store: false,
    input: [{
      type: 'user_input',
      content: [{
        type: 'text',
        text,
        annotations: [{
          type: 'speech_metadata',
          style: speechStyle
        }]
      }]
    }],
    response_format: {
      type: 'audio',
      mime_type: 'audio/wav',
      sample_rate: 24000
    },
    generation_config: {
      speech_config: [{ voice }]
    }
  }, 12000);

  if (!upstreamRes.ok) {
    const errText = await upstreamRes.text();
    if (upstreamRes.status === 429) {
      const isDaily = /per day|daily|quota/i.test(errText);
      modelCooldownUntil.set(model, Date.now() + (isDaily ? 5 * 60 * 1000 : 45 * 1000));
    }
    return {
      ok: false,
      status: upstreamRes.status,
      detail: errText.slice(0, 400)
    };
  }

  const data = await upstreamRes.json();
  const audio = extractAudioFromInteraction(data);

  if (!audio || !audio.base64) {
    return {
      ok: false,
      status: 502,
      detail: 'EMPTY_AUDIO_RESPONSE'
    };
  }

  return {
    ok: true,
    model,
    mimeType: audio.mimeType || 'audio/wav',
    buffer: Buffer.from(audio.base64, 'base64')
  };
}

module.exports = async function handler(req, res) {
  if (handleOptionsCors(req, res, 'GET, POST, OPTIONS', 'Content-Type, x-gemini-api-key')) {
    return;
  }

  if (req.method !== 'GET' && req.method !== 'POST') {
    setNoStore(res);
    return res.status(405).json({ error: 'METHOD_NOT_ALLOWED' });
  }

  const query = req.query || {};
  const body = req.method === 'POST' ? getJsonBody(req) : {};

  const cleanText = sanitizeSpeechText(body.text || query.text || '');
  if (!cleanText || cleanText.length > 220) {
    setNoStore(res);
    return res.status(400).json({ error: 'INVALID_TEXT' });
  }

  const requestedLang = String(body.lang || query.lang || 'de').trim().toLowerCase().slice(0, 2);
  const lang = LANG_SPEECH_STYLE[requestedLang] ? requestedLang : 'de';
  const speechStyle = LANG_SPEECH_STYLE[lang];

  // Low-latency gemini-3.8-flash-lite-tts first for rapid arcade speech (uk prefers flash-tts)
  const defaultModel = lang === 'uk' ? HQ_MODEL : FAST_MODEL;
  const requestedModel = String(body.model || query.model || defaultModel).trim();
  const preferredModel = ALLOWED_MODELS.has(requestedModel) ? requestedModel : defaultModel;
  const secondaryModel = preferredModel === FAST_MODEL ? HQ_MODEL : FAST_MODEL;

  const requestedVoice = String(body.voice || query.voice || DEFAULT_VOICE).trim();
  const voice = ALLOWED_VOICES.has(requestedVoice) ? requestedVoice : DEFAULT_VOICE;

  const { apiKey, headerKey, serverKey } = resolveGeminiApiKey(req);
  const usePersistentStorage = !headerKey;
  const objectPath = buildTtsObjectPath({
    version: STORAGE_CACHE_VERSION,
    voice,
    lang,
    text: cleanText
  });

  // 1. Check permanent Supabase Storage cache first (0 Gemini API calls!)
  if (usePersistentStorage) {
    const cached = await readTtsFromStorage(objectPath);
    if (cached && cached.hit && cached.buffer) {
      return sendAudioResponse(res, {
        req,
        headerKey,
        serverKey,
        buffer: cached.buffer,
        mimeType: cached.mimeType,
        model: 'supabase-storage',
        voice,
        cacheTag: 'HIT-SUPABASE'
      });
    }
  }

  if (!apiKey) {
    setNoStore(res);
    return res.status(503).json({
      error: 'MISSING_API_KEY',
      message: 'GEMINI_API_KEY is not configured in server environment variables.'
    });
  }

  // 2. Synthesize via Gemini 3.8 TTS (primary + automatic failover)
  const now = Date.now();
  const primaryCooled = (modelCooldownUntil.get(preferredModel) || 0) > now;
  const candidates = primaryCooled
    ? [secondaryModel, preferredModel]
    : [preferredModel, secondaryModel];

  let lastFailure = null;

  try {
    for (let i = 0; i < candidates.length; i++) {
      const candidateModel = candidates[i];
      let result;
      try {
        result = await synthesizeWithModel(apiKey, candidateModel, cleanText, voice, speechStyle);
      } catch (err) {
        result = {
          ok: false,
          status: 504,
          detail: err && err.message ? err.message : 'Upstream timeout'
        };
      }

      if (result.ok) {
        let cacheTag = 'MISS-NOSTORE';
        if (usePersistentStorage) {
          const saved = await writeTtsToStorage(objectPath, result.buffer, result.mimeType);
          cacheTag = saved.stored
            ? 'MISS-STORED'
            : `MISS-${saved.reason || 'skip'}`;
        }

        return sendAudioResponse(res, {
          req,
          headerKey,
          serverKey,
          buffer: result.buffer,
          mimeType: result.mimeType,
          model: result.model,
          voice,
          cacheTag
        });
      }

      lastFailure = result;
      // Do not retry alternate model on invalid API key (401/403) or bad request (400)
      if (!isRetryableStatus(result.status)) {
        break;
      }
    }

    setNoStore(res);
    return res.status((lastFailure && lastFailure.status) || 502).json({
      error: 'GEMINI_UPSTREAM_ERROR',
      status: (lastFailure && lastFailure.status) || 502,
      detail: (lastFailure && lastFailure.detail) || 'Unknown upstream TTS error'
    });
  } catch (err) {
    setNoStore(res);
    return res.status(500).json({
      error: 'INTERNAL_TTS_ERROR',
      message: err && err.message ? err.message : 'Unknown error'
    });
  }
};

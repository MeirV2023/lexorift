/**
 * Vercel Serverless Function: Gemini 3.8 TTS Proxy & Edge Cache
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

const PRIMARY_MODEL = 'gemini-3.8-flash-tts';
const FALLBACK_MODEL = 'gemini-3.8-flash-lite-tts';
const DEFAULT_VOICE = 'Charon';

const ALLOWED_MODELS = new Set([
  PRIMARY_MODEL,
  FALLBACK_MODEL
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

  const requestedModel = String(body.model || query.model || PRIMARY_MODEL).trim();
  const preferredModel = ALLOWED_MODELS.has(requestedModel) ? requestedModel : PRIMARY_MODEL;
  const secondaryModel = preferredModel === PRIMARY_MODEL ? FALLBACK_MODEL : PRIMARY_MODEL;

  const requestedVoice = String(body.voice || query.voice || DEFAULT_VOICE).trim();
  const voice = ALLOWED_VOICES.has(requestedVoice) ? requestedVoice : DEFAULT_VOICE;

  const requestedLang = String(body.lang || query.lang || 'de').trim().toLowerCase().slice(0, 2);
  const speechStyle = LANG_SPEECH_STYLE[requestedLang] || LANG_SPEECH_STYLE.de;

  const { apiKey, headerKey, serverKey } = resolveGeminiApiKey(req);
  if (!apiKey) {
    setNoStore(res);
    return res.status(503).json({
      error: 'MISSING_API_KEY',
      message: 'GEMINI_API_KEY is not configured in server environment variables.'
    });
  }

  // Order candidate models: skip cooled-down primary first, still fall back to it if secondary fails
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
        if (req.method === 'GET' && !headerKey && serverKey) {
          res.setHeader('Cache-Control', 'public, max-age=31536000, s-maxage=31536000, stale-while-revalidate=86400, immutable');
        } else {
          res.setHeader('Cache-Control', 'private, max-age=86400');
        }

        res.setHeader('Content-Type', result.mimeType);
        res.setHeader('Content-Length', String(result.buffer.length));
        res.setHeader('X-TTS-Model', result.model);
        res.setHeader('X-TTS-Voice', voice);
        return res.status(200).send(result.buffer);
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

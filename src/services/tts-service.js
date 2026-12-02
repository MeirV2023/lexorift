// Сервис студийной озвучки Gemini 3.8 TTS (мужской голос Charon) + кэш IndexedDB + резервный синтез речи (SRP / DIP)
import { bus } from '../core/events.js';
import { KEY_STORAGE_NAME, loadSavedSettings, saveSettingsPatch } from '../core/storage.js';
import { TARGET_LANG_META } from '../config/constants.js';
import { sound } from './sound-engine.js';

const PRIMARY_TTS_MODEL = 'gemini-3.8-flash-tts';
const FALLBACK_TTS_MODEL = 'gemini-3.8-flash-lite-tts';
const DEFAULT_MALE_VOICE = 'Charon';
const TTS_CACHE_VERSION = 'v2';

const MALE_FALLBACK_VOICE_RE = /\b(charon|conrad|killian|stefan|florian|markus|daniel|david|guy|christopher|ryan|andrew|brian|george|alex|dmitry|pavel|yuri|alvaro|pablo|jorge|diego|ahmet|asaf|avri|hamed|shakir|ostap|male)\b/i;
const HIGH_QUALITY_FALLBACK_RE = /\b(natural|neural|online|google|premium|enhanced|wavenet)\b/i;

function sanitizeTtsText(text) {
  return String(text || '')
    .replace(/\s*\((?:Sg\.|Pl\.|m\.|f\.|n\.|м\.р\.|ж\.р\.|ср\.р\.)\)\s*/gi, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export class GeminiTTSManager {
  constructor(soundEngine) {
    this.soundEngine = soundEngine;
    this.enabled = true;
    this.model = PRIMARY_TTS_MODEL;
    this.voice = DEFAULT_MALE_VOICE;
    this.localApiKey = '';
    this.serverAvailable = null;
    this.serverRetryAt = 0;
    this.prefetchPausedUntil = 0;

    this.memoryBufferCache = new Map();
    this.memoryWavCache = new Map();
    this.inflightPromises = new Map();
    this.prefetchQueue = [];
    this.activePrefetches = 0;
    this.currentSource = null;
    this.currentHtmlAudio = null;
    this.currentHtmlAudioUrl = '';
    this.dbPromise = null;
    this._speakSeq = 0;

    this._loadConfig();
  }

  _loadConfig() {
    const saved = loadSavedSettings();
    if (typeof saved.ttsEnabled === 'boolean') this.enabled = saved.ttsEnabled;
    this.model = PRIMARY_TTS_MODEL;
    this.voice = DEFAULT_MALE_VOICE;
    try {
      this.localApiKey = (localStorage.getItem(KEY_STORAGE_NAME) || '').trim();
    } catch (_) {
      this.localApiKey = '';
    }
  }

  saveConfig() {
    saveSettingsPatch({
      ttsEnabled: this.enabled
    });
  }

  setEnabled(nextEnabled) {
    this.enabled = Boolean(nextEnabled);
    if (!this.enabled) {
      this.stopCurrent();
    }
    this.saveConfig();
    bus.emit('tts:status');
    return this.enabled;
  }

  toggleEnabled() {
    return this.setEnabled(!this.enabled);
  }

  setLocalApiKey(keyStr) {
    this.localApiKey = (keyStr || '').trim();
    try {
      if (this.localApiKey) {
        localStorage.setItem(KEY_STORAGE_NAME, this.localApiKey);
      } else {
        localStorage.removeItem(KEY_STORAGE_NAME);
      }
    } catch (_) {}
  }

  canAttemptServer() {
    const isHttp = location.protocol === 'http:' || location.protocol === 'https:';
    return isHttp && Date.now() >= this.serverRetryAt;
  }

  canAttemptGemini() {
    return this.canAttemptServer() || Boolean(this.localApiKey);
  }

  _cacheKey(text, lang) {
    return `${TTS_CACHE_VERSION}|${this.voice}|${lang || 'de'}|${text.trim()}`;
  }

  _openDb() {
    if (this.dbPromise) return this.dbPromise;
    if (!('indexedDB' in window)) return Promise.resolve(null);

    this.dbPromise = new Promise((resolve) => {
      try {
        const req = indexedDB.open('lexorift_gemini_tts_v2', 1);
        req.onupgradeneeded = () => {
          const db = req.result;
          if (!db.objectStoreNames.contains('wavs')) {
            db.createObjectStore('wavs');
          }
        };
        req.onsuccess = () => resolve(req.result);
        req.onerror = () => resolve(null);
      } catch (_) {
        resolve(null);
      }
    });
    return this.dbPromise;
  }

  async _readFromIdb(key) {
    const db = await this._openDb();
    if (!db) return null;
    return new Promise((resolve) => {
      try {
        const tx = db.transaction('wavs', 'readonly');
        const req = tx.objectStore('wavs').get(key);
        req.onsuccess = () => resolve(req.result || null);
        req.onerror = () => resolve(null);
      } catch (_) {
        resolve(null);
      }
    });
  }

  async _writeToIdb(key, arrayBuffer) {
    const db = await this._openDb();
    if (!db) return;
    try {
      const tx = db.transaction('wavs', 'readwrite');
      tx.objectStore('wavs').put(arrayBuffer, key);
    } catch (_) {}
  }

  _extractBase64Audio(data) {
    if (!data || typeof data !== 'object') return null;
    if (Array.isArray(data.steps)) {
      for (let i = data.steps.length - 1; i >= 0; i--) {
        const step = data.steps[i];
        if (step && step.type === 'model_output' && Array.isArray(step.content)) {
          for (let j = step.content.length - 1; j >= 0; j--) {
            const part = step.content[j];
            if (part && part.type === 'audio' && part.data) {
              return part.data;
            }
          }
        }
      }
    }
    if (data.output_audio && data.output_audio.data) return data.output_audio.data;
    return null;
  }

  _base64ToArrayBuffer(b64) {
    const binary = atob(b64);
    const len = binary.length;
    const bytes = new Uint8Array(len);
    for (let i = 0; i < len; i++) {
      bytes[i] = binary.charCodeAt(i);
    }
    return bytes.buffer;
  }

  async _fetchDirectGemini(cleanText, lang) {
    if (!this.localApiKey) return null;
    const meta = TARGET_LANG_META[lang] || TARGET_LANG_META.de;
    const models = [PRIMARY_TTS_MODEL, FALLBACK_TTS_MODEL];

    for (const model of models) {
      const res = await fetch('https://generativelanguage.googleapis.com/v1beta/interactions', {
        method: 'POST',
        headers: {
          'x-goog-api-key': this.localApiKey,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          model,
          store: false,
          input: [{
            type: 'user_input',
            content: [{
              type: 'text',
              text: cleanText,
              annotations: [{
                type: 'speech_metadata',
                style: meta.speechStyle
              }]
            }]
          }],
          response_format: {
            type: 'audio',
            mime_type: 'audio/wav',
            sample_rate: 24000
          },
          generation_config: {
            speech_config: [{ voice: this.voice }]
          }
        })
      });

      if (res.ok) {
        const json = await res.json();
        const b64 = this._extractBase64Audio(json);
        if (b64) return this._base64ToArrayBuffer(b64);
      } else if (res.status !== 429 && res.status < 500) {
        break;
      }
    }
    return null;
  }

  async _fetchWavArrayBuffer(cleanText, lang = 'de', isPrefetch = false) {
    if (this.canAttemptServer()) {
      const params = new URLSearchParams({
        text: cleanText,
        voice: this.voice,
        lang,
        v: TTS_CACHE_VERSION
      });
      const url = `/api/tts?${params.toString()}`;
      const maxAttempts = isPrefetch ? 1 : 2;

      for (let attempt = 0; attempt < maxAttempts; attempt++) {
        try {
          const res = await fetch(url, { method: 'GET', credentials: 'same-origin' });
          if (res.ok) {
            const ct = (res.headers.get('content-type') || '').toLowerCase();
            if (ct.startsWith('audio/') || ct.includes('octet-stream')) {
              const buf = await res.arrayBuffer();
              if (buf && buf.byteLength > 44) {
                this.serverAvailable = true;
                this.serverRetryAt = 0;
                bus.emit('tts:status');
                return buf;
              }
            }
          }

          if (res.status === 404) {
            this.serverAvailable = false;
            this.serverRetryAt = Date.now() + 60000;
            bus.emit('tts:status');
            break;
          }

          if (res.status === 503) {
            this.serverAvailable = false;
            this.serverRetryAt = Date.now() + 30000;
            bus.emit('tts:status');
            break;
          }

          if (res.status === 429) {
            const quotaHeader = (res.headers.get('x-tts-quota') || '').toLowerCase();
            if (quotaHeader === 'exceeded') {
              const tier = (res.headers.get('x-tts-quota-tier') || 'guest').toLowerCase();
              this.prefetchPausedUntil = Date.now() + 30000;
              bus.emit('tts:quota_exceeded', { tier });
              break;
            }
            this.prefetchPausedUntil = Date.now() + 15000;
            break;
          }

          if (res.status >= 500) {
            this.prefetchPausedUntil = Date.now() + 10000;
            if (attempt + 1 < maxAttempts) {
              await new Promise(r => setTimeout(r, 300));
              continue;
            }
          }
          break;
        } catch (_) {
          if (attempt + 1 < maxAttempts) {
            await new Promise(r => setTimeout(r, 300));
            continue;
          }
          break;
        }
      }
    }

    if (this.localApiKey && (!this.canAttemptServer() || this.serverAvailable === false)) {
      try {
        return await this._fetchDirectGemini(cleanText, lang);
      } catch (_) {
        return null;
      }
    }

    return null;
  }

  async _getOrFetchWavBytes(cleanText, lang = 'de', isPrefetch = false) {
    const key = this._cacheKey(cleanText, lang);
    if (this.memoryWavCache.has(key)) {
      return this.memoryWavCache.get(key);
    }
    if (this.inflightPromises.has(key)) {
      return this.inflightPromises.get(key);
    }

    const promise = (async () => {
      try {
        let wavBytes = await this._readFromIdb(key);
        if (!wavBytes) {
          if (!this.canAttemptGemini()) return null;
          wavBytes = await this._fetchWavArrayBuffer(cleanText, lang, isPrefetch);
          if (!wavBytes) return null;
          this._writeToIdb(key, wavBytes.slice(0));
        }
        this.memoryWavCache.set(key, wavBytes);
        return wavBytes;
      } catch (_) {
        return null;
      } finally {
        this.inflightPromises.delete(key);
      }
    })();

    this.inflightPromises.set(key, promise);
    return promise;
  }

  async getOrFetchAudioBuffer(text, lang = 'de', isPrefetch = false) {
    const cleanText = sanitizeTtsText(text);
    if (!cleanText) return null;

    const key = this._cacheKey(cleanText, lang);
    if (this.memoryBufferCache.has(key)) {
      return this.memoryBufferCache.get(key);
    }

    const wavBytes = await this._getOrFetchWavBytes(cleanText, lang, isPrefetch);
    if (!wavBytes) return null;

    try {
      const audioCtx = this.soundEngine.init();
      if (!audioCtx) return null;
      const decoded = await audioCtx.decodeAudioData(wavBytes.slice(0));
      this.memoryBufferCache.set(key, decoded);
      return decoded;
    } catch (_) {
      return null;
    }
  }

  async _decodeAndCacheBuffer(key, wavBytes) {
    if (!wavBytes) return null;
    if (this.memoryBufferCache.has(key)) {
      return this.memoryBufferCache.get(key);
    }
    const audioCtx = this.soundEngine.ctx || this.soundEngine.init();
    if (!audioCtx) return null;
    try {
      const decoded = await audioCtx.decodeAudioData(wavBytes.slice(0));
      this.memoryBufferCache.set(key, decoded);
      return decoded;
    } catch (_) {
      return null;
    }
  }

  prefetch(text, lang = 'de', priority = false) {
    if (!this.enabled || !this.canAttemptGemini()) return;
    if (!priority && Date.now() < this.prefetchPausedUntil) return;
    const cleanText = sanitizeTtsText(text);
    if (!cleanText) return;
    const key = this._cacheKey(cleanText, lang);
    if (this.memoryBufferCache.has(key)) return;
    if (this.memoryWavCache.has(key)) {
      // WAV already in RAM — pre-decode into AudioBuffer for 0ms playback!
      this._decodeAndCacheBuffer(key, this.memoryWavCache.get(key));
      return;
    }
    if (this.inflightPromises.has(key)) return;

    const existingIdx = this.prefetchQueue.findIndex(q => q.text === cleanText && q.lang === lang);
    if (existingIdx !== -1) {
      if (priority && existingIdx > 0) {
        const [item] = this.prefetchQueue.splice(existingIdx, 1);
        this.prefetchQueue.unshift(item);
      }
      return;
    }

    if (priority) {
      this.prefetchQueue.unshift({ text: cleanText, lang, priority: true });
    } else {
      this.prefetchQueue.push({ text: cleanText, lang, priority: false });
    }
    this._drainPrefetchQueue();
  }

  _drainPrefetchQueue() {
    while (this.activePrefetches < 3 && this.prefetchQueue.length > 0) {
      const nextItem = this.prefetchQueue[0];
      if (!nextItem.priority && Date.now() < this.prefetchPausedUntil) {
        this.prefetchQueue = this.prefetchQueue.filter(q => q.priority);
        if (this.prefetchQueue.length === 0) return;
      }
      const item = this.prefetchQueue.shift();
      this.activePrefetches++;
      const key = this._cacheKey(item.text, item.lang);
      this._getOrFetchWavBytes(item.text, item.lang, !item.priority)
        .then((wavBytes) => {
          if (wavBytes && this.soundEngine.ctx) {
            return this._decodeAndCacheBuffer(key, wavBytes);
          }
          return null;
        })
        .finally(() => {
          this.activePrefetches--;
          this._drainPrefetchQueue();
        });
    }
  }

  stopCurrent() {
    this._speakSeq++;
    if (this.currentSource) {
      try { this.currentSource.stop(); } catch (_) {}
      this.currentSource = null;
    }
    if (this.currentHtmlAudio) {
      try {
        this.currentHtmlAudio.pause();
        this.currentHtmlAudio.currentTime = 0;
      } catch (_) {}
      this.currentHtmlAudio = null;
    }
    if (this.currentHtmlAudioUrl) {
      try { URL.revokeObjectURL(this.currentHtmlAudioUrl); } catch (_) {}
      this.currentHtmlAudioUrl = '';
    }
    if ('speechSynthesis' in window) {
      try { window.speechSynthesis.cancel(); } catch (_) {}
    }
  }

  async speak(text, lang = 'de', forceSpeak = false) {
    if (!this.enabled && !forceSpeak) return false;
    const cleanText = sanitizeTtsText(text);
    if (!cleanText) return false;

    const seq = ++this._speakSeq;
    const key = this._cacheKey(cleanText, lang);

    // 0 ms synchronous fast-path when AudioBuffer is already pre-decoded in RAM!
    const cachedBuffer = this.memoryBufferCache.get(key);
    if (cachedBuffer) {
      this._startDecodedBufferSyncOrAsync(cachedBuffer, seq);
      return true;
    }

    if (this.canAttemptGemini()) {
      const wavBytes = await this._getOrFetchWavBytes(cleanText, lang, false);
      if (seq !== this._speakSeq) return true;

      if (wavBytes) {
        const buffer = await this._decodeAndCacheBuffer(key, wavBytes);
        if (seq !== this._speakSeq) return true;

        if (buffer) {
          this._startDecodedBufferSyncOrAsync(buffer, seq);
          return true;
        }
        const playedHtml = await this._playWavElementFallback(wavBytes, seq);
        if (playedHtml) return true;
      }
    }

    if (seq !== this._speakSeq) return false;
    this._speakBrowserFallback(cleanText, lang);
    return false;
  }

  _startDecodedBufferSyncOrAsync(audioBuffer, seq) {
    const audioCtx = this.soundEngine.init();
    if (!audioCtx) return;

    const launch = () => {
      if (seq !== this._speakSeq) return;
      if (this.currentSource) {
        try { this.currentSource.stop(); } catch (_) {}
        this.currentSource = null;
      }
      if (this.currentHtmlAudio) {
        try { this.currentHtmlAudio.pause(); } catch (_) {}
        this.currentHtmlAudio = null;
      }
      if ('speechSynthesis' in window) {
        try { window.speechSynthesis.cancel(); } catch (_) {}
      }

      const src = audioCtx.createBufferSource();
      src.buffer = audioBuffer;
      const gain = audioCtx.createGain();
      const now = audioCtx.currentTime;
      gain.gain.setValueAtTime(0.001, now);
      gain.gain.linearRampToValueAtTime(0.98, now + 0.004);
      src.connect(gain);
      gain.connect(audioCtx.destination);
      src.start(now);
      this.currentSource = src;
    };

    if (audioCtx.state === 'running') {
      launch();
    } else {
      audioCtx.resume().then(launch).catch(launch);
    }
  }

  async _playWavElementFallback(wavBytes, seq) {
    try {
      if (seq !== this._speakSeq) return false;
      if (this.currentSource) {
        try { this.currentSource.stop(); } catch (_) {}
        this.currentSource = null;
      }
      if (this.currentHtmlAudio) {
        try { this.currentHtmlAudio.pause(); } catch (_) {}
        this.currentHtmlAudio = null;
      }
      if (this.currentHtmlAudioUrl) {
        try { URL.revokeObjectURL(this.currentHtmlAudioUrl); } catch (_) {}
        this.currentHtmlAudioUrl = '';
      }
      const blob = new Blob([wavBytes], { type: 'audio/wav' });
      const url = URL.createObjectURL(blob);
      const audioEl = new Audio(url);
      audioEl.volume = 0.98;
      this.currentHtmlAudio = audioEl;
      this.currentHtmlAudioUrl = url;
      audioEl.addEventListener('ended', () => {
        if (this.currentHtmlAudioUrl === url) {
          URL.revokeObjectURL(url);
          this.currentHtmlAudioUrl = '';
        }
      }, { once: true });
      await audioEl.play();
      return true;
    } catch (_) {
      return false;
    }
  }

  _pickBestFallbackVoice(lang) {
    const voices = window.speechSynthesis.getVoices() || [];
    const matching = voices.filter(v => v.lang && v.lang.toLowerCase().startsWith(lang));
    if (matching.length === 0) return null;

    let best = matching[0];
    let bestScore = -1;
    for (const v of matching) {
      const name = String(v.name || '');
      let score = 0;
      if (MALE_FALLBACK_VOICE_RE.test(name)) score += 10;
      if (HIGH_QUALITY_FALLBACK_RE.test(name)) score += 6;
      if (!v.localService) score += 2;
      if (score > bestScore) {
        bestScore = score;
        best = v;
      }
    }
    return best;
  }

  _speakBrowserFallback(text, lang = 'de') {
    if (!('speechSynthesis' in window)) return;
    try {
      const meta = TARGET_LANG_META[lang] || TARGET_LANG_META.de;
      window.speechSynthesis.cancel();
      const utter = new SpeechSynthesisUtterance(text);
      utter.lang = meta.bcp47;
      utter.rate = 0.95;
      utter.pitch = 0.92;
      utter.volume = 0.95;
      const matchedVoice = this._pickBestFallbackVoice(lang);
      if (matchedVoice) utter.voice = matchedVoice;
      window.speechSynthesis.speak(utter);
    } catch (_) {}
  }
}

export const ttsManager = new GeminiTTSManager(sound);

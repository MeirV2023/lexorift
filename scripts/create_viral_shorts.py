#!/usr/bin/env python3
"""
LEXORIFT Viral Short-Form Video Producer (TikTok · YouTube Shorts · Instagram Reels · Reddit)
1080x1920 @ 60fps CFR · Real Live Gameplay + Real Gemini 3.8 TTS Narration + Kinetic Safe-Zone Captions.

Produces for each language pair (en_de, ru_de):
  - videos/viral_<pair>_clean.mp4   (Clean 60fps gameplay + SFX + German TTS — ideal for Reddit native video)
  - videos/viral_<pair>_tts38.mp4   (Viral TikTok/Shorts/Reels cut with Gemini 3.8 TTS narration + kinetic captions + CTA)
"""

import argparse
import asyncio
import datetime
import hashlib
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from playwright.async_api import async_playwright

# Reuse battle recorder primitives from scripts/record_shorts.py
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from record_shorts import (  # noqa: E402
    BRIDGE_SEPARATORS,
    DPR,
    FONT_BOLD_PATH,
    FONT_REG_PATH,
    OUT_H,
    OUT_W,
    PREVIEWS_DIR,
    TARGET_FPS,
    VIDEOS_DIR,
    VIEWPORT_H,
    VIEWPORT_W,
    ScreencastRecorder,
    encode_clean_video,
    get_battle_snapshot,
    play_human_battle,
    probe_media_info,
    pull_wav_audio,
    write_concat_file,
)

DEFAULT_URL = "https://www.lexorift.com"
SAMPLE_RATE = 48000
CACHE_DIR = Path(os.environ.get("TEMP", str(VIDEOS_DIR))) / "lexorift_viral_tts38_cache"


def run_ffmpeg(args: list[str], desc: str, capture_stderr: bool = False) -> str:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ffmpeg, "-y", "-hide_banner", *args]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg failed ({desc}):\n{res.stderr}\n{res.stdout}")
    return res.stderr if capture_stderr else ""


def probe_duration(mp4_path: Path) -> float:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    res = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(mp4_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr)
    if not m:
        raise RuntimeError(f"Could not probe duration for {mp4_path}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def measure_wav(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def atempo_chain(factor: float) -> str:
    parts = []
    f = float(factor)
    while f < 0.5:
        parts.append("atempo=0.5")
        f /= 0.5
    while f > 2.0:
        parts.append("atempo=2.0")
        f /= 2.0
    parts.append(f"atempo={f:.5f}")
    return ",".join(parts)


class GeminiDailyQuotaError(RuntimeError):
    pass


def _polish_wav(src_audio: Path, out_wav: Path, speed: float = 1.07) -> float:
    af_parts = [
        "silenceremove=start_periods=1:start_silence=0.03:start_threshold=-42dB",
        "areverse",
        "silenceremove=start_periods=1:start_silence=0.03:start_threshold=-42dB",
        "areverse",
        "highpass=f=85",
    ]
    if abs(speed - 1.0) > 0.005:
        af_parts.append(atempo_chain(speed))
    af_parts.extend([f"aresample={SAMPLE_RATE}", "aformat=channel_layouts=stereo"])

    run_ffmpeg(
        [
            "-loglevel", "warning",
            "-i", str(src_audio),
            "-af", ",".join(af_parts),
            "-ar", str(SAMPLE_RATE),
            "-ac", "2",
            str(out_wav),
        ],
        f"polish audio {out_wav.name}",
    )
    return measure_wav(out_wav)


def synth_gemini_tts38(
    text: str,
    lang: str,
    voice: str,
    api_base: str,
    out_wav: Path,
    model: str = "gemini-3.8-flash-tts",
    speed: float = 1.07,
) -> float:
    """Synthesize crisp studio narration via deployed Gemini 3.8 TTS (/api/tts) and trim silence."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(f"v1|{model}|{voice}|{lang}|{text}".encode("utf-8")).hexdigest()[:20]
    raw_cached = CACHE_DIR / f"raw_{lang}_{voice}_{key}.wav"

    if not (raw_cached.is_file() and raw_cached.stat().st_size > 2000):
        qs = urllib.parse.urlencode({
            "text": text,
            "lang": lang,
            "voice": voice,
            "model": model,
        })
        url = f"{api_base.rstrip('/')}/api/tts?{qs}"
        last_err = None
        for attempt in range(1, 4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "LEXORIFT-ViralShorts/1.0"})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    audio_bytes = resp.read()
                    if resp.status == 200 and len(audio_bytes) > 2000:
                        raw_cached.write_bytes(audio_bytes)
                        print(
                            f"  [Gemini 3.8 TTS] {lang}/{voice} -> {resp.headers.get('X-TTS-Model')} "
                            f"({resp.headers.get('X-TTS-Cache')}, {len(audio_bytes)//1024} KB)"
                        )
                        break
            except urllib.error.HTTPError as err:
                err_body = err.read().decode("utf-8", errors="replace")
                if err.code == 429 and ("per day" in err_body.lower() or "quota" in err_body.lower() or "free tier" in err_body.lower()):
                    raise GeminiDailyQuotaError(f"Gemini 3.8 TTS daily limit hit: {err_body[:220]}") from err
                last_err = f"HTTP {err.code}: {err_body[:160]}"
                time.sleep(1.2 * attempt)
            except Exception as err:
                last_err = err
                time.sleep(1.0 * attempt)
        else:
            raise RuntimeError(f"Gemini 3.8 TTS failed for '{text}': {last_err}")

    return _polish_wav(raw_cached, out_wav, speed=speed)


async def synth_neural_fallback(
    text: str,
    voice: str,
    out_wav: Path,
    speed: float = 1.07,
) -> float:
    """Consistent high-expression neural narration fallback when Gemini Free Tier 10/day quota is exhausted."""
    raw_mp3 = out_wav.with_suffix(".mp3")
    last_err = None
    for attempt in range(1, 5):
        try:
            comm = edge_tts.Communicate(text, voice=voice)
            await comm.save(str(raw_mp3))
            if raw_mp3.is_file() and raw_mp3.stat().st_size > 1000:
                await asyncio.sleep(0.35)
                break
        except Exception as err:
            last_err = err
            await asyncio.sleep(0.8 * attempt)
    else:
        raise RuntimeError(f"Neural TTS failed for '{text}': {last_err}")
    return _polish_wav(raw_mp3, out_wav, speed=speed)


def build_viral_init_script(native_lang: str, target_lang: str = "de") -> str:
    """Seed clean guest profile (no onboarding/cookie popups, all 6 weapons unlocked, Studio Charon voice)."""
    today = datetime.date.today().isoformat()
    learned = [f"{target_lang}:seed_{i}" for i in range(75)]
    save_v1 = {
        "nativeLang": native_lang,
        "targetLang": target_lang,
        "onboardingDone": True,
        "ttsEnabled": True,
        "ttsModel": "gemini-3.8-flash-tts",
        "ttsVoice": "Charon",
        "weaponId": "tesla",
        "speedPresetIndex": 2,
        "speedMult": 0.78,
        "activeCourseId": "de-b1-reisen-verkehr",
        "activeModuleIndex": 0,
        "activeLessonIndex": 0,
        "highScore": 18420,
        "typeWithArticle": False,
    }
    daily_progress = {
        "lastActiveDate": today,
        "streakDays": 12,
        "bestStreakDays": 12,
        "todayDate": today,
        "todayWords": [f"{target_lang}:w{i}" for i in range(1, 9)],
    }
    cookie_consent = {
        "version": 1,
        "functional": True,
        "analytics": False,
        "timestamp": today,
    }

    return f"""
(() => {{
  try {{
    localStorage.clear();
    localStorage.setItem('lexorift_save_v1', {json.dumps(json.dumps(save_v1))});
    localStorage.setItem('lexorift_learned_words_v1', {json.dumps(json.dumps(learned))});
    localStorage.setItem('lexorift_daily_progress_v1', {json.dumps(json.dumps(daily_progress))});
    localStorage.setItem('lexorift_cookie_consent_v1', {json.dumps(json.dumps(cookie_consent))});
  }} catch (_) {{}}

  const OrigAudioContext = window.AudioContext || window.webkitAudioContext;
  if (!OrigAudioContext) return;
  const origConnect = AudioNode.prototype.connect;

  window.__recActive = false;
  window.__recChunks = [];
  window.__recSampleRate = 48000;
  window.__recSharedCtx = null;
  window.__recTap = null;
  window.__recProc = null;
  window.__recSilentSink = null;

  function ensureRecorderAudio() {{
    if (window.__recSharedCtx) return window.__recSharedCtx;
    let ctx;
    try {{
      ctx = new OrigAudioContext({{ sampleRate: 48000 }});
    }} catch (_) {{
      ctx = new OrigAudioContext();
    }}
    window.__recSharedCtx = ctx;
    window.__recSampleRate = ctx.sampleRate || 48000;

    const tap = ctx.createGain();
    tap.gain.value = 1.0;

    const proc = ctx.createScriptProcessor(2048, 2, 2);
    const silentSink = ctx.createGain();
    silentSink.gain.value = 0.0;

    window.__recTap = tap;
    window.__recProc = proc;
    window.__recSilentSink = silentSink;

    proc.onaudioprocess = (ev) => {{
      if (!window.__recActive) return;
      const inBuf = ev.inputBuffer;
      const ch0 = inBuf.getChannelData(0);
      const ch1 = inBuf.numberOfChannels > 1 ? inBuf.getChannelData(1) : ch0;
      const len = ch0.length;
      const pcm = new Int16Array(len * 2);
      for (let i = 0; i < len; i++) {{
        let l = ch0[i];
        let r = ch1[i];
        if (l > 1) l = 1; else if (l < -1) l = -1;
        if (r > 1) r = 1; else if (r < -1) r = -1;
        pcm[i * 2] = l < 0 ? (l * 32768) | 0 : (l * 32767) | 0;
        pcm[i * 2 + 1] = r < 0 ? (r * 32768) | 0 : (r * 32767) | 0;
      }}
      window.__recChunks.push(pcm);
    }};

    origConnect.call(tap, proc);
    origConnect.call(proc, silentSink);
    origConnect.call(silentSink, ctx.destination);
    return ctx;
  }}

  AudioNode.prototype.connect = function(dest) {{
    const res = origConnect.apply(this, arguments);
    try {{
      const ctx = window.__recSharedCtx;
      if (
        ctx &&
        dest === ctx.destination &&
        this !== window.__recSilentSink &&
        this !== window.__recProc &&
        this !== window.__recTap
      ) {{
        origConnect.call(this, window.__recTap);
      }}
    }} catch (_) {{}}
    return res;
  }};

  function PatchedAudioContext() {{
    return ensureRecorderAudio();
  }}
  PatchedAudioContext.prototype = OrigAudioContext.prototype;
  window.AudioContext = PatchedAudioContext;
  if (window.webkitAudioContext) {{
    window.webkitAudioContext = PatchedAudioContext;
  }}

  window.__ensureRecAudio = ensureRecorderAudio;

  window.__recStart = async () => {{
    const ctx = ensureRecorderAudio();
    if (ctx.state === 'suspended') {{
      await ctx.resume();
    }}
    window.__recChunks = [];
    window.__recActive = true;
    return Date.now() / 1000.0;
  }};

  window.__recStop = () => {{
    window.__recActive = false;
    const endEpoch = Date.now() / 1000.0;
    const chunks = window.__recChunks || [];
    let totalShorts = 0;
    for (const c of chunks) totalShorts += c.length;
    const merged = new Int16Array(totalShorts);
    let offset = 0;
    for (const c of chunks) {{
      merged.set(c, offset);
      offset += c.length;
    }}
    window.__recMergedBytes = new Uint8Array(merged.buffer);
    window.__recChunks = [];
    return {{
      sampleRate: window.__recSampleRate || 48000,
      byteLength: window.__recMergedBytes.byteLength,
      endEpoch,
    }};
  }};

  window.__recReadSlice = (start, length) => {{
    const buf = window.__recMergedBytes;
    if (!buf) return '';
    const slice = buf.subarray(start, Math.min(buf.byteLength, start + length));
    let bin = '';
    const step = 0x8000;
    for (let i = 0; i < slice.length; i += step) {{
      bin += String.fromCharCode.apply(null, slice.subarray(i, i + step));
    }}
    return btoa(bin);
  }};
}})();
"""


async def prewarm_german_tts(page) -> dict:
    await page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
    await page.wait_for_function(
        """async () => {
            const { state } = await import('/src/state/store.js');
            return Boolean(state && state.activeCourseId);
        }""",
        timeout=20000,
    )
    stats = await page.evaluate(
        """async () => {
            window.__ensureRecAudio();
            const storeMod = await import('/src/state/store.js');
            const catMod = await import('/src/domain/catalog-service.js');
            const ttsMod = await import('/src/services/tts-service.js');
            const physMod = await import('/src/engine/arena-physics.js');
            const gpMod = await import('/src/engine/gameplay.js');
            const nudgeMod = await import('/src/ui/auth-nudge.js');
            window.__recStore = storeMod;
            window.__recPhysics = physMod;
            window.__recGameplay = gpMod;
            window.__recNudge = nudgeMod;

            const sel = catMod.getActiveSelection();
            const pool = sel.course && sel.mod && sel.lesson
              ? catMod.resolveLessonBaseWords(sel.course, sel.mod, sel.lesson, storeMod.state.activeLessonIndex)
              : [];

            let cached = 0;
            const texts = pool.map(e => (e.withArticle || e.word || '').trim()).filter(Boolean);
            for (let i = 0; i < texts.length; i += 3) {
                const batch = texts.slice(i, i + 3);
                const results = await Promise.all(
                    batch.map(txt => ttsMod.ttsManager.getOrFetchAudioBuffer(txt, 'de'))
                );
                results.forEach(buf => { if (buf) cached++; });
            }
            return { total: texts.length, cached };
        }"""
    )
    print(f"  [Game TTS Prewarm] {stats}")
    return stats


def _fit_font(draw, text: str, path: str, max_sz: int, min_sz: int, max_w: int):
    sz = max_sz
    while sz > min_sz:
        f = ImageFont.truetype(path, sz)
        bb = draw.textbbox((0, 0), text, font=f)
        if bb[2] - bb[0] <= max_w:
            return f
        sz -= 2
    return ImageFont.truetype(path, min_sz)


def render_kinetic_caption(
    out_path: Path,
    lines: list[tuple[str, tuple[int, int, int]]],
    kicker: str = "",
    kicker_rgb: tuple[int, int, int] = (56, 189, 248),
    y_center: int = 1090,
) -> None:
    """
    Render bold TikTok / Reels / Shorts creator-style kinetic caption inside Universal Safe Zone
    (leaves top 200px, bottom 380px, right 130px clear of platform buttons & captions).
    """
    img = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    safe_w = OUT_W - 180  # 900px centered -> 90px left/right clearance for TikTok/Reels/Shorts buttons
    cx = OUT_W // 2

    # Measure kicker + lines
    f_kicker = ImageFont.truetype(FONT_BOLD_PATH, 24)
    line_fonts = []
    line_heights = []
    max_line_w = 0

    for text, _ in lines:
        f = _fit_font(draw, text, FONT_BOLD_PATH, 54, 34, safe_w - 46)
        bb = draw.textbbox((0, 0), text, font=f, stroke_width=6)
        w = bb[2] - bb[0]
        h = bb[3] - bb[1]
        line_fonts.append((f, w, h, bb[1]))
        line_heights.append(h)
        max_line_w = max(max_line_w, w)

    gap = 12
    kicker_h = 44 if kicker else 0
    total_h = kicker_h + sum(line_heights) + gap * max(0, len(lines) - 1)

    pad_x = 34
    pad_y = 22
    box_w = min(safe_w, max(max_line_w + pad_x * 2, 420))
    box_h = total_h + pad_y * 2
    x0 = cx - box_w // 2
    x1 = cx + box_w // 2
    y0 = y_center - box_h // 2
    y1 = y_center + box_h // 2

    # Subtle cosmic glass backing + neon outer glow so captions pop over ANY frame
    glow = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle(
        [x0 - 4, y0 - 4, x1 + 4, y1 + 4],
        radius=30,
        outline=(*kicker_rgb, 175),
        width=6,
    )
    glow = glow.filter(ImageFilter.GaussianBlur(11))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=28,
        fill=(5, 12, 28, 218),
        outline=(*kicker_rgb, 230),
        width=3,
    )

    cur_y = y0 + pad_y
    if kicker:
        kb = draw.textbbox((0, 0), kicker, font=f_kicker)
        kw = kb[2] - kb[0]
        kx = cx - kw // 2
        draw.rounded_rectangle(
            [kx - 16, cur_y - 2, kx + kw + 16, cur_y + 32],
            radius=16,
            fill=(12, 30, 62, 240),
            outline=(*kicker_rgb, 210),
            width=2,
        )
        draw.text((kx, cur_y + 1), kicker, font=f_kicker, fill=(*kicker_rgb, 255))
        cur_y += kicker_h

    for (text, rgb), (f, w, h, top_off) in zip(lines, line_fonts):
        tx = cx - w // 2
        ty = cur_y - top_off
        draw.text(
            (tx, ty + 4),
            text,
            font=f,
            fill=(0, 0, 0, 215),
            stroke_width=6,
            stroke_fill=(0, 0, 0, 220),
        )
        draw.text(
            (tx, ty),
            text,
            font=f,
            fill=(*rgb, 255),
            stroke_width=5,
            stroke_fill=(4, 10, 22, 245),
        )
        cur_y += h + gap

    img.save(out_path)


def render_viral_cta(
    out_path: Path,
    headline: str,
    domain: str,
    subline: str,
    y_center: int = 1120,
) -> None:
    """High-converting final CTA card inside TikTok/Shorts/Reels safe zone."""
    img = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    cx = OUT_W // 2
    box_w = 900
    box_h = 252
    x0, x1 = cx - box_w // 2, cx + box_w // 2
    y0, y1 = y_center - box_h // 2, y_center + box_h // 2

    glow = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 5], radius=34, outline=(52, 211, 153, 210), width=7)
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    img = Image.alpha_composite(img, glow)

    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=32,
        fill=(5, 14, 30, 248),
        outline=(52, 211, 153, 252),
        width=3,
    )

    f_head = _fit_font(draw, headline, FONT_BOLD_PATH, 32, 22, box_w - 54)
    f_dom = _fit_font(draw, domain, FONT_BOLD_PATH, 62, 42, box_w - 54)
    f_sub = _fit_font(draw, subline, FONT_BOLD_PATH, 26, 19, box_w - 54)

    hb = draw.textbbox((0, 0), headline, font=f_head)
    draw.text((cx - (hb[2] - hb[0]) // 2, y0 + 24), headline, font=f_head, fill=(125, 211, 252, 255))

    db = draw.textbbox((0, 0), domain, font=f_dom)
    dw = db[2] - db[0]
    draw.rounded_rectangle(
        [cx - dw // 2 - 28, y0 + 78, cx + dw // 2 + 28, y0 + 162],
        radius=24,
        fill=(16, 185, 129, 255),
        outline=(167, 243, 208, 255),
        width=2,
    )
    draw.text((cx - dw // 2, y0 + 86), domain, font=f_dom, fill=(4, 24, 18, 255))

    sb = draw.textbbox((0, 0), subline, font=f_sub)
    draw.text((cx - (sb[2] - sb[0]) // 2, y0 + 186), subline, font=f_sub, fill=(241, 245, 249, 255))

    img.save(out_path)


def render_top_badge(out_path: Path, text: str) -> None:
    """Subtle always-on top-left brand pill below the status bar safe zone."""
    img = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT_BOLD_PATH, 24)
    bb = draw.textbbox((0, 0), text, font=f)
    w = (bb[2] - bb[0]) + 34
    x0, y0 = 42, 168
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + 42], radius=21, fill=(6, 16, 36, 205), outline=(56, 189, 248, 210), width=2)
    draw.text((x0 + 17, y0 + 6), text, font=f, fill=(186, 230, 253, 255))
    img.save(out_path)


async def record_viral_master(page, base_url: str, lang_pair: str, tmp_dir: Path) -> dict:
    """Record a crisp 25-27s vertical 1080x1920 60fps master showcasing ALL viral hooks."""
    print(f"\n=== RECORDING VIRAL MASTER ({lang_pair}) ===")
    await page.goto(base_url, wait_until="domcontentloaded", timeout=30000)
    await prewarm_german_tts(page)

    cdp = await page.context.new_cdp_session(page)
    rec = ScreencastRecorder(cdp, tmp_dir)
    await rec.start_cdp_stream()

    # Pre-launch battle BEFORE frame 1 so the video opens with instant space combat!
    await page.evaluate("() => window.__recGameplay.startLevelNow()")
    await page.wait_for_function(
        """() => {
            const st = window.__recStore.state;
            return st.screenMode === 'play' && st.running && st.activeWords.length >= 1 &&
                   st.activeWords.some(w => w.y > 120);
        }""",
        timeout=15000,
    )

    start_epoch = await page.evaluate("() => window.__recStart()")
    rec.begin_capture(start_epoch)
    marks = {"start": 0.0}

    # BEAT 1 (0.0s - ~4.2s): Instant hook — destroy 2 words fast with Tesla & Plasma!
    b1 = await play_human_battle(
        page,
        weapon_schedule=["5", "1"],
        target_words_to_type=2,
        max_elapsed_sec=4.6,
        rec_start_epoch=start_epoch,
        trigger_emp=False,
    )
    marks["anki_open"] = round(time.time() - start_epoch, 3)

    # BEAT 2 (~4.2s - ~8.2s): Open Anki (.apkg) Import Modal right over battle!
    await page.evaluate("""async () => {
        const mod = await import('/src/ui/modals.js');
        mod.openCustomWordsModal('anki');
    }""")
    await asyncio.sleep(3.5)
    await page.evaluate("""() => {
        const dlg = document.getElementById('customWordsDialog');
        if (dlg && dlg.open) dlg.close();
        const st = window.__recStore.state;
        if (st.paused) st.paused = false;
        const ov = document.getElementById('centerOverlay');
        if (ov) ov.classList.add('hidden');
    }""")
    await asyncio.sleep(0.25)
    marks["combat_resume"] = round(time.time() - start_epoch, 3)

    # BEAT 3 (~8.2s - ~21.0s): Gravity-Wave pushback + Missiles + Neon-Synth + Railgun + EMP!
    b3 = await play_human_battle(
        page,
        weapon_schedule=["2", "2", "4", "6", "6", "3"],
        target_words_to_type=5,
        max_elapsed_sec=21.2,
        rec_start_epoch=start_epoch,
        trigger_emp=True,
    )
    marks["victory"] = round(time.time() - start_epoch, 3)

    # BEAT 4 (~21.2s - ~25.5s): Show Mission Complete + FSRS-5 + Brand-New "Save with Google" card!
    await page.evaluate("""() => {
        window.__recNudge.markRecentUnlockedWeapon({
            id: 'gravity', icon: '🌀',
            names: { en: 'Gravity Wave', ru: 'Грави-волна', de: 'Gravitationswelle' }
        });
        window.__recGameplay.completeLevel();
    }""")
    await asyncio.sleep(4.2)

    rec.end_capture()
    await rec.stop_cdp_stream()

    wav_path = tmp_dir / "game_audio.wav"
    audio_dur, rms, peak, end_epoch = await pull_wav_audio(page, wav_path)

    concat_path = tmp_dir / "frames.txt"
    video_dur, avg_fps = write_concat_file(rec.frames, start_epoch, end_epoch, concat_path)
    dur = min(video_dur, audio_dur)

    clean_mp4 = VIDEOS_DIR / f"viral_{lang_pair}_clean.mp4"
    encode_clean_video(concat_path, wav_path, clean_mp4, dur)
    marks["total_dur"] = round(dur, 3)
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    marks_file = PREVIEWS_DIR / f"viral_{lang_pair}_marks.json"
    marks_file.write_text(json.dumps(marks, indent=2), encoding="utf-8")

    print(
        f"  [Clean Master] {clean_mp4.name}: dur={dur:.2f}s, fps={avg_fps:.1f}, "
        f"rms={rms:.4f}, marks={marks}, b1={b1['wordsDestroyed']}, b3={b3['wordsDestroyed']}"
    )
    return {"clean_mp4": clean_mp4, "dur": dur, "marks": marks, "avg_fps": avg_fps, "rms": rms}


SCRIPTS_BY_PAIR = {
    "en_de": {
        "native_lang": "en",
        "locale": "en-US",
        "tts_lang": "en",
        "voice": "Puck",
        "fallback_voice": "en-US-GuyNeural",
        "top_badge": "LEXORIFT.COM · FREE IN BROWSER",
        "cta_headline": "PLAY YOUR ANKI DECKS FREE",
        "cta_domain": "LEXORIFT.COM",
        "cta_subline": "8 Languages · FSRS-5 · Zero Signup",
        "beats": [
            {
                "id": "hook",
                "anchor": "start",
                "offset": 0.12,
                "speed": 1.08,
                "text": "Stop forcing yourself to flip boring Anki flashcards.",
                "kicker": "ANKI BURNOUT SOLVED",
                "kicker_rgb": (250, 204, 21),
                "lines": [
                    ("STOP FLIPPING BORING", (248, 250, 252)),
                    ("ANKI FLASHCARDS", (250, 204, 21)),
                ],
                "y": 1110,
            },
            {
                "id": "anki",
                "anchor": "anki_open",
                "offset": 0.15,
                "speed": 1.07,
                "text": "Drop any Anki deck into your browser, or pick forty German courses.",
                "kicker": "LOCAL .APKG IMPORT",
                "kicker_rgb": (56, 189, 248),
                "lines": [
                    ("DROP ANY .APKG DECK", (103, 232, 249)),
                    ("OR 40 A1–B2 COURSES", (248, 250, 252)),
                ],
                "y": 235,
            },
            {
                "id": "articles",
                "anchor": "combat_resume",
                "offset": 0.25,
                "speed": 1.06,
                "text": "Color-coded articles and real studio pronunciation on every hit.",
                "kicker": "DER · DIE · DAS + STUDIO AI VOICE",
                "kicker_rgb": (244, 114, 182),
                "lines": [
                    ("COLOR ARTICLES +", (248, 250, 252)),
                    ("STUDIO GERMAN VOICE", (244, 114, 182)),
                ],
                "y": 1110,
            },
            {
                "id": "weapons",
                "anchor": "combat_resume",
                "offset": 5.30,
                "speed": 1.08,
                "text": "Unlock six sci-fi weapons, from Gravity Waves to Neon-Synth!",
                "kicker": "6 UNLOCKABLE WEAPONS",
                "kicker_rgb": (251, 146, 60),
                "lines": [
                    ("GRAVITY WAVE · MISSILES", (253, 186, 116)),
                    ("NEON-SYNTH + EMP!", (248, 250, 252)),
                ],
                "y": 1110,
            },
            {
                "id": "fsrs",
                "anchor": "victory",
                "offset": -2.40,
                "speed": 1.08,
                "text": "Real FSRS-5 spaced repetition, synced in one click.",
                "kicker": "REAL FSRS-5 MEMORY",
                "kicker_rgb": (52, 211, 153),
                "lines": [
                    ("REAL FSRS-5 ALGORITHM", (110, 231, 183)),
                    ("1-CLICK CLOUD SYNC", (248, 250, 252)),
                ],
                "y": 310,
            },
            {
                "id": "cta",
                "anchor": "victory",
                "offset": 1.10,
                "speed": 1.06,
                "text": "Play free right now at lexorift dot com. No signup needed!",
                "is_cta": True,
                "y": 1140,
            },
        ],
    },
    "ru_de": {
        "native_lang": "ru",
        "locale": "ru-RU",
        "tts_lang": "ru",
        "voice": "Puck",
        "fallback_voice": "ru-RU-SvetlanaNeural",
        "top_badge": "LEXORIFT.COM · БЕСПЛАТНО В БРАУЗЕРЕ",
        "cta_headline": "УЧИ НЕМЕЦКИЙ ИГРАЯ",
        "cta_domain": "LEXORIFT.COM",
        "cta_subline": "Anki .apkg · FSRS-5 · Без регистрации",
        "beats": [
            {
                "id": "hook",
                "anchor": "start",
                "offset": 0.12,
                "speed": 1.08,
                "text": "Хватит зубрить немецкий по скучным карточкам!",
                "kicker": "НЕМЕЦКИЙ БЕЗ ЗУБРЁЖКИ",
                "kicker_rgb": (250, 204, 21),
                "lines": [
                    ("ХВАТИТ ЗУБРИТЬ СЛОВА", (248, 250, 252)),
                    ("ПО СКУЧНЫМ КАРТОЧКАМ!", (250, 204, 21)),
                ],
                "y": 1110,
            },
            {
                "id": "anki",
                "anchor": "anki_open",
                "offset": 0.15,
                "speed": 1.08,
                "text": "Загрузи свою колоду Анки в браузер или выбери сорок курсов до Б2.",
                "kicker": "ИМПОРТ ANKI (.APKG) + A1–B2",
                "kicker_rgb": (56, 189, 248),
                "lines": [
                    ("ЗАГРУЗИ СВОЮ ANKI", (103, 232, 249)),
                    ("ИЛИ 40 КУРСОВ A1–B2", (248, 250, 252)),
                ],
                "y": 235,
            },
            {
                "id": "articles",
                "anchor": "combat_resume",
                "offset": 0.25,
                "speed": 1.07,
                "text": "Цвета артиклей дер, ди, дас и живая студийная озвучка каждого слова.",
                "kicker": "DER · DIE · DAS + СТУДИЙНАЯ ОЗВУЧКА",
                "kicker_rgb": (244, 114, 182),
                "lines": [
                    ("ЦВЕТА АРТИКЛЕЙ +", (248, 250, 252)),
                    ("ЖИВАЯ ОЗВУЧКА AI", (244, 114, 182)),
                ],
                "y": 1110,
            },
            {
                "id": "weapons",
                "anchor": "combat_resume",
                "offset": 5.30,
                "speed": 1.08,
                "text": "Прокачивай шесть пушек — от грави-волны до неон-синта!",
                "kicker": "6 КОСМИЧЕСКИХ ПУШЕК",
                "kicker_rgb": (251, 146, 60),
                "lines": [
                    ("ГРАВИ-ВОЛНА · РАКЕТЫ", (253, 186, 116)),
                    ("НЕОН-СИНТ И ЭМИ!", (248, 250, 252)),
                ],
                "y": 1110,
            },
            {
                "id": "fsrs",
                "anchor": "victory",
                "offset": -2.40,
                "speed": 1.08,
                "text": "Внутри алгоритм FSRS-5 и сохранение прогресса в один клик.",
                "kicker": "УМНАЯ ПАМЯТЬ FSRS-5",
                "kicker_rgb": (52, 211, 153),
                "lines": [
                    ("АЛГОРИТМ FSRS-5", (110, 231, 183)),
                    ("ОБЛАКО В 1 КЛИК", (248, 250, 252)),
                ],
                "y": 310,
            },
            {
                "id": "cta",
                "anchor": "victory",
                "offset": 1.10,
                "speed": 1.06,
                "text": "Играй бесплатно на lexorift точка ком. Без регистрации!",
                "is_cta": True,
                "y": 1140,
            },
        ],
    },
}


async def produce_viral_cut(
    clean_mp4: Path,
    dur: float,
    marks: dict,
    lang_pair: str,
    api_base: str,
    tmp_dir: Path,
    tts_mode: str = "auto",
) -> tuple[Path, str]:
    """Synthesize narration (Gemini 3.8 TTS primary -> Neural fallback on Free Tier 429), render kinetic overlays, encode MP4."""
    cfg = SCRIPTS_BY_PAIR[lang_pair]
    out_mp4 = VIDEOS_DIR / f"viral_{lang_pair}_tts38.mp4"
    tts_dir = tmp_dir / "tts"
    ov_dir = tmp_dir / "ov"
    tts_dir.mkdir(parents=True, exist_ok=True)
    ov_dir.mkdir(parents=True, exist_ok=True)

    # 1. Synthesize all beats with consistent voice (Gemini 3.8 TTS primary)
    clips = []
    engine_used = "gemini-3.8-flash-tts"

    if tts_mode in ("auto", "gemini"):
        try:
            for beat in cfg["beats"]:
                wav_p = tts_dir / f"{beat['id']}.wav"
                clip_dur = synth_gemini_tts38(
                    text=beat["text"],
                    lang=cfg["tts_lang"],
                    voice=cfg["voice"],
                    api_base=api_base,
                    out_wav=wav_p,
                    speed=beat.get("speed", 1.07),
                )
                anchor_t = float(marks.get(beat["anchor"], 0.0))
                planned = max(0.10, anchor_t + float(beat.get("offset", 0.0)))
                clips.append({**beat, "wav": wav_p, "dur": clip_dur, "planned": planned})
        except GeminiDailyQuotaError as qerr:
            if tts_mode == "gemini":
                raise
            print(f"  [TTS Notice] {qerr}")
            print(f"  [TTS Fallback] Switching full {lang_pair} narration to consistent neural voice ({cfg['fallback_voice']}) for zero voice-jump.")
            clips = []
            engine_used = f"neural-fallback:{cfg['fallback_voice']}"

    if not clips:
        engine_used = f"neural-fallback:{cfg['fallback_voice']}"
        for beat in cfg["beats"]:
            wav_p = tts_dir / f"{beat['id']}_nn.wav"
            clip_dur = await synth_neural_fallback(
                text=beat["text"],
                voice=cfg["fallback_voice"],
                out_wav=wav_p,
                speed=beat.get("speed", 1.07),
            )
            anchor_t = float(marks.get(beat["anchor"], 0.0))
            planned = max(0.10, anchor_t + float(beat.get("offset", 0.0)))
            clips.append({**beat, "wav": wav_p, "dur": clip_dur, "planned": planned})

    # 2. Schedule non-overlapping narration timestamps cleanly within video duration
    scheduled = []
    prev_end = 0.0
    for c in clips:
        # Leave a slightly longer breathing pocket after "articles" so viewer hears German word!
        min_gap = 0.85 if (scheduled and scheduled[-1]["id"] == "articles") else 0.18
        st = max(c["planned"], prev_end + min_gap) if prev_end > 0 else c["planned"]
        en = st + c["dur"]
        scheduled.append({**c, "start": round(st, 3), "end": round(en, 3)})
        prev_end = en

    # If last clip slightly overflows, extend final freeze frame by up to 2.5s so CTA never cuts off!
    final_dur = max(dur, round(scheduled[-1]["end"] + 0.55, 3))
    extra_pad = max(0.0, final_dur - dur)

    print(f"  [Schedule {lang_pair}] video={dur:.2f}s -> final={final_dur:.2f}s (pad={extra_pad:.2f}s)")
    for s in scheduled:
        print(f"    {s['start']:5.2f}s - {s['end']:5.2f}s [{s['id']}] ({s['dur']:.2f}s)")

    # 3. Render PNG kinetic overlays (clean zero-clutter layout — top HUD already displays LEXORIFT branding)
    overlay_specs = []
    for idx, s in enumerate(scheduled):
        png_p = ov_dir / f"beat_{idx}_{s['id']}.png"
        if s.get("is_cta"):
            render_viral_cta(png_p, cfg["cta_headline"], cfg["cta_domain"], cfg["cta_subline"], y_center=s["y"])
            ov_end = final_dur
        else:
            render_kinetic_caption(
                png_p,
                lines=s["lines"],
                kicker=s["kicker"],
                kicker_rgb=s["kicker_rgb"],
                y_center=s["y"],
            )
            nxt_start = scheduled[idx + 1]["start"] if idx + 1 < len(scheduled) else final_dur
            ov_end = min(nxt_start - 0.08, s["end"] + 0.35)
        overlay_specs.append((png_p, max(0.0, s["start"] - 0.08), max(s["start"] + 0.6, ov_end)))

    # 4. Build FFmpeg filtergraph: video padding + RGBA overlays + top neon progress bar + sidechain ducked audio
    inputs = ["-i", str(clean_mp4)]
    for ov_p, _, _ in overlay_specs:
        inputs.extend(["-loop", "1", "-t", f"{final_dur:.3f}", "-i", str(ov_p)])
    nar_first_idx = 1 + len(overlay_specs)
    for s in scheduled:
        inputs.extend(["-i", str(s["wav"])])

    vf_parts = []
    if extra_pad > 0.01:
        vf_parts.append(f"[0:v]tpad=stop_mode=clone:stop_duration={extra_pad:.3f},format=rgba[vbase]")
    else:
        vf_parts.append("[0:v]format=rgba[vbase]")

    last_v = "vbase"
    for idx, (_, st, en) in enumerate(overlay_specs, start=1):
        en_c = min(final_dur, en)
        fo_st = max(st, en_c - 0.18)
        ov_lbl = f"ov{idx}"
        out_lbl = f"v{idx}"
        vf_parts.append(
            f"[{idx}:v]format=rgba,"
            f"fade=t=in:st={st:.3f}:d=0.16:alpha=1,"
            f"fade=t=out:st={fo_st:.3f}:d=0.18:alpha=1[{ov_lbl}]"
        )
        vf_parts.append(
            f"[{last_v}][{ov_lbl}]overlay=0:0:enable='between(t,{st:.3f},{en_c:.3f})'[{out_lbl}]"
        )
        last_v = out_lbl

    # Animated glowing retention bar at very top (always visible above UI!)
    vf_parts.append(
        f"color=c=#22d3ee@0.92:s={OUT_W}x10:r={TARGET_FPS}:d={final_dur:.3f}[pbar]"
    )
    vf_parts.append(
        f"[{last_v}][pbar]overlay=x='-W+(t/{final_dur:.3f})*W':y=0:shortest=1,format=yuv420p[vout]"
    )

    # Audio graph: combine Gemini 3.8 narration track + sidechain-ducked game audio
    af_parts = []
    nar_labels = []
    for i, s in enumerate(scheduled):
        in_i = nar_first_idx + i
        ms = int(round(s["start"] * 1000))
        lbl = f"n{i}"
        af_parts.append(f"[{in_i}:a]adelay={ms}|{ms},volume=1.32[{lbl}]")
        nar_labels.append(f"[{lbl}]")

    af_parts.append(
        f"{''.join(nar_labels)}amix=inputs={len(scheduled)}:duration=longest:normalize=0,"
        f"apad=whole_dur={final_dur:.3f},atrim=0:{final_dur:.3f},"
        f"acompressor=threshold=-16dB:ratio=3:attack=8:release=110:makeup=2.2[narr_bus]"
    )
    af_parts.append("[narr_bus]asplit=2[narr_mix][narr_sc]")

    if extra_pad > 0.01:
        af_parts.append(f"[0:a]apad=whole_dur={final_dur:.3f},atrim=0:{final_dur:.3f},volume=0.88[game_raw]")
    else:
        af_parts.append(f"[0:a]atrim=0:{final_dur:.3f},volume=0.88[game_raw]")

    af_parts.append(
        "[game_raw][narr_sc]sidechaincompress=threshold=0.028:ratio=5.5:attack=15:release=240:makeup=1[game_duck]"
    )
    af_parts.append(
        "[game_duck][narr_mix]amix=inputs=2:duration=first:normalize=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.95[aout]"
    )

    filter_complex = ";".join(vf_parts + af_parts)

    run_ffmpeg(
        [
            "-loglevel", "warning",
            *inputs,
            "-filter_complex", filter_complex,
            "-map", "[vout]",
            "-map", "[aout]",
            "-c:v", "libx264",
            "-crf", "17",
            "-preset", "medium",
            "-r", str(TARGET_FPS),
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", str(SAMPLE_RATE),
            "-ac", "2",
            "-t", f"{final_dur:.3f}",
            "-movflags", "+faststart",
            str(out_mp4),
        ],
        f"encode viral {out_mp4.name}",
    )

    # Extract 4 verification frames (Hook, Anki Modal, Weapons, Final CTA)
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    frame_times = [
        min(final_dur - 0.5, scheduled[0]["start"] + 0.9),
        min(final_dur - 0.5, scheduled[1]["start"] + 1.0),
        min(final_dur - 0.5, scheduled[3]["start"] + 0.9),
        max(0.5, final_dur - 0.8),
    ]
    for i, t_pos in enumerate(frame_times, start=1):
        png = PREVIEWS_DIR / f"viral_{lang_pair}_f{i}.png"
        run_ffmpeg(
            ["-loglevel", "warning", "-ss", f"{t_pos:.3f}", "-i", str(out_mp4), "-frames:v", "1", str(png)],
            f"preview {png.name}",
        )

    info = probe_media_info(out_mp4)
    print(f"  [DONE] {out_mp4.name} ({info['size_mb']} MB, {final_dur:.2f}s, voice={engine_used})")
    return out_mp4, engine_used


async def main_async(url: str, pairs: list[str], reuse_clean: bool = False, tts_mode: str = "auto"):
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    tmp_root = Path(os.environ.get("TEMP", str(VIDEOS_DIR))) / "lexorift_viral_tmp"
    if tmp_root.exists():
        shutil.rmtree(tmp_root, ignore_errors=True)
    tmp_root.mkdir(parents=True, exist_ok=True)

    produced = []
    try:
        need_browser = False
        for pair in pairs:
            clean_p = VIDEOS_DIR / f"viral_{pair}_clean.mp4"
            if not (reuse_clean and clean_p.is_file()):
                need_browser = True
                break

        browser = None
        pw_cm = None
        if need_browser:
            pw_cm = await async_playwright().start()
            browser = await pw_cm.chromium.launch(
                channel="chrome",
                headless=True,
                args=[
                    "--autoplay-policy=no-user-gesture-required",
                    "--mute-audio",
                    "--disable-renderer-backgrounding",
                    "--disable-background-timer-throttling",
                ],
            )
        try:
            for pair in pairs:
                cfg = SCRIPTS_BY_PAIR[pair]
                pair_tmp = tmp_root / pair
                pair_tmp.mkdir(parents=True, exist_ok=True)
                clean_p = VIDEOS_DIR / f"viral_{pair}_clean.mp4"
                marks_p = PREVIEWS_DIR / f"viral_{pair}_marks.json"

                if reuse_clean and clean_p.is_file():
                    dur = probe_duration(clean_p)
                    if marks_p.is_file():
                        marks = json.loads(marks_p.read_text(encoding="utf-8"))
                    else:
                        marks = {
                            "start": 0.0,
                            "anki_open": 5.5,
                            "combat_resume": 9.3,
                            "victory": max(18.0, dur - 4.1),
                            "total_dur": dur,
                        }
                    master = {"clean_mp4": clean_p, "dur": dur, "marks": marks}
                    print(f"\n=== REUSING CLEAN MASTER ({pair}): {clean_p.name} ({dur:.2f}s) ===")
                else:
                    ctx = await browser.new_context(
                        viewport={"width": VIEWPORT_W, "height": VIEWPORT_H},
                        device_scale_factor=DPR,
                        locale=cfg["locale"],
                    )
                    await ctx.add_init_script(build_viral_init_script(cfg["native_lang"], "de"))
                    page = await ctx.new_page()
                    master = await record_viral_master(page, url, pair, pair_tmp)
                    await ctx.close()

                voiced_mp4, engine_used = await produce_viral_cut(
                    master["clean_mp4"],
                    master["dur"],
                    master["marks"],
                    pair,
                    url,
                    pair_tmp,
                    tts_mode=tts_mode,
                )
                produced.append((master["clean_mp4"], voiced_mp4, engine_used))
        finally:
            if browser:
                await browser.close()
            if pw_cm:
                await pw_cm.stop()
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)

    print("\n=== VIRAL SHORTS COMPLETE ===")
    for clean_p, voiced_p, engine_used in produced:
        print(f"  Engine ({voiced_p.name}): {engine_used}")
        for pth in (clean_p, voiced_p):
            d = probe_duration(pth)
            print(f"  {pth.name}: {d:.2f}s ({pth.stat().st_size / (1024*1024):.2f} MB)")


def main():
    parser = argparse.ArgumentParser(description="Produce LEXORIFT viral Shorts with Gemini 3.8 TTS")
    parser.add_argument("--url", default=DEFAULT_URL, help="Deployed app URL")
    parser.add_argument("--lang", choices=("all", "en_de", "ru_de"), default="all")
    parser.add_argument("--reuse-clean", action="store_true", help="Reuse existing clean master MP4s and re-voice only")
    parser.add_argument("--tts-mode", choices=("auto", "gemini", "neural"), default="auto")
    args = parser.parse_args()
    pairs = ["en_de", "ru_de"] if args.lang == "all" else [args.lang]
    asyncio.run(main_async(args.url, pairs, reuse_clean=args.reuse_clean, tts_mode=args.tts_mode))


if __name__ == "__main__":
    main()

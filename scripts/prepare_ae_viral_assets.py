#!/usr/bin/env python3
"""
Prepare all studio-grade assets for the Adobe After Effects 2024 Viral Short V2:
  1. Real Gemini 3.8 Flash TTS narration (voice: Puck, natural 1.0x cadence)
  2. Procedural 122 BPM Synthwave Music Bed + Clock Tick + Riser + Sub-Bass Drop + Whoosh/Glitch SFX
  3. Broadcast -14 LUFS Master Audio Mix (Gemini 3.8 TTS + Ducked Synthwave + Ducked Gameplay Audio + SFX)
  4. High-contrast Visual Assets (Boring Anki Card Cold-Open, Red X Stamp, Glowing CTA Arrow)
  5. Complete Adobe After Effects 2024 ExtendScript (build_lexorift_viral_v2.jsx)
"""

import json
import math
import os
import random
import shutil
import struct
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
AE_DIR = ROOT_DIR / "videos" / "ae_v2"
ASSETS_DIR = AE_DIR / "assets"
AUDIO_DIR = ASSETS_DIR / "audio"
GFX_DIR = ASSETS_DIR / "gfx"
CLEAN_GAMEPLAY = ROOT_DIR / "videos" / "viral_en_de_clean.mp4"
AVATAR_SRC = Path(r"C:\Users\PC\.gemini\antigravity\brain\7ae2b57b-d81f-4334-8cd0-a0082f272334\brand_kit\avatar_emblem_1024.png")
TEST_HOOK_WAV = Path(r"C:\Users\PC\.gemini\antigravity\brain\7ae2b57b-d81f-4334-8cd0-a0082f272334\scratch\tts_hook_test.wav")

API_BASE = "https://www.lexorift.com"
SAMPLE_RATE = 48000
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_BLACK = r"C:\Windows\Fonts\arialbd.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"


def run_ffmpeg(args: list[str], desc: str) -> None:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    res = subprocess.run(
        [ffmpeg, "-y", "-hide_banner", "-loglevel", "warning", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg failed ({desc}):\n{res.stderr}\n{res.stdout}")


def measure_wav(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def fetch_gemini_tts38(text: str, out_raw: Path, out_clean: Path, voice: str = "Puck", speed: float = 1.05) -> float:
    """Fetch authentic Gemini 3.8 Flash TTS WAV (silence trimmed, crisp creator cadence)."""
    if not (out_raw.is_file() and out_raw.stat().st_size > 3000):
        qs = urllib.parse.urlencode({
            "text": text,
            "lang": "en",
            "voice": voice,
            "model": "gemini-3.8-flash-tts",
        })
        url = f"{API_BASE}/api/tts?{qs}"
        last_err = None
        for attempt in range(1, 5):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "LEXORIFT-AE-V2/1.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = r.read()
                    if r.status == 200 and len(data) > 3000:
                        out_raw.write_bytes(data)
                        print(
                            f"  [Gemini 3.8 TTS] OK -> {r.headers.get('X-TTS-Model')} "
                            f"({r.headers.get('X-TTS-Cache')}, rem={r.headers.get('X-TTS-Quota-Remaining')}, {len(data)//1024} KB)"
                        )
                        time.sleep(0.6)
                        break
            except Exception as err:
                last_err = err
                time.sleep(1.5 * attempt)
        else:
            raise RuntimeError(f"Gemini 3.8 TTS failed for '{text}': {last_err}")
    else:
        print(f"  [Gemini 3.8 TTS] Reusing cached raw WAV: {out_raw.name}")

    af_chain = [
        "silenceremove=start_periods=1:start_silence=0.025:start_threshold=-42dB",
        "areverse",
        "silenceremove=start_periods=1:start_silence=0.025:start_threshold=-42dB",
        "areverse",
        "highpass=f=85",
        "equalizer=f=3200:width_type=o:width=1.4:g=2.5",
    ]
    if abs(speed - 1.0) > 0.005:
        af_chain.append(f"atempo={speed:.4f}")
    af_chain.extend([f"aresample={SAMPLE_RATE}", "aformat=channel_layouts=stereo"])

    run_ffmpeg(
        [
            "-i", str(out_raw),
            "-af", ",".join(af_chain),
            "-ar", str(SAMPLE_RATE),
            "-ac", "2",
            str(out_clean),
        ],
        f"clean tts {out_clean.name}",
    )
    return measure_wav(out_clean)


def write_stereo_wav(path: Path, left: list[float], right: list[float], sr: int = SAMPLE_RATE) -> None:
    n = min(len(left), len(right))
    pcm = bytearray(n * 4)
    pack_into = struct.pack_into
    for i in range(n):
        lv = max(-0.98, min(0.98, left[i]))
        rv = max(-0.98, min(0.98, right[i]))
        pack_into("<hh", pcm, i * 4, int(lv * 32767), int(rv * 32767))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm)


def synth_sfx_and_synthwave(
    total_dur: float,
    drop_time: float,
    whoosh_times: list[float],
    stamp_time: float,
    emp_time: float,
    out_music_wav: Path,
    out_sfx_wav: Path,
) -> None:
    """
    Generate 100% copyright-free studio audio:
      - out_music_wav: 122 BPM driving retro synthwave bassline + punchy kick/snare + cosmic pad (starts on drop_time!)
      - out_sfx_wav: ticking clock, tension riser, massive sub-bass drop, red-stamp thud, glitch zap, whooshes, EMP boom
    """
    sr = SAMPLE_RATE
    n_total = int(math.ceil(total_dur * sr))
    mus_l = [0.0] * n_total
    mus_r = [0.0] * n_total
    sfx_l = [0.0] * n_total
    sfx_r = [0.0] * n_total
    rng = random.Random(2026)

    def add_mono(buf_l, buf_r, start_s, samples, pan=0.0):
        idx0 = int(start_s * sr)
        gl = math.sqrt(0.5 * (1.0 - pan))
        gr = math.sqrt(0.5 * (1.0 + pan))
        for k, v in enumerate(samples):
            p = idx0 + k
            if 0 <= p < n_total:
                buf_l[p] += v * gl
                buf_r[p] += v * gr

    # --- 1. SFX: Cold-Open Clock Ticks (boring Anki tension) ---
    for tick_t in (0.15, 0.55, 0.95, 1.35):
        if tick_t < drop_time - 0.2:
            ln = int(0.055 * sr)
            s = [
                math.sin(2 * math.pi * 1650 * (i / sr)) * math.exp(-i / (0.008 * sr)) * 0.24
                for i in range(ln)
            ]
            add_mono(sfx_l, sfx_r, tick_t, s)

    # --- 2. SFX: Red X Stamp Thud ---
    ln = int(0.22 * sr)
    stamp_s = [
        (math.sin(2 * math.pi * (145 * math.exp(-i / (0.05 * sr)) + 42) * (i / sr)) * 0.65
         + (rng.uniform(-1, 1) * math.exp(-i / (0.018 * sr)) * 0.35))
        * math.exp(-i / (0.075 * sr))
        for i in range(ln)
    ]
    add_mono(sfx_l, sfx_r, stamp_time, stamp_s)

    # --- 3. SFX: Tension Riser into Drop ---
    riser_dur = min(1.05, max(0.5, drop_time - 0.55))
    riser_start = max(0.0, drop_time - riser_dur)
    rn = int(riser_dur * sr)
    phase = 0.0
    riser = []
    for i in range(rn):
        u = i / float(rn)
        freq = 160.0 + (1650.0 * (u ** 2.3))
        phase += 2 * math.pi * freq / sr
        noise = rng.uniform(-1, 1) * (u ** 2.2) * 0.28
        val = (math.sin(phase) * 0.16 + noise) * (u ** 1.6)
        riser.append(val)
    add_mono(sfx_l, sfx_r, riser_start, riser)

    # --- 4. SFX: MASSIVE Sub-Bass Drop + Glitch Shatter at drop_time ---
    dn = int(0.95 * sr)
    ph = 0.0
    drop_s = []
    for i in range(dn):
        t = i / float(sr)
        f = 36.0 + 98.0 * math.exp(-t / 0.09)
        ph += 2 * math.pi * f / sr
        sub = math.sin(ph) * math.exp(-t / 0.34) * 0.85
        crack = (rng.uniform(-1, 1) * math.exp(-t / 0.045) * 0.48) if t < 0.18 else 0.0
        glitch = (math.sin(2 * math.pi * (920 if int(t * 90) % 2 == 0 else 410) * t) * math.exp(-t / 0.09) * 0.26) if t < 0.22 else 0.0
        drop_s.append(sub + crack + glitch)
    add_mono(sfx_l, sfx_r, drop_time, drop_s)

    # --- 5. SFX: Crisp Cinematic Whooshes on Camera Zooms/Cuts ---
    for wt in whoosh_times:
        wn = int(0.32 * sr)
        w_samples = []
        lp = 0.0
        for i in range(wn):
            u = i / float(wn)
            env = math.sin(math.pi * u) ** 1.6
            cutoff = 0.06 + 0.38 * math.sin(math.pi * u)
            raw = rng.uniform(-1, 1)
            lp += cutoff * (raw - lp)
            w_samples.append(lp * env * 0.42)
        add_mono(sfx_l, sfx_r, max(0.0, wt - 0.14), w_samples, pan=rng.uniform(-0.25, 0.25))

    # --- 6. SFX: EMP Shockwave Power Blast ---
    if 0 < emp_time < total_dur - 0.4:
        en = int(0.85 * sr)
        eph = 0.0
        emp_s = []
        for i in range(en):
            t = i / float(sr)
            f = 42.0 + 180.0 * math.exp(-t / 0.12)
            eph += 2 * math.pi * f / sr
            emp_s.append((math.sin(eph) * 0.62 + rng.uniform(-1, 1) * 0.25 * math.exp(-t / 0.08)) * math.exp(-t / 0.28))
        add_mono(sfx_l, sfx_r, emp_time, emp_s)

    # --- 7. MUSIC: 122 BPM Driving Retro Synthwave Bed (starts right on drop_time!) ---
    bpm = 122.0
    beat_s = 60.0 / bpm
    step16_s = beat_s / 4.0

    # D minor synthwave progression: Dm -> Bb -> F -> C (each 4 beats = 16 steps)
    chord_roots = [73.42, 58.27, 87.31, 65.41]  # D2, Bb1, F2, C2
    arp_ratios = [1.0, 1.0, 2.0, 1.0, 1.5, 1.0, 2.0, 1.5]
    pad_ratios = [2.0, 2.378, 3.0]  # minor triad approx / rich fifths

    t_cur = drop_time
    step_idx = 0
    while t_cur < total_dur - 0.05:
        bar = (step_idx // 16) % len(chord_roots)
        root_f = chord_roots[bar]
        sub_step = step_idx % 16

        # Punchy 4-on-the-floor Kick (steps 0, 4, 8, 12)
        if sub_step % 4 == 0:
            kn = int(0.18 * sr)
            kph = 0.0
            kick = []
            for i in range(kn):
                t = i / float(sr)
                kf = 48.0 + 115.0 * math.exp(-t / 0.025)
                kph += 2 * math.pi * kf / sr
                kick.append(math.sin(kph) * math.exp(-t / 0.075) * 0.42)
            add_mono(mus_l, mus_r, t_cur, kick)

        # Gated 80s Snare (steps 4, 12)
        if sub_step in (4, 12):
            sn = int(0.16 * sr)
            snare = []
            for i in range(sn):
                t = i / float(sr)
                body = math.sin(2 * math.pi * 195 * t) * math.exp(-t / 0.032) * 0.22
                wire = rng.uniform(-1, 1) * math.exp(-t / 0.068) * 0.24
                snare.append(body + wire)
            add_mono(mus_l, mus_r, t_cur, snare)

        # Crisp Hi-Hat (off-beats: 2, 6, 10, 14)
        if sub_step in (2, 6, 10, 14):
            hn = int(0.045 * sr)
            hat = [rng.uniform(-1, 1) * math.exp(-(i / sr) / 0.012) * 0.11 for i in range(hn)]
            add_mono(mus_l, mus_r, t_cur, hat, pan=0.22 if sub_step in (2, 10) else -0.22)

        # Rolling 16th-Note Synthwave Bass (ducked slightly on kick steps)
        bn = int(step16_s * 0.92 * sr)
        bf = root_f * arp_ratios[sub_step % len(arp_ratios)]
        duck = 0.55 if (sub_step % 4 == 0) else 1.0
        bass = []
        lp_b = 0.0
        for i in range(bn):
            t = i / float(sr)
            u = i / float(bn)
            # Sawtooth + sub sine warmth
            saw = 2.0 * ((bf * t) % 1.0) - 1.0
            lp_b += 0.22 * (saw - lp_b)
            env = math.sin(min(1.0, u * 12.0) * math.pi * 0.5) * math.exp(-u * 2.1)
            bass.append((lp_b * 0.20 + math.sin(2 * math.pi * bf * t) * 0.14) * env * duck)
        add_mono(mus_l, mus_r, t_cur, bass)

        # Warm Stereo Cosmic Pad at start of each bar
        if sub_step == 0:
            pn = int(min(beat_s * 4.0, total_dur - t_cur) * sr)
            idx0 = int(t_cur * sr)
            for i in range(pn):
                p = idx0 + i
                if p >= n_total:
                    break
                t = i / float(sr)
                u = i / float(max(1, pn))
                env = math.sin(min(1.0, u * 6.0) * math.pi * 0.5) * (1.0 - 0.35 * u)
                vl = 0.0
                vr = 0.0
                for ri, r_mult in enumerate(pad_ratios):
                    f0 = root_f * r_mult * 2.0
                    vl += math.sin(2 * math.pi * (f0 * 0.998) * t)
                    vr += math.sin(2 * math.pi * (f0 * 1.002) * t)
                mus_l[p] += vl * env * 0.045
                mus_r[p] += vr * env * 0.045

        t_cur += step16_s
        step_idx += 1

    # Gentle fade-out on last 0.6s of music
    fade_n = int(0.6 * sr)
    for i in range(fade_n):
        idx = n_total - 1 - i
        if idx >= 0:
            g = i / float(fade_n)
            mus_l[idx] *= g
            mus_r[idx] *= g

    write_stereo_wav(out_music_wav, mus_l, mus_r, sr)
    write_stereo_wav(out_sfx_wav, sfx_l, sfx_r, sr)
    print(f"  [Audio Synth] Generated 122 BPM Synthwave ({out_music_wav.stat().st_size//1024} KB) + SFX ({out_sfx_wav.stat().st_size//1024} KB)")


def generate_gfx_assets() -> None:
    """Create crisp transparent PNG assets for After Effects 2024 cold-open & CTA."""
    GFX_DIR.mkdir(parents=True, exist_ok=True)
    W, H = 1080, 1920

    # 1. Realistic "Boring Anki Flashcard" screen (high contrast — ALSO killer YouTube Search Thumbnail!)
    card = Image.new("RGB", (W, H), (229, 231, 235))
    d = ImageDraw.Draw(card)

    # Dull Anki-style top bar
    d.rectangle([0, 0, W, 150], fill=(209, 213, 219))
    d.line([(0, 150), (W, 150)], fill=(156, 163, 175), width=3)
    f_top = ImageFont.truetype(FONT_BOLD, 34)
    f_small = ImageFont.truetype(FONT_REG, 30)
    f_card_word = ImageFont.truetype(FONT_BOLD, 88)
    f_card_sub = ImageFont.truetype(FONT_REG, 38)
    f_btn = ImageFont.truetype(FONT_BOLD, 40)
    f_due = ImageFont.truetype(FONT_BOLD, 44)

    d.text((54, 58), "Decks   ·   German B1 Vocab", font=f_top, fill=(55, 65, 81))
    d.text((W - 260, 60), "247 due", font=f_top, fill=(185, 28, 28))

    # Central dull white flashcard box
    cx0, cy0, cx1, cy1 = 68, 430, W - 68, 1210
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(255, 255, 255), outline=(203, 213, 225), width=4)
    d.text((cx0 + 50, cy0 + 44), "FRONT  ·  CARD 1 / 247", font=f_small, fill=(148, 163, 184))
    d.line([(cx0 + 40, cy0 + 105), (cx1 - 40, cy0 + 105)], fill=(226, 232, 240), width=2)

    word = "die Urlaubsplanung"
    wb = d.textbbox((0, 0), word, font=f_card_word)
    d.text(((W - (wb[2] - wb[0])) // 2, cy0 + 275), word, font=f_card_word, fill=(17, 24, 39))

    sub = "(noun · feminine · B1)"
    sb = d.textbbox((0, 0), sub, font=f_card_sub)
    d.text(((W - (sb[2] - sb[0])) // 2, cy0 + 405), sub, font=f_card_sub, fill=(107, 114, 128))

    # Dull "Show Answer" button
    bx0, by0, bx1, by1 = 220, cy1 - 150, W - 220, cy1 - 52
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=16, fill=(229, 231, 235), outline=(156, 163, 175), width=3)
    bt = "Show Answer"
    bb = d.textbbox((0, 0), bt, font=f_btn)
    d.text(((W - (bb[2] - bb[0])) // 2, by0 + 22), bt, font=f_btn, fill=(55, 65, 81))

    # Boring review counts footer
    d.text((220, 1290), "247", font=f_due, fill=(37, 99, 235))
    d.text((490, 1290), "38", font=f_due, fill=(220, 38, 38))
    d.text((740, 1290), "112", font=f_due, fill=(22, 163, 74))

    # Subtle bottom dark bar
    d.rectangle([0, H - 220, W, H], fill=(209, 213, 219))
    card.save(GFX_DIR / "anki_boring_card.png", optimize=True)

    # 2. Big Bold Red X Stamp (transparent 680x680 PNG for AE slam-in!)
    S = 680
    stamp = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([44, 44, S - 44, S - 44], outline=(239, 68, 68, 200), width=34)
    gd.line([(175, 175), (S - 175, S - 175)], fill=(239, 68, 68, 220), width=56)
    gd.line([(S - 175, 175), (175, S - 175)], fill=(239, 68, 68, 220), width=56)
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    stamp = Image.alpha_composite(stamp, glow)
    sd = ImageDraw.Draw(stamp)
    sd.ellipse([48, 48, S - 48, S - 48], fill=(127, 29, 29, 80), outline=(239, 68, 68, 255), width=28)
    sd.line([(175, 175), (S - 175, S - 175)], fill=(248, 113, 113, 255), width=48)
    sd.line([(S - 175, 175), (175, S - 175)], fill=(248, 113, 113, 255), width=48)
    sd.line([(175, 175), (S - 175, S - 175)], fill=(254, 226, 226, 255), width=16)
    sd.line([(S - 175, 175), (175, S - 175)], fill=(254, 226, 226, 255), width=16)
    stamp.save(GFX_DIR / "red_x_stamp.png", optimize=True)

    # 3. Glowing Neon Arrow pointing right/down toward YouTube/TikTok Comments & Bio (420x220 RGBA)
    AW, AH = 420, 220
    arr = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
    ag = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
    agd = ImageDraw.Draw(ag)
    pts = [(45, 76), (255, 76), (255, 28), (385, 110), (255, 192), (255, 144), (45, 144)]
    agd.polygon(pts, fill=(52, 211, 153, 210), outline=(167, 243, 208, 255))
    ag = ag.filter(ImageFilter.GaussianBlur(14))
    arr = Image.alpha_composite(arr, ag)
    ad = ImageDraw.Draw(arr)
    ad.polygon(pts, fill=(16, 185, 129, 255), outline=(236, 253, 245, 255))
    arr.save(GFX_DIR / "cta_arrow.png", optimize=True)

    # 4. Copy circular-safe LEXORIFT Emblem into assets/gfx/
    if AVATAR_SRC.is_file():
        em = Image.open(AVATAR_SRC).convert("RGBA").resize((420, 420), Image.Resampling.LANCZOS)
        # Circular alpha mask with glowing neon ring
        circ = Image.new("L", (420, 420), 0)
        ImageDraw.Draw(circ).ellipse([10, 10, 410, 410], fill=255)
        out_em = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
        out_em.paste(em, (0, 0), circ)
        ImageDraw.Draw(out_em).ellipse([8, 8, 412, 412], outline=(56, 189, 248, 245), width=6)
        out_em.save(GFX_DIR / "lexorift_emblem_badge.png", optimize=True)

    print(f"  [GFX] Built viral visual assets in {GFX_DIR}")


def write_ae_builder_jsx(manifest: dict, jsx_path: Path) -> None:
    """Write a complete, studio-grade Adobe After Effects 2024 ExtendScript builder."""
    m_json = json.dumps(manifest, ensure_ascii=False, indent=2)
    jsx_code = f'''// ============================================================================
// LEXORIFT VIRAL V2 — Automated Adobe After Effects 2024 Motion Graphics Builder
// Creates editable 1080x1920 @ 60fps .aep project with:
//   - Boring Anki Cold-Open -> Red X Slam -> RGB Glitch + White Flash Transition
//   - Dynamic Camera Zoom Rig (Easy-Ease Punch-Ins + Explosion Wiggle Shake)
//   - True Motion Blur + Word-by-Word Bouncy Kinetic Subtitles (Overshoot Expression)
//   - Glowing Pulsing LEXORIFT.COM Outro + Animated Arrow to Pinned Comment & Bio
//   - Broadcast Master Audio (Gemini 3.8 Flash TTS + 122 BPM Synthwave + SFX)
// ============================================================================

(function buildLexoriftViralV2() {{
    var M = {m_json};

    app.beginSuppressDialogs();
    app.beginUndoGroup("Build LEXORIFT Viral V2");

    try {{
        var proj = app.project || app.newProject();
        if (proj.numItems > 0) {{
            app.newProject();
            proj = app.project;
        }}

        var W = 1080;
        var H = 1920;
        var FPS = 60;
        var DUR = M.totalDur;

        // 1. Import all prepared assets cleanly
        function importAsset(filePath) {{
            var f = new File(filePath);
            if (!f.exists) throw new Error("Missing asset: " + filePath);
            return proj.importFile(new ImportOptions(f));
        }}

        var gameplayItem = importAsset(M.files.gameplay);
        var audioItem = importAsset(M.files.masterAudio);
        var ankiCardItem = importAsset(M.files.ankiCard);
        var redXItem = importAsset(M.files.redX);
        var arrowItem = importAsset(M.files.ctaArrow);
        var emblemItem = importAsset(M.files.emblem);

        // 2. Create Main Vertical 1080x1920 @ 60fps Composition
        var comp = proj.items.addComp("LEXORIFT_Viral_V2_EN_DE", W, H, 1.0, DUR, FPS);
        comp.bgColor = [0.015, 0.035, 0.085];
        comp.motionBlur = true;
        comp.shutterAngle = 180;

        // Helper: Apply Easy Ease to all keyframes of a property
        function easeAll(prop, infIn, infOut) {{
            var n = prop.numKeys;
            if (n < 1) return;
            var eIn = new KeyframeEase(0, infIn || 72);
            var eOut = new KeyframeEase(0, infOut || 72);
            for (var k = 1; k <= n; k++) {{
                var val = prop.keyValue(k);
                var dims = (val instanceof Array) ? val.length : 1;
                var arrIn = [];
                var arrOut = [];
                for (var d = 0; d < dims; d++) {{
                    arrIn.push(eIn);
                    arrOut.push(eOut);
                }}
                try {{ prop.setTemporalEaseAtKey(k, arrIn, arrOut); }} catch (e) {{}}
            }}
        }}

        // 3. Master Audio Track (Gemini 3.8 TTS + 122 BPM Synthwave + SFX + Ducked Gameplay)
        var audioLayer = comp.layers.add(audioItem);
        audioLayer.name = "MASTER_AUDIO_GEMINI38_SYNTHWAVE";
        audioLayer.startTime = 0;

        // 4. Dynamic Camera Rig Null (drives smooth punch-ins, zooms & explosion camera shakes!)
        var camNull = comp.layers.addNull(DUR);
        camNull.name = "CAM_RIG_NULL";
        camNull.property("Transform").property("Position").setValue([W / 2, H / 2]);
        camNull.property("Transform").property("Anchor Point").setValue([50, 50]);

        var cScale = camNull.property("Transform").property("Scale");
        var cPos = camNull.property("Transform").property("Position");

        var tDrop = M.marks.drop;          // ~1.85s (into gameplay!)
        var tAnki = M.marks.ankiShow;      // when Anki modal opens in timeline
        var tCombat = M.marks.combatBack;  // when combat resumes
        var tWeapons = M.marks.weapons;    // weapon escalation punch-in
        var tEmp = M.marks.emp;            // EMP shockwave hit
        var tVictory = M.marks.victory;    // Mission Complete screen
        var tOutro = M.marks.outro;        // Final CTA overlay

        // Camera Scale choreography (full-bleed edge-to-edge on EVERY frame — zero black borders!)
        cScale.setValueAtTime(tDrop, [138, 138]);
        cScale.setValueAtTime(tDrop + 0.28, [112, 112]);
        cScale.setValueAtTime(tAnki - 0.15, [106, 106]);
        cScale.setValueAtTime(tAnki + 0.35, [114, 114]);
        cScale.setValueAtTime(tCombat - 0.15, [112, 112]);
        cScale.setValueAtTime(tCombat + 0.35, [118, 118]);
        cScale.setValueAtTime(tWeapons, [112, 112]);
        cScale.setValueAtTime(tWeapons + 0.35, [118, 118]);
        cScale.setValueAtTime(tEmp, [126, 126]);
        cScale.setValueAtTime(tEmp + 0.35, [106, 106]);
        cScale.setValueAtTime(tVictory + 0.2, [106, 106]);
        cScale.setValueAtTime(tOutro + 0.3, [104, 104]);
        easeAll(cScale, 78, 78);

        // Camera Position pan (strictly bounded within extra zoom margin so edges NEVER show!)
        cPos.setValueAtTime(tDrop, [W / 2, H / 2 + 110]);
        cPos.setValueAtTime(tDrop + 0.32, [W / 2, H / 2 + 70]);
        cPos.setValueAtTime(tAnki + 0.35, [W / 2, H / 2 - 15]);
        cPos.setValueAtTime(tCombat + 0.35, [W / 2, H / 2 + 120]);
        cPos.setValueAtTime(tWeapons + 0.35, [W / 2, H / 2 + 110]);
        cPos.setValueAtTime(tVictory + 0.25, [W / 2, H / 2 + 25]);
        cPos.setValueAtTime(tOutro + 0.3, [W / 2, H / 2]);
        easeAll(cPos, 75, 75);

        // Add explosion/impact camera shake expression ONLY on the exact drop & EMP beats!
        cPos.expression =
            "var base = value;\\n" +
            "var amp = 0;\\n" +
            "var d1 = time - " + tDrop.toFixed(3) + ";\\n" +
            "if (d1 >= 0 && d1 < 0.36) amp += 28 * Math.exp(-d1 * 9.5);\\n" +
            "var d2 = time - " + tEmp.toFixed(3) + ";\\n" +
            "if (d2 >= 0 && d2 < 0.42) amp += 34 * Math.exp(-d2 * 8.5);\\n" +
            "var d3 = time - " + tWeapons.toFixed(3) + ";\\n" +
            "if (d3 >= 0 && d3 < 0.25) amp += 14 * Math.exp(-d3 * 12.0);\\n" +
            "if (amp > 0.4) {{ wiggle(26, amp); }} else {{ base; }}";

        // 5. Live 60 FPS Space Gameplay Layer (parented to CAM_RIG_NULL, muted since masterAudio carries ducked mix)
        var gameLayer = comp.layers.add(gameplayItem);
        gameLayer.name = "LEXORIFT_60FPS_GAMEPLAY";
        gameLayer.audioEnabled = false;
        gameLayer.startTime = tDrop - 0.12;
        gameLayer.inPoint = tDrop;
        gameLayer.outPoint = DUR;
        gameLayer.motionBlur = true;
        gameLayer.parent = camNull;
        // Reset child transform AFTER parenting so gameplay fills 100% edge-to-edge with ZERO black margins!
        gameLayer.property("Transform").property("Position").setValue([50, 50]);
        gameLayer.property("Transform").property("Scale").setValue([102, 102]);

        // Subtle Glow + Outro Blur on gameplay layer
        try {{
            var gBlur = gameLayer.property("Effects").addProperty("ADBE Gaussian Blur 2");
            var blurProp = gBlur.property("Blurriness");
            blurProp.setValueAtTime(tOutro - 0.15, 0);
            blurProp.setValueAtTime(tOutro + 0.28, 34);
            easeAll(blurProp, 75, 75);
        }} catch (e) {{}}

        // 6. COLD-OPEN ACT 1: Boring Anki Flashcard -> Red X Slam -> Whip-Zoom Shatter!
        var ankiLayer = comp.layers.add(ankiCardItem);
        ankiLayer.name = "COLDOPEN_BORING_ANKI";
        ankiLayer.inPoint = 0;
        ankiLayer.outPoint = tDrop + 0.04;
        ankiLayer.motionBlur = true;
        var aScale = ankiLayer.property("Transform").property("Scale");
        aScale.setValueAtTime(0.0, [100, 100]);
        aScale.setValueAtTime(tDrop - 0.22, [104, 104]);
        aScale.setValueAtTime(tDrop + 0.02, [175, 175]);
        easeAll(aScale, 82, 82);
        var aRot = ankiLayer.property("Transform").property("Rotation");
        aRot.setValueAtTime(tDrop - 0.20, 0);
        aRot.setValueAtTime(tDrop + 0.02, -9);
        easeAll(aRot, 80, 80);

        // Red X Stamp slamming onto the boring Anki card at M.marks.stamp!
        var redXLayer = comp.layers.add(redXItem);
        redXLayer.name = "COLDOPEN_RED_X_SLAM";
        redXLayer.inPoint = M.marks.stamp;
        redXLayer.outPoint = tDrop + 0.04;
        redXLayer.motionBlur = true;
        redXLayer.property("Transform").property("Position").setValue([W / 2, 820]);
        var rxScale = redXLayer.property("Transform").property("Scale");
        rxScale.setValueAtTime(M.marks.stamp, [270, 270]);
        rxScale.setValueAtTime(M.marks.stamp + 0.11, [88, 88]);
        rxScale.setValueAtTime(M.marks.stamp + 0.19, [104, 104]);
        rxScale.setValueAtTime(M.marks.stamp + 0.26, [100, 100]);
        easeAll(rxScale, 78, 78);
        redXLayer.property("Transform").property("Rotation").setValue(-11);
        redXLayer.property("Transform").property("Position").expression =
            "var dt = time - " + M.marks.stamp.toFixed(3) + ";\\n" +
            "if (dt >= 0.08 && dt < 0.34) {{ wiggle(32, 24 * Math.exp(-(dt-0.08)*10)); }} else {{ value; }}";

        // 7. Flash / Glitch Impact Transitions (Drop + EMP)
        function addImpactFlash(tHit, colorRgb, peakOp, name) {{
            var fl = comp.layers.addSolid(colorRgb, name, W, H, 1.0, 0.5);
            fl.startTime = Math.max(0, tHit - 0.06);
            fl.blendingMode = BlendingMode.ADD;
            var op = fl.property("Transform").property("Opacity");
            op.setValueAtTime(Math.max(0, tHit - 0.05), 0);
            op.setValueAtTime(tHit, peakOp);
            op.setValueAtTime(tHit + 0.24, 0);
            easeAll(op, 75, 75);
        }}
        addImpactFlash(tDrop, [0.45, 0.92, 1.0], 92, "FLASH_DROP_CYAN");
        addImpactFlash(tEmp, [1.0, 0.85, 0.35], 78, "FLASH_EMP_GOLD");

        // 8. Animated Neon Top Retention Progress Bar (Glows & sweeps 0 -> 100% smoothly!)
        var barLayer = comp.layers.addSolid([0.14, 0.85, 0.96], "RETENTION_PROGRESS_BAR", W, 12, 1.0, DUR);
        barLayer.property("Transform").property("Anchor Point").setValue([0, 0]);
        barLayer.property("Transform").property("Position").setValue([0, 0]);
        var barScale = barLayer.property("Transform").property("Scale");
        barScale.setValueAtTime(0, [0, 100]);
        barScale.setValueAtTime(DUR, [100, 100]);
        try {{
            var bglow = barLayer.property("Effects").addProperty("ADBE Glow");
            bglow.property("Glow Radius").setValue(24);
            bglow.property("Glow Intensity").setValue(1.4);
        }} catch (e) {{}}

        // 9. WORD-BY-WORD BOUNCY KINETIC SUBTITLES (Native AE Text + Overshoot Expression + Motion Blur!)
        function addKineticChunk(chunk, idx) {{
            var st = chunk.start;
            var en = chunk.end;
            if (en <= st + 0.05) return;

            var txtLayer = comp.layers.addText(chunk.text);
            txtLayer.name = "CAP_" + idx + "_" + chunk.text.replace(/[^A-Za-z0-9]/g, "_").slice(0, 18);
            txtLayer.inPoint = st;
            txtLayer.outPoint = en;
            txtLayer.motionBlur = true;

            var textProp = txtLayer.property("Source Text");
            var td = textProp.value;
            td.resetCharStyle();
            td.fontSize = chunk.size || 74;
            td.fillColor = chunk.color || [1, 1, 1];
            td.applyFill = true;
            td.applyStroke = true;
            td.strokeColor = [0.02, 0.04, 0.10];
            td.strokeWidth = 14;
            td.strokeOverFill = false;
            td.justification = ParagraphJustification.CENTER_JUSTIFY;
            try {{ td.font = "SegoeUI-Bold"; }} catch (e) {{
                try {{ td.font = "Arial-BoldMT"; }} catch (e2) {{}}
            }}
            td.text = chunk.text;
            textProp.setValue(td);

            // Center anchor point precisely on text bounding box
            var rect = txtLayer.sourceRectAtTime(st + 0.05, false);
            txtLayer.property("Transform").property("Anchor Point").setValue([
                rect.left + rect.width / 2,
                rect.top + rect.height / 2
            ]);
            txtLayer.property("Transform").property("Position").setValue([W / 2, chunk.y || 1100]);

            // Punchy TikTok/Shorts Spring-Bounce Pop-In Expression!
            txtLayer.property("Transform").property("Scale").expression =
                "var t = time - inPoint;\\n" +
                "var tOut = outPoint - time;\\n" +
                "var s = 100;\\n" +
                "if (t < 0.08) {{ s = linear(t, 0, 0.08, 45, 118); }}\\n" +
                "else if (t < 0.17) {{ s = easeOut(t, 0.08, 0.17, 118, 100); }}\\n" +
                "if (tOut < 0.07) {{ s = linear(tOut, 0, 0.07, 70, 100); }}\\n" +
                "[s, s];";

            // Subtle crisp Drop Shadow + Glow for pop over bright gameplay
            try {{
                var ds = txtLayer.property("Effects").addProperty("ADBE Drop Shadow");
                ds.property("Opacity").setValue(235);
                ds.property("Distance").setValue(10);
                ds.property("Softness").setValue(18);
            }} catch (e) {{}}
            if (chunk.glow) {{
                try {{
                    var gl = txtLayer.property("Effects").addProperty("ADBE Glow");
                    gl.property("Glow Threshold").setValue(65);
                    gl.property("Glow Radius").setValue(32);
                    gl.property("Glow Intensity").setValue(0.85);
                }} catch (e) {{}}
            }}
        }}

        for (var i = 0; i < M.captions.length; i++) {{
            addKineticChunk(M.captions[i], i + 1);
        }}

        // 10. HIGH-CONVERSION OUTRO: Dark Veil + Glowing Emblem + Pulsing LEXORIFT.COM + Bouncing Arrow!
        var outroVeil = comp.layers.addSolid([0.02, 0.05, 0.11], "OUTRO_COSMIC_VEIL", W, H, 1.0, DUR - tOutro + 0.3);
        outroVeil.startTime = tOutro - 0.15;
        var ovOp = outroVeil.property("Transform").property("Opacity");
        ovOp.setValueAtTime(tOutro - 0.15, 0);
        ovOp.setValueAtTime(tOutro + 0.22, 82);
        easeAll(ovOp, 75, 75);

        // Glowing LEXORIFT Emblem bouncing in at top-center
        var embLayer = comp.layers.add(emblemItem);
        embLayer.name = "OUTRO_LEXORIFT_EMBLEM";
        embLayer.inPoint = tOutro;
        embLayer.outPoint = DUR;
        embLayer.motionBlur = true;
        embLayer.property("Transform").property("Position").setValue([W / 2, 540]);
        embLayer.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = 86;\\n" +
            "if (t < 0.14) s = linear(t, 0, 0.14, 15, 102);\\n" +
            "else if (t < 0.26) s = easeOut(t, 0.14, 0.26, 102, 86);\\n" +
            "else s = 86 + Math.sin(t * 6.4) * 2.5;\\n" +
            "[s, s];";

        // Giant Emerald Pill Backing for LEXORIFT.COM
        var pillShape = comp.layers.addShape();
        pillShape.name = "OUTRO_DOMAIN_PILL_BG";
        pillShape.inPoint = tOutro + 0.06;
        pillShape.outPoint = DUR;
        pillShape.motionBlur = true;
        var grp = pillShape.property("Contents").addProperty("ADBE Vector Group");
        var rectP = grp.property("Contents").addProperty("ADBE Vector Shape - Rect");
        rectP.property("Size").setValue([790, 148]);
        rectP.property("Roundness").setValue(74);
        var fillP = grp.property("Contents").addProperty("ADBE Vector Graphic - Fill");
        fillP.property("Color").setValue([0.063, 0.725, 0.506]);
        var strokeP = grp.property("Contents").addProperty("ADBE Vector Graphic - Stroke");
        strokeP.property("Color").setValue([0.65, 0.96, 0.84]);
        strokeP.property("Stroke Width").setValue(5);
        pillShape.property("Transform").property("Position").setValue([W / 2, 865]);
        pillShape.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = 100;\\n" +
            "if (t < 0.12) s = linear(t, 0, 0.12, 20, 112);\\n" +
            "else if (t < 0.24) s = easeOut(t, 0.12, 0.24, 112, 100);\\n" +
            "else s = 100 + Math.abs(Math.sin(t * 6.38)) * 4.5;\\n" +
            "[s, s];";
        try {{
            var pgl = pillShape.property("Effects").addProperty("ADBE Glow");
            pgl.property("Glow Radius").setValue(42);
            pgl.property("Glow Intensity").setValue(1.1);
        }} catch (e) {{}}

        // Giant LEXORIFT.COM text with matching pulse expression (no parenting -> exact 100% scale!)
        var domTxt = comp.layers.addText("LEXORIFT.COM");
        domTxt.name = "OUTRO_LEXORIFT_DOMAIN_TEXT";
        domTxt.inPoint = tOutro + 0.06;
        domTxt.outPoint = DUR;
        domTxt.motionBlur = true;
        var dtd = domTxt.property("Source Text").value;
        dtd.resetCharStyle();
        dtd.fontSize = 86;
        dtd.fillColor = [0.02, 0.11, 0.08];
        dtd.applyFill = true;
        dtd.applyStroke = false;
        dtd.strokeOverFill = false;
        dtd.justification = ParagraphJustification.CENTER_JUSTIFY;
        try {{ dtd.font = "SegoeUI-Bold"; }} catch (e) {{}}
        domTxt.property("Source Text").setValue(dtd);
        var dRect = domTxt.sourceRectAtTime(tOutro + 0.12, false);
        domTxt.property("Transform").property("Anchor Point").setValue([
            dRect.left + dRect.width / 2,
            dRect.top + dRect.height / 2
        ]);
        domTxt.property("Transform").property("Position").setValue([W / 2, 865]);
        domTxt.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = 100;\\n" +
            "if (t < 0.12) s = linear(t, 0, 0.12, 20, 112);\\n" +
            "else if (t < 0.24) s = easeOut(t, 0.12, 0.24, 112, 100);\\n" +
            "else s = 100 + Math.abs(Math.sin(t * 6.38)) * 4.5;\\n" +
            "[s, s];";

        // Feature Sub-headline (strokeOverFill = false so crisp white text pops!)
        var subTxt = comp.layers.addText("FREE IN BROWSER  ·  NO SIGNUP\\nANKI (.APKG)  +  FSRS-5  +  8 LANGUAGES");
        subTxt.name = "OUTRO_SUB_FEATURES";
        subTxt.inPoint = tOutro + 0.18;
        subTxt.outPoint = DUR;
        var std = subTxt.property("Source Text").value;
        std.resetCharStyle();
        std.fontSize = 40;
        std.fillColor = [0.95, 0.98, 1.0];
        std.applyFill = true;
        std.applyStroke = true;
        std.strokeColor = [0.02, 0.05, 0.12];
        std.strokeWidth = 7;
        std.strokeOverFill = false;
        std.justification = ParagraphJustification.CENTER_JUSTIFY;
        try {{ std.font = "SegoeUI-Bold"; }} catch (e) {{}}
        subTxt.property("Source Text").setValue(std);
        var sRect = subTxt.sourceRectAtTime(tOutro + 0.25, false);
        subTxt.property("Transform").property("Anchor Point").setValue([
            sRect.left + sRect.width / 2,
            sRect.top + sRect.height / 2
        ]);
        subTxt.property("Transform").property("Position").setValue([W / 2, 1045]);

        // Pinned Comment & Bio CTA Callout + Animated Bouncing Neon Arrow!
        var pinTxt = comp.layers.addText("LINK IN PINNED COMMENT\\n& CHANNEL BIO!");
        pinTxt.name = "OUTRO_PINNED_COMMENT_CTA";
        pinTxt.inPoint = tOutro + 0.30;
        pinTxt.outPoint = DUR;
        var ptd = pinTxt.property("Source Text").value;
        ptd.resetCharStyle();
        ptd.fontSize = 54;
        ptd.fillColor = [0.99, 0.85, 0.18];
        ptd.applyFill = true;
        ptd.applyStroke = true;
        ptd.strokeColor = [0.03, 0.05, 0.12];
        ptd.strokeWidth = 10;
        ptd.strokeOverFill = false;
        ptd.justification = ParagraphJustification.CENTER_JUSTIFY;
        try {{ ptd.font = "SegoeUI-Bold"; }} catch (e) {{}}
        pinTxt.property("Source Text").setValue(ptd);
        var pRect = pinTxt.sourceRectAtTime(tOutro + 0.35, false);
        pinTxt.property("Transform").property("Anchor Point").setValue([
            pRect.left + pRect.width / 2,
            pRect.top + pRect.height / 2
        ]);
        pinTxt.property("Transform").property("Position").setValue([W / 2, 1235]);
        pinTxt.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = (t < 0.14) ? linear(t, 0, 0.14, 30, 110) : easeOut(t, 0.14, 0.25, 110, 100);\\n" +
            "[s, s];";
        try {{
            var pDrop = pinTxt.property("Effects").addProperty("ADBE Drop Shadow");
            pDrop.property("Opacity").setValue(235);
            pDrop.property("Distance").setValue(10);
            pDrop.property("Softness").setValue(18);
        }} catch (e) {{}}

        var arrLayer = comp.layers.add(arrowItem);
        arrLayer.name = "OUTRO_BOUNCING_ARROW";
        arrLayer.inPoint = tOutro + 0.35;
        arrLayer.outPoint = DUR;
        arrLayer.motionBlur = true;
        arrLayer.property("Transform").property("Scale").setValue([56, 56]);
        arrLayer.property("Transform").property("Rotation").setValue(12);
        arrLayer.property("Transform").property("Position").expression =
            "var t = time - inPoint;\\n" +
            "var bounce = Math.sin(t * 11.0) * 24;\\n" +
            "[815 + bounce, 1415 + bounce * 0.20];";

        // 11. Queue Composition for Render & Save .aep!
        var rqItem = proj.renderQueue.items.add(comp);
        var om = rqItem.outputModule(1);
        om.file = new File(M.files.aeRenderOut);

        var aepFile = new File(M.files.aepOut);
        proj.save(aepFile);

        var logFile = new File(M.files.buildLog);
        if (logFile.open("w")) {{
            logFile.writeln("OK_AEP_SAVED=" + aepFile.fsName);
            logFile.writeln("COMP=" + comp.name);
            logFile.writeln("LAYERS=" + comp.numLayers);
            logFile.writeln("DURATION=" + comp.duration.toFixed(3));
            logFile.close();
        }}
    }} catch (err) {{
        var errFile = new File(M.files.buildLog);
        if (errFile.open("w")) {{
            errFile.writeln("ERROR=" + err.toString() + " (line " + err.line + ")");
            errFile.close();
        }}
    }}

    app.endUndoGroup();
    app.endSuppressDialogs(false);
}})();
'''
    jsx_path.write_text(jsx_code, encoding="utf-8")
    print(f"  [AE JSX] Wrote After Effects 2024 script: {jsx_path}")


def main():
    AE_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    GFX_DIR.mkdir(parents=True, exist_ok=True)

    if not CLEAN_GAMEPLAY.is_file():
        raise FileNotFoundError(f"Clean gameplay master missing: {CLEAN_GAMEPLAY}")

    # Seed line 1 raw WAV from our fresh Gemini 3.8 test if present
    raw_01 = AUDIO_DIR / "tts_01_raw.wav"
    if TEST_HOOK_WAV.is_file() and not raw_01.is_file():
        shutil.copy2(TEST_HOOK_WAV, raw_01)

    # 1. Synthesize all 7 English viral narration lines via REAL Gemini 3.8 Flash TTS (voice: Puck, 1.0x natural!)
    script_lines = [
        {
            "id": "01_hook",
            "text": "Still studying German like this?",
            "chunks": [
                {"text": "STILL STUDYING", "color": [1.0, 1.0, 1.0], "y": 310, "size": 78},
                {"text": "GERMAN LIKE THIS?", "color": [0.98, 0.28, 0.28], "y": 310, "size": 78, "glow": True},
            ],
        },
        {
            "id": "02_reveal",
            "text": "I turned boring Anki decks into a space shooter!",
            "chunks": [
                {"text": "I TURNED ANKI", "color": [1.0, 1.0, 1.0], "y": 1110, "size": 78},
                {"text": "INTO A SPACE SHOOTER!", "color": [0.22, 0.90, 0.98], "y": 1110, "size": 74, "glow": True},
            ],
        },
        {
            "id": "03_anki",
            "text": "Drop any Anki file straight into your browser, or play forty built-in courses.",
            "chunks": [
                {"text": "DROP ANY .APKG FILE", "color": [0.99, 0.82, 0.16], "y": 245, "size": 74, "glow": True},
                {"text": "IN YOUR BROWSER", "color": [1.0, 1.0, 1.0], "y": 245, "size": 74},
                {"text": "OR 40 A1–B2 COURSES", "color": [0.35, 0.92, 1.0], "y": 245, "size": 70, "glow": True},
            ],
        },
        {
            "id": "04_articles",
            "text": "Every word glows by article, with real studio pronunciation.",
            "chunks": [
                {"text": "DER · DIE · DAS COLORS", "color": [0.96, 0.45, 0.72], "y": 1110, "size": 72, "glow": True},
                {"text": "REAL STUDIO VOICE!", "color": [1.0, 1.0, 1.0], "y": 1110, "size": 76, "glow": True},
            ],
        },
        {
            "id": "05_weapons",
            "text": "Unlock six sci-fi weapons — Gravity Waves, Missiles, and Neon-Synth!",
            "chunks": [
                {"text": "6 SCI-FI WEAPONS!", "color": [0.99, 0.62, 0.22], "y": 1110, "size": 78, "glow": True},
                {"text": "GRAVITY WAVE + MISSILES", "color": [1.0, 1.0, 1.0], "y": 1110, "size": 66},
                {"text": "NEON-SYNTH + EMP!", "color": [0.92, 0.48, 0.98], "y": 1110, "size": 74, "glow": True},
            ],
        },
        {
            "id": "06_fsrs",
            "text": "Powered by real FSRS-5 spaced repetition, synced in one click.",
            "chunks": [
                {"text": "REAL FSRS-5 MEMORY", "color": [0.22, 0.92, 0.64], "y": 295, "size": 74, "glow": True},
                {"text": "1-CLICK CLOUD SYNC", "color": [1.0, 1.0, 1.0], "y": 295, "size": 72},
            ],
        },
        {
            "id": "07_cta",
            "text": "Play free right now at lexorift dot com — link in the pinned comment and bio!",
            "chunks": [],  # Outro has dedicated giant pulsing LEXORIFT.COM + bouncing arrow!
        },
    ]

    print("=== 1. Synthesizing 7 Viral Beats via Gemini 3.8 Flash TTS ===")
    durs = {}
    wavs = {}
    for idx, item in enumerate(script_lines, start=1):
        raw_p = AUDIO_DIR / f"tts_{idx:02d}_raw.wav"
        clean_p = AUDIO_DIR / f"tts_{idx:02d}.wav"
        sp = 1.04 if idx <= 2 else 1.13
        d = fetch_gemini_tts38(item["text"], raw_p, clean_p, voice="Puck", speed=sp)
        durs[item["id"]] = d
        wavs[item["id"]] = clean_p
        print(f"    {item['id']}: {d:.2f}s (speed={sp}x)")

    # 2. Compute razor-tight viral timeline aligned to viral_en_de_clean.mp4 marks!
    # Clean gameplay has: anki_open=5.598s, combat_resume=9.404s, victory=21.227s, total=25.301s
    # We prepend 1.85s Boring Anki Cold-Open, so gameplay starts at tDrop = 1.85s (with -0.12s trim -> game_t = t - 1.73s)
    t_drop = max(1.85, round(durs["01_hook"] + 0.35, 3))
    t_stamp = round(t_drop - 0.82, 3)
    game_offset = t_drop - 0.12  # gameplay frame 0 sits at game_offset

    t_anki_show = round(game_offset + 5.60, 3)
    t_combat_back = round(game_offset + 9.40, 3)
    t_weapons = round(t_combat_back + 4.30, 3)
    t_emp = round(game_offset + 19.35, 3)
    t_victory = round(game_offset + 21.25, 3)

    # Schedule narration clips cleanly with zero overlaps + 0.9s breathing pocket after articles for German audio!
    planned_starts = {
        "01_hook": 0.08,
        "02_reveal": t_drop + 0.12,
        "03_anki": t_anki_show - 0.10,
        "04_articles": t_combat_back + 0.15,
        "05_weapons": t_weapons - 0.10,
        "06_fsrs": t_victory - 1.45,
        "07_cta": t_victory + 1.35,
    }

    scheduled = []
    prev_end = 0.0
    for item in script_lines:
        iid = item["id"]
        gap = 0.85 if (scheduled and scheduled[-1]["id"] == "04_articles") else 0.16
        st = max(planned_starts[iid], prev_end + gap) if prev_end > 0 else planned_starts[iid]
        en = st + durs[iid]
        scheduled.append({**item, "start": round(st, 3), "end": round(en, 3), "dur": round(durs[iid], 3), "wav": wavs[iid]})
        prev_end = en

    t_outro = round(scheduled[-1]["start"] - 0.15, 3)
    total_dur = round(max(game_offset + 25.30, scheduled[-1]["end"] + 0.70), 3)

    # Build word-chunk kinetic caption timing proportional to character lengths
    ae_captions = []
    for s in scheduled:
        chunks = s["chunks"]
        if not chunks:
            continue
        weights = [max(4, len(c["text"])) for c in chunks]
        w_sum = float(sum(weights))
        cur_t = s["start"]
        for ci, c in enumerate(chunks):
            span = s["dur"] * (weights[ci] / w_sum)
            c_end = s["end"] + 0.15 if ci == len(chunks) - 1 else cur_t + span
            ae_captions.append({
                "text": c["text"],
                "start": round(cur_t, 3),
                "end": round(c_end, 3),
                "color": c["color"],
                "y": c["y"],
                "size": c["size"],
                "glow": bool(c.get("glow", False)),
            })
            cur_t += span

    print("\n=== 2. Synthesizing 122 BPM Synthwave Music + Pro Sound Design SFX ===")
    music_wav = AUDIO_DIR / "synthwave_bed.wav"
    sfx_wav = AUDIO_DIR / "sfx_hits.wav"
    whoosh_times = [t_anki_show, t_combat_back, t_weapons, t_victory, t_outro]
    synth_sfx_and_synthwave(
        total_dur=total_dur,
        drop_time=t_drop,
        whoosh_times=whoosh_times,
        stamp_time=t_stamp,
        emp_time=t_emp,
        out_music_wav=music_wav,
        out_sfx_wav=sfx_wav,
    )

    print("\n=== 3. Mixing Broadcast -14 LUFS Master Audio (Gemini 3.8 TTS + Music + SFX + Gameplay) ===")
    master_audio_wav = AUDIO_DIR / "master_audio_v2.wav"
    inputs = ["-i", str(CLEAN_GAMEPLAY), "-i", str(music_wav), "-i", str(sfx_wav)]
    for s in scheduled:
        inputs.extend(["-i", str(s["wav"])])

    af = []
    # Delay gameplay audio to start at game_offset (after Boring Anki cold-open)
    g_ms = int(round(game_offset * 1000))
    af.append(f"[0:a]adelay={g_ms}|{g_ms},apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},volume=0.82[game_a]")
    af.append(f"[1:a]apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},volume=0.34[mus_a]")
    af.append(f"[2:a]apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},volume=0.68[sfx_a]")

    # Mix all 7 Gemini 3.8 Flash TTS lines
    n_labels = []
    for i, s in enumerate(scheduled):
        ms = int(round(s["start"] * 1000))
        lbl = f"v{i}"
        af.append(f"[{3 + i}:a]adelay={ms}|{ms},volume=1.40[{lbl}]")
        n_labels.append(f"[{lbl}]")

    af.append(
        f"{''.join(n_labels)}amix=inputs={len(scheduled)}:duration=longest:normalize=0,"
        f"apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},"
        f"acompressor=threshold=-16dB:ratio=3:attack=6:release=95:makeup=2.0[narr_bus]"
    )
    af.append("[narr_bus]asplit=3[narr_mix][narr_sc1][narr_sc2]")
    # Sidechain-duck BOTH music AND gameplay audio cleanly when narrator speaks!
    af.append("[mus_a][narr_sc1]sidechaincompress=threshold=0.025:ratio=6:attack=12:release=220:makeup=1[mus_duck]")
    af.append("[game_a][narr_sc2]sidechaincompress=threshold=0.025:ratio=5:attack=12:release=200:makeup=1[game_duck]")
    af.append(
        "[narr_mix][mus_duck][game_duck][sfx_a]amix=inputs=4:duration=first:normalize=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=8,alimiter=limit=0.95[aout]"
    )

    run_ffmpeg(
        [
            *inputs,
            "-filter_complex", ";".join(af),
            "-map", "[aout]",
            "-ar", str(SAMPLE_RATE),
            "-ac", "2",
            str(master_audio_wav),
        ],
        "mix master_audio_v2.wav",
    )
    print(f"  [Master Mix] Ready: {master_audio_wav} ({total_dur:.2f}s, {master_audio_wav.stat().st_size//1024} KB)")

    print("\n=== 4. Generating Viral GFX + Padded Gameplay + After Effects 2024 Script ===")
    generate_gfx_assets()

    # Freeze-pad the end of clean gameplay (skip if already generated & locked by open AE GUI!)
    gameplay_padded = ASSETS_DIR / "gameplay_padded.mp4"
    if not (gameplay_padded.is_file() and gameplay_padded.stat().st_size > 1000000):
        pad_needed = max(2.0, (total_dur - game_offset) - 25.25 + 1.2)
        run_ffmpeg(
            [
                "-i", str(CLEAN_GAMEPLAY),
                "-vf", f"tpad=stop_mode=clone:stop_duration={pad_needed:.3f},format=yuv420p",
                "-an",
                "-c:v", "libx264",
                "-crf", "16",
                "-preset", "fast",
                "-r", "60",
                str(gameplay_padded),
            ],
            "pad gameplay video for AE outro",
        )
    else:
        print(f"  [Gameplay] Reusing existing padded footage: {gameplay_padded.name}")

    manifest = {
        "totalDur": total_dur,
        "marks": {
            "stamp": t_stamp,
            "drop": t_drop,
            "ankiShow": t_anki_show,
            "combatBack": t_combat_back,
            "weapons": t_weapons,
            "emp": t_emp,
            "victory": t_victory,
            "outro": t_outro,
        },
        "captions": ae_captions,
        "files": {
            "gameplay": gameplay_padded.resolve().as_posix(),
            "masterAudio": master_audio_wav.resolve().as_posix(),
            "ankiCard": (GFX_DIR / "anki_boring_card.png").resolve().as_posix(),
            "redX": (GFX_DIR / "red_x_stamp.png").resolve().as_posix(),
            "ctaArrow": (GFX_DIR / "cta_arrow.png").resolve().as_posix(),
            "emblem": (GFX_DIR / "lexorift_emblem_badge.png").resolve().as_posix(),
            "aepOut": (AE_DIR / "lexorift_viral_v2_en_de.aep").resolve().as_posix(),
            "aeRenderOut": (AE_DIR / "lexorift_viral_v2_raw.mov").resolve().as_posix(),
            "buildLog": (AE_DIR / "ae_build_log.txt").resolve().as_posix(),
        },
    }
    (AE_DIR / "ae_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    jsx_path = AE_DIR / "build_lexorift_viral_v2.jsx"
    write_ae_builder_jsx(manifest, jsx_path)

    print("\n=== ALL ASSETS & AE 2024 BUILDER READY ===")
    print(f"  Duration : {total_dur:.2f}s @ 60fps (1080x1920)")
    print(f"  Marks    : {manifest['marks']}")
    print(f"  AE Script: {jsx_path}")


if __name__ == "__main__":
    main()

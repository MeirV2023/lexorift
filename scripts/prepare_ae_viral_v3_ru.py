#!/usr/bin/env python3
"""
LEXORIFT Viral V3 (RU -> DE) — Cinema-Grade Adobe After Effects 2024 Production Pipeline
=========================================================================================
Generates a complete editable 1080x1920 @ 60 FPS After Effects 2024 project + studio assets:
  1. Real Gemini 3.8 Flash TTS Russian studio narration (voice: Puck, broadcast EQ + pacing)
  2. Upgraded 122 BPM Retro-Cyberpunk Synthwave Music + Cinematic SFX (Clock, Stamp, Riser,
     Massive Sub-Bass Shatter Drop, Laser Whooshes, Gravity-Wave Boom, Rocket Blast, Sparkle)
  3. Broadcast -14 LUFS Master Audio Mix (Sidechain-ducked Music & Gameplay under Narration)
  4. Split-Screen Visual Hook from Frame 0.00s (Boring Russian Anki TOP vs Live 60fps Space
     Combat BOTTOM + Glowing Neon VS Divider + Red X Slam)
  5. Real Verified Adobe After Effects 2024 VFX Stack:
       - 3D Layer Perspective Whip-Shatter Transition + 3D Camera Tilts + 180-deg Motion Blur
       - RGB Chromatic Aberration Glitch Rig (ADBE Shift Channels Additive Split)
       - Velocity Lens Warp Punch (ADBE Optics Compensation FOV + Reverse Lens Distortion)
       - Zoom Impact Burst (CC Radial Fast Blur) + Exposure Flash (ADBE Exposure2)
       - True Neon Glow (ADBE Glo2 — verified AE 2024 matchName!)
       - Holographic Metallic Sheen (CC Light Sweep on Anki Modal, Victory & LEXORIFT.COM Pill)
       - Expanding Neon Vector Shockwave Rings + Rotating Holographic Portal Ring
       - Cosmic Depth Particles (CC Particle Systems II + CC Star Burst)
       - 122 BPM Beat-Synced Camera Micro-Pump & Outro Pulse
       - Bouncy Cyrillic Kinetic Subtitles (SegoeUI-Black + Dark Backing Pill + ADBE Glo2)
"""

import json
import math
import os
import random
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
AE_DIR = ROOT_DIR / "videos" / "ae_v3_ru"
ASSETS_DIR = AE_DIR / "assets"
AUDIO_DIR = ASSETS_DIR / "audio"
GFX_DIR = ASSETS_DIR / "gfx"
CLEAN_GAMEPLAY = ROOT_DIR / "videos" / "viral_ru_de_clean.mp4"
MARKS_JSON = ROOT_DIR / "videos" / "previews" / "viral_ru_de_marks.json"
AVATAR_SRC = Path(
    r"C:\Users\PC\.gemini\antigravity\brain\7ae2b57b-d81f-4334-8cd0-a0082f272334\brand_kit\avatar_emblem_1024.png"
)

API_BASE = "https://www.lexorift.com"
SAMPLE_RATE = 48000
FONT_BLACK = r"C:\Windows\Fonts\seguibl.ttf"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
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


def fetch_gemini_tts38_ru(
    text: str,
    out_raw: Path,
    out_clean: Path,
    voice: str = "Puck",
    speed: float = 1.15,
) -> float:
    """Fetch or reuse authentic Gemini 3.8 Flash TTS Russian studio WAV and polish for broadcast."""
    if not (out_raw.is_file() and out_raw.stat().st_size > 3000):
        qs = urllib.parse.urlencode(
            {
                "text": text,
                "lang": "ru",
                "voice": voice,
                "model": "gemini-3.8-flash-tts",
            }
        )
        url = f"{API_BASE}/api/tts?{qs}"
        last_err = None
        for attempt in range(1, 5):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "LEXORIFT-AE-V3-RU/1.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = r.read()
                    if r.status == 200 and len(data) > 3000:
                        out_raw.write_bytes(data)
                        print(
                            f"  [Gemini 3.8 RU] OK -> {r.headers.get('X-TTS-Model')} "
                            f"({r.headers.get('X-TTS-Cache')}, rem={r.headers.get('X-TTS-Quota-Remaining')}, {len(data)//1024} KB)"
                        )
                        time.sleep(0.6)
                        break
            except Exception as err:
                last_err = err
                time.sleep(1.5 * attempt)
        else:
            raise RuntimeError(f"Gemini 3.8 RU TTS failed for '{text}': {last_err}")
    else:
        print(f"  [Gemini 3.8 RU] Reusing verified studio WAV: {out_raw.name}")

    # Broadcast Russian voice chain: tight silence trim + warm low-cut + airy presence + crisp tempo
    af_chain = [
        "silenceremove=start_periods=1:start_silence=0.02:start_threshold=-40dB",
        "areverse",
        "silenceremove=start_periods=1:start_silence=0.02:start_threshold=-40dB",
        "areverse",
        "highpass=f=80",
        "equalizer=f=220:width_type=o:width=1.2:g=1.4",
        "equalizer=f=3400:width_type=o:width=1.3:g=2.8",
        "equalizer=f=8500:width_type=o:width=1.4:g=1.5",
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
        f"polish ru tts {out_clean.name}",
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


def synth_sfx_and_cyberpunk_music(
    total_dur: float,
    drop_time: float,
    stamp_time: float,
    gwave_time: float,
    rockets_time: float,
    neonsynth_time: float,
    whoosh_times: list[float],
    outro_time: float,
    out_music_wav: Path,
    out_sfx_wav: Path,
) -> None:
    """
    Generate 100% copyright-free studio audio:
      - out_music_wav: 122 BPM Cyberpunk-Synthwave (punchy 4/4 kick, gated 80s snare, stereo hats,
        rolling sawtooth sub-bass, shimmering octave lead arpeggio, warm stereo cosmic pad)
      - out_sfx_wav: clock ticks, Red X slam thud, tension riser, massive sub-bass drop + glass shatter,
        Gravity-Wave resonance pulse, Rocket impact boom, Neon-Synth shimmer, cinematic whooshes, outro chime
    """
    sr = SAMPLE_RATE
    n_total = int(math.ceil(total_dur * sr))
    mus_l = [0.0] * n_total
    mus_r = [0.0] * n_total
    sfx_l = [0.0] * n_total
    sfx_r = [0.0] * n_total
    rng = random.Random(202603)

    def add_mono(buf_l, buf_r, start_s, samples, pan=0.0):
        idx0 = int(start_s * sr)
        gl = math.sqrt(0.5 * (1.0 - pan))
        gr = math.sqrt(0.5 * (1.0 + pan))
        for k, v in enumerate(samples):
            p = idx0 + k
            if 0 <= p < n_total:
                buf_l[p] += v * gl
                buf_r[p] += v * gr

    # 1. Cold-Open Subtle Tension Heartbeat / Clock Ticks
    for tick_t in (0.12, 0.52, 0.92):
        if tick_t < stamp_time - 0.12:
            ln = int(0.055 * sr)
            s = [
                math.sin(2 * math.pi * 1720 * (i / sr)) * math.exp(-i / (0.0075 * sr)) * 0.24
                for i in range(ln)
            ]
            add_mono(sfx_l, sfx_r, tick_t, s)

    # 2. Heavy Red X Stamp Slam Thud + metallic snap
    ln = int(0.28 * sr)
    stamp_s = [
        (
            math.sin(2 * math.pi * (155 * math.exp(-i / (0.045 * sr)) + 38) * (i / sr)) * 0.78
            + (rng.uniform(-1, 1) * math.exp(-i / (0.022 * sr)) * 0.42)
            + math.sin(2 * math.pi * 880 * (i / sr)) * math.exp(-i / (0.015 * sr)) * 0.18
        )
        * math.exp(-i / (0.085 * sr))
        for i in range(ln)
    ]
    add_mono(sfx_l, sfx_r, stamp_time, stamp_s)

    # 3. High-Tension Sci-Fi Riser into Shatter Drop
    riser_dur = min(1.05, max(0.55, drop_time - 0.45))
    riser_start = max(0.0, drop_time - riser_dur)
    rn = int(riser_dur * sr)
    phase = 0.0
    riser = []
    for i in range(rn):
        u = i / float(rn)
        freq = 150.0 + (2100.0 * (u ** 2.4))
        phase += 2 * math.pi * freq / sr
        noise = rng.uniform(-1, 1) * (u ** 2.1) * 0.30
        riser.append((math.sin(phase) * 0.18 + noise) * (u ** 1.5))
    add_mono(sfx_l, sfx_r, riser_start, riser)

    # 4. MASSIVE Sub-Bass Drop + Glass/Glitch Shatter at drop_time
    dn = int(1.05 * sr)
    ph = 0.0
    drop_s = []
    for i in range(dn):
        t = i / float(sr)
        f = 34.0 + 112.0 * math.exp(-t / 0.085)
        ph += 2 * math.pi * f / sr
        sub = math.sin(ph) * math.exp(-t / 0.36) * 0.92
        shatter = (
            (rng.uniform(-1, 1) * 0.48 + math.sin(2 * math.pi * 2850 * t) * 0.16)
            * math.exp(-t / 0.055)
            if t < 0.24
            else 0.0
        )
        glitch = (
            math.sin(2 * math.pi * (1080 if int(t * 95) % 2 == 0 else 440) * t)
            * math.exp(-t / 0.11)
            * 0.28
            if t < 0.25
            else 0.0
        )
        drop_s.append(sub + shatter + glitch)
    add_mono(sfx_l, sfx_r, drop_time, drop_s)

    # 5. Gravity-Wave Sci-Fi Sub-Pulse Boom
    if 0 < gwave_time < total_dur - 0.5:
        gn = int(0.85 * sr)
        gph = 0.0
        gw_s = []
        for i in range(gn):
            t = i / float(sr)
            f = 42.0 + 210.0 * math.exp(-t / 0.13)
            gph += 2 * math.pi * f / sr
            ring = math.sin(2 * math.pi * (520.0 - 240.0 * t) * t) * math.exp(-t / 0.18) * 0.22
            gw_s.append((math.sin(gph) * 0.65 + ring) * math.exp(-t / 0.28))
        add_mono(sfx_l, sfx_r, gwave_time, gw_s)

    # 6. Rocket Blast Impact Boom
    if 0 < rockets_time < total_dur - 0.5:
        rkn = int(0.65 * sr)
        rkph = 0.0
        rk_s = []
        for i in range(rkn):
            t = i / float(sr)
            f = 38.0 + 140.0 * math.exp(-t / 0.08)
            rkph += 2 * math.pi * f / sr
            rk_s.append((math.sin(rkph) * 0.55 + rng.uniform(-1, 1) * 0.30 * math.exp(-t / 0.07)) * math.exp(-t / 0.22))
        add_mono(sfx_l, sfx_r, rockets_time, rk_s)

    # 7. Neon-Synth Laser Shimmer Chord
    if 0 < neonsynth_time < total_dur - 0.5:
        nsn = int(0.55 * sr)
        ns_s = []
        for i in range(nsn):
            t = i / float(sr)
            u = i / float(nsn)
            env = math.sin(min(1.0, u * 8.0) * math.pi * 0.5) * math.exp(-t / 0.22)
            chord = (
                math.sin(2 * math.pi * 587.33 * t)
                + 0.7 * math.sin(2 * math.pi * 880.0 * t)
                + 0.5 * math.sin(2 * math.pi * 1174.66 * t)
            ) * 0.14
            ns_s.append(chord * env)
        add_mono(sfx_l, sfx_r, neonsynth_time, ns_s)

    # 8. Cinematic Whooshes on Camera Transitions
    for wt in whoosh_times:
        wn = int(0.32 * sr)
        w_samples = []
        lp = 0.0
        for i in range(wn):
            u = i / float(wn)
            env = math.sin(math.pi * u) ** 1.6
            cutoff = 0.06 + 0.40 * math.sin(math.pi * u)
            raw = rng.uniform(-1, 1)
            lp += cutoff * (raw - lp)
            w_samples.append(lp * env * 0.42)
        add_mono(sfx_l, sfx_r, max(0.0, wt - 0.14), w_samples, pan=rng.uniform(-0.28, 0.28))

    # 9. Outro Bright Holographic Shimmer Chime
    if 0 < outro_time < total_dur - 0.6:
        cn = int(0.95 * sr)
        chime = []
        for i in range(cn):
            t = i / float(sr)
            env = math.sin(min(1.0, t / 0.04) * math.pi * 0.5) * math.exp(-t / 0.36)
            v = (
                math.sin(2 * math.pi * 587.33 * t) * 0.20
                + math.sin(2 * math.pi * 880.0 * t) * 0.16
                + math.sin(2 * math.pi * 1174.66 * t) * 0.12
                + math.sin(2 * math.pi * 1760.0 * t) * 0.08
            )
            chime.append(v * env)
        add_mono(sfx_l, sfx_r, outro_time, chime)

    # 10. MUSIC: 122 BPM Driving Retro-Cyberpunk Synthwave (starts cleanly on drop_time!)
    bpm = 122.0
    beat_s = 60.0 / bpm
    step16_s = beat_s / 4.0

    # Epic D-minor Cyberpunk progression: Dm -> Bb -> F -> C
    chord_roots = [73.42, 58.27, 87.31, 65.41]
    arp_ratios = [1.0, 1.0, 2.0, 1.0, 1.5, 1.0, 2.0, 1.5]
    lead_ratios = [4.0, 4.756, 6.0, 8.0, 6.0, 4.756, 4.0, 3.0]
    pad_ratios = [2.0, 2.378, 3.0]

    t_cur = drop_time
    step_idx = 0
    while t_cur < total_dur - 0.05:
        bar = (step_idx // 16) % len(chord_roots)
        root_f = chord_roots[bar]
        sub_step = step_idx % 16

        # Punchy 4-on-the-floor Kick
        if sub_step % 4 == 0:
            kn = int(0.18 * sr)
            kph = 0.0
            kick = []
            for i in range(kn):
                t = i / float(sr)
                kf = 46.0 + 122.0 * math.exp(-t / 0.024)
                kph += 2 * math.pi * kf / sr
                kick.append(math.sin(kph) * math.exp(-t / 0.075) * 0.44)
            add_mono(mus_l, mus_r, t_cur, kick)

        # Gated 80s Snare on 2 & 4
        if sub_step in (4, 12):
            sn = int(0.17 * sr)
            snare = []
            for i in range(sn):
                t = i / float(sr)
                body = math.sin(2 * math.pi * 192 * t) * math.exp(-t / 0.032) * 0.24
                wire = rng.uniform(-1, 1) * math.exp(-t / 0.072) * 0.25
                snare.append(body + wire)
            add_mono(mus_l, mus_r, t_cur, snare)

        # Crisp Stereo Hi-Hat
        if sub_step in (2, 6, 10, 14):
            hn = int(0.045 * sr)
            hat = [rng.uniform(-1, 1) * math.exp(-(i / sr) / 0.012) * 0.11 for i in range(hn)]
            add_mono(mus_l, mus_r, t_cur, hat, pan=0.26 if sub_step in (2, 10) else -0.26)

        # Rolling 16th-Note Sawtooth Bass
        bn = int(step16_s * 0.92 * sr)
        bf = root_f * arp_ratios[sub_step % len(arp_ratios)]
        duck = 0.52 if (sub_step % 4 == 0) else 1.0
        bass = []
        lp_b = 0.0
        for i in range(bn):
            t = i / float(sr)
            u = i / float(bn)
            saw = 2.0 * ((bf * t) % 1.0) - 1.0
            lp_b += 0.24 * (saw - lp_b)
            env = math.sin(min(1.0, u * 12.0) * math.pi * 0.5) * math.exp(-u * 2.0)
            bass.append((lp_b * 0.22 + math.sin(2 * math.pi * bf * t) * 0.14) * env * duck)
        add_mono(mus_l, mus_r, t_cur, bass)

        # Shimmering Cyberpunk Pluck Arp (every 8th note, stereo panned!)
        if sub_step % 2 == 0 and t_cur >= gwave_time - 0.5:
            an = int(step16_s * 1.45 * sr)
            af = root_f * lead_ratios[(sub_step // 2) % len(lead_ratios)]
            arp = []
            for i in range(an):
                t = i / float(sr)
                u = i / float(an)
                env = math.sin(min(1.0, u * 14.0) * math.pi * 0.5) * math.exp(-u * 3.2)
                val = (math.sin(2 * math.pi * af * t) * 0.075 + math.sin(2 * math.pi * af * 2 * t) * 0.025) * env
                arp.append(val)
            add_mono(mus_l, mus_r, t_cur, arp, pan=0.35 if (sub_step % 4 == 0) else -0.35)

        # Warm Stereo Cosmic Pad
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
                for r_mult in pad_ratios:
                    f0 = root_f * r_mult * 2.0
                    vl += math.sin(2 * math.pi * (f0 * 0.998) * t)
                    vr += math.sin(2 * math.pi * (f0 * 1.002) * t)
                mus_l[p] += vl * env * 0.048
                mus_r[p] += vr * env * 0.048

        t_cur += step16_s
        step_idx += 1

    # Gentle music fade-out on final 0.7s
    fade_n = int(0.7 * sr)
    for i in range(fade_n):
        idx = n_total - 1 - i
        if idx >= 0:
            g = i / float(fade_n)
            mus_l[idx] *= g
            mus_r[idx] *= g

    write_stereo_wav(out_music_wav, mus_l, mus_r, sr)
    write_stereo_wav(out_sfx_wav, sfx_l, sfx_r, sr)
    print(
        f"  [Audio Synth] 122 BPM Cyberpunk Synthwave ({out_music_wav.stat().st_size//1024} KB) "
        f"+ Pro SFX ({out_sfx_wav.stat().st_size//1024} KB)"
    )


def generate_ru_gfx_assets() -> None:
    """Create studio-crisp Russian visual assets for Split-Screen Cold-Open, Red X, VS Badge & Outro."""
    GFX_DIR.mkdir(parents=True, exist_ok=True)
    W, H_TOP = 1080, 820

    # 1. Russian Boring Anki Top-Half Split Card (1080x820 RGBA — sits cleanly over top half from 0.00s!)
    card = Image.new("RGBA", (W, H_TOP), (226, 229, 234, 255))
    d = ImageDraw.Draw(card)

    # Dull Anki header bar
    d.rectangle([0, 0, W, 118], fill=(204, 210, 218, 255))
    d.line([(0, 118), (W, 118)], fill=(156, 163, 175, 255), width=3)

    f_hdr = ImageFont.truetype(FONT_BOLD, 32)
    f_small = ImageFont.truetype(FONT_REG, 26)
    f_word = ImageFont.truetype(FONT_BLACK, 74)
    f_sub = ImageFont.truetype(FONT_REG, 32)
    f_btn = ImageFont.truetype(FONT_BOLD, 34)
    f_tag = ImageFont.truetype(FONT_BLACK, 30)

    d.text((48, 42), "Anki  ·  Немецкий B1", font=f_hdr, fill=(55, 65, 81, 255))
    # Red overdue pill
    d.rounded_rectangle([W - 355, 30, W - 40, 88], radius=14, fill=(254, 226, 226, 255), outline=(220, 38, 38, 255), width=2)
    d.text((W - 332, 40), "247 к повторению", font=ImageFont.truetype(FONT_BOLD, 28), fill=(185, 28, 28, 255))

    # Central dull white flashcard box
    cx0, cy0, cx1, cy1 = 62, 168, W - 62, 748
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=22, fill=(255, 255, 255, 255), outline=(198, 206, 218, 255), width=4)
    d.text((cx0 + 42, cy0 + 30), "КАРТОЧКА  1 / 247   ·   СКУЧНАЯ ЗУБРЁЖКА", font=f_small, fill=(148, 163, 184, 255))
    d.line([(cx0 + 36, cy0 + 82), (cx1 - 36, cy0 + 82)], fill=(226, 232, 240, 255), width=2)

    word = "die Urlaubsplanung"
    wb = d.textbbox((0, 0), word, font=f_word)
    d.text(((W - (wb[2] - wb[0])) // 2, cy0 + 160), word, font=f_word, fill=(17, 24, 39, 255))

    sub = "(сущ. · жен. род · уровень B1)"
    sb = d.textbbox((0, 0), sub, font=f_sub)
    d.text(((W - (sb[2] - sb[0])) // 2, cy0 + 275), sub, font=f_sub, fill=(107, 114, 128, 255))

    # Dull "Показать ответ" button
    bx0, by0, bx1, by1 = 230, cy1 - 125, W - 230, cy1 - 44
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill=(229, 231, 235, 255), outline=(156, 163, 175, 255), width=3)
    bt = "Показать ответ"
    bb = d.textbbox((0, 0), bt, font=f_btn)
    d.text(((W - (bb[2] - bb[0])) // 2, by0 + 18), bt, font=f_btn, fill=(75, 85, 99, 255))

    card.save(GFX_DIR / "anki_split_top_ru.png", optimize=True)

    # 2. Neon VS Divider Badge (1080x160 RGBA — glowing cyan/red laser divider between boring top & epic bottom!)
    DW, DH = 1080, 160
    div = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
    dg = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
    dgd = ImageDraw.Draw(dg)
    dgd.line([(0, DH // 2), (DW, DH // 2)], fill=(34, 211, 238, 240), width=18)
    dgd.ellipse([DW // 2 - 58, DH // 2 - 58, DW // 2 + 58, DH // 2 + 58], fill=(14, 165, 233, 210))
    dg = dg.filter(ImageFilter.GaussianBlur(14))
    div = Image.alpha_composite(div, dg)

    dd = ImageDraw.Draw(div)
    dd.line([(0, DH // 2), (DW, DH // 2)], fill=(186, 250, 255, 255), width=6)

    # Left label: ▲ ОБЫЧНЫЕ КАРТОЧКИ   |   Right label: ▼ ИГРА LEXORIFT
    f_pill = ImageFont.truetype(FONT_BLACK, 22)
    dd.rounded_rectangle([36, DH // 2 - 34, 356, DH // 2 + 34], radius=18, fill=(127, 29, 29, 240), outline=(248, 113, 113, 255), width=3)
    dd.text((196, DH // 2), "▲ ОБЫЧНЫЕ КАРТОЧКИ", font=f_pill, fill=(254, 226, 226, 255), anchor="mm")

    dd.rounded_rectangle([DW - 356, DH // 2 - 34, DW - 36, DH // 2 + 34], radius=18, fill=(6, 78, 59, 242), outline=(52, 211, 153, 255), width=3)
    dd.text((DW - 196, DH // 2), "▼ ИГРА LEXORIFT", font=f_pill, fill=(167, 243, 208, 255), anchor="mm")

    # Center VS circle (exact geometric center via anchor="mm")
    dd.ellipse([DW // 2 - 50, DH // 2 - 50, DW // 2 + 50, DH // 2 + 50], fill=(11, 20, 42, 255), outline=(56, 189, 248, 255), width=6)
    vs_f = ImageFont.truetype(FONT_BLACK, 44)
    dd.text((DW // 2, DH // 2), "VS", font=vs_f, fill=(255, 255, 255, 255), anchor="mm")
    div.save(GFX_DIR / "vs_divider_ru.png", optimize=True)

    # 3. Bold Glowing Red X Stamp (560x560 RGBA)
    S = 560
    stamp = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([38, 38, S - 38, S - 38], outline=(239, 68, 68, 220), width=30)
    gd.line([(145, 145), (S - 145, S - 145)], fill=(239, 68, 68, 230), width=48)
    gd.line([(S - 145, 145), (145, S - 145)], fill=(239, 68, 68, 230), width=48)
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    stamp = Image.alpha_composite(stamp, glow)
    sd = ImageDraw.Draw(stamp)
    sd.ellipse([42, 42, S - 42, S - 42], fill=(127, 29, 29, 95), outline=(239, 68, 68, 255), width=24)
    sd.line([(145, 145), (S - 145, S - 145)], fill=(248, 113, 113, 255), width=42)
    sd.line([(S - 145, 145), (145, S - 145)], fill=(248, 113, 113, 255), width=42)
    sd.line([(145, 145), (S - 145, S - 145)], fill=(254, 226, 226, 255), width=14)
    sd.line([(S - 145, 145), (145, S - 145)], fill=(254, 226, 226, 255), width=14)
    stamp.save(GFX_DIR / "red_x_stamp.png", optimize=True)

    # 4. Glowing Neon CTA Arrow pointing cleanly down-right (420x220 RGBA)
    AW, AH = 420, 220
    arr = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
    ag = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
    agd = ImageDraw.Draw(ag)
    pts = [(45, 76), (255, 76), (255, 28), (385, 110), (255, 192), (255, 144), (45, 144)]
    agd.polygon(pts, fill=(52, 211, 153, 220), outline=(167, 243, 208, 255))
    ag = ag.filter(ImageFilter.GaussianBlur(14))
    arr = Image.alpha_composite(arr, ag)
    ad = ImageDraw.Draw(arr)
    ad.polygon(pts, fill=(16, 185, 129, 255), outline=(236, 253, 245, 255))
    arr.save(GFX_DIR / "cta_arrow.png", optimize=True)

    # 5. Circular-safe LEXORIFT Brand Emblem with Cyan Halo
    if AVATAR_SRC.is_file():
        em = Image.open(AVATAR_SRC).convert("RGBA").resize((420, 420), Image.Resampling.LANCZOS)
        circ = Image.new("L", (420, 420), 0)
        ImageDraw.Draw(circ).ellipse([10, 10, 410, 410], fill=255)
        out_em = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
        out_em.paste(em, (0, 0), circ)
        ImageDraw.Draw(out_em).ellipse([8, 8, 412, 412], outline=(56, 189, 248, 250), width=7)
        out_em.save(GFX_DIR / "lexorift_emblem_badge.png", optimize=True)

    print(f"  [GFX RU] Built split-screen & outro visual assets in {GFX_DIR}")


def write_ae_v3_ru_jsx(manifest: dict, jsx_path: Path) -> None:
    """Write a cinema-grade Adobe After Effects 2024 ExtendScript builder using 100% verified VFX."""
    m_json = json.dumps(manifest, ensure_ascii=False, indent=2)
    jsx_code = f'''// ============================================================================
// LEXORIFT VIRAL V3 (RU -> DE) — Cinema-Grade Adobe After Effects 2024 Builder
// 100% Verified AE 2024 MatchNames:
//   - Split-Screen Hook from Frame 0.00s (Boring Anki TOP vs Live Combat BOTTOM)
//   - 3D Layer Whip-Shatter Transition + 3D Camera Perspective Tilts + Motion Blur
//   - RGB Chromatic Aberration Glitch Rig (ADBE Shift Channels Additive Split)
//   - Velocity Lens Warp (ADBE Optics Compensation) + Zoom Burst (CC Radial Fast Blur)
//   - Exposure Impact Flash (ADBE Exposure2) + True Neon Glow (ADBE Glo2)
//   - Holographic Metallic Sheen (CC Light Sweep) on Anki Modal, Victory & Outro Pill
//   - Expanding Neon Vector Shockwave Rings + Rotating Portal Ring
//   - Cosmic Depth Particles (CC Particle Systems II + CC Star Burst)
//   - 122 BPM Beat-Synced Camera Micro-Pump & Outro Pulse
//   - Bouncy Cyrillic Subtitles (SegoeUI-Black + Backing Pill + ADBE Glo2)
// ============================================================================

(function buildLexoriftViralV3RU() {{
    var M = {m_json};

    app.beginSuppressDialogs();
    app.beginUndoGroup("Build LEXORIFT Viral V3 RU");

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
        var BPM_BEAT = 60.0 / 122.0;

        function importAsset(filePath) {{
            var f = new File(filePath);
            if (!f.exists) throw new Error("Missing asset: " + filePath);
            return proj.importFile(new ImportOptions(f));
        }}

        var gameplayItem = importAsset(M.files.gameplay);
        var previewClipItem = importAsset(M.files.splitPreviewClip);
        var audioItem = importAsset(M.files.masterAudio);
        var ankiSplitItem = importAsset(M.files.ankiSplitTop);
        var vsDivItem = importAsset(M.files.vsDivider);
        var redXItem = importAsset(M.files.redX);
        var arrowItem = importAsset(M.files.ctaArrow);
        var emblemItem = importAsset(M.files.emblem);

        var comp = proj.items.addComp("LEXORIFT_Viral_V3_RU_DE", W, H, 1.0, DUR, FPS);
        comp.bgColor = [0.012, 0.028, 0.075];
        comp.motionBlur = true;
        comp.shutterAngle = 180;

        function easeAll(prop, infIn, infOut) {{
            var n = prop.numKeys;
            if (n < 1) return;
            var eIn = new KeyframeEase(0, infIn || 76);
            var eOut = new KeyframeEase(0, infOut || 76);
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

        function addRealGlow(layer, thresh, radius, intensity) {{
            try {{
                var g = layer.property("Effects").addProperty("ADBE Glo2");
                g.property("Glow Threshold").setValue(thresh);
                g.property("Glow Radius").setValue(radius);
                g.property("Glow Intensity").setValue(intensity);
                return g;
            }} catch (e) {{ return null; }}
        }}

        var tStamp = M.marks.stamp;
        var tDrop = M.marks.drop;
        var tAnki = M.marks.ankiShow;
        var tCombat = M.marks.combatBack;
        var tGwave = M.marks.gwave;
        var tRockets = M.marks.rockets;
        var tNeon = M.marks.neonsynth;
        var tVictory = M.marks.victory;
        var tOutro = M.marks.outro;

        // ====================================================================
        // 1. MASTER AUDIO TRACK (Gemini 3.8 RU + 122 BPM Cyberpunk + SFX)
        // ====================================================================
        var audioLayer = comp.layers.add(audioItem);
        audioLayer.name = "MASTER_AUDIO_V3_RU_GEMINI38";
        audioLayer.startTime = 0;

        // ====================================================================
        // 2. DYNAMIC 3D CAMERA RIG NULL (Zooms + 3D Tilts + 122 BPM Beat Pump + Shake!)
        // ====================================================================
        var camNull = comp.layers.addNull(DUR);
        camNull.name = "CAM_RIG_3D_NULL";
        camNull.threeDLayer = true;
        camNull.property("Transform").property("Anchor Point").setValue([50, 50, 0]);
        camNull.property("Transform").property("Position").setValue([W / 2, H / 2, 0]);

        var cScale = camNull.property("Transform").property("Scale");
        var cPos = camNull.property("Transform").property("Position");
        var cYRot = camNull.property("Transform").property("Y Rotation");
        var cXRot = camNull.property("Transform").property("X Rotation");

        // Full-bleed edge-to-edge scale choreography (>= 108% everywhere so 3D tilts NEVER expose edges!)
        cScale.setValueAtTime(tDrop, [142, 142, 100]);
        cScale.setValueAtTime(tDrop + 0.30, [112, 112, 100]);
        cScale.setValueAtTime(tAnki - 0.18, [109, 109, 100]);
        cScale.setValueAtTime(tAnki + 0.32, [117, 117, 100]);
        cScale.setValueAtTime(tCombat - 0.18, [112, 112, 100]);
        cScale.setValueAtTime(tGwave, [126, 126, 100]);
        cScale.setValueAtTime(tGwave + 0.38, [112, 112, 100]);
        cScale.setValueAtTime(tRockets, [124, 124, 100]);
        cScale.setValueAtTime(tRockets + 0.36, [113, 113, 100]);
        cScale.setValueAtTime(tNeon, [120, 120, 100]);
        cScale.setValueAtTime(tNeon + 0.35, [111, 111, 100]);
        cScale.setValueAtTime(tVictory + 0.25, [110, 110, 100]);
        cScale.setValueAtTime(tOutro + 0.30, [108, 108, 100]);
        easeAll(cScale, 78, 78);

        // Subtle 122 BPM Beat-Synced Scale Micro-Pump during combat (tDrop -> tOutro)!
        cScale.expression =
            "var base = value;\\n" +
            "var dt = time - " + tDrop.toFixed(3) + ";\\n" +
            "if (dt > 0.35 && time < " + tOutro.toFixed(3) + ") {{\\n" +
            "  var ph = (dt % " + BPM_BEAT.toFixed(5) + ") / " + BPM_BEAT.toFixed(5) + ";\\n" +
            "  var pump = 1.6 * Math.exp(-ph * 7.5);\\n" +
            "  [base[0] + pump, base[1] + pump, 100];\\n" +
            "}} else {{ base; }}";

        // Strictly bounded camera framing pans (zero exposed edges!)
        cPos.setValueAtTime(tDrop, [W / 2, H / 2 + 85, 0]);
        cPos.setValueAtTime(tDrop + 0.32, [W / 2, H / 2 + 45, 0]);
        cPos.setValueAtTime(tAnki + 0.32, [W / 2, H / 2 + 95, 0]);
        cPos.setValueAtTime(tGwave + 0.25, [W / 2, H / 2 + 85, 0]);
        cPos.setValueAtTime(tRockets + 0.30, [W / 2, H / 2 + 75, 0]);
        cPos.setValueAtTime(tVictory + 0.25, [W / 2, H / 2 + 15, 0]);
        cPos.setValueAtTime(tOutro + 0.30, [W / 2, H / 2, 0]);
        easeAll(cPos, 76, 76);

        // Impact Camera Shake on Drop, Gravity-Wave, Rockets & Neon-Synth!
        cPos.expression =
            "var base = value;\\n" +
            "var amp = 0;\\n" +
            "var d1 = time - " + tDrop.toFixed(3) + ";\\n" +
            "if (d1 >= 0 && d1 < 0.38) amp += 30 * Math.exp(-d1 * 9.0);\\n" +
            "var d2 = time - " + tGwave.toFixed(3) + ";\\n" +
            "if (d2 >= 0 && d2 < 0.40) amp += 28 * Math.exp(-d2 * 8.8);\\n" +
            "var d3 = time - " + tRockets.toFixed(3) + ";\\n" +
            "if (d3 >= 0 && d3 < 0.30) amp += 22 * Math.exp(-d3 * 10.5);\\n" +
            "var d4 = time - " + tNeon.toFixed(3) + ";\\n" +
            "if (d4 >= 0 && d4 < 0.26) amp += 16 * Math.exp(-d4 * 11.5);\\n" +
            "if (amp > 0.4) {{ var w = wiggle(28, amp); [w[0], w[1], base[2]]; }} else {{ base; }}";

        // Subtle Cinema 3D Perspective Tilts on key feature reveals (stays strictly inside safe bleed!)
        cYRot.setValueAtTime(tDrop, 0);
        cYRot.setValueAtTime(tAnki, 0);
        cYRot.setValueAtTime(tAnki + 0.40, 3.8);
        cYRot.setValueAtTime(tCombat - 0.15, -2.5);
        cYRot.setValueAtTime(tGwave + 0.20, 0);
        cYRot.setValueAtTime(tRockets + 0.25, -3.2);
        cYRot.setValueAtTime(tNeon + 0.25, 3.2);
        cYRot.setValueAtTime(tVictory + 0.25, 0);
        easeAll(cYRot, 78, 78);

        cXRot.setValueAtTime(tDrop, -4.0);
        cXRot.setValueAtTime(tDrop + 0.32, 0);
        cXRot.setValueAtTime(tAnki + 0.35, 2.2);
        cXRot.setValueAtTime(tCombat + 0.20, 0);
        cXRot.setValueAtTime(tGwave, -2.8);
        cXRot.setValueAtTime(tGwave + 0.35, 0);
        easeAll(cXRot, 78, 78);

        // ====================================================================
        // 3. LIVE 60 FPS RUSSIAN GAMEPLAY + RGB CHROMATIC ABERRATION GLITCH RIG!
        // ====================================================================
        var gameLayer = comp.layers.add(gameplayItem);
        gameLayer.name = "LEXORIFT_60FPS_GAMEPLAY_RU";
        gameLayer.threeDLayer = true;
        gameLayer.audioEnabled = false;
        gameLayer.startTime = M.marks.gameOffset;
        gameLayer.inPoint = tDrop;
        gameLayer.outPoint = DUR;
        gameLayer.motionBlur = true;
        gameLayer.parent = camNull;
        gameLayer.property("Transform").property("Position").setValue([50, 50, 0]);
        gameLayer.property("Transform").property("Scale").setValue([104, 104, 100]);

        // Holographic CC Light Sweep ONLY during Anki Modal & Victory Screen (cleanly off in between!)
        try {{
            var gSweep = gameLayer.property("Effects").addProperty("CC Light Sweep");
            gSweep.property("Direction").setValue(32);
            gSweep.property("Width").setValue(110);
            gSweep.property("Edge Intensity").setValue(14);
            gSweep.property("Light Color").setValue([0.45, 0.95, 1.0]);
            var swInt = gSweep.property("Sweep Intensity");
            swInt.setValueAtTime(tAnki - 0.12, 0);
            swInt.setValueAtTime(tAnki, 42);
            swInt.setValueAtTime(tAnki + 0.85, 0);
            swInt.setValueAtTime(tVictory - 0.10, 0);
            swInt.setValueAtTime(tVictory + 0.05, 42);
            swInt.setValueAtTime(tVictory + 0.95, 0);
            var swCenter = gSweep.property("Center");
            swCenter.setValueAtTime(tAnki - 0.10, [-280, 960]);
            swCenter.setValueAtTime(tAnki + 0.85, [1380, 960]);
            swCenter.setValueAtTime(tVictory - 0.08, [-280, 960]);
            swCenter.setValueAtTime(tVictory + 0.92, [1380, 960]);
        }} catch (e) {{}}

        // Smooth Gaussian Blur during Outro!
        try {{
            var gBlur = gameLayer.property("Effects").addProperty("ADBE Gaussian Blur 2");
            var blurP = gBlur.property("Blurriness");
            blurP.setValueAtTime(tOutro - 0.16, 0);
            blurP.setValueAtTime(tOutro + 0.30, 38);
            easeAll(blurP, 76, 76);
        }} catch (e) {{}}

        // TRUE RGB CHROMATIC ABERRATION SPLIT RIG (Red + Cyan Additive Ghost Layers on impact beats!)
        function addRgbSplitGhost(channelMode, dirSign, name) {{
            var ghost = comp.layers.add(gameplayItem);
            ghost.name = name;
            ghost.threeDLayer = true;
            ghost.audioEnabled = false;
            ghost.startTime = M.marks.gameOffset;
            ghost.inPoint = tDrop;
            ghost.outPoint = tOutro;
            ghost.blendingMode = BlendingMode.ADD;
            ghost.parent = camNull;
            ghost.property("Transform").property("Scale").setValue([104, 104, 100]);

            // Isolate pure Red or pure Cyan/Blue channel via ADBE Shift Channels
            try {{
                var sc = ghost.property("Effects").addProperty("ADBE Shift Channels");
                // Values: 2=Red, 3=Green, 4=Blue, 10=Full Off
                if (channelMode === "RED") {{
                    sc.property("Take Red From").setValue(2);
                    sc.property("Take Green From").setValue(10);
                    sc.property("Take Blue From").setValue(10);
                }} else {{
                    sc.property("Take Red From").setValue(10);
                    sc.property("Take Green From").setValue(3);
                    sc.property("Take Blue From").setValue(4);
                }}
            }} catch (e) {{}}

            // Split horizontally ONLY on Drop, Gravity-Wave, Rockets & Neon-Synth beats (0% opacity rest of time!)
            ghost.property("Transform").property("Position").expression =
                "var dx = 0;\\n" +
                "var d1 = time - " + tDrop.toFixed(3) + "; if (d1 >= 0 && d1 < 0.32) dx += 36 * Math.exp(-d1 * 11.0);\\n" +
                "var d2 = time - " + tGwave.toFixed(3) + "; if (d2 >= 0 && d2 < 0.30) dx += 28 * Math.exp(-d2 * 11.5);\\n" +
                "var d3 = time - " + tRockets.toFixed(3) + "; if (d3 >= 0 && d3 < 0.26) dx += 24 * Math.exp(-d3 * 12.5);\\n" +
                "var d4 = time - " + tNeon.toFixed(3) + "; if (d4 >= 0 && d4 < 0.24) dx += 22 * Math.exp(-d4 * 12.5);\\n" +
                "[50 + (" + dirSign + ") * dx, 50, 0];";

            ghost.property("Transform").property("Opacity").expression =
                "var op = 0;\\n" +
                "var d1 = time - " + tDrop.toFixed(3) + "; if (d1 >= 0 && d1 < 0.32) op = Math.max(op, 85 * Math.exp(-d1 * 10.0));\\n" +
                "var d2 = time - " + tGwave.toFixed(3) + "; if (d2 >= 0 && d2 < 0.30) op = Math.max(op, 75 * Math.exp(-d2 * 10.5));\\n" +
                "var d3 = time - " + tRockets.toFixed(3) + "; if (d3 >= 0 && d3 < 0.26) op = Math.max(op, 68 * Math.exp(-d3 * 11.5));\\n" +
                "var d4 = time - " + tNeon.toFixed(3) + "; if (d4 >= 0 && d4 < 0.24) op = Math.max(op, 65 * Math.exp(-d4 * 11.5));\\n" +
                "op;";
        }}
        addRgbSplitGhost("RED", 1, "VFX_RGB_GLITCH_RED");
        addRgbSplitGhost("CYAN", -1, "VFX_RGB_GLITCH_CYAN");

        // ====================================================================
        // 4. ACT 1 SPLIT-SCREEN HOOK FROM FRAME 0.00s!
        //    BOTTOM HALF = LIVE 60 FPS SPACE COMBAT ALREADY PLAYING AT 0.00s!
        //    TOP HALF    = BORING RUSSIAN ANKI CARD -> RED X SLAM -> 3D WHIP-SHATTER!
        // ====================================================================
        var splitBotLayer = comp.layers.add(previewClipItem);
        splitBotLayer.name = "HOOK_SPLIT_LIVE_COMBAT_BOTTOM";
        splitBotLayer.audioEnabled = false;
        splitBotLayer.inPoint = 0;
        splitBotLayer.outPoint = tDrop + 0.04;
        splitBotLayer.motionBlur = true;
        // Position bottom combat preview (1080x1180) full-bleed in bottom half (y=790..1970 -> zero gap!)
        splitBotLayer.property("Transform").property("Position").setValue([W / 2, 1380]);
        var sbScale = splitBotLayer.property("Transform").property("Scale");
        sbScale.setValueAtTime(0.0, [101, 101]);
        sbScale.setValueAtTime(tDrop - 0.16, [106, 106]);
        sbScale.setValueAtTime(tDrop + 0.03, [145, 145]);
        easeAll(sbScale, 80, 80);

        // Top-Half Boring Russian Anki Card (3D Layer that Whip-Flips upward out of frame on tDrop!)
        var ankiTopLayer = comp.layers.add(ankiSplitItem);
        ankiTopLayer.name = "HOOK_SPLIT_BORING_ANKI_TOP";
        ankiTopLayer.threeDLayer = true;
        ankiTopLayer.inPoint = 0;
        ankiTopLayer.outPoint = tDrop + 0.08;
        ankiTopLayer.motionBlur = true;
        var atPos = ankiTopLayer.property("Transform").property("Position");
        atPos.setValueAtTime(0.0, [W / 2, 410, 0]);
        atPos.setValueAtTime(tDrop - 0.18, [W / 2, 410, 0]);
        atPos.setValueAtTime(tDrop + 0.06, [W / 2, -520, -320]);
        easeAll(atPos, 85, 85);
        var atXRot = ankiTopLayer.property("Transform").property("X Rotation");
        atXRot.setValueAtTime(tDrop - 0.18, 0);
        atXRot.setValueAtTime(tDrop + 0.06, 48);
        easeAll(atXRot, 85, 85);

        // Glowing Neon VS Divider Bar (sits right on the split line y=820 & shoots up with the shatter!)
        var vsLayer = comp.layers.add(vsDivItem);
        vsLayer.name = "HOOK_NEON_VS_DIVIDER";
        vsLayer.inPoint = 0;
        vsLayer.outPoint = tDrop + 0.08;
        vsLayer.motionBlur = true;
        var vsPos = vsLayer.property("Transform").property("Position");
        vsPos.setValueAtTime(0.0, [W / 2, 820]);
        vsPos.setValueAtTime(tDrop - 0.18, [W / 2, 820]);
        vsPos.setValueAtTime(tDrop + 0.06, [W / 2, -160]);
        easeAll(vsPos, 85, 85);
        addRealGlow(vsLayer, 82, 18, 0.48);

        // Red X Stamp slamming onto the boring Russian Anki card at tStamp!
        var redXLayer = comp.layers.add(redXItem);
        redXLayer.name = "HOOK_RED_X_SLAM";
        redXLayer.threeDLayer = true;
        redXLayer.inPoint = tStamp;
        redXLayer.outPoint = tDrop + 0.08;
        redXLayer.motionBlur = true;
        var rxPos = redXLayer.property("Transform").property("Position");
        rxPos.setValueAtTime(tStamp, [W / 2, 445, -20]);
        rxPos.setValueAtTime(tDrop - 0.18, [W / 2, 445, -20]);
        rxPos.setValueAtTime(tDrop + 0.06, [W / 2, -480, -350]);
        easeAll(rxPos, 85, 85);
        var rxScale = redXLayer.property("Transform").property("Scale");
        rxScale.setValueAtTime(tStamp, [260, 260, 100]);
        rxScale.setValueAtTime(tStamp + 0.10, [82, 82, 100]);
        rxScale.setValueAtTime(tStamp + 0.18, [96, 96, 100]);
        rxScale.setValueAtTime(tStamp + 0.25, [90, 90, 100]);
        easeAll(rxScale, 80, 80);
        redXLayer.property("Transform").property("Z Rotation").setValue(-10);
        addRealGlow(redXLayer, 45, 32, 1.0);

        // ====================================================================
        // 5. EXPANDING NEON SHOCKWAVE RINGS (Native AE Vector Rings + Real ADBE Glo2!)
        // ====================================================================
        function addShockwaveRing(tHit, rgbColor, yCenter, name) {{
            var ring = comp.layers.addShape();
            ring.name = name;
            ring.inPoint = tHit;
            ring.outPoint = Math.min(DUR, tHit + 0.58);
            ring.blendingMode = BlendingMode.ADD;
            ring.motionBlur = true;
            ring.property("Transform").property("Position").setValue([W / 2, yCenter]);

            var grp = ring.property("Contents").addProperty("ADBE Vector Group");
            var ell = grp.property("Contents").addProperty("ADBE Vector Shape - Ellipse");
            ell.property("Size").setValue([520, 520]);
            var str = grp.property("Contents").addProperty("ADBE Vector Graphic - Stroke");
            str.property("Color").setValue(rgbColor);
            var sw = str.property("Stroke Width");
            sw.setValueAtTime(tHit, 46);
            sw.setValueAtTime(tHit + 0.45, 2);
            easeAll(sw, 78, 78);

            var rs = ring.property("Transform").property("Scale");
            rs.setValueAtTime(tHit, [14, 14]);
            rs.setValueAtTime(tHit + 0.48, [295, 295]);
            easeAll(rs, 84, 84);

            var ro = ring.property("Transform").property("Opacity");
            ro.setValueAtTime(tHit, 95);
            ro.setValueAtTime(tHit + 0.14, 85);
            ro.setValueAtTime(tHit + 0.48, 0);
            easeAll(ro, 75, 75);

            addRealGlow(ring, 40, 48, 1.65);
        }}
        addShockwaveRing(tDrop, [0.22, 0.92, 1.0], 880, "VFX_SHOCKWAVE_DROP_CYAN");
        addShockwaveRing(tGwave, [0.16, 0.95, 0.72], 960, "VFX_SHOCKWAVE_GWAVE_MINT");
        addShockwaveRing(tRockets, [1.0, 0.58, 0.16], 760, "VFX_SHOCKWAVE_ROCKETS_GOLD");
        addShockwaveRing(tNeon, [0.95, 0.36, 0.98], 820, "VFX_SHOCKWAVE_NEON_MAGENTA");

        // ====================================================================
        // 6. MASTER VFX ADJUSTMENT LAYER (Optics Lens Warp + CC Radial Fast Blur + Exposure Flash!)
        // ====================================================================
        var vfxAdj = comp.layers.addSolid([1, 1, 1], "VFX_VELOCITY_IMPACT_ADJ", W, H, 1.0, DUR);
        vfxAdj.adjustmentLayer = true;
        vfxAdj.inPoint = tStamp;
        vfxAdj.outPoint = tOutro;

        // 6A. ADBE Optics Compensation (Cinema Velocity FOV Warp on Drop, G-Wave & Rockets!)
        try {{
            var opt = vfxAdj.property("Effects").addProperty("ADBE Optics Compensation");
            opt.property("Reverse Lens Distortion").setValue(1);
            var fov = opt.property("Field Of View (FOV)");
            fov.setValueAtTime(tDrop - 0.12, 0);
            fov.setValueAtTime(tDrop, 62);
            fov.setValueAtTime(tDrop + 0.30, 0);
            fov.setValueAtTime(tGwave - 0.08, 0);
            fov.setValueAtTime(tGwave, 38);
            fov.setValueAtTime(tGwave + 0.28, 0);
            fov.setValueAtTime(tRockets - 0.08, 0);
            fov.setValueAtTime(tRockets, 32);
            fov.setValueAtTime(tRockets + 0.24, 0);
            easeAll(fov, 82, 82);
        }} catch (e) {{}}

        // 6B. CC Radial Fast Blur (Zoom Burst on Drop & G-Wave!)
        try {{
            var rfb = vfxAdj.property("Effects").addProperty("CC Radial Fast Blur");
            rfb.property("Center").setValue([W / 2, H / 2]);
            var rAmt = rfb.property("Amount");
            rAmt.setValueAtTime(tDrop - 0.10, 0);
            rAmt.setValueAtTime(tDrop, 58);
            rAmt.setValueAtTime(tDrop + 0.26, 0);
            rAmt.setValueAtTime(tGwave - 0.06, 0);
            rAmt.setValueAtTime(tGwave, 32);
            rAmt.setValueAtTime(tGwave + 0.24, 0);
            rAmt.setValueAtTime(tRockets - 0.06, 0);
            rAmt.setValueAtTime(tRockets, 24);
            rAmt.setValueAtTime(tRockets + 0.20, 0);
            easeAll(rAmt, 82, 82);
        }} catch (e) {{}}

        // 6C. ADBE Exposure2 (Punchy Cinema White/Neon Exposure Pop on Beats!)
        try {{
            var exp = vfxAdj.property("Effects").addProperty("ADBE Exposure2");
            var expVal = exp.property("Exposure");
            expVal.setValueAtTime(tStamp - 0.04, 0);
            expVal.setValueAtTime(tStamp, 0.55);
            expVal.setValueAtTime(tStamp + 0.14, 0);
            expVal.setValueAtTime(tDrop - 0.06, 0);
            expVal.setValueAtTime(tDrop, 1.35);
            expVal.setValueAtTime(tDrop + 0.24, 0);
            expVal.setValueAtTime(tGwave - 0.04, 0);
            expVal.setValueAtTime(tGwave, 0.85);
            expVal.setValueAtTime(tGwave + 0.22, 0);
            expVal.setValueAtTime(tRockets - 0.04, 0);
            expVal.setValueAtTime(tRockets, 0.65);
            expVal.setValueAtTime(tRockets + 0.18, 0);
            easeAll(expVal, 80, 80);
        }} catch (e) {{}}

        // ====================================================================
        // 7. AMBIENT COSMIC WARP PARTICLES (CC Star Burst — lush sci-fi atmosphere!)
        // ====================================================================
        var starSolid = comp.layers.addSolid([0.35, 0.88, 1.0], "VFX_COSMIC_STAR_PARTICLES", W, H, 1.0, DUR);
        starSolid.inPoint = tDrop;
        starSolid.outPoint = DUR;
        starSolid.blendingMode = BlendingMode.ADD;
        starSolid.property("Transform").property("Opacity").setValue(24);
        try {{
            var sb = starSolid.property("Effects").addProperty("CC Star Burst");
            sb.property("Scatter").setValue(260);
            sb.property("Size").setValue(46);
            sb.property("Grid Spacing").setValue(14);
            var sbSpeed = sb.property("Speed");
            sbSpeed.setValueAtTime(tDrop, 2.2);
            sbSpeed.setValueAtTime(tDrop + 0.45, 0.35);
            sbSpeed.setValueAtTime(tOutro, 0.45);
            easeAll(sbSpeed, 75, 75);
        }} catch (e) {{}}

        // ====================================================================
        // 8. GLOWING NEON TOP RETENTION PROGRESS BAR (with REAL ADBE Glo2!)
        // ====================================================================
        var barLayer = comp.layers.addSolid([0.12, 0.88, 0.96], "RETENTION_PROGRESS_BAR", W, 13, 1.0, DUR);
        barLayer.property("Transform").property("Anchor Point").setValue([0, 0]);
        barLayer.property("Transform").property("Position").setValue([0, 0]);
        var barScale = barLayer.property("Transform").property("Scale");
        barScale.setValueAtTime(0, [0, 100]);
        barScale.setValueAtTime(DUR, [100, 100]);
        addRealGlow(barLayer, 35, 28, 1.6);

        // ====================================================================
        // 9. BOUNCY CYRILLIC KINETIC SUBTITLES (Dark Backing Pill + SegoeUI-Black + Real Glow!)
        // ====================================================================
        function addKineticCaption(chunk, idx) {{
            var st = chunk.start;
            var en = chunk.end;
            if (en <= st + 0.05) return;

            var txtLayer = comp.layers.addText(chunk.text);
            txtLayer.name = "CAP_RU_" + idx;
            txtLayer.inPoint = st;
            txtLayer.outPoint = en;
            txtLayer.motionBlur = true;

            var textProp = txtLayer.property("Source Text");
            var td = textProp.value;
            td.resetCharStyle();
            td.fontSize = chunk.size || 72;
            td.fillColor = chunk.color || [1, 1, 1];
            td.applyFill = true;
            td.applyStroke = true;
            td.strokeColor = [0.015, 0.035, 0.095];
            td.strokeWidth = 16;
            td.strokeOverFill = false;
            td.justification = ParagraphJustification.CENTER_JUSTIFY;
            try {{ td.font = "SegoeUIBlack"; }} catch (e0) {{
                try {{ td.font = "SegoeUI-Bold"; }} catch (e1) {{
                    try {{ td.font = "Arial-BoldMT"; }} catch (e2) {{}}
                }}
            }}
            td.text = chunk.text;
            textProp.setValue(td);

            var rect = txtLayer.sourceRectAtTime(st + 0.05, false);
            txtLayer.property("Transform").property("Anchor Point").setValue([
                rect.left + rect.width / 2,
                rect.top + rect.height / 2
            ]);
            txtLayer.property("Transform").property("Position").setValue([W / 2, chunk.y || 1120]);

            // Subtle dark glassmorphic pill BEHIND caption for 100% legibility over lasers!
            if (chunk.pill !== false) {{
                var pillW = Math.min(1010, Math.max(420, rect.width + 92));
                var pillH = Math.max(96, rect.height + 42);
                var bgPill = comp.layers.addShape();
                bgPill.name = "CAP_BG_" + idx;
                bgPill.inPoint = st;
                bgPill.outPoint = en;
                bgPill.moveAfter(txtLayer);
                var pGrp = bgPill.property("Contents").addProperty("ADBE Vector Group");
                var pRect = pGrp.property("Contents").addProperty("ADBE Vector Shape - Rect");
                pRect.property("Size").setValue([pillW, pillH]);
                pRect.property("Roundness").setValue(28);
                var pFill = pGrp.property("Contents").addProperty("ADBE Vector Graphic - Fill");
                pFill.property("Color").setValue([0.02, 0.05, 0.13]);
                var pStroke = pGrp.property("Contents").addProperty("ADBE Vector Graphic - Stroke");
                pStroke.property("Color").setValue(chunk.color || [0.35, 0.90, 1.0]);
                pStroke.property("Stroke Width").setValue(3);
                bgPill.property("Transform").property("Position").setValue([W / 2, chunk.y || 1120]);
                bgPill.property("Transform").property("Opacity").setValue(74);
                bgPill.property("Transform").property("Scale").expression =
                    "var t = time - inPoint;\\n" +
                    "var tOut = outPoint - time;\\n" +
                    "var s = 100;\\n" +
                    "if (t < 0.08) {{ s = linear(t, 0, 0.08, 45, 114); }}\\n" +
                    "else if (t < 0.17) {{ s = easeOut(t, 0.08, 0.17, 114, 100); }}\\n" +
                    "if (tOut < 0.07) {{ s = linear(tOut, 0, 0.07, 72, 100); }}\\n" +
                    "[s, s];";
            }}

            // Energetic TikTok/Reels Spring-Bounce Pop-In + Snappy Micro-Tilt!
            txtLayer.property("Transform").property("Scale").expression =
                "var t = time - inPoint;\\n" +
                "var tOut = outPoint - time;\\n" +
                "var s = 100;\\n" +
                "if (t < 0.08) {{ s = linear(t, 0, 0.08, 42, 118); }}\\n" +
                "else if (t < 0.17) {{ s = easeOut(t, 0.08, 0.17, 118, 100); }}\\n" +
                "if (tOut < 0.07) {{ s = linear(tOut, 0, 0.07, 70, 100); }}\\n" +
                "[s, s];";

            var tiltSign = (idx % 2 === 0) ? 1 : -1;
            txtLayer.property("Transform").property("Rotation").expression =
                "var t = time - inPoint;\\n" +
                "if (t < 0.16) easeOut(t, 0, 0.16, " + (tiltSign * 3.2) + ", 0); else 0;";

            try {{
                var ds = txtLayer.property("Effects").addProperty("ADBE Drop Shadow");
                ds.property("Opacity").setValue(240);
                ds.property("Distance").setValue(10);
                ds.property("Softness").setValue(18);
            }} catch (e) {{}}
            if (chunk.glow) {{
                addRealGlow(txtLayer, 62, 26, 0.85);
            }}
        }}

        for (var ci = 0; ci < M.captions.length; ci++) {{
            addKineticCaption(M.captions[ci], ci + 1);
        }}

        // ====================================================================
        // 10. CINEMA HOLOGRAPHIC OUTRO: Cosmic Veil + Rotating Portal Ring +
        //     Glowing LEXORIFT.COM Pill w/ CC Light Sweep + Russian CTA + Arrow!
        // ====================================================================
        var outroVeil = comp.layers.addSolid([0.015, 0.04, 0.10], "OUTRO_COSMIC_VEIL", W, H, 1.0, DUR - tOutro + 0.35);
        outroVeil.startTime = tOutro - 0.18;
        var ovOp = outroVeil.property("Transform").property("Opacity");
        ovOp.setValueAtTime(tOutro - 0.18, 0);
        ovOp.setValueAtTime(tOutro + 0.25, 84);
        easeAll(ovOp, 76, 76);

        // Rotating Holographic Neon Portal Ring behind the LEXORIFT Emblem!
        var portalRing = comp.layers.addShape();
        portalRing.name = "OUTRO_HOLOGRAPHIC_PORTAL_RING";
        portalRing.inPoint = tOutro;
        portalRing.outPoint = DUR;
        portalRing.blendingMode = BlendingMode.ADD;
        var prGrp = portalRing.property("Contents").addProperty("ADBE Vector Group");
        var prEll = prGrp.property("Contents").addProperty("ADBE Vector Shape - Ellipse");
        prEll.property("Size").setValue([415, 415]);
        var prStr = prGrp.property("Contents").addProperty("ADBE Vector Graphic - Stroke");
        prStr.property("Color").setValue([0.22, 0.88, 1.0]);
        prStr.property("Stroke Width").setValue(10);
        try {{
            var dashes = prStr.property("Dashes");
            dashes.addProperty("ADBE Vector Stroke Dash 1").setValue(42);
            dashes.addProperty("ADBE Vector Stroke Gap 1").setValue(22);
        }} catch (e) {{}}
        portalRing.property("Transform").property("Position").setValue([W / 2, 515]);
        portalRing.property("Transform").property("Rotation").expression = "(time - inPoint) * 44;";
        portalRing.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = (t < 0.18) ? easeOut(t, 0, 0.18, 20, 102) : 102 + Math.sin(t * 5.0) * 3.0;\\n" +
            "[s, s];";
        addRealGlow(portalRing, 35, 36, 1.55);

        // LEXORIFT Brand Emblem bouncing into center of portal ring
        var embLayer = comp.layers.add(emblemItem);
        embLayer.name = "OUTRO_LEXORIFT_EMBLEM";
        embLayer.inPoint = tOutro;
        embLayer.outPoint = DUR;
        embLayer.motionBlur = true;
        embLayer.property("Transform").property("Position").setValue([W / 2, 515]);
        embLayer.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = 86;\\n" +
            "if (t < 0.14) s = linear(t, 0, 0.14, 15, 102);\\n" +
            "else if (t < 0.26) s = easeOut(t, 0.14, 0.26, 102, 86);\\n" +
            "else s = 86 + Math.sin(t * 6.4) * 2.5;\\n" +
            "[s, s];";

        // Giant Emerald LEXORIFT.COM Pill with REAL ADBE Glo2 + CC Light Sweep Metallic Sheen!
        var pillShape = comp.layers.addShape();
        pillShape.name = "OUTRO_DOMAIN_PILL_BG";
        pillShape.inPoint = tOutro + 0.06;
        pillShape.outPoint = DUR;
        pillShape.motionBlur = true;
        var grp = pillShape.property("Contents").addProperty("ADBE Vector Group");
        var rectP = grp.property("Contents").addProperty("ADBE Vector Shape - Rect");
        rectP.property("Size").setValue([810, 152]);
        rectP.property("Roundness").setValue(76);
        var fillP = grp.property("Contents").addProperty("ADBE Vector Graphic - Fill");
        fillP.property("Color").setValue([0.063, 0.75, 0.52]);
        var strokeP = grp.property("Contents").addProperty("ADBE Vector Graphic - Stroke");
        strokeP.property("Color").setValue([0.70, 0.98, 0.88]);
        strokeP.property("Stroke Width").setValue(6);
        pillShape.property("Transform").property("Position").setValue([W / 2, 845]);
        pillShape.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = 100;\\n" +
            "if (t < 0.12) s = linear(t, 0, 0.12, 20, 112);\\n" +
            "else if (t < 0.24) s = easeOut(t, 0.12, 0.24, 112, 100);\\n" +
            "else {{\\n" +
            "  var ph = ((time - " + tDrop.toFixed(3) + ") % " + BPM_BEAT.toFixed(5) + ") / " + BPM_BEAT.toFixed(5) + ";\\n" +
            "  s = 100 + 4.8 * Math.exp(-ph * 6.5);\\n" +
            "}}\\n" +
            "[s, s];";
        addRealGlow(pillShape, 50, 44, 1.15);

        // Holographic Metallic Light Sweep gleaming across LEXORIFT.COM pill every 1.3s!
        try {{
            var pSweep = pillShape.property("Effects").addProperty("CC Light Sweep");
            pSweep.property("Direction").setValue(28);
            pSweep.property("Width").setValue(85);
            pSweep.property("Sweep Intensity").setValue(78);
            pSweep.property("Edge Intensity").setValue(25);
            pSweep.property("Light Color").setValue([0.85, 1.0, 0.96]);
            pSweep.property("Center").expression =
                "var t = (time - inPoint) % 1.35;\\n" +
                "var x = linear(t, 0, 0.72, -480, 480);\\n" +
                "[x, 0];";
        }} catch (e) {{}}

        // Giant LEXORIFT.COM text synced to exact same 122 BPM beat pulse (unparented -> crisp 100% scale!)
        var domTxt = comp.layers.addText("LEXORIFT.COM");
        domTxt.name = "OUTRO_LEXORIFT_DOMAIN_TEXT";
        domTxt.inPoint = tOutro + 0.06;
        domTxt.outPoint = DUR;
        domTxt.motionBlur = true;
        var dtd = domTxt.property("Source Text").value;
        dtd.resetCharStyle();
        dtd.fontSize = 86;
        dtd.fillColor = [0.015, 0.10, 0.07];
        dtd.applyFill = true;
        dtd.applyStroke = false;
        dtd.strokeOverFill = false;
        dtd.justification = ParagraphJustification.CENTER_JUSTIFY;
        try {{ dtd.font = "SegoeUIBlack"; }} catch (e) {{
            try {{ dtd.font = "SegoeUI-Bold"; }} catch (e2) {{}}
        }}
        domTxt.property("Source Text").setValue(dtd);
        var dRect = domTxt.sourceRectAtTime(tOutro + 0.12, false);
        domTxt.property("Transform").property("Anchor Point").setValue([
            dRect.left + dRect.width / 2,
            dRect.top + dRect.height / 2
        ]);
        domTxt.property("Transform").property("Position").setValue([W / 2, 845]);
        domTxt.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = 100;\\n" +
            "if (t < 0.12) s = linear(t, 0, 0.12, 20, 112);\\n" +
            "else if (t < 0.24) s = easeOut(t, 0.12, 0.24, 112, 100);\\n" +
            "else {{\\n" +
            "  var ph = ((time - " + tDrop.toFixed(3) + ") % " + BPM_BEAT.toFixed(5) + ") / " + BPM_BEAT.toFixed(5) + ";\\n" +
            "  s = 100 + 4.8 * Math.exp(-ph * 6.5);\\n" +
            "}}\\n" +
            "[s, s];";

        // Crisp Russian Features Sub-headline
        var subTxt = comp.layers.addText("БЕСПЛАТНО В БРАУЗЕРЕ  ·  БЕЗ РЕГИСТРАЦИИ\\nANKI (.APKG)  +  FSRS-5  +  8 ЯЗЫКОВ");
        subTxt.name = "OUTRO_SUB_FEATURES_RU";
        subTxt.inPoint = tOutro + 0.18;
        subTxt.outPoint = DUR;
        var std = subTxt.property("Source Text").value;
        std.resetCharStyle();
        std.fontSize = 37;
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
        subTxt.property("Transform").property("Position").setValue([W / 2, 1025]);

        // Golden Russian CTA Callout + Glowing Bouncing Arrow!
        var pinTxt = comp.layers.addText("ССЫЛКА В ОПИСАНИИ\\nИ ПРОФИЛЕ!");
        pinTxt.name = "OUTRO_CTA_RU";
        pinTxt.inPoint = tOutro + 0.28;
        pinTxt.outPoint = DUR;
        var ptd = pinTxt.property("Source Text").value;
        ptd.resetCharStyle();
        ptd.fontSize = 56;
        ptd.fillColor = [0.99, 0.85, 0.18];
        ptd.applyFill = true;
        ptd.applyStroke = true;
        ptd.strokeColor = [0.03, 0.05, 0.12];
        ptd.strokeWidth = 11;
        ptd.strokeOverFill = false;
        ptd.justification = ParagraphJustification.CENTER_JUSTIFY;
        try {{ ptd.font = "SegoeUIBlack"; }} catch (e) {{
            try {{ ptd.font = "SegoeUI-Bold"; }} catch (e2) {{}}
        }}
        pinTxt.property("Source Text").setValue(ptd);
        var pRect = pinTxt.sourceRectAtTime(tOutro + 0.35, false);
        pinTxt.property("Transform").property("Anchor Point").setValue([
            pRect.left + pRect.width / 2,
            pRect.top + pRect.height / 2
        ]);
        pinTxt.property("Transform").property("Position").setValue([W / 2, 1225]);
        pinTxt.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = (t < 0.14) ? linear(t, 0, 0.14, 30, 112) : easeOut(t, 0.14, 0.25, 112, 100);\\n" +
            "[s, s];";
        try {{
            var pDrop = pinTxt.property("Effects").addProperty("ADBE Drop Shadow");
            pDrop.property("Opacity").setValue(235);
            pDrop.property("Distance").setValue(10);
            pDrop.property("Softness").setValue(18);
        }} catch (e) {{}}
        addRealGlow(pinTxt, 65, 22, 0.70);

        var arrLayer = comp.layers.add(arrowItem);
        arrLayer.name = "OUTRO_BOUNCING_ARROW";
        arrLayer.inPoint = tOutro + 0.34;
        arrLayer.outPoint = DUR;
        arrLayer.motionBlur = true;
        arrLayer.property("Transform").property("Scale").setValue([56, 56]);
        arrLayer.property("Transform").property("Rotation").setValue(16);
        arrLayer.property("Transform").property("Position").expression =
            "var t = time - inPoint;\\n" +
            "var bounce = Math.sin(t * 11.0) * 24;\\n" +
            "[805 + bounce, 1410 + bounce * 0.25];";
        addRealGlow(arrLayer, 45, 24, 0.9);

        // ====================================================================
        // 11. QUEUE FOR RENDER & SAVE EDITABLE .AEP PROJECT!
        // ====================================================================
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
    print(f"  [AE JSX V3 RU] Wrote After Effects 2024 script: {jsx_path}")


def main() -> None:
    AE_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    GFX_DIR.mkdir(parents=True, exist_ok=True)

    if not CLEAN_GAMEPLAY.is_file():
        raise FileNotFoundError(f"Clean Russian gameplay master missing: {CLEAN_GAMEPLAY}")

    marks_raw = json.loads(MARKS_JSON.read_text(encoding="utf-8"))
    raw_anki_open = float(marks_raw["anki_open"])        # 4.862
    raw_combat_back = float(marks_raw["combat_resume"])  # 8.669
    raw_victory = float(marks_raw["victory"])            # 21.709
    raw_total = float(marks_raw["total_dur"])            # 25.813

    # 1. Polish all 7 verified Gemini 3.8 Flash TTS Russian studio narration lines (voice: Puck)
    script_lines = [
        {
            "id": "01_hook",
            "text": "Всё ещё зубришь немецкий по скучным карточкам?",
            "speed": 1.12,
            "chunks": [
                {"text": "ВСЁ ЕЩЁ ЗУБРИШЬ", "color": [1.0, 1.0, 1.0], "y": 1085, "size": 74},
                {"text": "НЕМЕЦКИЙ ТАК?", "color": [1.0, 0.30, 0.30], "y": 1085, "size": 78, "glow": True},
            ],
        },
        {
            "id": "02_reveal",
            "text": "Я превратил колоды Анки в космический шутер!",
            "speed": 1.12,
            "chunks": [
                {"text": "Я ПРЕВРАТИЛ ANKI", "color": [1.0, 1.0, 1.0], "y": 1125, "size": 72},
                {"text": "В КОСМИЧЕСКИЙ ШУТЕР!", "color": [0.22, 0.92, 1.0], "y": 1125, "size": 66, "glow": True},
            ],
        },
        {
            "id": "03_anki",
            "text": "Загружай любые файлы Анки прямо в браузер — или играй сорок готовых курсов!",
            "speed": 1.22,
            "chunks": [
                {"text": "ЛЮБОЙ ФАЙЛ .APKG", "color": [0.99, 0.84, 0.18], "y": 185, "size": 70, "glow": True},
                {"text": "ПРЯМО В БРАУЗЕРЕ", "color": [1.0, 1.0, 1.0], "y": 185, "size": 70},
                {"text": "40 КУРСОВ A1–B2!", "color": [0.30, 0.94, 1.0], "y": 185, "size": 70, "glow": True},
            ],
        },
        {
            "id": "04_articles",
            "text": "Каждый артикль светится своим цветом, а слова озвучивает студийный диктор.",
            "speed": 1.18,
            "chunks": [
                {"text": "DER · DIE · DAS ЦВЕТОМ", "color": [0.98, 0.45, 0.74], "y": 1135, "size": 66, "glow": True},
                {"text": "СТУДИЙНАЯ ОЗВУЧКА!", "color": [1.0, 1.0, 1.0], "y": 1135, "size": 70, "glow": True},
            ],
        },
        {
            "id": "05_weapons",
            "text": "Открывай шесть видов оружия: плазму, грави-волну, ракеты и неон-синт!",
            "speed": 1.18,
            "chunks": [
                {"text": "6 ВИДОВ ОРУЖИЯ!", "color": [1.0, 0.62, 0.20], "y": 1135, "size": 74, "glow": True},
                {"text": "ПЛАЗМА И ГРАВИ-ВОЛНА", "color": [0.28, 0.94, 1.0], "y": 1135, "size": 64, "glow": True},
                {"text": "РАКЕТЫ И НЕОН-СИНТ!", "color": [0.94, 0.46, 1.0], "y": 1135, "size": 66, "glow": True},
            ],
        },
        {
            "id": "06_fsrs",
            "text": "Внутри настоящий алгоритм повторений и сохранение прогресса в один клик.",
            "speed": 1.18,
            "chunks": [
                {"text": "АЛГОРИТМ FSRS-5", "color": [0.22, 0.95, 0.66], "y": 255, "size": 74, "glow": True},
                {"text": "ОБЛАКО В 1 КЛИК!", "color": [1.0, 1.0, 1.0], "y": 255, "size": 72},
            ],
        },
        {
            "id": "07_cta",
            "text": "Играй бесплатно прямо сейчас на Лексорифт точка ком — ссылка в описании и профиле!",
            "speed": 1.16,
            "chunks": [],
        },
    ]

    print("=== 1. Polishing 7 Russian Studio Narration Lines (Gemini 3.8 Flash TTS · Puck) ===")
    durs = {}
    wavs = {}
    for idx, item in enumerate(script_lines, start=1):
        raw_p = AUDIO_DIR / f"tts_{idx:02d}_raw.wav"
        clean_p = AUDIO_DIR / f"tts_{idx:02d}.wav"
        d = fetch_gemini_tts38_ru(item["text"], raw_p, clean_p, voice="Puck", speed=item["speed"])
        durs[item["id"]] = d
        wavs[item["id"]] = clean_p
        print(f"    {item['id']}: {d:.2f}s (speed={item['speed']}x)")

    # 2. Razor-tight millisecond timeline synced to viral_ru_de_clean.mp4!
    t_drop = max(2.15, round(durs["01_hook"] + 0.22, 3))
    t_stamp = round(t_drop - 0.88, 3)
    game_offset = round(t_drop - 0.10, 3)

    t_anki_show = round(game_offset + raw_anki_open, 3)
    t_combat_back = round(game_offset + raw_combat_back, 3)
    t_gwave = round(game_offset + 9.15, 3)     # Gravity-Wave radial rings explode!
    t_rockets = round(game_offset + 14.00, 3)  # Weapon: Rockets!
    t_neonsynth = round(game_offset + 16.50, 3) # Weapon: Neon-Synth!
    t_victory = round(game_offset + raw_victory, 3)

    planned_starts = {
        "01_hook": 0.06,
        "02_reveal": round(t_drop + 0.12, 3),
        "03_anki": round(t_anki_show - 0.12, 3),
        "04_articles": round(t_combat_back + 0.10, 3),
        "05_weapons": round(t_rockets - 0.10, 3),
        "06_fsrs": round(t_victory - 2.35, 3),
        "07_cta": round(t_victory + 1.85, 3),
    }

    scheduled = []
    prev_end = 0.0
    for item in script_lines:
        iid = item["id"]
        # Leave 0.85s breathing pocket after 04_articles so real German studio pronunciation shines!
        gap = 0.85 if (scheduled and scheduled[-1]["id"] == "04_articles") else 0.18
        st = max(planned_starts[iid], prev_end + gap) if prev_end > 0 else planned_starts[iid]
        en = st + durs[iid]
        scheduled.append({**item, "start": round(st, 3), "end": round(en, 3), "dur": round(durs[iid], 3), "wav": wavs[iid]})
        prev_end = en

    t_outro = round(scheduled[-1]["start"] - 0.18, 3)
    total_dur = round(max(game_offset + raw_total, scheduled[-1]["end"] + 0.80), 3)

    print("\n  [Timeline Schedule]")
    for s in scheduled:
        print(f"    {s['id']:12s}: {s['start']:5.2f}s -> {s['end']:5.2f}s ({s['dur']:.2f}s)")
    print(f"    DROP={t_drop:.2f}s | ANKI={t_anki_show:.2f}s | GWAVE={t_gwave:.2f}s | ROCKETS={t_rockets:.2f}s | VICTORY={t_victory:.2f}s | OUTRO={t_outro:.2f}s | TOTAL={total_dur:.2f}s")

    # Build kinetic caption timing proportional to character count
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
            c_end = s["end"] + 0.14 if ci == len(chunks) - 1 else cur_t + span
            ae_captions.append(
                {
                    "text": c["text"],
                    "start": round(cur_t, 3),
                    "end": round(c_end, 3),
                    "color": c["color"],
                    "y": c["y"],
                    "size": c["size"],
                    "glow": bool(c.get("glow", False)),
                }
            )
            cur_t += span

    print("\n=== 2. Synthesizing 122 BPM Cyberpunk Synthwave + Pro Sound Design SFX ===")
    music_wav = AUDIO_DIR / "cyberpunk_bed_v3.wav"
    sfx_wav = AUDIO_DIR / "sfx_hits_v3.wav"
    whoosh_times = [t_anki_show, t_combat_back, t_victory, t_outro]
    synth_sfx_and_cyberpunk_music(
        total_dur=total_dur,
        drop_time=t_drop,
        stamp_time=t_stamp,
        gwave_time=t_gwave,
        rockets_time=t_rockets,
        neonsynth_time=t_neonsynth,
        whoosh_times=whoosh_times,
        outro_time=t_outro,
        out_music_wav=music_wav,
        out_sfx_wav=sfx_wav,
    )

    print("\n=== 3. Mixing Broadcast -14 LUFS Master Audio (Gemini 3.8 RU + Music + SFX + Gameplay) ===")
    master_audio_wav = AUDIO_DIR / "master_audio_v3_ru.wav"
    inputs = ["-i", str(CLEAN_GAMEPLAY), "-i", str(music_wav), "-i", str(sfx_wav)]
    for s in scheduled:
        inputs.extend(["-i", str(s["wav"])])

    af = []
    g_ms = int(round(game_offset * 1000))
    af.append(f"[0:a]adelay={g_ms}|{g_ms},apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},volume=0.84[game_a]")
    af.append(f"[1:a]apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},volume=0.35[mus_a]")
    af.append(f"[2:a]apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},volume=0.72[sfx_a]")

    n_labels = []
    for i, s in enumerate(scheduled):
        ms = int(round(s["start"] * 1000))
        lbl = f"v{i}"
        af.append(f"[{3 + i}:a]adelay={ms}|{ms},volume=1.42[{lbl}]")
        n_labels.append(f"[{lbl}]")

    af.append(
        f"{''.join(n_labels)}amix=inputs={len(scheduled)}:duration=longest:normalize=0,"
        f"apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},"
        f"acompressor=threshold=-16dB:ratio=3:attack=6:release=95:makeup=2.2[narr_bus]"
    )
    af.append("[narr_bus]asplit=3[narr_mix][narr_sc1][narr_sc2]")
    af.append("[mus_a][narr_sc1]sidechaincompress=threshold=0.025:ratio=6:attack=12:release=210:makeup=1[mus_duck]")
    af.append("[game_a][narr_sc2]sidechaincompress=threshold=0.025:ratio=5:attack=12:release=190:makeup=1[game_duck]")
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
        "mix master_audio_v3_ru.wav",
    )
    print(f"  [Master Mix] Ready: {master_audio_wav} ({total_dur:.2f}s, {master_audio_wav.stat().st_size//1024} KB)")

    print("\n=== 4. Building Russian Visual Assets + Split-Screen Preview Clip + Padded Gameplay ===")
    generate_ru_gfx_assets()

    # 4A. Create a crisp action-packed bottom-half preview clip (from Gravity-Wave combat at 9.05s!)
    #     1:1 native pixel aspect ratio (1080x1180 from y=310..1490): shows words, lasers, Gravity-Wave & ship at Frame 0.00s!
    split_preview_mp4 = ASSETS_DIR / "split_preview_combat.mp4"
    run_ffmpeg(
        [
            "-ss", "9.05",
            "-t", f"{t_drop + 0.35:.3f}",
            "-i", str(CLEAN_GAMEPLAY),
            "-vf", "crop=1080:1180:0:310,format=yuv420p",
            "-an",
            "-c:v", "libx264",
            "-crf", "16",
            "-preset", "fast",
            "-r", "60",
            str(split_preview_mp4),
        ],
        "build split-screen live combat preview clip",
    )

    # 4B. Freeze-pad end of viral_ru_de_clean.mp4 cleanly for outro
    gameplay_padded = ASSETS_DIR / "gameplay_ru_padded.mp4"
    pad_needed = max(2.5, (total_dur - game_offset) - raw_total + 1.5)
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
        "pad Russian gameplay footage for AE outro",
    )

    manifest = {
        "totalDur": total_dur,
        "marks": {
            "stamp": t_stamp,
            "drop": t_drop,
            "gameOffset": game_offset,
            "ankiShow": t_anki_show,
            "combatBack": t_combat_back,
            "gwave": t_gwave,
            "rockets": t_rockets,
            "neonsynth": t_neonsynth,
            "victory": t_victory,
            "outro": t_outro,
        },
        "captions": ae_captions,
        "files": {
            "gameplay": gameplay_padded.resolve().as_posix(),
            "splitPreviewClip": split_preview_mp4.resolve().as_posix(),
            "masterAudio": master_audio_wav.resolve().as_posix(),
            "ankiSplitTop": (GFX_DIR / "anki_split_top_ru.png").resolve().as_posix(),
            "vsDivider": (GFX_DIR / "vs_divider_ru.png").resolve().as_posix(),
            "redX": (GFX_DIR / "red_x_stamp.png").resolve().as_posix(),
            "ctaArrow": (GFX_DIR / "cta_arrow.png").resolve().as_posix(),
            "emblem": (GFX_DIR / "lexorift_emblem_badge.png").resolve().as_posix(),
            "aepOut": (AE_DIR / "lexorift_viral_v3_ru_de.aep").resolve().as_posix(),
            "aeRenderOut": (AE_DIR / "lexorift_viral_v3_ru_raw.mov").resolve().as_posix(),
            "buildLog": (AE_DIR / "ae_build_log.txt").resolve().as_posix(),
        },
    }
    (AE_DIR / "ae_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    jsx_path = AE_DIR / "build_lexorift_viral_v3_ru.jsx"
    write_ae_v3_ru_jsx(manifest, jsx_path)

    print("\n=== ALL V3 RU ASSETS & AE 2024 SCRIPT READY ===")
    print(f"  Duration : {total_dur:.2f}s @ 60fps (1080x1920)")
    print(f"  AE Script: {jsx_path}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
LEXORIFT Viral V4 (YouTube Shorts EN -> DE) — Nano Banana 3 + Adobe After Effects 2024
=======================================================================================
Engineered specifically from 2025-2026 viral YouTube Shorts retention mechanics:
  1. Payoff-First 3D Visual Shock Hook (0.00s): Nano Banana 3 CGI Starfighter shattering
     boring flashcards + Volumetric CC Light Rays + CC Star Burst + 1-2 word kinetic karaoke
  2. True 3D Floating Titanium Phone Mockup (Scene 2): 3D tilted smartphone with live 60 FPS
     gameplay inside the glass + CC Light Sweep glare + Nano Banana 3 3D Energy Cube Bento Card
     -> Apple-Keynote Macro Fly-Through directly into Full-Screen 60 FPS Combat!
  3. Pattern Interrupts Every 1.5-2.5s: Color-coded DER/DIE/DAS badges, Gravity-Wave RGB Glitch
     + Optics Compensation FOV Warp + Expanding Neon Shockwaves, Velocity Weapon Escalation
  4. Nano Banana 3 3D Holographic Neural Brain Cutaway (Scene 5): Apple/Linear-style floating
     Glassmorphic Bento Stat Cards (FSRS-5 ENGINE / 1-CLICK SYNC / $0 FREE) with damped spring physics
  5. Seamless Algorithmic Loop Bridge (Scene 6 -> Scene 1): 128 BPM exact bar-locked music +
     riser resolving on Frame 0.00s + voice bridge ("...That's literally why" -> "I replaced
     boring Anki flashcards...") + whip-zoom match-cut to push Average Percentage Viewed > 100%!
"""

import json
import math
import random
import struct
import subprocess
import time
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
AE_DIR = ROOT_DIR / "videos" / "ae_v4_yt"
ASSETS_DIR = AE_DIR / "assets"
AUDIO_DIR = ASSETS_DIR / "audio"
GFX_DIR = ASSETS_DIR / "gfx"
CLEAN_GAMEPLAY = ROOT_DIR / "videos" / "viral_en_de_clean.mp4"
MARKS_JSON = ROOT_DIR / "videos" / "previews" / "viral_en_de_marks.json"

BRAIN_DIR = Path(r"C:\Users\PC\.gemini\antigravity\brain\7ae2b57b-d81f-4334-8cd0-a0082f272334")
NANO_HERO_SRC = BRAIN_DIR / "starfighter_shattering_flashcards_1797111172133.jpg"
NANO_BRAIN_SRC = BRAIN_DIR / "holographic_ai_brain_1797111168842.jpg"
NANO_CUBE_SRC = BRAIN_DIR / "obsidian_plasma_cube_icon_1797111166731.jpg"
AVATAR_SRC = BRAIN_DIR / "brand_kit" / "avatar_emblem_1024.png"

API_BASE = "https://www.lexorift.com"
SAMPLE_RATE = 48000
BPM = 128.0
BEAT_S = 60.0 / BPM          # 0.46875 s
BAR_S = BEAT_S * 4.0         # 1.87500 s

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


def fetch_and_polish_tts_en(
    text: str,
    out_raw: Path,
    out_clean: Path,
    voice: str = "Puck",
    speed: float = 1.20,
    tight_end: bool = False,
) -> float:
    """Reuse or fetch Gemini 3.8 Flash TTS WAV and apply broadcast YouTube Shorts voice EQ."""
    if not (out_raw.is_file() and out_raw.stat().st_size > 3000):
        qs = urllib.parse.urlencode(
            {
                "text": text,
                "lang": "en",
                "voice": voice,
                "model": "gemini-3.8-flash-tts",
            }
        )
        url = f"{API_BASE}/api/tts?{qs}"
        last_err = None
        for attempt in range(1, 5):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "LEXORIFT-AE-V4-YT/1.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = r.read()
                    if r.status == 200 and len(data) > 3000:
                        out_raw.write_bytes(data)
                        print(f"  [Gemini 3.8 EN] OK -> {r.headers.get('X-TTS-Model')} ({len(data)//1024} KB)")
                        time.sleep(0.5)
                        break
            except Exception as err:
                last_err = err
                time.sleep(1.5 * attempt)
        else:
            raise RuntimeError(f"Gemini 3.8 TTS failed for '{text}': {last_err}")
    else:
        print(f"  [Gemini 3.8 EN] Reusing verified studio WAV: {out_raw.name}")

    end_thresh = "-34dB" if tight_end else "-40dB"
    end_sil = "0.01" if tight_end else "0.02"
    af_chain = [
        "silenceremove=start_periods=1:start_silence=0.015:start_threshold=-38dB",
        "areverse",
        f"silenceremove=start_periods=1:start_silence={end_sil}:start_threshold={end_thresh}",
        "areverse",
        "highpass=f=85",
        "equalizer=f=240:width_type=o:width=1.2:g=1.2",
        "equalizer=f=3300:width_type=o:width=1.3:g=3.0",
        "equalizer=f=9000:width_type=o:width=1.4:g=1.6",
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
        f"polish en tts {out_clean.name}",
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


def synth_loopable_audio_and_sfx(
    total_dur: float,
    marks: dict,
    ui_pop_times: list[float],
    whoosh_times: list[float],
    out_music_wav: Path,
    out_sfx_wav: Path,
) -> None:
    """
    Generate 100% copyright-free SEAMLESSLY LOOPABLE 128 BPM Tech-Cyberpunk Music + Viral UI/Impact SFX:
      - Frame 0.00s hits with a MASSIVE Sub-Bass Drop that resolves the final 0.58s Loop Riser!
      - Crisp Apple/Jitter tactile UI pop clicks on Bento Cards & Article Pills!
      - Cinematic Whooshes, Gravity-Wave Bass Boom, Missiles Blast, Neon-Synth Shimmer, Brain Vault Chime!
      - Zero abrupt music cut at loop seam — exact 128 BPM grid locks Bar N -> Bar 1!
    """
    sr = SAMPLE_RATE
    n_total = int(round(total_dur * sr))
    mus_l = [0.0] * n_total
    mus_r = [0.0] * n_total
    sfx_l = [0.0] * n_total
    sfx_r = [0.0] * n_total
    rng = random.Random(202612)

    def add_mono(buf_l, buf_r, start_s, samples, pan=0.0, wrap=False):
        idx0 = int(round(start_s * sr))
        gl = math.sqrt(0.5 * (1.0 - pan))
        gr = math.sqrt(0.5 * (1.0 + pan))
        for k, v in enumerate(samples):
            p = idx0 + k
            if wrap:
                p = p % n_total
                buf_l[p] += v * gl
                buf_r[p] += v * gr
            elif 0 <= p < n_total:
                buf_l[p] += v * gl
                buf_r[p] += v * gr

    # 1. FRAME 0.00s MASSIVE HERO IMPACT + GLASS SHATTER (resolves the seamless loop riser!)
    dn = int(0.95 * sr)
    ph = 0.0
    hero_drop = []
    for i in range(dn):
        t = i / float(sr)
        f = 35.0 + 115.0 * math.exp(-t / 0.085)
        ph += 2 * math.pi * f / sr
        sub = math.sin(ph) * math.exp(-t / 0.34) * 0.88
        shatter = (
            (rng.uniform(-1, 1) * 0.44 + math.sin(2 * math.pi * 2900 * t) * 0.16)
            * math.exp(-t / 0.05)
            if t < 0.22
            else 0.0
        )
        hero_drop.append(sub + shatter)
    add_mono(sfx_l, sfx_r, 0.0, hero_drop)

    # 2. SEAMLESS LOOP RISER ON FINAL 0.58s (builds straight into Frame 0.00s impact!)
    r_dur = 0.58
    rn = int(r_dur * sr)
    rph = 0.0
    riser = []
    for i in range(rn):
        u = i / float(rn)
        freq = 220.0 + 2400.0 * (u ** 2.3)
        rph += 2 * math.pi * freq / sr
        noise = rng.uniform(-1, 1) * (u ** 2.0) * 0.30
        riser.append((math.sin(rph) * 0.20 + noise) * (u ** 1.6))
    add_mono(sfx_l, sfx_r, max(0.0, total_dur - r_dur), riser)

    # 3. Crisp Jitter/Apple Tactile UI Pop Clicks (for Bento Stat Cards & Badges!)
    for pt in ui_pop_times:
        pn = int(0.065 * sr)
        pop = []
        for i in range(pn):
            t = i / float(sr)
            f = 420.0 + 980.0 * math.exp(-t / 0.012)
            env = math.sin(min(1.0, t / 0.004) * math.pi * 0.5) * math.exp(-t / 0.016)
            pop.append(math.sin(2 * math.pi * f * t) * env * 0.42)
        add_mono(sfx_l, sfx_r, pt, pop, pan=rng.uniform(-0.18, 0.18))

    # 4. Cinematic Whooshes on Major Scene Transitions (3D Phone Fly-In, Glass Fly-Through, Brain Vault, Outro)
    for wt in whoosh_times:
        wn = int(0.34 * sr)
        w_s = []
        lp = 0.0
        for i in range(wn):
            u = i / float(wn)
            env = math.sin(math.pi * u) ** 1.6
            cutoff = 0.06 + 0.42 * math.sin(math.pi * u)
            raw = rng.uniform(-1, 1)
            lp += cutoff * (raw - lp)
            w_s.append(lp * env * 0.48)
        add_mono(sfx_l, sfx_r, max(0.0, wt - 0.15), w_s, pan=rng.uniform(-0.25, 0.25))

    # 5. Combat Impact Sub-Hits (Fly-Through Drop, Gravity-Wave, Missiles, Neon-Synth, Brain Vault Chime)
    for hit_t, pitch_hi in [
        (marks["flyThrough"], 160.0),
        (marks["gwave"], 210.0),
        (marks["missiles"], 135.0),
        (marks["neonsynth"], 240.0),
    ]:
        hn = int(0.68 * sr)
        hph = 0.0
        hit_s = []
        for i in range(hn):
            t = i / float(sr)
            f = 40.0 + pitch_hi * math.exp(-t / 0.10)
            hph += 2 * math.pi * f / sr
            glitch = (
                math.sin(2 * math.pi * (960 if int(t * 92) % 2 == 0 else 430) * t)
                * math.exp(-t / 0.08)
                * 0.18
                if t < 0.18
                else 0.0
            )
            hit_s.append((math.sin(hph) * 0.62 + glitch) * math.exp(-t / 0.24))
        add_mono(sfx_l, sfx_r, hit_t, hit_s)

    # 6. Holographic Brain & Outro Bright Sci-Fi Chime
    for chime_t in (marks["brain"], marks["outro"]):
        cn = int(0.85 * sr)
        ch = []
        for i in range(cn):
            t = i / float(sr)
            env = math.sin(min(1.0, t / 0.03) * math.pi * 0.5) * math.exp(-t / 0.32)
            v = (
                math.sin(2 * math.pi * 587.33 * t) * 0.18
                + math.sin(2 * math.pi * 880.0 * t) * 0.15
                + math.sin(2 * math.pi * 1174.66 * t) * 0.11
                + math.sin(2 * math.pi * 1760.0 * t) * 0.07
            )
            ch.append(v * env)
        add_mono(sfx_l, sfx_r, chime_t, ch)

    # 7. SEAMLESS 128 BPM TECH-CYBERPUNK MUSIC BED (Exact Bar Grid, Wraps Cleanly at Loop Boundary!)
    step16_s = BEAT_S / 4.0
    n_steps = int(round(total_dur / step16_s))

    # D-minor tech-synthwave progression (4-bar cycle): Dm -> Bb -> F -> C
    chord_roots = [73.42, 58.27, 87.31, 65.41]
    bass_pattern = [1.0, 1.0, 2.0, 1.0, 1.5, 1.0, 2.0, 1.5]
    arp_pattern = [4.0, 4.756, 6.0, 8.0, 6.0, 4.756, 4.0, 3.0]
    pad_ratios = [2.0, 2.378, 3.0]

    for step_idx in range(n_steps):
        t_cur = step_idx * step16_s
        bar = (step_idx // 16) % len(chord_roots)
        root_f = chord_roots[bar]
        sub_step = step_idx % 16

        # Punchy 4-on-the-floor Kick (wraps cleanly across seam!)
        if sub_step % 4 == 0:
            kn = int(0.17 * sr)
            kph = 0.0
            kick = []
            for i in range(kn):
                t = i / float(sr)
                kf = 46.0 + 128.0 * math.exp(-t / 0.022)
                kph += 2 * math.pi * kf / sr
                kick.append(math.sin(kph) * math.exp(-t / 0.072) * 0.46)
            add_mono(mus_l, mus_r, t_cur, kick, wrap=True)

        # Crisp Tech-Clap / Gated Snare on beats 2 & 4
        if sub_step in (4, 12):
            sn = int(0.15 * sr)
            snare = []
            for i in range(sn):
                t = i / float(sr)
                body = math.sin(2 * math.pi * 205 * t) * math.exp(-t / 0.028) * 0.22
                wire = rng.uniform(-1, 1) * math.exp(-t / 0.062) * 0.25
                snare.append(body + wire)
            add_mono(mus_l, mus_r, t_cur, snare, wrap=True)

        # Off-beat Stereo Crisp Hi-Hats
        if sub_step in (2, 6, 10, 14):
            hn = int(0.042 * sr)
            hat = [rng.uniform(-1, 1) * math.exp(-(i / sr) / 0.011) * 0.11 for i in range(hn)]
            add_mono(mus_l, mus_r, t_cur, hat, pan=0.28 if sub_step in (2, 10) else -0.28, wrap=True)

        # Rolling 16th-Note Cyberpunk Saw Bass
        bn = int(step16_s * 0.90 * sr)
        bf = root_f * bass_pattern[sub_step % len(bass_pattern)]
        duck = 0.50 if (sub_step % 4 == 0) else 1.0
        bass = []
        lp_b = 0.0
        for i in range(bn):
            t = i / float(sr)
            u = i / float(bn)
            saw = 2.0 * ((bf * t) % 1.0) - 1.0
            lp_b += 0.26 * (saw - lp_b)
            env = math.sin(min(1.0, u * 12.0) * math.pi * 0.5) * math.exp(-u * 2.0)
            bass.append((lp_b * 0.23 + math.sin(2 * math.pi * bf * t) * 0.14) * env * duck)
        add_mono(mus_l, mus_r, t_cur, bass, wrap=True)

        # Shimmering Cyberpunk Tech-Pluck Arp (stereo bounce!)
        if sub_step % 2 == 0:
            an = int(step16_s * 1.35 * sr)
            af = root_f * arp_pattern[(sub_step // 2) % len(arp_pattern)]
            arp = []
            for i in range(an):
                t = i / float(sr)
                u = i / float(an)
                env = math.sin(min(1.0, u * 14.0) * math.pi * 0.5) * math.exp(-u * 3.4)
                val = (math.sin(2 * math.pi * af * t) * 0.072 + math.sin(2 * math.pi * af * 2 * t) * 0.022) * env
                arp.append(val)
            add_mono(mus_l, mus_r, t_cur, arp, pan=0.38 if (sub_step % 4 == 0) else -0.38, wrap=True)

        # Warm Stereo Cosmic Pad (wraps smoothly across seam!)
        if sub_step == 0:
            pn = int(BAR_S * sr)
            idx0 = int(round(t_cur * sr))
            for i in range(pn):
                p = (idx0 + i) % n_total
                t = i / float(sr)
                u = i / float(max(1, pn))
                env = math.sin(min(1.0, u * 6.0) * math.pi * 0.5) * (1.0 - 0.30 * u)
                vl = 0.0
                vr = 0.0
                for r_mult in pad_ratios:
                    f0 = root_f * r_mult * 2.0
                    vl += math.sin(2 * math.pi * (f0 * 0.998) * t)
                    vr += math.sin(2 * math.pi * (f0 * 1.002) * t)
                mus_l[p] += vl * env * 0.045
                mus_r[p] += vr * env * 0.045

    write_stereo_wav(out_music_wav, mus_l, mus_r, sr)
    write_stereo_wav(out_sfx_wav, sfx_l, sfx_r, sr)
    print(
        f"  [Audio V4] Seamless 128 BPM Tech-Synthwave ({out_music_wav.stat().st_size//1024} KB) "
        f"+ Pro UI/Impact SFX ({out_sfx_wav.stat().st_size//1024} KB)"
    )


def prepare_gfx_and_nano_assets() -> None:
    """
    Prepare all Nano Banana 3 CGI assets + custom 3D Titanium Smartphone Bezel +
    Cyberpunk Perspective Grid + Glassmorphic Bento Stat Cards + Brand Emblem & Arrow!
    """
    GFX_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Copy & crisp-fit our 3 Nano Banana 3 CGI renders!
    def fit_cover(src: Path, dst: Path, tw: int, th: int) -> None:
        im = Image.open(src).convert("RGB")
        sw, sh = im.size
        scale = max(tw / sw, th / sh)
        nw, nh = int(round(sw * scale)), int(round(sh * scale))
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        x0 = (nw - tw) // 2
        y0 = (nh - th) // 2
        im.crop((x0, y0, x0 + tw, y0 + th)).save(dst, quality=96, optimize=True)

    fit_cover(NANO_HERO_SRC, GFX_DIR / "nano_hero_shatter.jpg", 1080, 1920)
    fit_cover(NANO_BRAIN_SRC, GFX_DIR / "nano_fsrs_brain.jpg", 1080, 1920)
    fit_cover(NANO_CUBE_SRC, GFX_DIR / "nano_energy_cube.jpg", 512, 512)

    # 2. Ultra-Sleek 3D Titanium Smartphone Frame (760 x 1280 RGBA, exact 9:16 inner screen 666 x 1184!)
    #    Bezel thickness >= 26px at corners so rectangular 666x1184 video corners stay 100% hidden inside bezel!
    PW, PH = 760, 1280
    SW, SH = 666, 1184  # exact 9:16 match to 1080x1920!
    sx0 = (PW - SW) // 2   # 47
    sy0 = (PH - SH) // 2   # 48
    sx1 = sx0 + SW         # 713
    sy1 = sy0 + SH         # 1232

    phone = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))

    # Subtle glowing neon cyan outer aura rim
    aura = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aura)
    ad.rounded_rectangle([18, 18, PW - 18, PH - 18], radius=82, outline=(56, 189, 248, 220), width=10)
    aura = aura.filter(ImageFilter.GaussianBlur(12))
    phone = Image.alpha_composite(phone, aura)

    # Solid Titanium outer chassis + dark obsidian inner bezel
    chassis = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    cd = ImageDraw.Draw(chassis)
    # Brushed Titanium metallic outer shell
    cd.rounded_rectangle([16, 16, PW - 16, PH - 16], radius=82, fill=(72, 86, 108, 255), outline=(148, 178, 212, 255), width=5)
    # Side titanium volume/power hardware buttons
    cd.rounded_rectangle([8, 260, 18, 345], radius=4, fill=(110, 130, 158, 255))
    cd.rounded_rectangle([8, 370, 18, 455], radius=4, fill=(110, 130, 158, 255))
    cd.rounded_rectangle([PW - 18, 320, PW - 8, 445], radius=4, fill=(110, 130, 158, 255))
    # Deep black inner bezel glass lip
    cd.rounded_rectangle([26, 26, PW - 26, PH - 26], radius=72, fill=(8, 12, 22, 255), outline=(45, 62, 86, 255), width=3)

    # Punch exact transparent rounded-rect screen window (666 x 1184, radius 48)
    mask_alpha = Image.new("L", (PW, PH), 255)
    md = ImageDraw.Draw(mask_alpha)
    md.rounded_rectangle([sx0, sy0, sx1, sy1], radius=46, fill=0)
    # Apply punch-out alpha to chassis
    r_ch, g_ch, b_ch, a_ch = chassis.split()
    new_a = Image.composite(a_ch, Image.new("L", (PW, PH), 0), mask_alpha)
    chassis.putalpha(new_a)
    phone = Image.alpha_composite(phone, chassis)

    # Subtle glossy inner screen rim + sleek Dynamic Island pill at top-center of screen!
    pd = ImageDraw.Draw(phone)
    pd.rounded_rectangle([sx0 - 1, sy0 - 1, sx1 + 1, sy1 + 1], radius=47, outline=(56, 189, 248, 110), width=2)
    di_w, di_h = 156, 36
    pd.rounded_rectangle(
        [(PW - di_w) // 2, sy0 + 16, (PW + di_w) // 2, sy0 + 16 + di_h],
        radius=18,
        fill=(6, 9, 16, 250),
        outline=(30, 41, 59, 220),
        width=2,
    )
    # Tiny camera lens dot inside Dynamic Island
    pd.ellipse([(PW + di_w) // 2 - 32, sy0 + 25, (PW + di_w) // 2 - 14, sy0 + 43], fill=(18, 38, 66, 255), outline=(56, 189, 248, 160), width=1)
    phone.save(GFX_DIR / "phone_bezel_titanium.png", optimize=True)

    # 3. Sleek Cyberpunk Architectural Grid Backdrop (1080 x 1920 RGBA for Scene 2 3D Phone Vault!)
    GW, GH = 1080, 1920
    grid = Image.new("RGBA", (GW, GH), (5, 11, 24, 255))
    gd = ImageDraw.Draw(grid)
    # Radial cyan/indigo spotlight center glow
    spot = Image.new("RGBA", (GW, GH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spot)
    sd.ellipse([120, 460, 960, 1460], fill=(14, 165, 233, 62))
    sd.ellipse([260, 640, 820, 1280], fill=(16, 185, 129, 44))
    spot = spot.filter(ImageFilter.GaussianBlur(120))
    grid = Image.alpha_composite(grid, spot)
    gd = ImageDraw.Draw(grid)
    # Crisp subtle neon architectural grid lines
    for x in range(0, GW + 1, 90):
        gd.line([(x, 0), (x, GH)], fill=(56, 189, 248, 22), width=2)
    for y in range(0, GH + 1, 90):
        gd.line([(0, y), (GW, y)], fill=(56, 189, 248, 22), width=2)
    # Bright horizon accent line behind phone
    gd.line([(0, 960), (GW, 960)], fill=(56, 189, 248, 48), width=3)
    grid.convert("RGB").save(GFX_DIR / "cyber_vault_grid.jpg", quality=94, optimize=True)

    # 4. Sleek Apple/Linear Glassmorphic Bento Stat Cards (rendered super crisp at 2x scale -> downsampled!)
    def make_bento_card(filename: str, w: int, h: int, accent_rgb: tuple, tag: str, title: str, subtitle: str) -> None:
        card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gld = ImageDraw.Draw(gl)
        gld.rounded_rectangle([14, 14, w - 14, h - 14], radius=32, outline=(*accent_rgb, 180), width=8)
        gl = gl.filter(ImageFilter.GaussianBlur(10))
        card = Image.alpha_composite(card, gl)

        d = ImageDraw.Draw(card)
        d.rounded_rectangle([16, 16, w - 16, h - 16], radius=30, fill=(9, 18, 36, 232), outline=(*accent_rgb, 245), width=4)
        # Accent top pill bar
        d.rounded_rectangle([38, 36, 122, 46], radius=5, fill=(*accent_rgb, 255))

        f_tag = ImageFont.truetype(FONT_BOLD, 24)
        f_title = ImageFont.truetype(FONT_BLACK, 44)
        f_sub = ImageFont.truetype(FONT_REG, 27)
        d.text((38, 60), tag, font=f_tag, fill=(*accent_rgb, 255))
        d.text((38, 96), title, font=f_title, fill=(248, 250, 252, 255))
        d.text((38, 154), subtitle, font=f_sub, fill=(148, 163, 184, 255))
        card.save(GFX_DIR / filename, optimize=True)

    make_bento_card(
        "bento_anki_drop.png", 640, 218, (56, 189, 248),
        "LOCAL BROWSER PARSER", "ANY ANKI .APKG", "Or 40 built-in A1–B2 courses"
    )
    make_bento_card(
        "bento_fsrs.png", 490, 214, (52, 211, 153),
        "MEMORY ENGINE", "FSRS-5 AI", "Real spaced repetition"
    )
    make_bento_card(
        "bento_sync.png", 490, 214, (56, 189, 248),
        "CROSS-DEVICE", "1-CLICK SYNC", "Desktop + Mobile cloud"
    )
    make_bento_card(
        "bento_free.png", 860, 224, (250, 204, 21),
        "ZERO PAYWALL · 8 LANGUAGES", "$0 PLAY FREE NOW", "No install · No mandatory login"
    )

    # 5. Color-Coded German Article Badges (DER / DIE / DAS)
    def make_article_pill(filename: str, word: str, label: str, bg: tuple, border: tuple) -> None:
        pw, ph = 300, 118
        im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        gl = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(gl).rounded_rectangle([12, 12, pw - 12, ph - 12], radius=28, outline=(*border, 210), width=10)
        gl = gl.filter(ImageFilter.GaussianBlur(10))
        im = Image.alpha_composite(im, gl)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([14, 14, pw - 14, ph - 14], radius=26, fill=(*bg, 238), outline=(*border, 255), width=4)
        d.text((pw // 2, 46), word, font=ImageFont.truetype(FONT_BLACK, 44), fill=(255, 255, 255, 255), anchor="mm")
        d.text((pw // 2, 84), label, font=ImageFont.truetype(FONT_BOLD, 21), fill=(*border, 255), anchor="mm")
        im.save(GFX_DIR / filename, optimize=True)

    make_article_pill("pill_der.png", "DER", "MASCULINE", (12, 42, 84), (56, 189, 248))
    make_article_pill("pill_die.png", "DIE", "FEMININE", (82, 18, 52), (244, 114, 182))
    make_article_pill("pill_das.png", "DAS", "NEUTER", (6, 68, 52), (52, 211, 153))

    # 6. Top Hook Status Badge & Weapons HUD Pill
    def make_top_chip(filename: str, w: int, h: int, dot_rgb: tuple, text: str, border_rgb: tuple) -> None:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([8, 8, w - 8, h - 8], radius=h // 2, fill=(10, 18, 36, 232), outline=(*border_rgb, 240), width=3)
        d.ellipse([32, h // 2 - 11, 54, h // 2 + 11], fill=(*dot_rgb, 255))
        d.text((w // 2 + 14, h // 2), text, font=ImageFont.truetype(FONT_BLACK, 30), fill=(248, 250, 252, 255), anchor="mm")
        im.save(GFX_DIR / filename, optimize=True)

    make_top_chip("chip_hook.png", 680, 78, (56, 189, 248), "ANKI BURNOUT? SOLVED.", (56, 189, 248))
    make_top_chip("chip_weapons.png", 640, 78, (251, 146, 60), "6 UNLOCKABLE SCI-FI WEAPONS", (251, 146, 60))

    # 7. Glowing Neon CTA Arrow + Circular LEXORIFT Brand Emblem
    AW, AH = 420, 220
    arr = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
    ag = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
    pts = [(45, 76), (255, 76), (255, 28), (385, 110), (255, 192), (255, 144), (45, 144)]
    ImageDraw.Draw(ag).polygon(pts, fill=(52, 211, 153, 220), outline=(167, 243, 208, 255))
    ag = ag.filter(ImageFilter.GaussianBlur(14))
    arr = Image.alpha_composite(arr, ag)
    ImageDraw.Draw(arr).polygon(pts, fill=(16, 185, 129, 255), outline=(236, 253, 245, 255))
    arr.save(GFX_DIR / "cta_arrow.png", optimize=True)

    if AVATAR_SRC.is_file():
        em = Image.open(AVATAR_SRC).convert("RGBA").resize((420, 420), Image.Resampling.LANCZOS)
        circ = Image.new("L", (420, 420), 0)
        ImageDraw.Draw(circ).ellipse([10, 10, 410, 410], fill=255)
        out_em = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
        out_em.paste(em, (0, 0), circ)
        ImageDraw.Draw(out_em).ellipse([8, 8, 412, 412], outline=(56, 189, 248, 250), width=7)
        out_em.save(GFX_DIR / "lexorift_emblem_badge.png", optimize=True)

    print(f"  [GFX V4] Built Nano Banana 3 CGI + 3D Titanium Phone + Bento Cards in {GFX_DIR}")


def write_ae_v4_yt_jsx(manifest: dict, jsx_path: Path) -> None:
    """Write the flagship Adobe After Effects 2024 YouTube Shorts V4 builder."""
    m_json = json.dumps(manifest, ensure_ascii=False, indent=2)
    jsx_code = f'''// ============================================================================
// LEXORIFT VIRAL V4 (YouTube Shorts EN) — Nano Banana 3 + After Effects 2024
//   - Scene 1: Nano Banana 3 3D Hero Starfighter Shattering Flashcards + CC Light Rays
//   - Scene 2: True 3D Floating Titanium Phone Mockup + Nano Banana 3 Energy Cube Bento
//              -> Apple-Keynote Macro Fly-Through Straight Into Full-Screen 60fps Combat!
//   - Scene 3: Full-Screen Combat + Staggered DER/DIE/DAS Color Pills + Gravity-Wave RGB Glitch
//   - Scene 4: Velocity Weapon Escalation (Missiles -> Neon-Synth) + 3D Tilts + Shockwaves
//   - Scene 5: Nano Banana 3 3D Holographic Brain Vault + Floating Apple Bento Stat Cards
//   - Scene 6: Rotating Holographic Portal Outro + Seamless 128 BPM Loop Whip-Zoom Match-Cut!
// ============================================================================

(function buildLexoriftViralV4YT() {{
    var M = {m_json};

    app.beginSuppressDialogs();
    app.beginUndoGroup("Build LEXORIFT Viral V4 YouTube Shorts");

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
        var BPM_BEAT = 60.0 / 128.0;

        function importAsset(filePath) {{
            var f = new File(filePath);
            if (!f.exists) throw new Error("Missing asset: " + filePath);
            return proj.importFile(new ImportOptions(f));
        }}

        var gameplayItem = importAsset(M.files.gameplay);
        var audioItem = importAsset(M.files.masterAudio);
        var nanoHeroItem = importAsset(M.files.nanoHero);
        var nanoBrainItem = importAsset(M.files.nanoBrain);
        var nanoCubeItem = importAsset(M.files.nanoCube);
        var phoneBezelItem = importAsset(M.files.phoneBezel);
        var gridBgItem = importAsset(M.files.cyberGrid);
        var bentoAnkiItem = importAsset(M.files.bentoAnki);
        var bentoFsrsItem = importAsset(M.files.bentoFsrs);
        var bentoSyncItem = importAsset(M.files.bentoSync);
        var bentoFreeItem = importAsset(M.files.bentoFree);
        var pillDerItem = importAsset(M.files.pillDer);
        var pillDieItem = importAsset(M.files.pillDie);
        var pillDasItem = importAsset(M.files.pillDas);
        var chipHookItem = importAsset(M.files.chipHook);
        var chipWeaponsItem = importAsset(M.files.chipWeapons);
        var emblemItem = importAsset(M.files.emblem);
        var arrowItem = importAsset(M.files.ctaArrow);

        function easeAll(prop, infIn, infOut) {{
            var n = prop.numKeys;
            if (n < 1) return;
            var eIn = new KeyframeEase(0, infIn || 78);
            var eOut = new KeyframeEase(0, infOut || 78);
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

        // Damped harmonic Jitter/Apple spring-bounce scale expression!
        function springScaleExpr(targetScale) {{
            var s = targetScale || 100;
            return (
                "var t = time - inPoint;\\n" +
                "var tOut = outPoint - time;\\n" +
                "var s = " + s + ";\\n" +
                "if (t < 0.09) {{ s = linear(t, 0, 0.09, " + (s * 0.25).toFixed(1) + ", " + (s * 1.12).toFixed(1) + "); }}\\n" +
                "else if (t < 0.45) {{\\n" +
                "  var u = t - 0.09;\\n" +
                "  s = " + s + " + " + (s * 0.12).toFixed(2) + " * Math.cos(u * 18.0) * Math.exp(-u * 8.5);\\n" +
                "}}\\n" +
                "if (tOut < 0.09) {{ s = linear(tOut, 0, 0.09, " + (s * 0.45).toFixed(1) + ", " + s + "); }}\\n" +
                "[s, s];"
            );
        }}

        var tPhone = M.marks.phoneIn;
        var tFly = M.marks.flyThrough;
        var tGwave = M.marks.gwave;
        var tMissiles = M.marks.missiles;
        var tNeon = M.marks.neonsynth;
        var tBrain = M.marks.brain;
        var tOutro = M.marks.outro;
        var tLoopWhip = M.marks.loopWhip;

        // ====================================================================
        // 0. PRE-COMP: TRUE 3D TITANIUM SMARTPHONE MOCKUP (760 x 1280 @ 60fps)
        //    Houses live 60 FPS gameplay (Anki Import Modal + Lasers) cleanly inside titanium bezel!
        // ====================================================================
        var phoneComp = proj.items.addComp("COMP_TITANIUM_PHONE_3D", 760, 1280, 1.0, 10.0, FPS);
        phoneComp.bgColor = [0.02, 0.04, 0.09];
        phoneComp.motionBlur = true;

        // Live 60fps gameplay inside exact 666x1184 inner aperture (starts at 5.25s -> Anki modal opens right inside 3D phone!)
        var pgLayer = phoneComp.layers.add(gameplayItem);
        pgLayer.name = "PHONE_INNER_GAMEPLAY";
        pgLayer.audioEnabled = false;
        pgLayer.startTime = -5.25;
        pgLayer.property("Transform").property("Position").setValue([380, 640]);
        pgLayer.property("Transform").property("Scale").setValue([61.8, 61.8]);

        // Sleek Titanium Bezel + Dynamic Island on top (26px corner bevel cleanly frames rounded screen!)
        var bezelLayer = phoneComp.layers.add(phoneBezelItem);
        bezelLayer.name = "PHONE_TITANIUM_BEZEL";
        bezelLayer.property("Transform").property("Position").setValue([380, 640]);

        // ====================================================================
        // MAIN COMPOSITION: LEXORIFT_Viral_V4_YT_Shorts (1080x1920 @ 60fps)
        // ====================================================================
        var comp = proj.items.addComp("LEXORIFT_Viral_V4_YT_Shorts", W, H, 1.0, DUR, FPS);
        comp.bgColor = [0.012, 0.028, 0.070];
        comp.motionBlur = true;
        comp.shutterAngle = 180;

        // Master Audio Track (128 BPM Seamless Tech-Synthwave + Gemini 3.8 EN + Pro UI/Impact SFX)
        var audioLayer = comp.layers.add(audioItem);
        audioLayer.name = "MASTER_AUDIO_V4_YT_128BPM";
        audioLayer.startTime = 0;

        // ====================================================================
        // SCENE 3 & 4 (BASE LAYER): FULL-SCREEN 60 FPS COMBAT + 3D CAMERA RIG + RGB GLITCH!
        //   Active from tFly -> tBrain (combat), plus blurred softly behind Outro (tOutro -> DUR)!
        // ====================================================================
        var camNull = comp.layers.addNull(DUR);
        camNull.name = "COMBAT_3D_CAM_RIG";
        camNull.threeDLayer = true;
        camNull.property("Transform").property("Anchor Point").setValue([50, 50, 0]);
        camNull.property("Transform").property("Position").setValue([W / 2, H / 2, 0]);

        var cScale = camNull.property("Transform").property("Scale");
        var cPos = camNull.property("Transform").property("Position");
        var cYRot = camNull.property("Transform").property("Y Rotation");
        var cXRot = camNull.property("Transform").property("X Rotation");

        // Full-bleed edge-to-edge scale choreography (>= 110% everywhere so 3D tilts never clip!)
        cScale.setValueAtTime(tFly, [144, 144, 100]);
        cScale.setValueAtTime(tFly + 0.28, [113, 113, 100]);
        cScale.setValueAtTime(tGwave, [126, 126, 100]);
        cScale.setValueAtTime(tGwave + 0.36, [112, 112, 100]);
        cScale.setValueAtTime(tMissiles, [126, 126, 100]);
        cScale.setValueAtTime(tMissiles + 0.32, [114, 114, 100]);
        cScale.setValueAtTime(tNeon, [124, 124, 100]);
        cScale.setValueAtTime(tNeon + 0.32, [112, 112, 100]);
        cScale.setValueAtTime(tBrain - 0.16, [138, 138, 100]);
        cScale.setValueAtTime(tOutro, [108, 108, 100]);
        easeAll(cScale, 78, 78);

        // 128 BPM Kick-Synced Micro-Pump during combat!
        cScale.expression =
            "var base = value;\\n" +
            "if (time >= " + (tFly + 0.30).toFixed(3) + " && time < " + (tBrain - 0.16).toFixed(3) + ") {{\\n" +
            "  var ph = (time % " + BPM_BEAT.toFixed(5) + ") / " + BPM_BEAT.toFixed(5) + ";\\n" +
            "  var p = 1.8 * Math.exp(-ph * 7.5);\\n" +
            "  [base[0] + p, base[1] + p, 100];\\n" +
            "}} else {{ base; }}";

        cPos.setValueAtTime(tFly, [W / 2, H / 2 + 85, 0]);
        cPos.setValueAtTime(tGwave + 0.25, [W / 2, H / 2 + 90, 0]);
        cPos.setValueAtTime(tMissiles + 0.25, [W / 2, H / 2 + 80, 0]);
        cPos.setValueAtTime(tNeon + 0.25, [W / 2, H / 2 + 75, 0]);
        cPos.setValueAtTime(tOutro, [W / 2, H / 2, 0]);
        easeAll(cPos, 76, 76);

        cPos.expression =
            "var base = value;\\n" +
            "var amp = 0;\\n" +
            "var d1 = time - " + tFly.toFixed(3) + "; if (d1 >= 0 && d1 < 0.34) amp += 28 * Math.exp(-d1 * 9.5);\\n" +
            "var d2 = time - " + tGwave.toFixed(3) + "; if (d2 >= 0 && d2 < 0.36) amp += 30 * Math.exp(-d2 * 9.0);\\n" +
            "var d3 = time - " + tMissiles.toFixed(3) + "; if (d3 >= 0 && d3 < 0.30) amp += 24 * Math.exp(-d3 * 10.5);\\n" +
            "var d4 = time - " + tNeon.toFixed(3) + "; if (d4 >= 0 && d4 < 0.28) amp += 20 * Math.exp(-d4 * 11.0);\\n" +
            "if (amp > 0.4) {{ var w = wiggle(30, amp); [w[0], w[1], base[2]]; }} else {{ base; }}";

        cYRot.setValueAtTime(tFly, 0);
        cYRot.setValueAtTime(tGwave + 0.25, 3.2);
        cYRot.setValueAtTime(tMissiles + 0.25, -4.2);
        cYRot.setValueAtTime(tNeon + 0.25, 4.2);
        cYRot.setValueAtTime(tBrain - 0.10, 0);
        easeAll(cYRot, 78, 78);

        cXRot.setValueAtTime(tFly, -4.5);
        cXRot.setValueAtTime(tFly + 0.30, 0);
        cXRot.setValueAtTime(tMissiles, -3.0);
        cXRot.setValueAtTime(tMissiles + 0.30, 0);
        easeAll(cXRot, 78, 78);

        // Full-Screen Combat Gameplay (starts cleanly at combat_resume=9.404s right on tFly!)
        var gameLayer = comp.layers.add(gameplayItem);
        gameLayer.name = "SCENE3_4_COMBAT_60FPS";
        gameLayer.threeDLayer = true;
        gameLayer.audioEnabled = false;
        gameLayer.startTime = tFly - 9.404;
        gameLayer.inPoint = tFly;
        gameLayer.outPoint = tBrain + 0.04;
        gameLayer.motionBlur = true;
        gameLayer.parent = camNull;
        gameLayer.property("Transform").property("Position").setValue([50, 50, 0]);
        gameLayer.property("Transform").property("Scale").setValue([104, 104, 100]);

        // RGB Chromatic Aberration Glitch Ghosts for Combat Beats!
        function addCombatRgbGhost(mode, sign, name) {{
            var g = comp.layers.add(gameplayItem);
            g.name = name;
            g.threeDLayer = true;
            g.audioEnabled = false;
            g.startTime = tFly - 9.404;
            g.inPoint = tFly;
            g.outPoint = tBrain;
            g.blendingMode = BlendingMode.ADD;
            g.parent = camNull;
            g.property("Transform").property("Scale").setValue([104, 104, 100]);
            try {{
                var sc = g.property("Effects").addProperty("ADBE Shift Channels");
                if (mode === "RED") {{
                    sc.property("Take Red From").setValue(2);
                    sc.property("Take Green From").setValue(10);
                    sc.property("Take Blue From").setValue(10);
                }} else {{
                    sc.property("Take Red From").setValue(10);
                    sc.property("Take Green From").setValue(3);
                    sc.property("Take Blue From").setValue(4);
                }}
            }} catch (e) {{}}
            g.property("Transform").property("Position").expression =
                "var dx = 0;\\n" +
                "var d1 = time - " + tFly.toFixed(3) + "; if (d1 >= 0 && d1 < 0.30) dx += 34 * Math.exp(-d1 * 11.0);\\n" +
                "var d2 = time - " + tGwave.toFixed(3) + "; if (d2 >= 0 && d2 < 0.28) dx += 30 * Math.exp(-d2 * 11.5);\\n" +
                "var d3 = time - " + tMissiles.toFixed(3) + "; if (d3 >= 0 && d3 < 0.26) dx += 26 * Math.exp(-d3 * 12.0);\\n" +
                "var d4 = time - " + tNeon.toFixed(3) + "; if (d4 >= 0 && d4 < 0.26) dx += 24 * Math.exp(-d4 * 12.0);\\n" +
                "[50 + (" + sign + ") * dx, 50, 0];";
            g.property("Transform").property("Opacity").expression =
                "var op = 0;\\n" +
                "var d1 = time - " + tFly.toFixed(3) + "; if (d1 >= 0 && d1 < 0.30) op = Math.max(op, 85 * Math.exp(-d1 * 10.0));\\n" +
                "var d2 = time - " + tGwave.toFixed(3) + "; if (d2 >= 0 && d2 < 0.28) op = Math.max(op, 80 * Math.exp(-d2 * 10.5));\\n" +
                "var d3 = time - " + tMissiles.toFixed(3) + "; if (d3 >= 0 && d3 < 0.26) op = Math.max(op, 72 * Math.exp(-d3 * 11.5));\\n" +
                "var d4 = time - " + tNeon.toFixed(3) + "; if (d4 >= 0 && d4 < 0.26) op = Math.max(op, 70 * Math.exp(-d4 * 11.5));\\n" +
                "op;";
        }}
        addCombatRgbGhost("RED", 1, "VFX_COMBAT_RGB_RED");
        addCombatRgbGhost("CYAN", -1, "VFX_COMBAT_RGB_CYAN");

        // Staggered DER / DIE / DAS Color Pills popping cleanly in the open dark zone below falling words!
        function addArticlePill(assetItem, name, xPos, tIn, tOut) {{
            var pl = comp.layers.add(assetItem);
            pl.name = name;
            pl.inPoint = tIn;
            pl.outPoint = tOut;
            pl.motionBlur = true;
            pl.property("Transform").property("Position").setValue([xPos, 575]);
            pl.property("Transform").property("Scale").expression = springScaleExpr(94);
        }}
        addArticlePill(pillDerItem, "BADGE_DER_BLUE", 215, tFly + 0.30, tMissiles - 0.10);
        addArticlePill(pillDieItem, "BADGE_DIE_PINK", 540, tFly + 0.48, tMissiles - 0.10);
        addArticlePill(pillDasItem, "BADGE_DAS_GREEN", 865, tFly + 0.66, tMissiles - 0.10);

        // Weapons HUD Chip cleanly positioned in open dark space below falling words during Scene 4!
        var wepChip = comp.layers.add(chipWeaponsItem);
        wepChip.name = "HUD_6_WEAPONS_CHIP";
        wepChip.inPoint = tMissiles - 0.05;
        wepChip.outPoint = tBrain - 0.05;
        wepChip.motionBlur = true;
        wepChip.property("Transform").property("Position").setValue([W / 2, 520]);
        wepChip.property("Transform").property("Scale").expression = springScaleExpr(100);

        // ====================================================================
        // SCENE 2 (tPhone -> tFly): TRUE 3D FLOATING TITANIUM PHONE VAULT!
        // ====================================================================
        // Keep Cyber Vault Grid strictly 2D so the 3D rotating Titanium Phone NEVER Z-intersects it!
        var gridBg = comp.layers.add(gridBgItem);
        gridBg.name = "SCENE2_CYBER_VAULT_BG";
        gridBg.inPoint = tPhone;
        gridBg.outPoint = tFly + 0.05;
        var gbgS = gridBg.property("Transform").property("Scale");
        gbgS.setValueAtTime(tPhone, [106, 106]);
        gbgS.setValueAtTime(tFly, [128, 128]);
        easeAll(gbgS, 75, 75);

        // Floating 3D Titanium Smartphone (tilts dramatically in 3D -> flattens -> FLIES INTO SCREEN!)
        var phone3D = comp.layers.add(phoneComp);
        phone3D.name = "SCENE2_TITANIUM_PHONE_3D";
        phone3D.threeDLayer = true;
        phone3D.startTime = tPhone;
        phone3D.inPoint = tPhone;
        phone3D.outPoint = tFly + 0.06;
        phone3D.motionBlur = true;

        var pPos = phone3D.property("Transform").property("Position");
        pPos.setValueAtTime(tPhone, [W / 2 + 260, H / 2 + 240, 260]);
        pPos.setValueAtTime(tPhone + 0.42, [W / 2 + 16, H / 2 + 85, 0]);
        pPos.setValueAtTime(tFly - 0.34, [W / 2, H / 2 + 75, 0]);
        pPos.setValueAtTime(tFly + 0.04, [W / 2, H / 2, -520]);
        easeAll(pPos, 82, 82);

        // Subtle organic 3D levitation float while presenting!
        pPos.expression =
            "var base = value;\\n" +
            "if (time > " + (tPhone + 0.42).toFixed(3) + " && time < " + (tFly - 0.36).toFixed(3) + ") {{\\n" +
            "  [base[0], base[1] + Math.sin((time - " + tPhone.toFixed(3) + ") * 3.8) * 14, base[2]];\\n" +
            "}} else {{ base; }}";

        var pScale = phone3D.property("Transform").property("Scale");
        pScale.setValueAtTime(tPhone, [48, 48, 100]);
        pScale.setValueAtTime(tPhone + 0.42, [77, 77, 100]);
        pScale.setValueAtTime(tFly - 0.34, [80, 80, 100]);
        pScale.setValueAtTime(tFly + 0.04, [175, 175, 100]);
        easeAll(pScale, 84, 84);

        var pYRot = phone3D.property("Transform").property("Y Rotation");
        pYRot.setValueAtTime(tPhone, -38);
        pYRot.setValueAtTime(tPhone + 0.48, -16);
        pYRot.setValueAtTime(tFly - 0.50, 12);
        pYRot.setValueAtTime(tFly - 0.06, 0);
        easeAll(pYRot, 80, 80);

        var pXRot = phone3D.property("Transform").property("X Rotation");
        pXRot.setValueAtTime(tPhone, 16);
        pXRot.setValueAtTime(tPhone + 0.48, 7);
        pXRot.setValueAtTime(tFly - 0.12, 0);
        easeAll(pXRot, 80, 80);

        // Specular Glass Glare sweeping across the tilted 3D phone screen + soft studio shadow!
        try {{
            var phDrop = phone3D.property("Effects").addProperty("ADBE Drop Shadow");
            phDrop.property("Opacity").setValue(215);
            phDrop.property("Distance").setValue(42);
            phDrop.property("Softness").setValue(85);
            var phSweep = phone3D.property("Effects").addProperty("CC Light Sweep");
            phSweep.property("Direction").setValue(26);
            phSweep.property("Width").setValue(130);
            phSweep.property("Sweep Intensity").setValue(52);
            phSweep.property("Edge Intensity").setValue(18);
            phSweep.property("Light Color").setValue([0.75, 0.96, 1.0]);
            var phSwC = phSweep.property("Center");
            phSwC.setValueAtTime(tPhone + 0.35, [-220, 640]);
            phSwC.setValueAtTime(tFly - 0.45, [980, 640]);
            easeAll(phSwC, 65, 65);
        }} catch (e) {{}}

        // Floating Jitter Bento Card + Nano Banana 3 3D Obsidian Energy Cube above the 3D Phone!
        var bentoAnki = comp.layers.add(bentoAnkiItem);
        bentoAnki.name = "SCENE2_BENTO_ANKI_DROP";
        bentoAnki.inPoint = tPhone + 0.25;
        bentoAnki.outPoint = tFly - 0.12;
        bentoAnki.motionBlur = true;
        bentoAnki.property("Transform").property("Position").setValue([695, 325]);
        bentoAnki.property("Transform").property("Scale").expression = springScaleExpr(94);

        var cubeLayer = comp.layers.add(nanoCubeItem);
        cubeLayer.name = "SCENE2_NANO3_ENERGY_CUBE";
        cubeLayer.inPoint = tPhone + 0.22;
        cubeLayer.outPoint = tFly - 0.12;
        cubeLayer.blendingMode = BlendingMode.SCREEN;
        cubeLayer.motionBlur = true;
        cubeLayer.property("Transform").property("Position").expression =
            "[200, 325 + Math.sin((time - inPoint) * 4.5) * 12];";
        cubeLayer.property("Transform").property("Scale").expression = springScaleExpr(52);
        cubeLayer.property("Transform").property("Rotation").expression = "Math.sin((time - inPoint) * 3.0) * 6.0;";

        // ====================================================================
        // SCENE 1 (0.00s -> tPhone): NANO BANANA 3 3D HERO STARFIGHTER SHATTER!
        // ====================================================================
        var heroLayer = comp.layers.add(nanoHeroItem);
        heroLayer.name = "SCENE1_NANO3_STARFIGHTER_HERO";
        heroLayer.threeDLayer = true;
        heroLayer.inPoint = 0;
        heroLayer.outPoint = tPhone + 0.06;
        heroLayer.motionBlur = true;

        var hScale = heroLayer.property("Transform").property("Scale");
        hScale.setValueAtTime(0.0, [118, 118, 100]);
        hScale.setValueAtTime(0.28, [108, 108, 100]);
        hScale.setValueAtTime(tPhone - 0.22, [118, 118, 100]);
        hScale.setValueAtTime(tPhone + 0.05, [170, 170, 100]);
        easeAll(hScale, 82, 82);

        var hPos = heroLayer.property("Transform").property("Position");
        hPos.setValueAtTime(0.0, [W / 2, H / 2, 0]);
        hPos.setValueAtTime(tPhone - 0.22, [W / 2 - 14, H / 2 - 22, 0]);
        easeAll(hPos, 75, 75);
        hPos.expression =
            "var base = value;\\n" +
            "if (time < 0.36) {{ var w = wiggle(30, 26 * Math.exp(-time * 9.0)); [w[0], w[1], base[2]]; }} else {{ base; }}";

        var hYRot = heroLayer.property("Transform").property("Y Rotation");
        hYRot.setValueAtTime(0.0, 4.0);
        hYRot.setValueAtTime(tPhone - 0.20, -4.0);
        easeAll(hYRot, 75, 75);

        // Volumetric CC Light Rays bursting from behind the starfighter's cyan plasma thrusters!
        try {{
            var lr1 = heroLayer.property("Effects").addProperty("CC Light Rays");
            lr1.property("Center").setValue([490, 920]);
            lr1.property("Radius").setValue(180);
            lr1.property("Color from Source").setValue(0);
            lr1.property("Color").setValue([0.28, 0.92, 1.0]);
            var lrInt1 = lr1.property("Intensity");
            lrInt1.setValueAtTime(0.0, 130);
            lrInt1.setValueAtTime(0.35, 55);
            lrInt1.setValueAtTime(tPhone - 0.15, 72);
            lrInt1.setValueAtTime(tPhone + 0.02, 160);
            easeAll(lrInt1, 78, 78);
        }} catch (e) {{}}

        // Sleek Top Hook Chip ("ANKI BURNOUT? SOLVED.")
        var hookChip = comp.layers.add(chipHookItem);
        hookChip.name = "SCENE1_HOOK_STATUS_CHIP";
        hookChip.inPoint = 0.08;
        hookChip.outPoint = tPhone - 0.08;
        hookChip.motionBlur = true;
        hookChip.property("Transform").property("Position").setValue([W / 2, 225]);
        hookChip.property("Transform").property("Scale").expression = springScaleExpr(100);

        // ====================================================================
        // SCENE 5 (tBrain -> tOutro): NANO BANANA 3 3D HOLOGRAPHIC BRAIN + APPLE BENTO CARDS!
        // ====================================================================
        var brainLayer = comp.layers.add(nanoBrainItem);
        brainLayer.name = "SCENE5_NANO3_HOLO_BRAIN";
        brainLayer.threeDLayer = true;
        brainLayer.inPoint = tBrain;
        brainLayer.outPoint = tOutro + 0.16;
        brainLayer.motionBlur = true;

        var brScale = brainLayer.property("Transform").property("Scale");
        brScale.setValueAtTime(tBrain, [132, 132, 100]);
        brScale.setValueAtTime(tBrain + 0.30, [106, 106, 100]);
        brScale.setValueAtTime(tOutro - 0.18, [118, 118, 100]);
        brScale.setValueAtTime(tOutro + 0.14, [142, 142, 100]);
        easeAll(brScale, 80, 80);

        // Volumetric Emerald-Cyan Light Rays radiating from the holographic FSRS-5 Brain!
        try {{
            var lr2 = brainLayer.property("Effects").addProperty("CC Light Rays");
            lr2.property("Center").setValue([540, 960]);
            lr2.property("Radius").setValue(210);
            lr2.property("Color from Source").setValue(0);
            lr2.property("Color").setValue([0.20, 0.95, 0.72]);
            lr2.property("Intensity").expression = "58 + Math.sin((time - inPoint) * 5.2) * 24;";
        }} catch (e) {{}}

        // 3 Rhythmic Apple/Linear Glassmorphic Bento Stat Cards popping around the 3D Brain!
        var bFsrs = comp.layers.add(bentoFsrsItem);
        bFsrs.name = "SCENE5_BENTO_FSRS5";
        bFsrs.inPoint = tBrain + 0.30;
        bFsrs.outPoint = tOutro - 0.08;
        bFsrs.motionBlur = true;
        bFsrs.property("Transform").property("Position").setValue([285, 345]);
        bFsrs.property("Transform").property("Scale").expression = springScaleExpr(96);

        var bSync = comp.layers.add(bentoSyncItem);
        bSync.name = "SCENE5_BENTO_1CLICK_SYNC";
        bSync.inPoint = tBrain + 1.55;
        bSync.outPoint = tOutro - 0.08;
        bSync.motionBlur = true;
        bSync.property("Transform").property("Position").setValue([795, 345]);
        bSync.property("Transform").property("Scale").expression = springScaleExpr(96);

        var bFree = comp.layers.add(bentoFreeItem);
        bFree.name = "SCENE5_BENTO_FREE_FOREVER";
        bFree.inPoint = tBrain + 2.75;
        bFree.outPoint = tOutro - 0.08;
        bFree.motionBlur = true;
        bFree.property("Transform").property("Position").setValue([W / 2, 1615]);
        bFree.property("Transform").property("Scale").expression = springScaleExpr(96);
        try {{
            var bfSw = bFree.property("Effects").addProperty("CC Light Sweep");
            bfSw.property("Direction").setValue(28);
            bfSw.property("Width").setValue(90);
            bfSw.property("Sweep Intensity").setValue(75);
            bfSw.property("Light Color").setValue([1.0, 0.95, 0.65]);
            bfSw.property("Center").expression = "var u = (time - inPoint) % 1.25; [linear(u, 0, 0.65, -200, 1080), 103];";
        }} catch (e) {{}}

        // ====================================================================
        // SCENE 6 (tOutro -> DUR): HOLOGRAPHIC LEXORIFT.COM OUTRO + SEAMLESS LOOP BRIDGE!
        // ====================================================================
        // Blurred Mission Complete background behind Outro
        var outroBg = comp.layers.add(gameplayItem);
        outroBg.name = "SCENE6_OUTRO_BG_VICTORY";
        outroBg.audioEnabled = false;
        outroBg.startTime = tOutro - 22.0;
        outroBg.inPoint = tOutro - 0.14;
        outroBg.outPoint = DUR;
        outroBg.property("Transform").property("Scale").setValue([108, 108]);
        try {{
            var obBlur = outroBg.property("Effects").addProperty("ADBE Gaussian Blur 2");
            obBlur.property("Blurriness").setValue(38);
        }} catch (e) {{}}

        var outroVeil = comp.layers.addSolid([0.015, 0.04, 0.10], "SCENE6_COSMIC_VEIL", W, H, 1.0, DUR - tOutro + 0.25);
        outroVeil.startTime = tOutro - 0.14;
        var ovOp = outroVeil.property("Transform").property("Opacity");
        ovOp.setValueAtTime(tOutro - 0.14, 0);
        ovOp.setValueAtTime(tOutro + 0.18, 84);
        easeAll(ovOp, 75, 75);

        // Rotating Neon Holographic Portal Ring behind Emblem
        var portalRing = comp.layers.addShape();
        portalRing.name = "SCENE6_PORTAL_RING";
        portalRing.inPoint = tOutro;
        portalRing.outPoint = DUR;
        portalRing.blendingMode = BlendingMode.ADD;
        var prGrp = portalRing.property("Contents").addProperty("ADBE Vector Group");
        var prEll = prGrp.property("Contents").addProperty("ADBE Vector Shape - Ellipse");
        prEll.property("Size").setValue([415, 415]);
        var prStr = prGrp.property("Contents").addProperty("ADBE Vector Graphic - Stroke");
        prStr.property("Color").setValue([0.22, 0.90, 1.0]);
        prStr.property("Stroke Width").setValue(10);
        try {{
            var dashes = prStr.property("Dashes");
            dashes.addProperty("ADBE Vector Stroke Dash 1").setValue(42);
            dashes.addProperty("ADBE Vector Stroke Gap 1").setValue(22);
        }} catch (e) {{}}
        portalRing.property("Transform").property("Position").setValue([W / 2, 515]);
        portalRing.property("Transform").property("Rotation").expression = "(time - inPoint) * 48;";
        portalRing.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = (t < 0.16) ? easeOut(t, 0, 0.16, 20, 102) : 102 + Math.sin(t * 5.2) * 3.0;\\n" +
            "if (time > " + tLoopWhip.toFixed(3) + ") s = linear(time, " + tLoopWhip.toFixed(3) + ", " + DUR.toFixed(3) + ", s, 210);\\n" +
            "[s, s];";
        addRealGlow(portalRing, 35, 36, 1.55);

        // LEXORIFT Brand Emblem
        var embLayer = comp.layers.add(emblemItem);
        embLayer.name = "SCENE6_LEXORIFT_EMBLEM";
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
            "if (time > " + tLoopWhip.toFixed(3) + ") s = linear(time, " + tLoopWhip.toFixed(3) + ", " + DUR.toFixed(3) + ", s, 185);\\n" +
            "[s, s];";

        // Giant Glowing Emerald LEXORIFT.COM Pill + CC Light Sweep + 128 BPM Pulse!
        var pillShape = comp.layers.addShape();
        pillShape.name = "SCENE6_DOMAIN_PILL";
        pillShape.inPoint = tOutro + 0.05;
        pillShape.outPoint = DUR;
        pillShape.motionBlur = true;
        var grp = pillShape.property("Contents").addProperty("ADBE Vector Group");
        var rectP = grp.property("Contents").addProperty("ADBE Vector Shape - Rect");
        rectP.property("Size").setValue([810, 152]);
        rectP.property("Roundness").setValue(76);
        var fillP = grp.property("Contents").addProperty("ADBE Vector Graphic - Fill");
        fillP.property("Color").setValue([0.063, 0.76, 0.54]);
        var strokeP = grp.property("Contents").addProperty("ADBE Vector Graphic - Stroke");
        strokeP.property("Color").setValue([0.72, 0.99, 0.90]);
        strokeP.property("Stroke Width").setValue(6);
        pillShape.property("Transform").property("Position").setValue([W / 2, 845]);
        pillShape.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = 100;\\n" +
            "if (t < 0.12) s = linear(t, 0, 0.12, 20, 112);\\n" +
            "else if (t < 0.24) s = easeOut(t, 0.12, 0.24, 112, 100);\\n" +
            "else {{ var ph = (time % " + BPM_BEAT.toFixed(5) + ") / " + BPM_BEAT.toFixed(5) + "; s = 100 + 4.8 * Math.exp(-ph * 6.5); }}\\n" +
            "if (time > " + tLoopWhip.toFixed(3) + ") s = linear(time, " + tLoopWhip.toFixed(3) + ", " + DUR.toFixed(3) + ", s, 170);\\n" +
            "[s, s];";
        addRealGlow(pillShape, 50, 42, 1.15);
        try {{
            var pSweep = pillShape.property("Effects").addProperty("CC Light Sweep");
            pSweep.property("Direction").setValue(28);
            pSweep.property("Width").setValue(90);
            pSweep.property("Sweep Intensity").setValue(80);
            pSweep.property("Edge Intensity").setValue(24);
            pSweep.property("Light Color").setValue([0.88, 1.0, 0.96]);
            pSweep.property("Center").expression = "var t = (time - inPoint) % 1.25; [linear(t, 0, 0.68, -480, 480), 0];";
        }} catch (e) {{}}

        // Unparented Giant LEXORIFT.COM Text synced to exact same 128 BPM Pulse!
        var domTxt = comp.layers.addText("LEXORIFT.COM");
        domTxt.name = "SCENE6_DOMAIN_TEXT";
        domTxt.inPoint = tOutro + 0.05;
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
        domTxt.property("Transform").property("Anchor Point").setValue([dRect.left + dRect.width / 2, dRect.top + dRect.height / 2]);
        domTxt.property("Transform").property("Position").setValue([W / 2, 845]);
        domTxt.property("Transform").property("Scale").expression =
            "var t = time - inPoint;\\n" +
            "var s = 100;\\n" +
            "if (t < 0.12) s = linear(t, 0, 0.12, 20, 112);\\n" +
            "else if (t < 0.24) s = easeOut(t, 0.12, 0.24, 112, 100);\\n" +
            "else {{ var ph = (time % " + BPM_BEAT.toFixed(5) + ") / " + BPM_BEAT.toFixed(5) + "; s = 100 + 4.8 * Math.exp(-ph * 6.5); }}\\n" +
            "if (time > " + tLoopWhip.toFixed(3) + ") s = linear(time, " + tLoopWhip.toFixed(3) + ", " + DUR.toFixed(3) + ", s, 170);\\n" +
            "[s, s];";

        var subTxt = comp.layers.addText("FREE IN BROWSER  ·  NO SIGNUP\\nANKI (.APKG)  +  FSRS-5  +  8 LANGUAGES");
        subTxt.name = "SCENE6_SUB_SPECS";
        subTxt.inPoint = tOutro + 0.15;
        subTxt.outPoint = DUR;
        var std = subTxt.property("Source Text").value;
        std.resetCharStyle();
        std.fontSize = 38;
        std.fillColor = [0.95, 0.98, 1.0];
        std.applyFill = true;
        std.applyStroke = true;
        std.strokeColor = [0.02, 0.05, 0.12];
        std.strokeWidth = 7;
        std.strokeOverFill = false;
        std.justification = ParagraphJustification.CENTER_JUSTIFY;
        try {{ std.font = "SegoeUI-Bold"; }} catch (e) {{}}
        subTxt.property("Source Text").setValue(std);
        var sRect = subTxt.sourceRectAtTime(tOutro + 0.22, false);
        subTxt.property("Transform").property("Anchor Point").setValue([sRect.left + sRect.width / 2, sRect.top + sRect.height / 2]);
        subTxt.property("Transform").property("Position").setValue([W / 2, 1025]);

        var pinTxt = comp.layers.addText("LINK IN CHANNEL BIO\\n& PINNED COMMENT!");
        pinTxt.name = "SCENE6_CTA_BIO";
        pinTxt.inPoint = tOutro + 0.24;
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
        try {{ ptd.font = "SegoeUIBlack"; }} catch (e) {{
            try {{ ptd.font = "SegoeUI-Bold"; }} catch (e2) {{}}
        }}
        pinTxt.property("Source Text").setValue(ptd);
        var pRect = pinTxt.sourceRectAtTime(tOutro + 0.30, false);
        pinTxt.property("Transform").property("Anchor Point").setValue([pRect.left + pRect.width / 2, pRect.top + pRect.height / 2]);
        pinTxt.property("Transform").property("Position").setValue([W / 2, 1225]);
        pinTxt.property("Transform").property("Scale").expression = springScaleExpr(100);
        addRealGlow(pinTxt, 65, 22, 0.72);

        var arrLayer = comp.layers.add(arrowItem);
        arrLayer.name = "SCENE6_BOUNCING_ARROW";
        arrLayer.inPoint = tOutro + 0.28;
        arrLayer.outPoint = DUR;
        arrLayer.motionBlur = true;
        arrLayer.property("Transform").property("Scale").setValue([56, 56]);
        arrLayer.property("Transform").property("Rotation").setValue(16);
        arrLayer.property("Transform").property("Position").expression =
            "var bounce = Math.sin((time - inPoint) * 11.5) * 24;\\n" +
            "[810 + bounce, 1410 + bounce * 0.22];";
        addRealGlow(arrLayer, 45, 24, 0.9);

        // SEAMLESS LOOP MATCH-CUT PRE-FLASH: Hero Starfighter fades cleanly in during final 0.20s
        // so Frame N -> Frame 0.00s is an invisible, hypnotic seamless loop!
        var loopHeroBridge = comp.layers.add(nanoHeroItem);
        loopHeroBridge.name = "SEAMLESS_LOOP_HERO_BRIDGE";
        loopHeroBridge.inPoint = DUR - 0.22;
        loopHeroBridge.outPoint = DUR;
        var lhOp = loopHeroBridge.property("Transform").property("Opacity");
        lhOp.setValueAtTime(DUR - 0.22, 0);
        lhOp.setValueAtTime(DUR, 100);
        var lhSc = loopHeroBridge.property("Transform").property("Scale");
        lhSc.setValueAtTime(DUR - 0.22, [145, 145]);
        lhSc.setValueAtTime(DUR, [118, 118]);
        easeAll(lhSc, 80, 80);

        // ====================================================================
        // GLOBAL VFX: SHOCKWAVE RINGS + COSMIC STAR PARTICLES + VELOCITY ADJUSTMENT LAYER!
        // ====================================================================
        function addShockwaveRing(tHit, rgbColor, yCenter, name) {{
            var ring = comp.layers.addShape();
            ring.name = name;
            ring.inPoint = tHit;
            ring.outPoint = Math.min(DUR, tHit + 0.55);
            ring.blendingMode = BlendingMode.ADD;
            ring.motionBlur = true;
            ring.property("Transform").property("Position").setValue([W / 2, yCenter]);
            var rGrp = ring.property("Contents").addProperty("ADBE Vector Group");
            var rEll = rGrp.property("Contents").addProperty("ADBE Vector Shape - Ellipse");
            rEll.property("Size").setValue([520, 520]);
            var rStr = rGrp.property("Contents").addProperty("ADBE Vector Graphic - Stroke");
            rStr.property("Color").setValue(rgbColor);
            var sw = rStr.property("Stroke Width");
            sw.setValueAtTime(tHit, 46);
            sw.setValueAtTime(tHit + 0.44, 2);
            easeAll(sw, 78, 78);
            var rs = ring.property("Transform").property("Scale");
            rs.setValueAtTime(tHit, [14, 14]);
            rs.setValueAtTime(tHit + 0.46, [295, 295]);
            easeAll(rs, 84, 84);
            var ro = ring.property("Transform").property("Opacity");
            ro.setValueAtTime(tHit, 95);
            ro.setValueAtTime(tHit + 0.14, 85);
            ro.setValueAtTime(tHit + 0.46, 0);
            easeAll(ro, 75, 75);
            addRealGlow(ring, 40, 46, 1.6);
        }}
        addShockwaveRing(0.0, [0.22, 0.92, 1.0], 920, "VFX_RING_HERO_LOOP0");
        addShockwaveRing(tFly, [0.22, 0.92, 1.0], 940, "VFX_RING_FLYTHROUGH");
        addShockwaveRing(tGwave, [0.16, 0.95, 0.72], 960, "VFX_RING_GWAVE");
        addShockwaveRing(tMissiles, [1.0, 0.58, 0.16], 760, "VFX_RING_MISSILES");
        addShockwaveRing(tNeon, [0.95, 0.36, 0.98], 820, "VFX_RING_NEONSYNTH");
        addShockwaveRing(tBrain, [0.22, 0.96, 0.76], 960, "VFX_RING_BRAIN_VAULT");

        // 3D Depth Cosmic Particles (CC Star Burst) across entire Short!
        var starSolid = comp.layers.addSolid([0.40, 0.90, 1.0], "VFX_COSMIC_STARBURST", W, H, 1.0, DUR);
        starSolid.blendingMode = BlendingMode.ADD;
        starSolid.property("Transform").property("Opacity").setValue(24);
        try {{
            var sb = starSolid.property("Effects").addProperty("CC Star Burst");
            sb.property("Scatter").setValue(270);
            sb.property("Size").setValue(44);
            sb.property("Grid Spacing").setValue(14);
            sb.property("Speed").setValue(0.42);
        }} catch (e) {{}}

        // Master Velocity Adjustment Layer (Optics Lens Warp + CC Radial Fast Blur + Exposure Flash!)
        var vfxAdj = comp.layers.addSolid([1, 1, 1], "VFX_MASTER_VELOCITY_ADJ", W, H, 1.0, DUR);
        vfxAdj.adjustmentLayer = true;

        try {{
            var opt = vfxAdj.property("Effects").addProperty("ADBE Optics Compensation");
            opt.property("Reverse Lens Distortion").setValue(1);
            var fov = opt.property("Field Of View (FOV)");
            fov.setValueAtTime(0.0, 52);
            fov.setValueAtTime(0.24, 0);
            fov.setValueAtTime(tPhone - 0.12, 0);
            fov.setValueAtTime(tPhone, 54);
            fov.setValueAtTime(tPhone + 0.24, 0);
            fov.setValueAtTime(tFly - 0.14, 0);
            fov.setValueAtTime(tFly, 64);
            fov.setValueAtTime(tFly + 0.28, 0);
            fov.setValueAtTime(tGwave - 0.08, 0);
            fov.setValueAtTime(tGwave, 36);
            fov.setValueAtTime(tGwave + 0.24, 0);
            fov.setValueAtTime(tBrain - 0.12, 0);
            fov.setValueAtTime(tBrain, 58);
            fov.setValueAtTime(tBrain + 0.26, 0);
            fov.setValueAtTime(tLoopWhip, 0);
            fov.setValueAtTime(DUR, 52);
            easeAll(fov, 82, 82);
        }} catch (e) {{}}

        try {{
            var rfb = vfxAdj.property("Effects").addProperty("CC Radial Fast Blur");
            rfb.property("Center").setValue([W / 2, H / 2]);
            var rAmt = rfb.property("Amount");
            rAmt.setValueAtTime(0.0, 44);
            rAmt.setValueAtTime(0.22, 0);
            rAmt.setValueAtTime(tPhone - 0.10, 0);
            rAmt.setValueAtTime(tPhone, 46);
            rAmt.setValueAtTime(tPhone + 0.22, 0);
            rAmt.setValueAtTime(tFly - 0.12, 0);
            rAmt.setValueAtTime(tFly, 58);
            rAmt.setValueAtTime(tFly + 0.24, 0);
            rAmt.setValueAtTime(tBrain - 0.10, 0);
            rAmt.setValueAtTime(tBrain, 52);
            rAmt.setValueAtTime(tBrain + 0.24, 0);
            rAmt.setValueAtTime(tLoopWhip, 0);
            rAmt.setValueAtTime(DUR, 44);
            easeAll(rAmt, 82, 82);
        }} catch (e) {{}}

        try {{
            var exp = vfxAdj.property("Effects").addProperty("ADBE Exposure2");
            var exV = exp.property("Exposure");
            exV.setValueAtTime(0.0, 1.15);
            exV.setValueAtTime(0.22, 0);
            exV.setValueAtTime(tPhone - 0.06, 0);
            exV.setValueAtTime(tPhone, 0.95);
            exV.setValueAtTime(tPhone + 0.20, 0);
            exV.setValueAtTime(tFly - 0.06, 0);
            exV.setValueAtTime(tFly, 1.25);
            exV.setValueAtTime(tFly + 0.22, 0);
            exV.setValueAtTime(tGwave - 0.04, 0);
            exV.setValueAtTime(tGwave, 0.78);
            exV.setValueAtTime(tGwave + 0.18, 0);
            exV.setValueAtTime(tBrain - 0.06, 0);
            exV.setValueAtTime(tBrain, 1.15);
            exV.setValueAtTime(tBrain + 0.22, 0);
            exV.setValueAtTime(DUR - 0.14, 0);
            exV.setValueAtTime(DUR, 1.15);
            easeAll(exV, 80, 80);
        }} catch (e) {{}}

        // Glowing Neon Top Retention Progress Bar
        var barLayer = comp.layers.addSolid([0.12, 0.88, 0.96], "RETENTION_PROGRESS_BAR", W, 13, 1.0, DUR);
        barLayer.property("Transform").property("Anchor Point").setValue([0, 0]);
        barLayer.property("Transform").property("Position").setValue([0, 0]);
        var barS = barLayer.property("Transform").property("Scale");
        barS.setValueAtTime(0, [0, 100]);
        barS.setValueAtTime(DUR, [100, 100]);
        addRealGlow(barLayer, 35, 28, 1.6);

        // ====================================================================
        // 1-2 WORD ACTIVE-WORD KINETIC KARAOKE SUBTITLES (Damped Spring + Glass Pill + Glow!)
        // ====================================================================
        function addKaraokeCaption(chunk, idx) {{
            var st = chunk.start;
            var en = chunk.end;
            if (en <= st + 0.05) return;

            var txtLayer = comp.layers.addText(chunk.text);
            txtLayer.name = "CAP_V4_" + idx;
            txtLayer.inPoint = st;
            txtLayer.outPoint = en;
            txtLayer.motionBlur = true;

            var textProp = txtLayer.property("Source Text");
            var td = textProp.value;
            td.resetCharStyle();
            td.fontSize = chunk.size || 82;
            td.fillColor = chunk.color || [1, 1, 1];
            td.applyFill = true;
            td.applyStroke = true;
            td.strokeColor = [0.015, 0.035, 0.095];
            td.strokeWidth = 17;
            td.strokeOverFill = false;
            td.justification = ParagraphJustification.CENTER_JUSTIFY;
            try {{ td.font = "SegoeUIBlack"; }} catch (e0) {{
                try {{ td.font = "SegoeUI-Bold"; }} catch (e1) {{
                    try {{ td.font = "Arial-BoldMT"; }} catch (e2) {{}}
                }}
            }}
            td.text = chunk.text;
            textProp.setValue(td);

            var rect = txtLayer.sourceRectAtTime(st + 0.04, false);
            txtLayer.property("Transform").property("Anchor Point").setValue([
                rect.left + rect.width / 2,
                rect.top + rect.height / 2
            ]);
            txtLayer.property("Transform").property("Position").setValue([W / 2, chunk.y || 1320]);

            // Sleek dark glassmorphic backing pill
            var pillW = Math.min(990, Math.max(360, rect.width + 88));
            var pillH = Math.max(98, rect.height + 40);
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
            bgPill.property("Transform").property("Position").setValue([W / 2, chunk.y || 1320]);
            bgPill.property("Transform").property("Opacity").setValue(76);
            bgPill.property("Transform").property("Scale").expression = springScaleExpr(100);

            txtLayer.property("Transform").property("Scale").expression = springScaleExpr(100);
            var tiltSign = (idx % 2 === 0) ? 1 : -1;
            txtLayer.property("Transform").property("Rotation").expression =
                "var t = time - inPoint; if (t < 0.15) easeOut(t, 0, 0.15, " + (tiltSign * 3.0) + ", 0); else 0;";

            try {{
                var ds = txtLayer.property("Effects").addProperty("ADBE Drop Shadow");
                ds.property("Opacity").setValue(240);
                ds.property("Distance").setValue(10);
                ds.property("Softness").setValue(18);
            }} catch (e) {{}}
            if (chunk.glow) {{
                addRealGlow(txtLayer, 62, 26, 0.88);
            }}
        }}

        for (var ci = 0; ci < M.captions.length; ci++) {{
            addKaraokeCaption(M.captions[ci], ci + 1);
        }}

        // Queue Composition & Save Editable .AEP!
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
    print(f"  [AE JSX V4 YT] Wrote After Effects 2024 script: {jsx_path}")


def main() -> None:
    AE_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    GFX_DIR.mkdir(parents=True, exist_ok=True)

    for req_file in (CLEAN_GAMEPLAY, NANO_HERO_SRC, NANO_BRAIN_SRC, NANO_CUBE_SRC):
        if not req_file.is_file():
            raise FileNotFoundError(f"Required asset missing: {req_file}")

    # 1. Polish all 6 verified Gemini 3.8 EN studio narration lines (with rapid 1-2 word karaoke chunks!)
    script_lines = [
        {
            "id": "01_hook",
            "text": "I replaced boring Anki flashcards with a sixty FPS space shooter!",
            "speed": 1.24,
            "tight_end": False,
            "chunks": [
                {"text": "I REPLACED", "color": [1.0, 1.0, 1.0], "y": 1390, "size": 84},
                {"text": "BORING ANKI", "color": [1.0, 0.30, 0.30], "y": 1390, "size": 88, "glow": True},
                {"text": "FLASHCARDS", "color": [1.0, 1.0, 1.0], "y": 1390, "size": 82},
                {"text": "WITH A 60 FPS", "color": [0.22, 0.94, 1.0], "y": 1390, "size": 84, "glow": True},
                {"text": "SPACE SHOOTER!", "color": [0.22, 0.96, 0.68], "y": 1390, "size": 82, "glow": True},
            ],
        },
        {
            "id": "02_phone3d",
            "text": "Drop any Anki deck straight into your browser, or play forty built-in courses.",
            "speed": 1.24,
            "tight_end": False,
            "chunks": [
                {"text": "DROP ANY", "color": [1.0, 1.0, 1.0], "y": 1595, "size": 78},
                {"text": "ANKI .APKG", "color": [0.99, 0.85, 0.18], "y": 1595, "size": 84, "glow": True},
                {"text": "IN BROWSER", "color": [1.0, 1.0, 1.0], "y": 1595, "size": 78},
                {"text": "OR 40 BUILT-IN", "color": [0.25, 0.94, 1.0], "y": 1595, "size": 76, "glow": True},
                {"text": "A1–B2 COURSES!", "color": [0.22, 0.96, 0.68], "y": 1595, "size": 78, "glow": True},
            ],
        },
        {
            "id": "03_articles",
            "text": "Every German article glows by color, with real studio pronunciation.",
            "speed": 1.20,
            "tight_end": False,
            "chunks": [
                {"text": "EVERY ARTICLE", "color": [1.0, 1.0, 1.0], "y": 1150, "size": 76},
                {"text": "GLOWS BY COLOR", "color": [0.98, 0.45, 0.74], "y": 1150, "size": 76, "glow": True},
                {"text": "REAL STUDIO", "color": [0.25, 0.94, 1.0], "y": 1150, "size": 80, "glow": True},
                {"text": "PRONUNCIATION!", "color": [1.0, 1.0, 1.0], "y": 1150, "size": 74, "glow": True},
            ],
        },
        {
            "id": "04_weapons",
            "text": "Unlock six sci-fi weapons, from Gravity Waves to Neon-Synth, while learning effortlessly.",
            "speed": 1.25,
            "tight_end": False,
            "chunks": [
                {"text": "UNLOCK 6", "color": [1.0, 0.62, 0.18], "y": 1150, "size": 84, "glow": True},
                {"text": "SCI-FI WEAPONS", "color": [1.0, 1.0, 1.0], "y": 1150, "size": 74},
                {"text": "GRAVITY WAVES", "color": [0.22, 0.94, 1.0], "y": 1150, "size": 76, "glow": True},
                {"text": "TO NEON-SYNTH!", "color": [0.95, 0.44, 1.0], "y": 1150, "size": 76, "glow": True},
                {"text": "EFFORTLESSLY.", "color": [0.22, 0.96, 0.68], "y": 1150, "size": 78, "glow": True},
            ],
        },
        {
            "id": "05_fsrs",
            "text": "Under the hood it runs real FSRS-5 spaced repetition, synced in one click, completely free.",
            "speed": 1.26,
            "tight_end": False,
            "chunks": [
                {"text": "UNDER THE HOOD", "color": [1.0, 1.0, 1.0], "y": 1355, "size": 74},
                {"text": "REAL FSRS-5", "color": [0.22, 0.96, 0.68], "y": 1355, "size": 86, "glow": True},
                {"text": "SPACED MEMORY", "color": [1.0, 1.0, 1.0], "y": 1355, "size": 74},
                {"text": "1-CLICK SYNC", "color": [0.25, 0.94, 1.0], "y": 1355, "size": 80, "glow": True},
                {"text": "100% FREE!", "color": [0.99, 0.85, 0.18], "y": 1355, "size": 88, "glow": True},
            ],
        },
        {
            "id": "06_loop_cta",
            "text": "Try it right now at lexorift dot com, link in bio! That's literally why",
            "speed": 1.18,
            "tight_end": True,
            "chunks": [],  # Outro has dedicated giant pulsing LEXORIFT.COM + bouncing arrow!
        },
    ]

    print("=== 1. Polishing 6 English V4 Narration Lines (Gemini 3.8 Flash TTS · Puck) ===")
    durs = {}
    wavs = {}
    for idx, item in enumerate(script_lines, start=1):
        raw_p = AUDIO_DIR / f"tts_{idx:02d}_raw.wav"
        clean_p = AUDIO_DIR / f"tts_{idx:02d}.wav"
        d = fetch_and_polish_tts_en(
            item["text"], raw_p, clean_p, voice="Puck", speed=item["speed"], tight_end=item["tight_end"]
        )
        durs[item["id"]] = d
        wavs[item["id"]] = clean_p
        print(f"    {item['id']:12s}: {d:.2f}s (speed={item['speed']}x)")

    # 2. Schedule 6 Scenes & Snap Total Duration to EXACT 128 BPM Bar Grid for Seamless Loop!
    s1_start = 0.03
    s1_end = s1_start + durs["01_hook"]
    t_phone = round(s1_end + 0.16, 3)

    s2_start = round(t_phone + 0.12, 3)
    s2_end = s2_start + durs["02_phone3d"]
    t_fly = round(s2_end + 0.14, 3)

    s3_start = round(t_fly + 0.12, 3)
    s3_end = s3_start + durs["03_articles"]
    t_gwave = round(t_fly + 0.65, 3)  # Gravity wave hits at ~10.05s in gameplay (0.65s after 9.404s!)

    # Leave 0.82s golden breathing pocket after Line 3 so authentic German studio pronunciation shines!
    t_missiles = round(s3_end + 0.82, 3)
    s4_start = round(t_missiles - 0.08, 3)
    s4_end = s4_start + durs["04_weapons"]
    t_neon = round(s4_start + durs["04_weapons"] * 0.54, 3)

    t_brain = round(s4_end + 0.16, 3)
    s5_start = round(t_brain + 0.12, 3)
    s5_end = s5_start + durs["05_fsrs"]

    t_outro = round(s5_end + 0.16, 3)
    # Snap total duration to exact 128 BPM bar multiple so music & loop seam lock to millisecond!
    min_total = t_outro + 0.18 + durs["06_loop_cta"] + 0.06
    n_bars = int(math.ceil(min_total / BAR_S))
    total_dur = round(n_bars * BAR_S, 4)

    # Anchor Line 6 so "That's literally why" finishes JUST 0.04s before total_dur -> SEAMLESS LOOP INTO "I replaced..."!
    s6_end = round(total_dur - 0.04, 3)
    s6_start = round(max(t_outro + 0.12, s6_end - durs["06_loop_cta"]), 3)
    t_loop_whip = round(total_dur - 0.52, 3)

    starts = {
        "01_hook": s1_start,
        "02_phone3d": s2_start,
        "03_articles": s3_start,
        "04_weapons": s4_start,
        "05_fsrs": s5_start,
        "06_loop_cta": s6_start,
    }
    scheduled = []
    for item in script_lines:
        iid = item["id"]
        st = starts[iid]
        en = round(st + durs[iid], 3)
        scheduled.append({**item, "start": round(st, 3), "end": en, "dur": round(durs[iid], 3), "wav": wavs[iid]})

    marks = {
        "phoneIn": t_phone,
        "flyThrough": t_fly,
        "gwave": t_gwave,
        "missiles": t_missiles,
        "neonsynth": t_neon,
        "brain": t_brain,
        "outro": t_outro,
        "loopWhip": t_loop_whip,
    }

    print("\n  [V4 YouTube Shorts Seamless-Loop Timeline]")
    for s in scheduled:
        print(f"    {s['id']:12s}: {s['start']:5.2f}s -> {s['end']:5.2f}s ({s['dur']:.2f}s)")
    print(f"    BARS={n_bars} @ 128 BPM -> EXACT LOOP DURATION = {total_dur:.4f}s")
    print(f"    MARKS: {marks}")

    # Build 1-2 word active-word karaoke captions!
    ae_captions = []
    for s in scheduled:
        chunks = s["chunks"]
        if not chunks:
            continue
        weights = [max(3, len(c["text"])) for c in chunks]
        w_sum = float(sum(weights))
        cur_t = s["start"]
        for ci, c in enumerate(chunks):
            span = s["dur"] * (weights[ci] / w_sum)
            c_end = s["end"] + 0.10 if ci == len(chunks) - 1 else cur_t + span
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

    print("\n=== 2. Synthesizing Seamless 128 BPM Tech-Cyberpunk Bed + Pro UI/Impact SFX ===")
    music_wav = AUDIO_DIR / "music_128bpm_loop.wav"
    sfx_wav = AUDIO_DIR / "sfx_v4_yt.wav"
    ui_pops = [
        0.08,
        t_phone + 0.25,
        t_fly + 0.30, t_fly + 0.48, t_fly + 0.66,
        t_missiles - 0.05,
        t_brain + 0.30, t_brain + 1.55, t_brain + 2.75,
        t_outro + 0.05, t_outro + 0.24,
    ]
    whooshes = [t_phone, t_fly, t_brain, t_outro]
    synth_loopable_audio_and_sfx(
        total_dur=total_dur,
        marks=marks,
        ui_pop_times=ui_pops,
        whoosh_times=whooshes,
        out_music_wav=music_wav,
        out_sfx_wav=sfx_wav,
    )

    print("\n=== 3. Mixing Broadcast -14 LUFS Master Audio (Sidechain-Ducked + Loop-Ready) ===")
    master_audio_wav = AUDIO_DIR / "master_audio_v4_yt.wav"

    # Extract only the combat segment audio (9.404s -> 9.404s + combat_len) so German voice aligns cleanly in Scene 3-4!
    combat_len = max(1.0, t_brain - t_fly)
    combat_audio_wav = AUDIO_DIR / "combat_audio_slice.wav"
    run_ffmpeg(
        [
            "-ss", "9.404",
            "-t", f"{combat_len:.3f}",
            "-i", str(CLEAN_GAMEPLAY),
            "-vn",
            "-ar", str(SAMPLE_RATE),
            "-ac", "2",
            str(combat_audio_wav),
        ],
        "slice combat gameplay audio",
    )

    inputs = ["-i", str(combat_audio_wav), "-i", str(music_wav), "-i", str(sfx_wav)]
    for s in scheduled:
        inputs.extend(["-i", str(s["wav"])])

    af = []
    c_ms = int(round(t_fly * 1000))
    af.append(f"[0:a]adelay={c_ms}|{c_ms},apad=whole_dur={total_dur:.4f},atrim=0:{total_dur:.4f},volume=0.88[game_a]")
    af.append(f"[1:a]apad=whole_dur={total_dur:.4f},atrim=0:{total_dur:.4f},volume=0.36[mus_a]")
    af.append(f"[2:a]apad=whole_dur={total_dur:.4f},atrim=0:{total_dur:.4f},volume=0.74[sfx_a]")

    n_labels = []
    for i, s in enumerate(scheduled):
        ms = int(round(s["start"] * 1000))
        lbl = f"v{i}"
        af.append(f"[{3 + i}:a]adelay={ms}|{ms},volume=1.45[{lbl}]")
        n_labels.append(f"[{lbl}]")

    af.append(
        f"{''.join(n_labels)}amix=inputs={len(scheduled)}:duration=longest:normalize=0,"
        f"apad=whole_dur={total_dur:.4f},atrim=0:{total_dur:.4f},"
        f"acompressor=threshold=-16dB:ratio=3:attack=5:release=90:makeup=2.2[narr_bus]"
    )
    af.append("[narr_bus]asplit=3[narr_mix][narr_sc1][narr_sc2]")
    af.append("[mus_a][narr_sc1]sidechaincompress=threshold=0.025:ratio=6:attack=10:release=190:makeup=1[mus_duck]")
    af.append("[game_a][narr_sc2]sidechaincompress=threshold=0.025:ratio=5:attack=10:release=175:makeup=1[game_duck]")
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
        "mix master_audio_v4_yt.wav",
    )
    print(f"  [Master Mix] Ready: {master_audio_wav} ({total_dur:.2f}s, {master_audio_wav.stat().st_size//1024} KB)")

    print("\n=== 4. Preparing Nano Banana 3 CGI + 3D Titanium Phone + Bento Cards + AE Script ===")
    prepare_gfx_and_nano_assets()

    gameplay_padded = ASSETS_DIR / "gameplay_en_padded.mp4"
    run_ffmpeg(
        [
            "-i", str(CLEAN_GAMEPLAY),
            "-vf", "tpad=stop_mode=clone:stop_duration=4.0,format=yuv420p",
            "-an",
            "-c:v", "libx264",
            "-crf", "16",
            "-preset", "fast",
            "-r", "60",
            str(gameplay_padded),
        ],
        "pad EN gameplay master",
    )

    manifest = {
        "totalDur": total_dur,
        "marks": marks,
        "captions": ae_captions,
        "files": {
            "gameplay": gameplay_padded.resolve().as_posix(),
            "masterAudio": master_audio_wav.resolve().as_posix(),
            "nanoHero": (GFX_DIR / "nano_hero_shatter.jpg").resolve().as_posix(),
            "nanoBrain": (GFX_DIR / "nano_fsrs_brain.jpg").resolve().as_posix(),
            "nanoCube": (GFX_DIR / "nano_energy_cube.jpg").resolve().as_posix(),
            "phoneBezel": (GFX_DIR / "phone_bezel_titanium.png").resolve().as_posix(),
            "cyberGrid": (GFX_DIR / "cyber_vault_grid.jpg").resolve().as_posix(),
            "bentoAnki": (GFX_DIR / "bento_anki_drop.png").resolve().as_posix(),
            "bentoFsrs": (GFX_DIR / "bento_fsrs.png").resolve().as_posix(),
            "bentoSync": (GFX_DIR / "bento_sync.png").resolve().as_posix(),
            "bentoFree": (GFX_DIR / "bento_free.png").resolve().as_posix(),
            "pillDer": (GFX_DIR / "pill_der.png").resolve().as_posix(),
            "pillDie": (GFX_DIR / "pill_die.png").resolve().as_posix(),
            "pillDas": (GFX_DIR / "pill_das.png").resolve().as_posix(),
            "chipHook": (GFX_DIR / "chip_hook.png").resolve().as_posix(),
            "chipWeapons": (GFX_DIR / "chip_weapons.png").resolve().as_posix(),
            "emblem": (GFX_DIR / "lexorift_emblem_badge.png").resolve().as_posix(),
            "ctaArrow": (GFX_DIR / "cta_arrow.png").resolve().as_posix(),
            "aepOut": (AE_DIR / "lexorift_viral_v4_yt.aep").resolve().as_posix(),
            "aeRenderOut": (AE_DIR / "lexorift_viral_v4_yt_raw.mov").resolve().as_posix(),
            "buildLog": (AE_DIR / "ae_build_log.txt").resolve().as_posix(),
        },
    }
    (AE_DIR / "ae_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    jsx_path = AE_DIR / "build_lexorift_viral_v4_yt.jsx"
    write_ae_v4_yt_jsx(manifest, jsx_path)

    print("\n=== ALL V4 YOUTUBE SHORTS ASSETS & AE 2024 SCRIPT READY ===")
    print(f"  Duration : {total_dur:.3f}s ({n_bars} bars @ 128 BPM Seamless Loop)")
    print(f"  AE Script: {jsx_path}")


if __name__ == "__main__":
    main()

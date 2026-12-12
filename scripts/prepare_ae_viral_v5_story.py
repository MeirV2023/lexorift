#!/usr/bin/env python3
"""
LEXORIFT Viral V5 — Pixar 3D Animated Story Short ("0/100 -> 100/100 MASTERED!")
==================================================================================
Nano Banana 3 (4 Consistent Pixar-Style 3D Dorm Story Shots) + Adobe After Effects 2024 (60 FPS):
  - Shot 1 (Stressed): Leo & Maya buried in flashcards; floating confused German word clouds
    orbiting their heads; overhead glowing RED RPG progress bar twitching stuck at 0 / 100!
  - Shot 2 (Eureka): Glowing cyan laptop discovery + Volumetric CC Light Rays onto their faces
    + floating "FOUND: LEXORIFT.COM" chip + overhead bar wakes up (0 -> 18 / 100)!
  - Shot 3 (PC Gaming): REAL LIVE 60 FPS LEXORIFT widescreen gameplay mapped onto their desktop
    monitor via ADBE Corner Pin + rising "+1 WORD / +XP" particles into overhead bar (18 -> 54/100)
    -> Macro Camera Fly-Through straight INTO the monitor screen!
  - Shot 4 (Full-Screen Flow State): Full-screen 60 FPS combat (Gravity Wave + Missiles + Neon-Synth)
    with RGB Chromatic Glitch + 3D tilts while overhead RPG bar rockets 54 -> 96 / 100!
  - Shot 5 (100/100 Victory): Leo & Maya mid-air high-five + overhead bar SLAMS 100 / 100 MASTERED!
    in blazing Emerald-Gold + LEVEL UP! badge + golden shockwaves + celebration sparkles + RPG fanfare!
  - Shot 6 (Outro): Rotating holographic portal emblem + glowing LEXORIFT.COM + bouncing CTA arrow!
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
AE_DIR = ROOT_DIR / "videos" / "ae_v5_story"
ASSETS_DIR = AE_DIR / "assets"
AUDIO_DIR = ASSETS_DIR / "audio"
GFX_DIR = ASSETS_DIR / "gfx"
CLEAN_GAMEPLAY = ROOT_DIR / "videos" / "viral_en_de_clean.mp4"

BRAIN_DIR = Path(r"C:\Users\PC\.gemini\antigravity\brain\7ae2b57b-d81f-4334-8cd0-a0082f272334")
SHOT1_SRC = BRAIN_DIR / "shot1_overwhelmed_dorm_1797115307522.jpg"
SHOT2_SRC = BRAIN_DIR / "shot2_eureka_discovery_v2_1797115321022.jpg"
SHOT3_SRC = BRAIN_DIR / "shot3_gaming_session_1797115312715.jpg"
SHOT4_SRC = BRAIN_DIR / "shot4_victory_celebration_v2_1797115322301.jpg"
AVATAR_SRC = BRAIN_DIR / "brand_kit" / "avatar_emblem_1024.png"

API_BASE = "https://www.lexorift.com"
SAMPLE_RATE = 48000
BPM = 126.0
BEAT_S = 60.0 / BPM

FONT_BLACK = r"C:\Windows\Fonts\seguibl.ttf"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

# Visually verified inner glass monitor corners on 1080x1920 Shot 3!
MONITOR_CORNERS = {
    "tl": [616, 1025],
    "tr": [1015, 1024],
    "bl": [590, 1334],
    "br": [974, 1406],
}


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


def polish_story_tts(text: str, out_raw: Path, out_clean: Path, speed: float = 1.18) -> float:
    if not (out_raw.is_file() and out_raw.stat().st_size > 3000):
        qs = urllib.parse.urlencode(
            {"text": text, "lang": "en", "voice": "Puck", "model": "gemini-3.8-flash-lite-tts"}
        )
        req = urllib.request.Request(f"{API_BASE}/api/tts?{qs}", headers={"User-Agent": "LEXORIFT-AE-V5/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            out_raw.write_bytes(r.read())
            time.sleep(0.5)
    else:
        print(f"  [Gemini 3.8 Story] Reusing verified studio WAV: {out_raw.name}")

    af_chain = [
        "silenceremove=start_periods=1:start_silence=0.018:start_threshold=-40dB",
        "areverse",
        "silenceremove=start_periods=1:start_silence=0.018:start_threshold=-40dB",
        "areverse",
        "highpass=f=85",
        "equalizer=f=240:width_type=o:width=1.2:g=1.2",
        "equalizer=f=3300:width_type=o:width=1.3:g=2.9",
        "equalizer=f=9000:width_type=o:width=1.4:g=1.5",
    ]
    if abs(speed - 1.0) > 0.005:
        af_chain.append(f"atempo={speed:.4f}")
    af_chain.extend([f"aresample={SAMPLE_RATE}", "aformat=channel_layouts=stereo"])

    run_ffmpeg(
        ["-i", str(out_raw), "-af", ",".join(af_chain), "-ar", str(SAMPLE_RATE), "-ac", "2", str(out_clean)],
        f"polish story tts {out_clean.name}",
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


def synth_story_score_and_sfx(
    total_dur: float,
    marks: dict,
    xp_tick_times: list[float],
    out_music_wav: Path,
    out_sfx_wav: Path,
) -> None:
    """
    Emotional Cinematic Story Score + RPG Sound Design:
      - Shot 1 (Stressed): Moody ticking clock + minor tension pulse + descending "stuck 0/100" fail blip
      - Shot 2 (Discovery): Magical ascending Eureka synth chord + UI discovery chime
      - Shots 3-4 (Gaming & Combat): Energetic 126 BPM Arcade Synthwave + RPG XP coin ticks + Fly-through Drop
      - Shot 5 (100/100 Victory): MASSIVE Triumphant Major-Key RPG LEVEL-UP Fanfare + golden shimmer!
      - Shot 6 (Outro): Uplifting resolve fade!
    """
    sr = SAMPLE_RATE
    n_total = int(math.ceil(total_dur * sr))
    mus_l = [0.0] * n_total
    mus_r = [0.0] * n_total
    sfx_l = [0.0] * n_total
    sfx_r = [0.0] * n_total
    rng = random.Random(202605)

    def add_mono(buf_l, buf_r, start_s, samples, pan=0.0):
        idx0 = int(round(start_s * sr))
        gl = math.sqrt(0.5 * (1.0 - pan))
        gr = math.sqrt(0.5 * (1.0 + pan))
        for k, v in enumerate(samples):
            p = idx0 + k
            if 0 <= p < n_total:
                buf_l[p] += v * gl
                buf_r[p] += v * gr

    t_disc = marks["discovery"]
    t_pc = marks["pcGaming"]
    t_fly = marks["flyThrough"]
    t_vic = marks["victory"]
    t_out = marks["outro"]

    # 1. SHOT 1: Anxious Clock Ticks + Low Minor Pad + 2 "Stuck at 0/100" Fail Blips
    t_tk = 0.15
    while t_tk < t_disc - 0.35:
        ln = int(0.048 * sr)
        tick = [math.sin(2 * math.pi * 1680 * (i / sr)) * math.exp(-i / (0.007 * sr)) * 0.22 for i in range(ln)]
        add_mono(sfx_l, sfx_r, t_tk, tick)
        t_tk += 0.44

    # Moody minor low cello/pad during Shot 1
    p1_n = int(t_disc * sr)
    for i in range(p1_n):
        t = i / float(sr)
        env = math.sin(min(1.0, t / 0.3) * math.pi * 0.5) * (1.0 - 0.25 * (t / max(0.1, t_disc)))
        v = (math.sin(2 * math.pi * 73.42 * t) * 0.16 + math.sin(2 * math.pi * 110.0 * t) * 0.08 + math.sin(2 * math.pi * 174.61 * t) * 0.05) * env
        mus_l[i] += v
        mus_r[i] += v

    # Frustrated descending "dropped back to 0!" blips
    for fail_t in (1.28, 2.48):
        if fail_t < t_disc - 0.2:
            fn = int(0.24 * sr)
            fph = 0.0
            fb = []
            for i in range(fn):
                t = i / float(sr)
                f = 340.0 - 165.0 * (t / 0.24)
                fph += 2 * math.pi * f / sr
                fb.append(math.sin(fph) * math.exp(-t / 0.10) * 0.30)
            add_mono(sfx_l, sfx_r, fail_t, fb)

    # 2. SHOT 2: Magical Ascending Eureka Shimmer Chord + Discovery Whoosh
    en = int(1.15 * sr)
    eur = []
    for i in range(en):
        t = i / float(sr)
        env = math.sin(min(1.0, t / 0.08) * math.pi * 0.5) * math.exp(-t / 0.48)
        v = (
            math.sin(2 * math.pi * 440.0 * t) * 0.16
            + math.sin(2 * math.pi * 554.37 * t) * 0.14
            + math.sin(2 * math.pi * 659.25 * t) * 0.14
            + math.sin(2 * math.pi * 880.0 * t) * 0.12
            + math.sin(2 * math.pi * 1318.5 * t) * 0.08
        ) * env
        eur.append(v)
    add_mono(sfx_l, sfx_r, t_disc, eur)

    # 3. CINEMATIC WHOOSHES on all major story cuts
    for wt in (t_disc, t_pc, t_fly, t_vic, t_out):
        wn = int(0.34 * sr)
        ws = []
        lp = 0.0
        for i in range(wn):
            u = i / float(wn)
            env = math.sin(math.pi * u) ** 1.6
            lp += (0.06 + 0.42 * math.sin(math.pi * u)) * (rng.uniform(-1, 1) - lp)
            ws.append(lp * env * 0.46)
        add_mono(sfx_l, sfx_r, max(0.0, wt - 0.15), ws, pan=rng.uniform(-0.24, 0.24))

    # 4. RPG XP-PICKUP COIN CHIMES as the overhead bar climbs 0 -> 100!
    for k, xt in enumerate(xp_tick_times):
        # Pitch rises playfully as progress approaches 100!
        base_f = 680.0 + min(520.0, k * 42.0)
        xn = int(0.11 * sr)
        xp_s = []
        for i in range(xn):
            t = i / float(sr)
            f = base_f if t < 0.045 else base_f * 1.334
            env = math.sin(min(1.0, t / 0.004) * math.pi * 0.5) * math.exp(-t / 0.042)
            xp_s.append(math.sin(2 * math.pi * f * t) * env * 0.28)
        add_mono(sfx_l, sfx_r, xt, xp_s, pan=rng.uniform(-0.22, 0.22))

    # 5. MASSIVE SUB-BASS DROP on Monitor Fly-Through (t_fly) + Gravity-Wave Beat!
    for hit_t, hi in [(t_fly, 185.0), (t_fly + 0.75, 210.0), (t_fly + 2.8, 150.0)]:
        if hit_t < t_vic - 0.3:
            dn = int(0.75 * sr)
            ph = 0.0
            ds = []
            for i in range(dn):
                t = i / float(sr)
                f = 38.0 + hi * math.exp(-t / 0.09)
                ph += 2 * math.pi * f / sr
                ds.append((math.sin(ph) * 0.72 + rng.uniform(-1, 1) * 0.26 * math.exp(-t / 0.05)) * math.exp(-t / 0.26))
            add_mono(sfx_l, sfx_r, hit_t, ds)

    # 6. SHOT 5 (t_vic): EPIC RPG "100 / 100 LEVEL UP!" MAJOR VICTORY FANFARE + SUB BOOM!
    # Sub impact boom
    bn = int(0.90 * sr)
    bph = 0.0
    v_boom = []
    for i in range(bn):
        t = i / float(sr)
        bph += 2 * math.pi * (38.0 + 140.0 * math.exp(-t / 0.08)) / sr
        v_boom.append(math.sin(bph) * math.exp(-t / 0.34) * 0.78)
    add_mono(sfx_l, sfx_r, t_vic, v_boom)

    # Bright triumphant C-Major -> G-Major -> C5 RPG Level-Up arpeggio fanfare!
    fanfare_notes = [
        (0.00, 523.25, 0.14),   # C5
        (0.09, 659.25, 0.14),   # E5
        (0.18, 783.99, 0.16),   # G5
        (0.28, 1046.50, 0.95),  # C6 (shimmer hold!)
        (0.28, 783.99, 0.95),   # G5 harmony
        (0.28, 659.25, 0.95),   # E5 harmony
    ]
    for off, nf, ndur in fanfare_notes:
        nn = int(ndur * sr)
        ns = []
        for i in range(nn):
            t = i / float(sr)
            env = math.sin(min(1.0, t / 0.012) * math.pi * 0.5) * math.exp(-t / (ndur * 0.45))
            val = (math.sin(2 * math.pi * nf * t) * 0.24 + math.sin(2 * math.pi * nf * 2 * t) * 0.09) * env
            ns.append(val)
        add_mono(sfx_l, sfx_r, t_vic + off, ns)

    # 7. UPBEAT 126 BPM ARCADE SYNTHWAVE MUSIC (kicks in right at t_pc -> bright major lift at t_vic!)
    step16_s = BEAT_S / 4.0
    t_cur = t_pc
    step_idx = 0
    # Energetic Uplifting Progression: F -> G -> Am -> C (shifts heroically upbeat!)
    prog_roots = [87.31, 98.00, 110.00, 130.81]
    arp_ratios = [1.0, 1.0, 2.0, 1.0, 1.5, 1.0, 2.0, 1.5]
    lead_ratios = [4.0, 5.0, 6.0, 8.0, 6.0, 5.0, 4.0, 3.0]
    pad_ratios = [2.0, 2.5, 3.0]

    while t_cur < total_dur - 0.05:
        bar = (step_idx // 16) % len(prog_roots)
        root_f = prog_roots[bar]
        sub_step = step_idx % 16

        if sub_step % 4 == 0:
            kn = int(0.17 * sr)
            kph = 0.0
            kick = []
            for i in range(kn):
                t = i / float(sr)
                kph += 2 * math.pi * (46.0 + 122.0 * math.exp(-t / 0.022)) / sr
                kick.append(math.sin(kph) * math.exp(-t / 0.072) * 0.44)
            add_mono(mus_l, mus_r, t_cur, kick)

        if sub_step in (4, 12):
            sn = int(0.15 * sr)
            snare = [
                (math.sin(2 * math.pi * 200 * (i / sr)) * math.exp(-(i / sr) / 0.028) * 0.22
                 + rng.uniform(-1, 1) * math.exp(-(i / sr) / 0.062) * 0.24)
                for i in range(sn)
            ]
            add_mono(mus_l, mus_r, t_cur, snare)

        if sub_step in (2, 6, 10, 14):
            hn = int(0.042 * sr)
            hat = [rng.uniform(-1, 1) * math.exp(-(i / sr) / 0.011) * 0.11 for i in range(hn)]
            add_mono(mus_l, mus_r, t_cur, hat, pan=0.25 if sub_step in (2, 10) else -0.25)

        bn = int(step16_s * 0.90 * sr)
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
            bass.append((lp_b * 0.21 + math.sin(2 * math.pi * bf * t) * 0.14) * env * duck)
        add_mono(mus_l, mus_r, t_cur, bass)

        if sub_step % 2 == 0:
            an = int(step16_s * 1.40 * sr)
            af = root_f * lead_ratios[(sub_step // 2) % len(lead_ratios)]
            arp = [
                (math.sin(2 * math.pi * af * (i / sr)) * 0.075 + math.sin(2 * math.pi * af * 2 * (i / sr)) * 0.024)
                * math.sin(min(1.0, (i / float(an)) * 14.0) * math.pi * 0.5)
                * math.exp(-(i / float(an)) * 3.2)
                for i in range(an)
            ]
            add_mono(mus_l, mus_r, t_cur, arp, pan=0.36 if (sub_step % 4 == 0) else -0.36)

        if sub_step == 0:
            pn = int(min(BEAT_S * 4.0, total_dur - t_cur) * sr)
            idx0 = int(round(t_cur * sr))
            for i in range(pn):
                p = idx0 + i
                if p >= n_total:
                    break
                t = i / float(sr)
                u = i / float(max(1, pn))
                env = math.sin(min(1.0, u * 6.0) * math.pi * 0.5) * (1.0 - 0.30 * u)
                vl = vr = 0.0
                for rm in pad_ratios:
                    f0 = root_f * rm * 2.0
                    vl += math.sin(2 * math.pi * (f0 * 0.998) * t)
                    vr += math.sin(2 * math.pi * (f0 * 1.002) * t)
                mus_l[p] += vl * env * 0.048
                mus_r[p] += vr * env * 0.048

        t_cur += step16_s
        step_idx += 1

    # Gentle fade-out on last 0.65s
    fade_n = int(0.65 * sr)
    for i in range(fade_n):
        idx = n_total - 1 - i
        if idx >= 0:
            g = i / float(fade_n)
            mus_l[idx] *= g
            mus_r[idx] *= g

    write_stereo_wav(out_music_wav, mus_l, mus_r, sr)
    write_stereo_wav(out_sfx_wav, sfx_l, sfx_r, sr)
    print(f"  [Audio V5] Story Score ({out_music_wav.stat().st_size//1024} KB) + RPG Level-Up SFX ({out_sfx_wav.stat().st_size//1024} KB)")


def prepare_story_gfx() -> None:
    """Prepare all 4 consistent Pixar 3D Story Shots + Floating Confusion Clouds + Discovery/Level-Up Badges!"""
    GFX_DIR.mkdir(parents=True, exist_ok=True)

    def fit_cover(src: Path, dst: Path, tw: int = 1080, th: int = 1920) -> None:
        im = Image.open(src).convert("RGB")
        sw, sh = im.size
        sc = max(tw / sw, th / sh)
        nw, nh = int(round(sw * sc)), int(round(sh * sc))
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        x0, y0 = (nw - tw) // 2, (nh - th) // 2
        im.crop((x0, y0, x0 + tw, y0 + th)).save(dst, quality=96, optimize=True)

    fit_cover(SHOT1_SRC, GFX_DIR / "story_01_stressed.jpg")
    fit_cover(SHOT2_SRC, GFX_DIR / "story_02_discovery.jpg")
    fit_cover(SHOT3_SRC, GFX_DIR / "story_03_gaming_pc.jpg")
    fit_cover(SHOT4_SRC, GFX_DIR / "story_04_victory.jpg")

    # 1. Floating Confused German Word Thought-Chips for Shot 1!
    def make_word_cloud(filename: str, text: str, border_rgb: tuple) -> None:
        f = ImageFont.truetype(FONT_BLACK, 34)
        tmp = Image.new("RGBA", (10, 10))
        bb = ImageDraw.Draw(tmp).textbbox((0, 0), text, font=f)
        tw = bb[2] - bb[0]
        w, h = tw + 68, 76
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(gl).rounded_rectangle([8, 8, w - 8, h - 8], radius=h // 2, outline=(*border_rgb, 210), width=8)
        gl = gl.filter(ImageFilter.GaussianBlur(8))
        im = Image.alpha_composite(im, gl)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([10, 10, w - 10, h - 10], radius=h // 2, fill=(18, 12, 28, 228), outline=(*border_rgb, 250), width=3)
        d.text((w // 2, h // 2), text, font=f, fill=(254, 226, 226, 255), anchor="mm")
        im.save(GFX_DIR / filename, optimize=True)

    make_word_cloud("cloud_w1.png", "die Urlaubsplanung??", (248, 113, 113))
    make_word_cloud("cloud_w2.png", "der? die? das?", (251, 146, 60))
    make_word_cloud("cloud_w3.png", "ausschildern?!", (244, 114, 182))
    make_word_cloud("cloud_w4.png", "der Fahrstreifen??", (248, 113, 113))

    # 2. Shot 2 Discovery Pop-Up Chip ("FOUND: LEXORIFT.COM")
    def make_pill(filename: str, w: int, h: int, bg: tuple, border: tuple, dot: tuple, text: str, fsize: int = 34) -> None:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(gl).rounded_rectangle([10, 10, w - 10, h - 10], radius=h // 2, outline=(*border, 220), width=10)
        gl = gl.filter(ImageFilter.GaussianBlur(10))
        im = Image.alpha_composite(im, gl)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=h // 2, fill=(*bg, 240), outline=(*border, 255), width=4)
        if dot:
            d.ellipse([36, h // 2 - 12, 60, h // 2 + 12], fill=(*dot, 255))
            d.text((w // 2 + 14, h // 2), text, font=ImageFont.truetype(FONT_BLACK, fsize), fill=(248, 250, 252, 255), anchor="mm")
        else:
            d.text((w // 2, h // 2), text, font=ImageFont.truetype(FONT_BLACK, fsize), fill=(255, 255, 255, 255), anchor="mm")
        im.save(GFX_DIR / filename, optimize=True)

    make_pill("chip_found_lexorift.png", 660, 86, (8, 24, 48), (56, 189, 248), (52, 211, 153), "FOUND: LEXORIFT.COM", 34)
    make_pill("badge_level_up.png", 620, 106, (20, 48, 30), (250, 204, 21), None, "LEVEL UP!  100%", 48)

    # 3. Floating XP Spark Popups (+1 WORD, +COMBO x5, +10 XP)
    make_pill("xp_plus1.png", 260, 68, (6, 48, 64), (56, 189, 248), None, "+1 WORD!", 28)
    make_pill("xp_combo.png", 300, 68, (48, 22, 64), (244, 114, 182), None, "+COMBO x5!", 28)
    make_pill("xp_10.png", 240, 68, (6, 56, 42), (52, 211, 153), None, "+10 XP!", 28)

    # 4. CTA Arrow + Circular Brand Emblem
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

    print(f"  [GFX V5] Built 4 Pixar 3D Story Shots + Thought Clouds + XP/Level-Up Badges in {GFX_DIR}")


def write_ae_v5_story_jsx(manifest: dict, jsx_path: Path) -> None:
    """Write the complete Adobe After Effects 2024 Animated Story Short V5 Builder."""
    m_json = json.dumps(manifest, ensure_ascii=False, indent=2)
    jsx_code = f'''// ============================================================================
// LEXORIFT VIRAL V5 — PIXAR 3D ANIMATED STORY SHORT ("0/100 -> 100/100 MASTERED!")
// Features:
//   - 4 Consistent Pixar 3D Dorm Story Shots with Living Handheld 2.5D/3D Camera Motion
//   - Shot 1: Swirling Confused German Word Clouds + Overhead Red Stuck 0/100 RPG Bar!
//   - Shot 2: Glowing Laptop Eureka + Volumetric CC Light Rays + "FOUND: LEXORIFT.COM"
//   - Shot 3: LIVE 60 FPS Widescreen Gameplay Mapped Onto Dorm Monitor (ADBE Corner Pin)
//             + Rising XP Sparks -> Macro Camera Fly-Through INTO Monitor Screen!
//   - Shot 4: Full-Screen 60 FPS Combat + RGB Glitch + Bar Rocketing 54 -> 96 / 100!
//   - Shot 5: Mid-Air High-Five Celebration + Overhead Bar SLAMS "100 / 100 MASTERED!"
//             in Blazing Emerald-Gold + LEVEL UP! Badge + Double Shockwaves + Golden Sparkles!
//   - Shot 6: Rotating Holographic Portal Emblem + Glowing LEXORIFT.COM Outro!
// ============================================================================

(function buildLexoriftStoryV5() {{
    var M = {m_json};

    app.beginSuppressDialogs();
    app.beginUndoGroup("Build LEXORIFT V5 Pixar Story Short");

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
        var BPM_BEAT = 60.0 / 126.0;

        function importAsset(filePath) {{
            var f = new File(filePath);
            if (!f.exists) throw new Error("Missing asset: " + filePath);
            return proj.importFile(new ImportOptions(f));
        }}

        var shot1Item = importAsset(M.files.shot1);
        var shot2Item = importAsset(M.files.shot2);
        var shot3Item = importAsset(M.files.shot3);
        var shot4Item = importAsset(M.files.shot4);
        var gameplayItem = importAsset(M.files.gameplay);
        var monitorClipItem = importAsset(M.files.monitorClip);
        var audioItem = importAsset(M.files.masterAudio);
        var cloud1Item = importAsset(M.files.cloud1);
        var cloud2Item = importAsset(M.files.cloud2);
        var cloud3Item = importAsset(M.files.cloud3);
        var cloud4Item = importAsset(M.files.cloud4);
        var chipFoundItem = importAsset(M.files.chipFound);
        var badgeLvlItem = importAsset(M.files.badgeLevelUp);
        var xp1Item = importAsset(M.files.xp1);
        var xpComboItem = importAsset(M.files.xpCombo);
        var xp10Item = importAsset(M.files.xp10);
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

        function springScaleExpr(targetScale) {{
            var s = targetScale || 100;
            return (
                "var t = time - inPoint;\\n" +
                "var tOut = outPoint - time;\\n" +
                "var s = " + s + ";\\n" +
                "if (t < 0.09) {{ s = linear(t, 0, 0.09, " + (s * 0.25).toFixed(1) + ", " + (s * 1.14).toFixed(1) + "); }}\\n" +
                "else if (t < 0.45) {{\\n" +
                "  var u = t - 0.09;\\n" +
                "  s = " + s + " + " + (s * 0.14).toFixed(2) + " * Math.cos(u * 18.0) * Math.exp(-u * 8.2);\\n" +
                "}}\\n" +
                "if (tOut < 0.09) {{ s = linear(tOut, 0, 0.09, " + (s * 0.45).toFixed(1) + ", " + s + "); }}\\n" +
                "[s, s];"
            );
        }}

        var tDisc = M.marks.discovery;
        var tPC = M.marks.pcGaming;
        var tFly = M.marks.flyThrough;
        var tVic = M.marks.victory;
        var tOutro = M.marks.outro;

        // ====================================================================
        // 0. PRE-COMP: SHOT 3 WITH LIVE 60 FPS GAMEPLAY CORNER-PINNED ONTO MONITOR!
        // ====================================================================
        var shot3Comp = proj.items.addComp("COMP_SHOT3_PC_LIVE_MONITOR", W, H, 1.0, 8.0, FPS);
        shot3Comp.bgColor = [0.02, 0.04, 0.08];
        shot3Comp.motionBlur = true;

        var s3Bg = shot3Comp.layers.add(shot3Item);
        s3Bg.name = "SHOT3_PIXAR_DORM_BG";
        s3Bg.property("Transform").property("Position").setValue([W / 2, H / 2]);

        var monGame = shot3Comp.layers.add(monitorClipItem);
        monGame.name = "SHOT3_LIVE_MONITOR_GAMEPLAY";
        monGame.audioEnabled = false;
        monGame.property("Transform").property("Position").setValue([W / 2, H / 2]);
        try {{
            var cp = monGame.property("Effects").addProperty("ADBE Corner Pin");
            cp.property("Upper Left").setValue(M.monitorCorners.tl);
            cp.property("Upper Right").setValue(M.monitorCorners.tr);
            cp.property("Lower Left").setValue(M.monitorCorners.bl);
            cp.property("Lower Right").setValue(M.monitorCorners.br);
        }} catch (e) {{}}
        addRealGlow(monGame, 72, 22, 0.45);

        // Subtle glass reflection sweeping across the dorm monitor screen!
        try {{
            var mSweep = monGame.property("Effects").addProperty("CC Light Sweep");
            mSweep.property("Direction").setValue(28);
            mSweep.property("Width").setValue(95);
            mSweep.property("Sweep Intensity").setValue(32);
            mSweep.property("Light Color").setValue([0.75, 0.96, 1.0]);
            var msC = mSweep.property("Center");
            msC.setValueAtTime(0.4, [450, 1200]);
            msC.setValueAtTime(3.2, [1150, 1200]);
        }} catch (e) {{}}

        // ====================================================================
        // MAIN COMPOSITION: LEXORIFT_Viral_V5_Story_3D (1080x1920 @ 60fps)
        // ====================================================================
        var comp = proj.items.addComp("LEXORIFT_Viral_V5_Story_3D", W, H, 1.0, DUR, FPS);
        comp.bgColor = [0.015, 0.032, 0.075];
        comp.motionBlur = true;
        comp.shutterAngle = 180;

        // Master Audio Track
        var audioLayer = comp.layers.add(audioItem);
        audioLayer.name = "MASTER_AUDIO_V5_STORY";
        audioLayer.startTime = 0;

        // ====================================================================
        // MASTER RPG PROGRESS CONTROLLER NULL (Scale[0] = 0..100 Words Learned!)
        // ====================================================================
        var progCtrl = comp.layers.addNull(DUR);
        progCtrl.name = "RPG_PROGRESS_CTRL";
        var pVal = progCtrl.property("Transform").property("Scale");
        // Shot 1: Desperately stuck at 0/100 (tries 0->3->0, 0->2->0!)
        pVal.setValueAtTime(0.00, [0, 100]);
        pVal.setValueAtTime(0.95, [3, 100]);
        pVal.setValueAtTime(1.32, [0, 100]);
        pVal.setValueAtTime(2.15, [2, 100]);
        pVal.setValueAtTime(2.52, [0, 100]);
        pVal.setValueAtTime(tDisc + 0.35, [0, 100]);
        // Shot 2 (Discovery): Wakes up 0 -> 18!
        pVal.setValueAtTime(tPC - 0.10, [18, 100]);
        // Shot 3 (PC Gaming): Climbs smoothly 18 -> 54!
        pVal.setValueAtTime(tFly - 0.10, [54, 100]);
        // Shot 4 (Full-Screen Flow State): Rockets 54 -> 96!
        pVal.setValueAtTime(tVic - 0.14, [96, 100]);
        // Shot 5 (100/100 LEVEL UP SLAM!): Hits 100!
        pVal.setValueAtTime(tVic + 0.04, [100, 100]);
        pVal.setValueAtTime(DUR, [100, 100]);
        easeAll(pVal, 62, 62);

        // ====================================================================
        // SHOT 4 BASE: FULL-SCREEN 60 FPS LIVE COMBAT (tFly -> tVic)
        // ====================================================================
        var combatNull = comp.layers.addNull(DUR);
        combatNull.name = "SHOT4_COMBAT_3D_CAM";
        combatNull.threeDLayer = true;
        combatNull.property("Transform").property("Anchor Point").setValue([50, 50, 0]);
        combatNull.property("Transform").property("Position").setValue([W / 2, H / 2, 0]);

        var cSc = combatNull.property("Transform").property("Scale");
        cSc.setValueAtTime(tFly, [145, 145, 100]);
        cSc.setValueAtTime(tFly + 0.28, [113, 113, 100]);
        cSc.setValueAtTime(tFly + 0.78, [126, 126, 100]);
        cSc.setValueAtTime(tFly + 1.15, [112, 112, 100]);
        cSc.setValueAtTime(tFly + 2.80, [124, 124, 100]);
        cSc.setValueAtTime(tFly + 3.15, [112, 112, 100]);
        cSc.setValueAtTime(tVic - 0.16, [138, 138, 100]);
        easeAll(cSc, 78, 78);
        cSc.expression =
            "var base = value;\\n" +
            "if (time > " + (tFly + 0.28).toFixed(3) + " && time < " + (tVic - 0.18).toFixed(3) + ") {{\\n" +
            "  var ph = ((time - " + tPC.toFixed(3) + ") % " + BPM_BEAT.toFixed(5) + ") / " + BPM_BEAT.toFixed(5) + ";\\n" +
            "  var p = 1.8 * Math.exp(-ph * 7.5);\\n" +
            "  [base[0] + p, base[1] + p, 100];\\n" +
            "}} else {{ base; }}";

        var cPos = combatNull.property("Transform").property("Position");
        cPos.setValueAtTime(tFly, [W / 2, H / 2 + 85, 0]);
        cPos.setValueAtTime(tVic, [W / 2, H / 2 + 75, 0]);
        cPos.expression =
            "var base = value;\\n" +
            "var amp = 0;\\n" +
            "var d1 = time - " + tFly.toFixed(3) + "; if (d1 >= 0 && d1 < 0.34) amp += 28 * Math.exp(-d1 * 9.5);\\n" +
            "var d2 = time - " + (tFly + 0.75).toFixed(3) + "; if (d2 >= 0 && d2 < 0.34) amp += 26 * Math.exp(-d2 * 9.5);\\n" +
            "var d3 = time - " + (tFly + 2.80).toFixed(3) + "; if (d3 >= 0 && d3 < 0.28) amp += 22 * Math.exp(-d3 * 10.5);\\n" +
            "if (amp > 0.4) {{ var w = wiggle(30, amp); [w[0], w[1], base[2]]; }} else {{ base; }}";

        var cYRot = combatNull.property("Transform").property("Y Rotation");
        cYRot.setValueAtTime(tFly, 0);
        cYRot.setValueAtTime(tFly + 1.10, 3.8);
        cYRot.setValueAtTime(tFly + 2.80, -3.8);
        cYRot.setValueAtTime(tVic - 0.10, 0);
        easeAll(cYRot, 78, 78);

        var gameLayer = comp.layers.add(gameplayItem);
        gameLayer.name = "SHOT4_FULLSCREEN_60FPS_COMBAT";
        gameLayer.threeDLayer = true;
        gameLayer.audioEnabled = false;
        gameLayer.startTime = tFly - 9.404;
        gameLayer.inPoint = tFly;
        gameLayer.outPoint = tVic + 0.04;
        gameLayer.motionBlur = true;
        gameLayer.parent = combatNull;
        gameLayer.property("Transform").property("Position").setValue([50, 50, 0]);
        gameLayer.property("Transform").property("Scale").setValue([104, 104, 100]);

        // RGB Chromatic Glitch Ghosts on Combat Hits
        function addRgbGhost(mode, sign, name) {{
            var g = comp.layers.add(gameplayItem);
            g.name = name;
            g.threeDLayer = true;
            g.audioEnabled = false;
            g.startTime = tFly - 9.404;
            g.inPoint = tFly;
            g.outPoint = tVic;
            g.blendingMode = BlendingMode.ADD;
            g.parent = combatNull;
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
                "var d1 = time - " + tFly.toFixed(3) + "; if (d1 >= 0 && d1 < 0.28) dx += 32 * Math.exp(-d1 * 11.0);\\n" +
                "var d2 = time - " + (tFly + 0.75).toFixed(3) + "; if (d2 >= 0 && d2 < 0.26) dx += 26 * Math.exp(-d2 * 11.5);\\n" +
                "var d3 = time - " + (tFly + 2.80).toFixed(3) + "; if (d3 >= 0 && d3 < 0.24) dx += 24 * Math.exp(-d3 * 12.0);\\n" +
                "[50 + (" + sign + ") * dx, 50, 0];";
            g.property("Transform").property("Opacity").expression =
                "var op = 0;\\n" +
                "var d1 = time - " + tFly.toFixed(3) + "; if (d1 >= 0 && d1 < 0.28) op = Math.max(op, 84 * Math.exp(-d1 * 10.5));\\n" +
                "var d2 = time - " + (tFly + 0.75).toFixed(3) + "; if (d2 >= 0 && d2 < 0.26) op = Math.max(op, 75 * Math.exp(-d2 * 11.0));\\n" +
                "var d3 = time - " + (tFly + 2.80).toFixed(3) + "; if (d3 >= 0 && d3 < 0.24) op = Math.max(op, 70 * Math.exp(-d3 * 11.5));\\n" +
                "op;";
        }}
        addRgbGhost("RED", 1, "VFX_COMBAT_RGB_RED");
        addRgbGhost("CYAN", -1, "VFX_COMBAT_RGB_CYAN");

        // ====================================================================
        // SHOT 3 (tPC -> tFly): LEO & MAYA PLAYING LIVE ON PC MONITOR -> FLY-THROUGH!
        // ====================================================================
        var s3Layer = comp.layers.add(shot3Comp);
        s3Layer.name = "SHOT3_STUDENTS_PC_GAMING";
        s3Layer.startTime = tPC;
        s3Layer.inPoint = tPC;
        s3Layer.outPoint = tFly + 0.06;
        s3Layer.motionBlur = true;

        var s3Sc = s3Layer.property("Transform").property("Scale");
        s3Sc.setValueAtTime(tPC, [106, 106]);
        s3Sc.setValueAtTime(tFly - 0.40, [116, 116]);
        s3Sc.setValueAtTime(tFly + 0.05, [315, 315]);
        easeAll(s3Sc, 82, 82);

        // Smooth handheld dolly + macro fly-in directly into the monitor glass center [795, 1200]!
        var s3Pos = s3Layer.property("Transform").property("Position");
        s3Pos.setValueAtTime(tPC, [W / 2, H / 2]);
        s3Pos.setValueAtTime(tFly - 0.40, [W / 2 - 42, H / 2 - 36]);
        s3Pos.setValueAtTime(tFly + 0.05, [W / 2 - 790, H / 2 - 740]);
        easeAll(s3Pos, 82, 82);
        s3Pos.expression =
            "var base = value;\\n" +
            "if (time < " + (tFly - 0.42).toFixed(3) + ") {{ var w = wiggle(1.3, 8); [base[0] + (w[0] - base[0]), base[1] + (w[1] - base[1])]; }} else {{ base; }}";

        // Floating XP Spark Pop-Ups bursting UP from the monitor into their overhead progress bar!
        function addRisingXp(assetItem, name, tIn, xStart) {{
            var xp = comp.layers.add(assetItem);
            xp.name = name;
            xp.inPoint = tIn;
            xp.outPoint = Math.min(tFly, tIn + 0.95);
            xp.motionBlur = true;
            var p = xp.property("Transform").property("Position");
            p.setValueAtTime(tIn, [xStart, 1010]);
            p.setValueAtTime(tIn + 0.85, [xStart + (xStart > 750 ? -70 : 40), 420]);
            easeAll(p, 75, 75);
            var o = xp.property("Transform").property("Opacity");
            o.setValueAtTime(tIn, 0);
            o.setValueAtTime(tIn + 0.10, 100);
            o.setValueAtTime(tIn + 0.65, 100);
            o.setValueAtTime(tIn + 0.90, 0);
            xp.property("Transform").property("Scale").expression = springScaleExpr(92);
        }}
        addRisingXp(xp1Item, "XP_POP_1", tPC + 0.35, 760);
        addRisingXp(xpComboItem, "XP_POP_2", tPC + 1.10, 820);
        addRisingXp(xp10Item, "XP_POP_3", tPC + 1.85, 730);
        addRisingXp(xp1Item, "XP_POP_4", tPC + 2.55, 800);

        // ====================================================================
        // SHOT 2 (tDisc -> tPC): EUREKA DISCOVERY AT GLOWING LAPTOP!
        // ====================================================================
        var s2Layer = comp.layers.add(shot2Item);
        s2Layer.name = "SHOT2_STUDENTS_DISCOVERY";
        s2Layer.inPoint = tDisc;
        s2Layer.outPoint = tPC + 0.06;
        s2Layer.motionBlur = true;

        var s2Sc = s2Layer.property("Transform").property("Scale");
        s2Sc.setValueAtTime(tDisc, [118, 118]);
        s2Sc.setValueAtTime(tDisc + 0.30, [106, 106]);
        s2Sc.setValueAtTime(tPC - 0.18, [115, 115]);
        s2Sc.setValueAtTime(tPC + 0.05, [155, 155]);
        easeAll(s2Sc, 80, 80);

        var s2Pos = s2Layer.property("Transform").property("Position");
        s2Pos.setValueAtTime(tDisc, [W / 2, H / 2]);
        s2Pos.expression = "wiggle(1.2, 8);";

        // Volumetric Cyan Light Rays beaming upward from the laptop screen onto Leo & Maya!
        try {{
            var lrDisc = s2Layer.property("Effects").addProperty("CC Light Rays");
            lrDisc.property("Center").setValue([540, 1660]);
            lrDisc.property("Radius").setValue(240);
            lrDisc.property("Color from Source").setValue(0);
            lrDisc.property("Color").setValue([0.22, 0.94, 0.92]);
            lrDisc.property("Intensity").expression = "65 + Math.sin((time - inPoint) * 5.5) * 22;";
        }} catch (e) {{}}

        // Floating "FOUND: LEXORIFT.COM" chip popping cleanly above the glowing laptop (never over their faces!)
        var foundChip = comp.layers.add(chipFoundItem);
        foundChip.name = "SHOT2_FOUND_LEXORIFT_CHIP";
        foundChip.inPoint = tDisc + 0.25;
        foundChip.outPoint = tPC - 0.06;
        foundChip.motionBlur = true;
        foundChip.property("Transform").property("Position").expression =
            "[540, 1635 + Math.sin((time - inPoint) * 4.2) * 8];";
        foundChip.property("Transform").property("Scale").expression = springScaleExpr(98);

        // ====================================================================
        // SHOT 1 (0.00s -> tDisc): STRESSED STUDENTS + SWIRLING GERMAN WORD CLOUDS!
        // ====================================================================
        var s1Layer = comp.layers.add(shot1Item);
        s1Layer.name = "SHOT1_STUDENTS_STRESSED";
        s1Layer.inPoint = 0;
        s1Layer.outPoint = tDisc + 0.06;
        s1Layer.motionBlur = true;

        var s1Sc = s1Layer.property("Transform").property("Scale");
        s1Sc.setValueAtTime(0.0, [106, 106]);
        s1Sc.setValueAtTime(tDisc - 0.20, [115, 115]);
        s1Sc.setValueAtTime(tDisc + 0.05, [158, 158]);
        easeAll(s1Sc, 80, 80);

        var s1Pos = s1Layer.property("Transform").property("Position");
        s1Pos.setValueAtTime(0.0, [W / 2, H / 2]);
        s1Pos.expression = "wiggle(1.8, 12);";

        var s1Rot = s1Layer.property("Transform").property("Rotation");
        s1Rot.setValueAtTime(0.0, -1.6);
        s1Rot.setValueAtTime(tDisc - 0.20, 1.8);
        easeAll(s1Rot, 70, 70);

        // 4 Confused Floating German Word Clouds swirling nervously around Leo & Maya's heads!
        function addConfusedCloud(assetItem, name, x0, y0, tIn, rotDeg) {{
            var cl = comp.layers.add(assetItem);
            cl.name = name;
            cl.inPoint = tIn;
            cl.outPoint = tDisc - 0.04;
            cl.motionBlur = true;
            cl.property("Transform").property("Position").expression =
                "[" + x0 + " + Math.sin(time * 3.1 + " + (x0 * 0.01).toFixed(2) + ") * 18, " +
                y0 + " + Math.cos(time * 2.7 + " + (y0 * 0.01).toFixed(2) + ") * 14];";
            cl.property("Transform").property("Rotation").expression =
                rotDeg + " + Math.sin(time * 4.0) * 3.5;";
            cl.property("Transform").property("Scale").expression = springScaleExpr(92);
        }}
        addConfusedCloud(cloud1Item, "CLOUD_URLAUBSPLANUNG", 300, 560, 0.14, -5);
        addConfusedCloud(cloud2Item, "CLOUD_DER_DIE_DAS", 790, 620, 0.42, 6);
        addConfusedCloud(cloud3Item, "CLOUD_AUSSCHILDERN", 240, 1265, 0.72, -4);
        addConfusedCloud(cloud4Item, "CLOUD_FAHRSTREIFEN", 785, 1295, 1.05, 5);

        // ====================================================================
        // SHOT 5 (tVic -> tOutro): 100 / 100 LEVEL UP VICTORY HIGH-FIVE!!
        // ====================================================================
        var s5Layer = comp.layers.add(shot4Item);
        s5Layer.name = "SHOT5_VICTORY_HIGHFIVE";
        s5Layer.inPoint = tVic;
        s5Layer.outPoint = tOutro + 0.16;
        s5Layer.motionBlur = true;

        var s5Sc = s5Layer.property("Transform").property("Scale");
        s5Sc.setValueAtTime(tVic, [124, 124]);
        s5Sc.setValueAtTime(tVic + 0.34, [106, 106]);
        s5Sc.setValueAtTime(tOutro - 0.14, [113, 113]);
        easeAll(s5Sc, 80, 80);

        var s5Pos = s5Layer.property("Transform").property("Position");
        s5Pos.setValueAtTime(tVic, [W / 2, H / 2]);
        s5Pos.expression =
            "var dt = time - " + tVic.toFixed(3) + ";\\n" +
            "if (dt >= 0 && dt < 0.35) wiggle(30, 26 * Math.exp(-dt * 9.0)); else wiggle(1.0, 6);";

        // Volumetric Golden Victory Light Rays behind their mid-air high-five!
        try {{
            var lrVic = s5Layer.property("Effects").addProperty("CC Light Rays");
            lrVic.property("Center").setValue([540, 820]);
            lrVic.property("Radius").setValue(250);
            lrVic.property("Color from Source").setValue(0);
            lrVic.property("Color").setValue([1.0, 0.88, 0.35]);
            var lrVInt = lrVic.property("Intensity");
            lrVInt.setValueAtTime(tVic, 145);
            lrVInt.setValueAtTime(tVic + 0.45, 62);
            easeAll(lrVInt, 78, 78);
        }} catch (e) {{}}

        // Giant Glowing "LEVEL UP! 100%" Golden Badge slamming in under the overhead bar!
        var lvlBadge = comp.layers.add(badgeLvlItem);
        lvlBadge.name = "SHOT5_LEVEL_UP_BADGE";
        lvlBadge.inPoint = tVic + 0.14;
        lvlBadge.outPoint = tOutro - 0.06;
        lvlBadge.motionBlur = true;
        lvlBadge.property("Transform").property("Position").setValue([W / 2, 470]);
        lvlBadge.property("Transform").property("Scale").expression = springScaleExpr(96);
        addRealGlow(lvlBadge, 58, 28, 0.9);

        // ====================================================================
        // ★ HERO SIGNATURE OVERLAY: LIVING OVERHEAD RPG PROGRESS BAR (0/100 -> 100/100!) ★
        //   Floats prominently right ABOVE the students' heads across Shots 1..5!
        // ====================================================================
        var hudNull = comp.layers.addNull(DUR);
        hudNull.name = "OVERHEAD_RPG_HUD_RIG";
        hudNull.inPoint = 0;
        hudNull.outPoint = tOutro + 0.15;
        hudNull.property("Transform").property("Anchor Point").setValue([50, 50]);

        var hudPos = hudNull.property("Transform").property("Position");
        hudPos.setValueAtTime(0.0, [W / 2, 275]);
        hudPos.setValueAtTime(tFly - 0.10, [W / 2, 275]);
        hudPos.setValueAtTime(tFly + 0.25, [W / 2, 145]);
        hudPos.setValueAtTime(tVic - 0.10, [W / 2, 145]);
        hudPos.setValueAtTime(tVic + 0.12, [W / 2, 295]);
        hudPos.setValueAtTime(tOutro - 0.10, [W / 2, 295]);
        hudPos.setValueAtTime(tOutro + 0.14, [W / 2, -160]);
        easeAll(hudPos, 80, 80);

        // Angry frustration shudder on 0/100 drop + gentle RPG levitation float!
        hudPos.expression =
            "var base = value;\\n" +
            "var dx = 0; var dy = Math.sin(time * 3.4) * 5;\\n" +
            "var f1 = time - 1.28; if (f1 >= 0 && f1 < 0.26) dx += Math.sin(f1 * 90) * 16 * Math.exp(-f1 * 10);\\n" +
            "var f2 = time - 2.48; if (f2 >= 0 && f2 < 0.26) dx += Math.sin(f2 * 90) * 16 * Math.exp(-f2 * 10);\\n" +
            "[base[0] + dx, base[1] + dy];";

        // Giant Elastic Level-Up Bounce right when hitting 100 / 100!
        hudNull.property("Transform").property("Scale").expression =
            "var s = 100;\\n" +
            "var dt = time - " + tVic.toFixed(3) + ";\\n" +
            "if (dt >= 0 && dt < 0.65) {{ s = 108 + 22 * Math.cos(dt * 18.0) * Math.exp(-dt * 6.5); }}\\n" +
            "else if (dt >= 0.65) {{ s = 108 + Math.sin(dt * 6.0) * 2.5; }}\\n" +
            "[s, s];";

        // 1. Dark Frosted RPG Capsule Housing + Little Pointer Triangle Below (Points to Students' Heads!)
        var hudBox = comp.layers.addShape();
        hudBox.name = "RPG_HUD_CAPSULE_BG";
        hudBox.inPoint = 0;
        hudBox.outPoint = tOutro + 0.15;
        hudBox.parent = hudNull;
        hudBox.property("Transform").property("Position").setValue([50, 50]);

        var boxGrp = hudBox.property("Contents").addProperty("ADBE Vector Group");
        var boxRect = boxGrp.property("Contents").addProperty("ADBE Vector Shape - Rect");
        boxRect.property("Size").setValue([830, 142]);
        boxRect.property("Roundness").setValue(34);
        var boxFill = boxGrp.property("Contents").addProperty("ADBE Vector Graphic - Fill");
        boxFill.property("Color").setValue([0.03, 0.06, 0.14]);
        var boxStroke = boxGrp.property("Contents").addProperty("ADBE Vector Graphic - Stroke");
        boxStroke.property("Stroke Width").setValue(5);
        // Live color morphing border: Red (stuck 0) -> Amber (warming) -> Cyan (flow) -> Emerald-Gold (100/100!)
        boxStroke.property("Color").expression =
            "var p = thisComp.layer('RPG_PROGRESS_CTRL').transform.scale[0];\\n" +
            "if (p < 8) [0.98, 0.28, 0.30, 1];\\n" +
            "else if (p < 42) [0.99, 0.68, 0.18, 1];\\n" +
            "else if (p < 99.5) [0.18, 0.90, 1.0, 1];\\n" +
            "else [0.22, 0.98, 0.64, 1];";
        hudBox.property("Transform").property("Opacity").setValue(90);

        // Dark recessed track behind progress fill
        var trackLayer = comp.layers.addShape();
        trackLayer.name = "RPG_HUD_BAR_TRACK";
        trackLayer.inPoint = 0;
        trackLayer.outPoint = tOutro + 0.15;
        trackLayer.parent = hudNull;
        trackLayer.property("Transform").property("Position").setValue([50, 82]);
        var trGrp = trackLayer.property("Contents").addProperty("ADBE Vector Group");
        var trRect = trGrp.property("Contents").addProperty("ADBE Vector Shape - Rect");
        trRect.property("Size").setValue([756, 36]);
        trRect.property("Roundness").setValue(18);
        var trFill = trGrp.property("Contents").addProperty("ADBE Vector Graphic - Fill");
        trFill.property("Color").setValue([0.08, 0.13, 0.24]);

        // 2. LIVE ANIMATED GLOWING FILL BAR (Left-anchored inside track, Scale X = 0% -> 100%!)
        var fillLayer = comp.layers.addSolid([1, 1, 1], "RPG_HUD_FILL_BAR", 752, 32, 1.0, DUR);
        fillLayer.inPoint = 0;
        fillLayer.outPoint = tOutro + 0.15;
        fillLayer.parent = hudNull;
        fillLayer.property("Transform").property("Anchor Point").setValue([0, 16]);
        fillLayer.property("Transform").property("Position").setValue([50 - 376, 82]);
        fillLayer.property("Transform").property("Scale").expression =
            "var p = clamp(thisComp.layer('RPG_PROGRESS_CTRL').transform.scale[0], 1.5, 100);\\n" +
            "[p, 100];";
        // Tint fill bar dynamically matching exact RPG stage color!
        try {{
            var tintFx = fillLayer.property("Effects").addProperty("ADBE Tint");
            tintFx.property("Map White To").expression =
                "var p = thisComp.layer('RPG_PROGRESS_CTRL').transform.scale[0];\\n" +
                "if (p < 8) [0.98, 0.24, 0.26, 1];\\n" +
                "else if (p < 42) [0.99, 0.68, 0.16, 1];\\n" +
                "else if (p < 99.5) [0.16, 0.90, 1.0, 1];\\n" +
                "else [0.18, 0.98, 0.60, 1];";
        }} catch (e) {{}}
        addRealGlow(fillLayer, 45, 26, 1.25);
        try {{
            var fSw = fillLayer.property("Effects").addProperty("CC Light Sweep");
            fSw.property("Direction").setValue(25);
            fSw.property("Width").setValue(65);
            fSw.property("Sweep Intensity").setValue(85);
            fSw.property("Light Color").setValue([1, 1, 1]);
            fSw.property("Center").expression = "var u = time % 1.1; [linear(u, 0, 0.65, -80, 820), 16];";
        }} catch (e) {{}}

        // 3. LIVE ANIMATED COUNTER TEXT ("WORDS LEARNED: 0 / 100" -> "100 / 100 MASTERED!")
        var hudTxt = comp.layers.addText("WORDS LEARNED: 0 / 100");
        hudTxt.name = "RPG_HUD_COUNTER_TEXT";
        hudTxt.inPoint = 0;
        hudTxt.outPoint = tOutro + 0.15;
        hudTxt.parent = hudNull;
        var htd = hudTxt.property("Source Text").value;
        htd.resetCharStyle();
        htd.fontSize = 44;
        htd.fillColor = [1, 1, 1];
        htd.applyFill = true;
        htd.applyStroke = true;
        htd.strokeColor = [0.02, 0.04, 0.10];
        htd.strokeWidth = 8;
        htd.strokeOverFill = false;
        htd.justification = ParagraphJustification.CENTER_JUSTIFY;
        try {{ htd.font = "SegoeUIBlack"; }} catch (e) {{
            try {{ htd.font = "SegoeUI-Bold"; }} catch (e2) {{}}
        }}
        hudTxt.property("Source Text").setValue(htd);
        hudTxt.property("Source Text").expression =
            "var p = Math.round(clamp(thisComp.layer('RPG_PROGRESS_CTRL').transform.scale[0], 0, 100));\\n" +
            "if (p >= 100) {{ '100 / 100  MASTERED!'; }} else if (p <= 3 && time < " + tDisc.toFixed(2) + ") {{ 'WORDS LEARNED:  ' + p + ' / 100  (STUCK!)'; }} else {{ 'WORDS LEARNED:  ' + p + ' / 100'; }}";
        hudTxt.property("Transform").property("Position").setValue([50, 38]);
        try {{
            var tTint = hudTxt.property("Effects").addProperty("ADBE Tint");
            tTint.property("Map White To").expression =
                "var p = thisComp.layer('RPG_PROGRESS_CTRL').transform.scale[0];\\n" +
                "if (p < 8) [1.0, 0.45, 0.45, 1];\\n" +
                "else if (p < 99.5) [0.95, 0.99, 1.0, 1];\\n" +
                "else [1.0, 0.90, 0.25, 1];";
        }} catch (e) {{}}
        addRealGlow(hudTxt, 68, 20, 0.65);

        // ====================================================================
        // SHOT 6 (tOutro -> DUR): HOLOGRAPHIC LEXORIFT.COM OUTRO!
        // ====================================================================
        var outroBg = comp.layers.add(shot4Item);
        outroBg.name = "SHOT6_OUTRO_BLUR_BG";
        outroBg.inPoint = tOutro - 0.16;
        outroBg.outPoint = DUR;
        outroBg.property("Transform").property("Scale").setValue([114, 114]);
        try {{
            var ob = outroBg.property("Effects").addProperty("ADBE Gaussian Blur 2");
            ob.property("Blurriness").setValue(38);
        }} catch (e) {{}}

        var outroVeil = comp.layers.addSolid([0.015, 0.04, 0.10], "SHOT6_COSMIC_VEIL", W, H, 1.0, DUR - tOutro + 0.25);
        outroVeil.startTime = tOutro - 0.16;
        var ovOp = outroVeil.property("Transform").property("Opacity");
        ovOp.setValueAtTime(tOutro - 0.16, 0);
        ovOp.setValueAtTime(tOutro + 0.18, 84);
        easeAll(ovOp, 75, 75);

        var portalRing = comp.layers.addShape();
        portalRing.name = "SHOT6_PORTAL_RING";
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
            "var t = time - inPoint; var s = (t < 0.16) ? easeOut(t, 0, 0.16, 20, 102) : 102 + Math.sin(t * 5.2) * 3.0; [s, s];";
        addRealGlow(portalRing, 35, 36, 1.55);

        var embLayer = comp.layers.add(emblemItem);
        embLayer.name = "SHOT6_LEXORIFT_EMBLEM";
        embLayer.inPoint = tOutro;
        embLayer.outPoint = DUR;
        embLayer.motionBlur = true;
        embLayer.property("Transform").property("Position").setValue([W / 2, 515]);
        embLayer.property("Transform").property("Scale").expression = springScaleExpr(86);

        var pillShape = comp.layers.addShape();
        pillShape.name = "SHOT6_DOMAIN_PILL";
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
            "var t = time - inPoint; var s = 100;\\n" +
            "if (t < 0.12) s = linear(t, 0, 0.12, 20, 112);\\n" +
            "else if (t < 0.24) s = easeOut(t, 0.12, 0.24, 112, 100);\\n" +
            "else {{ var ph = ((time - " + tPC.toFixed(3) + ") % " + BPM_BEAT.toFixed(5) + ") / " + BPM_BEAT.toFixed(5) + "; s = 100 + 4.8 * Math.exp(-ph * 6.5); }}\\n" +
            "[s, s];";
        addRealGlow(pillShape, 50, 42, 1.15);
        try {{
            var pSw = pillShape.property("Effects").addProperty("CC Light Sweep");
            pSw.property("Direction").setValue(28);
            pSw.property("Width").setValue(90);
            pSw.property("Sweep Intensity").setValue(80);
            pSw.property("Light Color").setValue([0.88, 1.0, 0.96]);
            pSw.property("Center").expression = "var t = (time - inPoint) % 1.25; [linear(t, 0, 0.68, -480, 480), 0];";
        }} catch (e) {{}}

        var domTxt = comp.layers.addText("LEXORIFT.COM");
        domTxt.name = "SHOT6_DOMAIN_TEXT";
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
        try {{ dtd.font = "SegoeUIBlack"; }} catch (e) {{ try {{ dtd.font = "SegoeUI-Bold"; }} catch (e2) {{}} }}
        domTxt.property("Source Text").setValue(dtd);
        var dRect = domTxt.sourceRectAtTime(tOutro + 0.12, false);
        domTxt.property("Transform").property("Anchor Point").setValue([dRect.left + dRect.width / 2, dRect.top + dRect.height / 2]);
        domTxt.property("Transform").property("Position").setValue([W / 2, 845]);
        domTxt.property("Transform").property("Scale").expression =
            "var t = time - inPoint; var s = 100;\\n" +
            "if (t < 0.12) s = linear(t, 0, 0.12, 20, 112);\\n" +
            "else if (t < 0.24) s = easeOut(t, 0.12, 0.24, 112, 100);\\n" +
            "else {{ var ph = ((time - " + tPC.toFixed(3) + ") % " + BPM_BEAT.toFixed(5) + ") / " + BPM_BEAT.toFixed(5) + "; s = 100 + 4.8 * Math.exp(-ph * 6.5); }}\\n" +
            "[s, s];";

        var subTxt = comp.layers.addText("FREE IN BROWSER  ·  NO SIGNUP\\nANKI (.APKG)  +  FSRS-5  +  8 LANGUAGES");
        subTxt.name = "SHOT6_SUB_SPECS";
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
        pinTxt.name = "SHOT6_CTA_BIO";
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
        try {{ ptd.font = "SegoeUIBlack"; }} catch (e) {{ try {{ ptd.font = "SegoeUI-Bold"; }} catch (e2) {{}} }}
        pinTxt.property("Source Text").setValue(ptd);
        var pRect = pinTxt.sourceRectAtTime(tOutro + 0.30, false);
        pinTxt.property("Transform").property("Anchor Point").setValue([pRect.left + pRect.width / 2, pRect.top + pRect.height / 2]);
        pinTxt.property("Transform").property("Position").setValue([W / 2, 1225]);
        pinTxt.property("Transform").property("Scale").expression = springScaleExpr(100);
        addRealGlow(pinTxt, 65, 22, 0.72);

        var arrLayer = comp.layers.add(arrowItem);
        arrLayer.name = "SHOT6_BOUNCING_ARROW";
        arrLayer.inPoint = tOutro + 0.28;
        arrLayer.outPoint = DUR;
        arrLayer.motionBlur = true;
        arrLayer.property("Transform").property("Scale").setValue([56, 56]);
        arrLayer.property("Transform").property("Rotation").setValue(16);
        arrLayer.property("Transform").property("Position").expression =
            "var b = Math.sin((time - inPoint) * 11.5) * 24; [810 + b, 1410 + b * 0.22];";
        addRealGlow(arrLayer, 45, 24, 0.9);

        // ====================================================================
        // GLOBAL VFX: SHOCKWAVE RINGS + VICTORY SPARKLES + VELOCITY ADJUSTMENT LAYER!
        // ====================================================================
        function addShockwaveRing(tHit, rgbColor, yCenter, name) {{
            var ring = comp.layers.addShape();
            ring.name = name;
            ring.inPoint = tHit;
            ring.outPoint = Math.min(DUR, tHit + 0.56);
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
            sw.setValueAtTime(tHit + 0.45, 2);
            easeAll(sw, 78, 78);
            var rs = ring.property("Transform").property("Scale");
            rs.setValueAtTime(tHit, [14, 14]);
            rs.setValueAtTime(tHit + 0.48, [300, 300]);
            easeAll(rs, 84, 84);
            var ro = ring.property("Transform").property("Opacity");
            ro.setValueAtTime(tHit, 95);
            ro.setValueAtTime(tHit + 0.14, 85);
            ro.setValueAtTime(tHit + 0.48, 0);
            easeAll(ro, 75, 75);
            addRealGlow(ring, 40, 46, 1.6);
        }}
        addShockwaveRing(tDisc, [0.22, 0.92, 1.0], 1100, "VFX_RING_DISCOVERY");
        addShockwaveRing(tFly, [0.22, 0.92, 1.0], 960, "VFX_RING_FLYTHROUGH");
        addShockwaveRing(tVic, [1.0, 0.85, 0.22], 295, "VFX_RING_100_GOLD");
        addShockwaveRing(tVic + 0.12, [0.18, 0.98, 0.62], 820, "VFX_RING_100_EMERALD");

        // Celebratory Golden Sparkles during Shot 5 (100/100 Victory High-Five!)
        var celebStars = comp.layers.addSolid([1.0, 0.88, 0.35], "VFX_VICTORY_GOLD_SPARKLES", W, H, 1.0, DUR);
        celebStars.inPoint = tVic;
        celebStars.outPoint = DUR;
        celebStars.blendingMode = BlendingMode.ADD;
        celebStars.property("Transform").property("Opacity").setValue(38);
        try {{
            var csb = celebStars.property("Effects").addProperty("CC Star Burst");
            csb.property("Scatter").setValue(240);
            csb.property("Size").setValue(54);
            csb.property("Grid Spacing").setValue(13);
            csb.property("Speed").setValue(0.65);
        }} catch (e) {{}}

        // Master Velocity Adjustment Layer (Optics Lens Warp + CC Radial Fast Blur + Exposure Flash)
        var vfxAdj = comp.layers.addSolid([1, 1, 1], "VFX_VELOCITY_ADJ", W, H, 1.0, DUR);
        vfxAdj.adjustmentLayer = true;
        try {{
            var opt = vfxAdj.property("Effects").addProperty("ADBE Optics Compensation");
            opt.property("Reverse Lens Distortion").setValue(1);
            var fov = opt.property("Field Of View (FOV)");
            fov.setValueAtTime(tDisc - 0.10, 0);
            fov.setValueAtTime(tDisc, 48);
            fov.setValueAtTime(tDisc + 0.22, 0);
            fov.setValueAtTime(tPC - 0.10, 0);
            fov.setValueAtTime(tPC, 46);
            fov.setValueAtTime(tPC + 0.22, 0);
            fov.setValueAtTime(tFly - 0.14, 0);
            fov.setValueAtTime(tFly, 66);
            fov.setValueAtTime(tFly + 0.28, 0);
            fov.setValueAtTime(tVic - 0.10, 0);
            fov.setValueAtTime(tVic, 58);
            fov.setValueAtTime(tVic + 0.26, 0);
            easeAll(fov, 82, 82);
        }} catch (e) {{}}
        try {{
            var rfb = vfxAdj.property("Effects").addProperty("CC Radial Fast Blur");
            rfb.property("Center").setValue([W / 2, H / 2]);
            var rAmt = rfb.property("Amount");
            rAmt.setValueAtTime(tDisc - 0.08, 0);
            rAmt.setValueAtTime(tDisc, 38);
            rAmt.setValueAtTime(tDisc + 0.20, 0);
            rAmt.setValueAtTime(tFly - 0.12, 0);
            rAmt.setValueAtTime(tFly, 60);
            rAmt.setValueAtTime(tFly + 0.24, 0);
            rAmt.setValueAtTime(tVic - 0.08, 0);
            rAmt.setValueAtTime(tVic, 48);
            rAmt.setValueAtTime(tVic + 0.22, 0);
            easeAll(rAmt, 82, 82);
        }} catch (e) {{}}
        try {{
            var exp = vfxAdj.property("Effects").addProperty("ADBE Exposure2");
            var exV = exp.property("Exposure");
            exV.setValueAtTime(tDisc - 0.05, 0);
            exV.setValueAtTime(tDisc, 0.95);
            exV.setValueAtTime(tDisc + 0.20, 0);
            exV.setValueAtTime(tFly - 0.06, 0);
            exV.setValueAtTime(tFly, 1.25);
            exV.setValueAtTime(tFly + 0.22, 0);
            exV.setValueAtTime(tVic - 0.05, 0);
            exV.setValueAtTime(tVic, 1.35);
            exV.setValueAtTime(tVic + 0.24, 0);
            easeAll(exV, 80, 80);
        }} catch (e) {{}}

        // Glowing Top Retention Progress Bar
        var barLayer = comp.layers.addSolid([0.12, 0.88, 0.96], "RETENTION_PROGRESS_BAR", W, 13, 1.0, DUR);
        barLayer.property("Transform").property("Anchor Point").setValue([0, 0]);
        barLayer.property("Transform").property("Position").setValue([0, 0]);
        var barS = barLayer.property("Transform").property("Scale");
        barS.setValueAtTime(0, [0, 100]);
        barS.setValueAtTime(DUR, [100, 100]);
        addRealGlow(barLayer, 35, 28, 1.6);

        // ====================================================================
        // 1-2 WORD ACTIVE-WORD KINETIC KARAOKE SUBTITLES
        // ====================================================================
        function addKaraokeCaption(chunk, idx) {{
            var st = chunk.start;
            var en = chunk.end;
            if (en <= st + 0.05) return;

            var txtLayer = comp.layers.addText(chunk.text);
            txtLayer.name = "CAP_V5_" + idx;
            txtLayer.inPoint = st;
            txtLayer.outPoint = en;
            txtLayer.motionBlur = true;

            var textProp = txtLayer.property("Source Text");
            var td = textProp.value;
            td.resetCharStyle();
            td.fontSize = chunk.size || 78;
            td.fillColor = chunk.color || [1, 1, 1];
            td.applyFill = true;
            td.applyStroke = true;
            td.strokeColor = [0.015, 0.035, 0.095];
            td.strokeWidth = 16;
            td.strokeOverFill = false;
            td.justification = ParagraphJustification.CENTER_JUSTIFY;
            try {{ td.font = "SegoeUIBlack"; }} catch (e0) {{
                try {{ td.font = "SegoeUI-Bold"; }} catch (e1) {{ try {{ td.font = "Arial-BoldMT"; }} catch (e2) {{}} }}
            }}
            td.text = chunk.text;
            textProp.setValue(td);

            var rect = txtLayer.sourceRectAtTime(st + 0.04, false);
            txtLayer.property("Transform").property("Anchor Point").setValue([rect.left + rect.width / 2, rect.top + rect.height / 2]);
            txtLayer.property("Transform").property("Position").setValue([W / 2, chunk.y || 1445]);

            var pillW = Math.min(990, Math.max(360, rect.width + 84));
            var pillH = Math.max(94, rect.height + 38);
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
            bgPill.property("Transform").property("Position").setValue([W / 2, chunk.y || 1445]);
            bgPill.property("Transform").property("Opacity").setValue(78);
            bgPill.property("Transform").property("Scale").expression = springScaleExpr(100);

            txtLayer.property("Transform").property("Scale").expression = springScaleExpr(100);
            var tiltSign = (idx % 2 === 0) ? 1 : -1;
            txtLayer.property("Transform").property("Rotation").expression =
                "var t = time - inPoint; if (t < 0.15) easeOut(t, 0, 0.15, " + (tiltSign * 2.8) + ", 0); else 0;";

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
            addKaraokeCaption(M.captions[ci], ci + 1);
        }}

        // Queue & Save Editable .AEP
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
    print(f"  [AE JSX V5 STORY] Wrote After Effects 2024 script: {jsx_path}")


def main() -> None:
    AE_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    GFX_DIR.mkdir(parents=True, exist_ok=True)

    for req_file in (CLEAN_GAMEPLAY, SHOT1_SRC, SHOT2_SRC, SHOT3_SRC, SHOT4_SRC):
        if not req_file.is_file():
            raise FileNotFoundError(f"Required asset missing: {req_file}")

    # 1. Polish all 5 verified English Pixar-Story Narration Lines (Gemini 3.8 TTS · Puck)
    script_lines = [
        {
            "id": "01_stuck",
            "text": "A hundred German words before tomorrow, and nothing will stick!",
            "speed": 1.15,
            "chunks": [
                {"text": "100 GERMAN WORDS", "color": [1.0, 0.85, 0.25], "y": 1490, "size": 76, "glow": True},
                {"text": "BEFORE TOMORROW...", "color": [1.0, 1.0, 1.0], "y": 1490, "size": 74},
                {"text": "NOTHING STICKS!", "color": [1.0, 0.30, 0.30], "y": 1490, "size": 82, "glow": True},
            ],
        },
        {
            "id": "02_discovery",
            "text": "Then we ditched boring flashcards and found this free browser space shooter!",
            "speed": 1.20,
            "chunks": [
                {"text": "DITCHED BORING", "color": [1.0, 1.0, 1.0], "y": 1445, "size": 76},
                {"text": "FLASHCARDS!", "color": [1.0, 0.35, 0.35], "y": 1445, "size": 82, "glow": True},
                {"text": "FOUND THIS FREE", "color": [0.22, 0.96, 0.68], "y": 1445, "size": 78, "glow": True},
                {"text": "SPACE SHOOTER!", "color": [0.22, 0.94, 1.0], "y": 1445, "size": 80, "glow": True},
            ],
        },
        {
            "id": "03_play",
            "text": "Drop any Anki deck, blast glowing articles, and unlock six sci-fi weapons with real FSRS-5 memory!",
            "speed": 1.20,
            "chunks": [
                {"text": "DROP ANY ANKI", "color": [0.99, 0.85, 0.18], "y": 1545, "size": 76, "glow": True},
                {"text": "BLAST ARTICLES!", "color": [0.98, 0.45, 0.74], "y": 1545, "size": 76, "glow": True},
                {"text": "6 SCI-FI WEAPONS", "color": [0.25, 0.94, 1.0], "y": 1140, "size": 76, "glow": True},
                {"text": "REAL FSRS-5 AI!", "color": [0.22, 0.96, 0.68], "y": 1140, "size": 80, "glow": True},
            ],
        },
        {
            "id": "04_victory",
            "text": "Ten minutes later? Zero to one hundred mastered, without even feeling like studying!",
            "speed": 1.16,
            "chunks": [
                {"text": "10 MINUTES LATER?", "color": [1.0, 1.0, 1.0], "y": 1500, "size": 74},
                {"text": "0 → 100 MASTERED!", "color": [0.22, 0.98, 0.64], "y": 1500, "size": 78, "glow": True},
                {"text": "DIDN'T EVEN FEEL", "color": [1.0, 1.0, 1.0], "y": 1500, "size": 74},
                {"text": "LIKE STUDYING!", "color": [1.0, 0.86, 0.22], "y": 1500, "size": 82, "glow": True},
            ],
        },
        {
            "id": "05_cta",
            "text": "Play free right now at lexorift dot com, link in bio!",
            "speed": 1.15,
            "chunks": [],
        },
    ]

    print("=== 1. Polishing 5 English Story Narration Lines (Gemini 3.8 TTS · Puck) ===")
    durs = {}
    wavs = {}
    for idx, item in enumerate(script_lines, start=1):
        raw_p = AUDIO_DIR / f"tts_{idx:02d}_raw.wav"
        clean_p = AUDIO_DIR / f"tts_{idx:02d}.wav"
        d = polish_story_tts(item["text"], raw_p, clean_p, speed=item["speed"])
        durs[item["id"]] = d
        wavs[item["id"]] = clean_p
        print(f"    {item['id']:12s}: {d:.2f}s (speed={item['speed']}x)")

    # 2. Schedule the 6-Scene Story Arc cleanly!
    s1_st = 0.08
    s1_en = s1_st + durs["01_stuck"]
    t_disc = round(s1_en + 0.24, 3)

    s2_st = round(t_disc + 0.14, 3)
    s2_en = s2_st + durs["02_discovery"]
    t_pc = round(s2_en + 0.22, 3)

    # Line 3 bridges Shot 3 (playing on PC monitor, first half) -> FLY-THROUGH -> Shot 4 (full-screen combat, second half!)
    s3_st = round(t_pc + 0.14, 3)
    s3_en = s3_st + durs["03_play"]
    t_fly = round(s3_st + durs["03_play"] * 0.47, 3)  # Fly straight into the monitor midway through Line 3!

    # Leave 0.80s golden breathing pocket at end of Shot 4 so real German studio pronunciation shines before Victory!
    t_vic = round(s3_en + 0.85, 3)
    s4_st = round(t_vic + 0.16, 3)
    s4_en = s4_st + durs["04_victory"]

    t_outro = round(s4_en + 0.30, 3)
    s5_st = round(t_outro + 0.18, 3)
    s5_en = s5_st + durs["05_cta"]
    total_dur = round(s5_en + 0.85, 3)

    starts = {
        "01_stuck": s1_st,
        "02_discovery": s2_st,
        "03_play": s3_st,
        "04_victory": s4_st,
        "05_cta": s5_st,
    }
    scheduled = []
    for item in script_lines:
        iid = item["id"]
        st = starts[iid]
        en = round(st + durs[iid], 3)
        scheduled.append({**item, "start": round(st, 3), "end": en, "dur": round(durs[iid], 3), "wav": wavs[iid]})

    marks = {
        "discovery": t_disc,
        "pcGaming": t_pc,
        "flyThrough": t_fly,
        "victory": t_vic,
        "outro": t_outro,
    }
    print("\n  [V5 Pixar Story Timeline]")
    for s in scheduled:
        print(f"    {s['id']:12s}: {s['start']:5.2f}s -> {s['end']:5.2f}s ({s['dur']:.2f}s)")
    print(f"    MARKS: {marks} | TOTAL = {total_dur:.2f}s")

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
            c_end = s["end"] + 0.12 if ci == len(chunks) - 1 else cur_t + span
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

    print("\n=== 2. Synthesizing Emotional Story Score + RPG XP & Level-Up SFX ===")
    music_wav = AUDIO_DIR / "story_score_v5.wav"
    sfx_wav = AUDIO_DIR / "story_sfx_v5.wav"
    xp_ticks = [
        t_disc + 0.95, t_disc + 1.85,
        t_pc + 0.40, t_pc + 1.15, t_pc + 1.90, t_pc + 2.60,
        t_fly + 0.55, t_fly + 1.25, t_fly + 1.95, t_fly + 2.65, t_fly + 3.30,
    ]
    xp_ticks = [t for t in xp_ticks if t < t_vic - 0.15]
    synth_story_score_and_sfx(total_dur, marks, xp_ticks, music_wav, sfx_wav)

    print("\n=== 3. Mixing Broadcast -14 LUFS Master Story Audio ===")
    master_audio_wav = AUDIO_DIR / "master_audio_v5_story.wav"
    combat_len = max(1.0, t_vic - t_fly)
    combat_audio_wav = AUDIO_DIR / "combat_audio_v5.wav"
    run_ffmpeg(
        [
            "-ss", "9.404", "-t", f"{combat_len:.3f}",
            "-i", str(CLEAN_GAMEPLAY), "-vn",
            "-ar", str(SAMPLE_RATE), "-ac", "2", str(combat_audio_wav),
        ],
        "slice combat gameplay audio",
    )

    inputs = ["-i", str(combat_audio_wav), "-i", str(music_wav), "-i", str(sfx_wav)]
    for s in scheduled:
        inputs.extend(["-i", str(s["wav"])])

    af = []
    c_ms = int(round(t_fly * 1000))
    af.append(f"[0:a]adelay={c_ms}|{c_ms},apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},volume=0.88[game_a]")
    af.append(f"[1:a]apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},volume=0.35[mus_a]")
    af.append(f"[2:a]apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},volume=0.74[sfx_a]")

    n_labels = []
    for i, s in enumerate(scheduled):
        ms = int(round(s["start"] * 1000))
        lbl = f"v{i}"
        af.append(f"[{3 + i}:a]adelay={ms}|{ms},volume=1.45[{lbl}]")
        n_labels.append(f"[{lbl}]")

    af.append(
        f"{''.join(n_labels)}amix=inputs={len(scheduled)}:duration=longest:normalize=0,"
        f"apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},"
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
        [*inputs, "-filter_complex", ";".join(af), "-map", "[aout]", "-ar", str(SAMPLE_RATE), "-ac", "2", str(master_audio_wav)],
        "mix master_audio_v5_story.wav",
    )
    print(f"  [Master Mix] Ready: {master_audio_wav} ({total_dur:.2f}s, {master_audio_wav.stat().st_size//1024} KB)")

    print("\n=== 4. Preparing 4 Pixar 3D Story Shots + Widescreen Monitor Clip + AE 2024 Script ===")
    prepare_story_gfx()

    # Create a crisp WIDESCREEN crop (1080x880 from y=250..1130) with setsar=1 (exact 1:1 square pixels!)
    # so AE ADBE Corner Pin locks onto TL/TR/BL/BR inner glass corners to the exact single pixel!
    monitor_clip = ASSETS_DIR / "monitor_widescreen_combat.mp4"
    run_ffmpeg(
        [
            "-ss", "9.50", "-t", "5.5",
            "-i", str(CLEAN_GAMEPLAY),
            "-vf", "crop=1080:880:0:250,scale=1080:1920,setsar=1,format=yuv420p",
            "-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-r", "60",
            str(monitor_clip),
        ],
        "build widescreen monitor gameplay clip",
    )

    gameplay_padded = ASSETS_DIR / "gameplay_en_padded.mp4"
    run_ffmpeg(
        [
            "-i", str(CLEAN_GAMEPLAY),
            "-vf", "tpad=stop_mode=clone:stop_duration=4.0,format=yuv420p",
            "-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-r", "60",
            str(gameplay_padded),
        ],
        "pad EN gameplay master",
    )

    manifest = {
        "totalDur": total_dur,
        "marks": marks,
        "monitorCorners": MONITOR_CORNERS,
        "captions": ae_captions,
        "files": {
            "shot1": (GFX_DIR / "story_01_stressed.jpg").resolve().as_posix(),
            "shot2": (GFX_DIR / "story_02_discovery.jpg").resolve().as_posix(),
            "shot3": (GFX_DIR / "story_03_gaming_pc.jpg").resolve().as_posix(),
            "shot4": (GFX_DIR / "story_04_victory.jpg").resolve().as_posix(),
            "gameplay": gameplay_padded.resolve().as_posix(),
            "monitorClip": monitor_clip.resolve().as_posix(),
            "masterAudio": master_audio_wav.resolve().as_posix(),
            "cloud1": (GFX_DIR / "cloud_w1.png").resolve().as_posix(),
            "cloud2": (GFX_DIR / "cloud_w2.png").resolve().as_posix(),
            "cloud3": (GFX_DIR / "cloud_w3.png").resolve().as_posix(),
            "cloud4": (GFX_DIR / "cloud_w4.png").resolve().as_posix(),
            "chipFound": (GFX_DIR / "chip_found_lexorift.png").resolve().as_posix(),
            "badgeLevelUp": (GFX_DIR / "badge_level_up.png").resolve().as_posix(),
            "xp1": (GFX_DIR / "xp_plus1.png").resolve().as_posix(),
            "xpCombo": (GFX_DIR / "xp_combo.png").resolve().as_posix(),
            "xp10": (GFX_DIR / "xp_10.png").resolve().as_posix(),
            "emblem": (GFX_DIR / "lexorift_emblem_badge.png").resolve().as_posix(),
            "ctaArrow": (GFX_DIR / "cta_arrow.png").resolve().as_posix(),
            "aepOut": (AE_DIR / "lexorift_viral_v5_story.aep").resolve().as_posix(),
            "aeRenderOut": (AE_DIR / "lexorift_viral_v5_story_raw.mov").resolve().as_posix(),
            "buildLog": (AE_DIR / "ae_build_log.txt").resolve().as_posix(),
        },
    }
    (AE_DIR / "ae_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    jsx_path = AE_DIR / "build_lexorift_viral_v5_story.jsx"
    write_ae_v5_story_jsx(manifest, jsx_path)

    print("\n=== ALL V5 PIXAR STORY ASSETS & AE 2024 SCRIPT READY ===")
    print(f"  Duration : {total_dur:.2f}s @ 60fps (1080x1920)")
    print(f"  AE Script: {jsx_path}")


if __name__ == "__main__":
    main()

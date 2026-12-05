#!/usr/bin/env python3
"""
三十分の灯 — Assembly script for 26 MiniMax H3 clips into final.mp4
Usage: python assemble.py ROOT
"""

import json
import math
import os
import platform
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ─── Constants ───────────────────────────────────────────────────────────────

FPS = 24
FRAMES_PER_CLIP = 170
TOTAL_CLIPS = 26
TOTAL_FRAMES = FRAMES_PER_CLIP * TOTAL_CLIPS  # 4420
WIDTH = 768
HEIGHT = 432
DURATION = TOTAL_FRAMES / FPS  # 184.1667 seconds

SAMPLE_RATE = 48000

# ─── Helpers ─────────────────────────────────────────────────────────────────


def run(cmd, check=True, capture=False):
    """Run subprocess with list args, return CompletedProcess."""
    kwargs = {}
    if capture:
        kwargs["stdout"] = subprocess.PIPE
        kwargs["stderr"] = subprocess.PIPE
    if check:
        result = subprocess.run(cmd, **kwargs)
        if result.returncode != 0:
            stderr_text = result.stderr.decode("utf-8", errors="replace") if result.stderr else ""
            raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{stderr_text}")
    else:
        result = subprocess.run(cmd, **kwargs)
    return result


def ffprobe_frame_count(path):
    """Get exact frame count from video stream."""
    result = run([
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-count_frames",
        "-show_entries", "stream=nb_read_frames",
        "-of", "csv=p=0",
        path
    ], capture=True)
    text = result.stdout.decode("utf-8").strip()
    return int(text)


def ffprobe_duration(path):
    """Get container duration in seconds."""
    result = run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "csv=p=0",
        path
    ], capture=True)
    return float(result.stdout.decode("utf-8").strip())


def ffprobe_audio_duration(path):
    """Get audio stream duration in seconds (0 if no audio)."""
    result = run([
        "ffprobe", "-v", "error",
        "-select_streams", "a:0",
        "-show_entries", "stream=duration",
        "-of", "csv=p=0",
        path
    ], capture=True)
    text = result.stdout.decode("utf-8").strip()
    if not text or text == "N/A":
        return 0.0
    return float(text)


def ffprobe_sample_count(path):
    """Get audio sample count."""
    result = run([
        "ffprobe", "-v", "error",
        "-select_streams", "a:0",
        "-count_packets",
        "-show_entries", "stream=nb_read_packets",
        "-of", "csv=p=0",
        path
    ], capture=True)
    text = result.stdout.decode("utf-8").strip()
    return int(text) if text else 0


# ─── Trim and Normalize Clips ────────────────────────────────────────────────


def trim_clip(src, dst, clip_idx):
    """
    Trim source clip to exactly 170 frames at 24fps, 768x432, with audio.
    Fails explicitly if fewer than 170 frames available.
    Pads audio with silence if shorter than video to guarantee exact duration.
    """
    # Probe frame count
    actual_frames = ffprobe_frame_count(src)
    if actual_frames < FRAMES_PER_CLIP:
        raise RuntimeError(
            f"Clip C{clip_idx+1:03d} has only {actual_frames} frames, "
            f"need {FRAMES_PER_CLIP}. Cannot pad — aborting."
        )

    # Calculate exact duration for 170 frames
    target_dur = FRAMES_PER_CLIP / FPS  # 170/24 = 7.08333...

    # Trim video to exact frame range, scale, pad audio to match video exactly
    vf = (
        f"trim=start_frame=0:end_frame={FRAMES_PER_CLIP},"
        f"setpts=PTS-STARTPTS,"
        f"scale={WIDTH}:{HEIGHT}:flags=lanczos"
    )
    # Pad audio to exact target duration to prevent -shortest cutting video frames
    af = (
        f"atrim=0:{target_dur},"
        f"asetpts=PTS-STARTPTS,"
        f"apad=whole_dur={target_dur}"
    )

    run([
        "ffmpeg", "-y",
        "-i", src,
        "-vf", vf,
        "-af", af,
        "-t", str(target_dur),
        "-r", str(FPS),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", str(SAMPLE_RATE),
        "-ac", "2",
        dst
    ])

    # Verify output frame count
    out_frames = ffprobe_frame_count(dst)
    if out_frames != FRAMES_PER_CLIP:
        raise RuntimeError(
            f"Clip C{clip_idx+1:03d} output has {out_frames} frames, expected {FRAMES_PER_CLIP}."
        )

    # Verify audio duration is close to target (within 50ms tolerance for AAC encoding)
    audio_dur = ffprobe_audio_duration(dst)
    if audio_dur > 0 and abs(audio_dur - target_dur) > 0.05:
        raise RuntimeError(
            f"Clip C{clip_idx+1:03d} audio duration {audio_dur:.4f}s "
            f"deviates from target {target_dur:.4f}s by more than 50ms."
        )


# ─── Audio Processing ────────────────────────────────────────────────────────


def normalize_clip_audio(src, dst):
    """
    Apply per-shot loudness normalization and click-suppressing edge fades.
    Uses ffmpeg loudnorm (light) and short afade edges.
    Pads audio to exact target duration to prevent duration mismatch.
    """
    target_dur = FRAMES_PER_CLIP / FPS
    fade_dur = 0.015  # 15ms edge fades to suppress clicks

    af = (
        f"loudnorm=I=-18:TP=-2:LRA=8:print_format=summary,"
        f"afade=t=in:st=0:d={fade_dur},"
        f"afade=t=out:st={target_dur - fade_dur}:d={fade_dur},"
        f"apad=whole_dur={target_dur}"
    )

    run([
        "ffmpeg", "-y",
        "-i", src,
        "-af", af,
        "-t", str(target_dur),
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", str(SAMPLE_RATE),
        "-ac", "2",
        dst
    ])


# ─── Ambient Bed Synthesis ───────────────────────────────────────────────────


def synthesize_ambient_bed(path, duration_s):
    """
    Synthesize a very quiet ambient bed: low-frequency room tone with subtle
    harmonic texture. Deterministic, using fixed seed.
    """
    np.random.seed(42)
    n_samples = int(duration_s * SAMPLE_RATE)

    # Base: very low rumble (room tone)
    t = np.linspace(0, duration_s, n_samples, endpoint=False)

    # Layer 1: filtered noise (brown noise approximation)
    white = np.random.randn(n_samples) * 0.01
    brown = np.cumsum(white)
    brown = brown / (np.max(np.abs(brown)) + 1e-9) * 0.008

    # Layer 2: very subtle sine drone at ~80Hz (building hum)
    drone = np.sin(2 * np.pi * 80 * t) * 0.003
    # Layer 3: slow amplitude modulation for organic feel
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t)

    bed = (brown + drone * lfo)

    # Gentle fade in/out over 3 seconds
    fade_samples = int(3.0 * SAMPLE_RATE)
    fade_in = np.linspace(0, 1, fade_samples) ** 2
    fade_out = np.linspace(1, 0, fade_samples) ** 2
    bed[:fade_samples] *= fade_in
    bed[-fade_samples:] *= fade_out

    # Write as WAV (stereo, identical channels)
    bed_stereo = np.column_stack([bed, bed])
    # Convert to int16
    audio_int16 = (bed_stereo * 32767).astype(np.int16)

    import wave
    with wave.open(str(path), 'w') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(audio_int16.tobytes())


# ─── Title and Credits Generation ────────────────────────────────────────────


def find_japanese_font():
    """Find a usable Japanese font on the system."""
    candidates = [
        # Windows
        "C:/Windows/Fonts/YuGothM.ttc",
        "C:/Windows/Fonts/meiryo.ttc",
        "C:/Windows/Fonts/msgothic.ttc",
        "C:/Windows/Fonts/YuMincho.ttc",
        "C:/Windows/Fonts/msgomin.ttc",
        # macOS
        "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
        "/System/Library/Fonts/Hiragino Sans GB font.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        # Linux
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    # Try fc-list
    try:
        result = subprocess.run(
            ["fc-list", ":lang=ja", "file"],
            capture_output=True, text=True
        )
        if result.returncode == 0 and result.stdout.strip():
            first_line = result.stdout.strip().split('\n')[0]
            path = first_line.split(':')[0].strip()
            if os.path.isfile(path):
                return path
    except Exception:
        pass
    return None


def resolve_japanese_font_name(font_path):
    """
    Resolve a real Japanese font family name from a font file path.
    On Windows, maps known font files to their registered family names.
    Falls back to reasonable defaults.
    """
    if font_path is None:
        return None

    path_lower = str(font_path).lower().replace("\\", "/")

    # Windows known mappings: file stem -> actual font family name
    windows_map = {
        "yugothm": "Yu Gothic",
        "yugothb": "Yu Gothic",
        "yugothl": "Yu Gothic Light",
        "yugothr": "Yu Gothic",
        "meiryo": "Meiryo",
        "meiryob": "Meiryo",
        "meiryoui": "Meiryo",
        "msgothic": "MS Gothic",
        "msgothic": "MS Gothic",
        "yumincho": "Yu Mincho",
        "msgomin": "MS Mincho",
        "notosanscjk": "Noto Sans CJK JP",
        "notosanscjkjp": "Noto Sans CJK JP",
        "arial unicode": "Arial Unicode MS",
    }

    # Extract filename stem for matching
    stem = Path(font_path).stem.lower()

    if stem in windows_map:
        return windows_map[stem]

    # Try fc-scan for family name
    try:
        result = subprocess.run(
            ["fc-scan", "--format", "%{family[0]}", str(font_path)],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip().split('\n')[0].strip()
    except Exception:
        pass

    # Try fc-list with file filter
    try:
        result = subprocess.run(
            ["fc-list", f"file={font_path}", "family"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0 and result.stdout.strip():
            family = result.stdout.strip().split('\n')[0].split(',')[0].strip()
            if family:
                return family
    except Exception:
        pass

    # Fallback: use the stem with basic cleanup
    name = Path(font_path).stem
    for suffix in ["-Regular", "-Bold", " Regular", " Bold"]:
        name = name.replace(suffix, "")
    return name


def render_title_frame(font_path, title_text, output_path):
    """Render a title card as a single-frame PNG (768x432)."""
    img = Image.new("RGBA", (WIDTH, HEIGHT), (10, 8, 15, 255))
    draw = ImageDraw.Draw(img)

    font_size = 48
    try:
        font = ImageFont.truetype(font_path, font_size)
    except Exception:
        font = ImageFont.load_default()

    # Center the title
    bbox = draw.textbbox((0, 0), title_text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (WIDTH - tw) // 2
    y = (HEIGHT - th) // 2

    # Draw with slight glow
    for offset in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        draw.text((x + offset[0], y + offset[1]), title_text,
                  font=font, fill=(180, 120, 60, 100))
    draw.text((x, y), title_text, font=font, fill=(240, 220, 190, 255))

    img.save(str(output_path), "PNG")


def render_credits_frame(font_path, credits_lines, output_path):
    """Render credits as a single-frame PNG."""
    img = Image.new("RGBA", (WIDTH, HEIGHT), (10, 8, 15, 255))
    draw = ImageDraw.Draw(img)

    font_size = 20
    try:
        font = ImageFont.truetype(font_path, font_size)
    except Exception:
        font = ImageFont.load_default()

    total_height = len(credits_lines) * (font_size + 10)
    y_start = (HEIGHT - total_height) // 2

    for i, line in enumerate(credits_lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        x = (WIDTH - tw) // 2
        y = y_start + i * (font_size + 10)
        draw.text((x, y), line, font=font, fill=(200, 190, 175, 230))

    img.save(str(output_path), "PNG")


# ─── ASS Subtitle Generation ─────────────────────────────────────────────────


def generate_ass(subtitles_path, title_text, credits_lines, font_name):
    """
    Generate ASS subtitle file with title overlay (first 5 seconds)
    and credits overlay (last 9 seconds, DURATION-10.0 to DURATION-1.0).
    Each credit card is displayed for ~3 seconds with fad(400,400).
    """
    title_start = 0.5
    title_end = 4.5
    credits_start = DURATION - 10.0
    credits_end = DURATION - 1.0

    ass_content = f"""[Script Info]
Title: 三十分の灯
ScriptType: v4.00+
PlayResX: {WIDTH}
PlayResY: {HEIGHT}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,{font_name},42,&H00BEB4F0,&H00000000,&H00000000,&H80000000,0,0,0,0,100,100,2,0,1,1,0,5,20,20,20,133
Style: Credits,{font_name},22,&H00AFAFA0,&H00000000,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,1.5,0,5,20,20,20,133

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,{format_ass_time(title_start)},{format_ass_time(title_end)},Title,,0,0,0,,{{\\fad(1500,1500)}}{title_text}
"""

    # Add credits lines — each card gets an equal share of the total window
    total_window = credits_end - credits_start  # 9.0 seconds
    num_cards = len(credits_lines)
    card_duration = total_window / num_cards  # 3.0s for 3 cards

    for i, line in enumerate(credits_lines):
        line_start = credits_start + i * card_duration
        line_end = line_start + card_duration
        ass_content += f"Dialogue: 0,{format_ass_time(line_start)},{format_ass_time(line_end)},Credits,,0,0,0,,{{\\fad(400,400)}}{line}\n"

    with open(str(subtitles_path), 'w', encoding='utf-8') as f:
        f.write(ass_content)


def format_ass_time(seconds):
    """Format seconds as H:MM:SS.cc for ASS."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    cs = int((seconds - int(seconds)) * 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


# ─── Main Assembly ───────────────────────────────────────────────────────────


def main():
    if len(sys.argv) != 2:
        print("Usage: python assemble.py ROOT", file=sys.stderr)
        sys.exit(1)

    root = Path(sys.argv[1]).resolve()
    clips_dir = root / "clips"
    screenplay_path = root / "screenplay.json"

    if not clips_dir.is_dir():
        raise RuntimeError(f"Clips directory not found: {clips_dir}")
    if not screenplay_path.is_file():
        raise RuntimeError(f"Screenplay not found: {screenplay_path}")

    # Load screenplay
    with open(screenplay_path, 'r', encoding='utf-8') as f:
        screenplay = json.load(f)

    title_text = screenplay.get("title", "三十分の灯")

    # Credits — 3 multi-line cards over DURATION-10.0 to DURATION-1.0 (9s total, ~3s each)
    credits_lines = [
        "原作・脚本・監督　Qwen4\\N音響デザイン　Qwen4",
        "映像生成　MiniMax H3\\N全26カット",
        "三十分の灯\\N── 終 ──",
    ]

    # Create temporary workspace
    tmp_dir = Path(tempfile.mkdtemp(prefix="sanjuppouno_"))
    trimmed_dir = tmp_dir / "trimmed"
    normalized_dir = tmp_dir / "normalized"
    trimmed_dir.mkdir()
    normalized_dir.mkdir()

    try:
        print("=== Phase 1: Trim and scale clips ===")
        trimmed_paths = []
        for i in range(TOTAL_CLIPS):
            clip_num = i + 1
            src = clips_dir / f"C{clip_num:03d}.mp4"
            dst = trimmed_dir / f"C{clip_num:03d}.mp4"

            if not src.is_file():
                raise RuntimeError(f"Missing clip: {src}")

            print(f"  Trimming C{clip_num:03d}...")
            trim_clip(str(src), str(dst), i)
            trimmed_paths.append(str(dst))

        print("=== Phase 2: Normalize audio ===")
        normalized_paths = []
        for i in range(TOTAL_CLIPS):
            clip_num = i + 1
            src = trimmed_dir / f"C{clip_num:03d}.mp4"
            dst = normalized_dir / f"C{clip_num:03d}.mp4"

            print(f"  Normalizing C{clip_num:03d}...")
            normalize_clip_audio(str(src), str(dst))
            normalized_paths.append(str(dst))

        print("=== Phase 3: Synthesize ambient bed ===")
        bed_path = tmp_dir / "ambient_bed.wav"
        synthesize_ambient_bed(bed_path, DURATION)
        print("  Ambient bed synthesized.")

        print("=== Phase 4: Concatenate clips ===")
        concat_list = tmp_dir / "concat.txt"
        with open(concat_list, 'w', encoding='utf-8') as f:
            for p in normalized_paths:
                # Use forward slashes for ffmpeg compatibility
                f.write(f"file '{Path(p).as_posix()}'\n")

        concatenated = tmp_dir / "concatenated.mp4"
        run([
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_list),
            "-c", "copy",
            str(concatenated)
        ])

        # Verify total frame count
        total_frames = ffprobe_frame_count(str(concatenated))
        if total_frames != TOTAL_FRAMES:
            raise RuntimeError(
                f"Concatenated video has {total_frames} frames, expected {TOTAL_FRAMES}."
            )
        print(f"  Concatenation verified: {total_frames} frames.")

        print("=== Phase 5: Mix ambient bed ===")
        with_bed = tmp_dir / "with_bed.mp4"
        # Mix the quiet bed underneath the native audio
        # Bed at -30dB relative, native audio dominant
        run([
            "ffmpeg", "-y",
            "-i", str(concatenated),
            "-i", str(bed_path),
            "-filter_complex",
            "[1:a]volume=0.08[bed];[0:a][bed]amix=inputs=2:duration=first:dropout_transition=3[aout]",
            "-map", "0:v",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", str(SAMPLE_RATE),
            "-ac", "2",
            str(with_bed)
        ])

        print("=== Phase 6: Generate subtitles (title + credits) ===")
        font_path = find_japanese_font()
        if font_path:
            font_name = resolve_japanese_font_name(font_path)
            if not font_name:
                font_name = "Noto Sans CJK JP"
        else:
            print("  WARNING: No Japanese font found. Using fallback.")
            font_name = "Noto Sans CJK JP"

        # On Windows, also try to provide the font directory for libass
        fontsdir = None
        if platform.system() == "Windows" and font_path:
            fontsdir = str(Path(font_path).parent)

        ass_path = tmp_dir / "subtitles.ass"
        generate_ass(ass_path, title_text, credits_lines, font_name)
        print(f"  ASS subtitles generated. Font: {font_name}")

        print("=== Phase 7: Final encode ===")
        # Burn subtitles and produce final output
        # Use ass filter for subtitle rendering
        final_output = root / "final.mp4"

        # Escape path for ffmpeg filter on Windows
        # libavfilter unescapes single backslash once before the ass filter parses
        # key=value options, so we need double-backslash before colon so the filter
        # string receives C\\:/... which becomes C:/... after one unescape pass.
        ass_escaped = str(ass_path).replace("\\", "/").replace(":", "\\\\:")

        # Build filter string with optional fontsdir for libass
        if fontsdir:
            fontsdir_escaped = fontsdir.replace("\\", "/").replace(":", "\\\\:")
            vf_filter = f"ass={ass_escaped}:fontsdir={fontsdir_escaped}"
        else:
            vf_filter = f"ass={ass_escaped}"

        run([
            "ffmpeg", "-y",
            "-i", str(with_bed),
            "-vf", vf_filter,
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", str(SAMPLE_RATE),
            "-ac", "2",
            "-movflags", "+faststart",
            "-r", str(FPS),
            str(final_output)
        ])

        # Final verification
        final_frames = ffprobe_frame_count(str(final_output))
        if final_frames != TOTAL_FRAMES:
            raise RuntimeError(
                f"Final output has {final_frames} frames, expected {TOTAL_FRAMES}."
            )

        final_dur = ffprobe_duration(str(final_output))
        print(f"\n=== SUCCESS ===")
        print(f"  Output: {final_output}")
        print(f"  Frames: {final_frames}")
        print(f"  Duration: {final_dur:.2f}s ({final_dur/60:.1f} min)")
        print(f"  Resolution: {WIDTH}x{HEIGHT}")
        print(f"  FPS: {FPS}")

    finally:
        # Cleanup temporary files
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
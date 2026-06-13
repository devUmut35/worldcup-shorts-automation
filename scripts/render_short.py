from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


try:
    from PIL import Image, ImageDraw, ImageFont
except ModuleNotFoundError as exc:
    raise SystemExit(
        "Missing Pillow. Install dependencies with: py -m pip install -r requirements.txt"
    ) from exc


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PACKET = ROOT / "output" / "production_packets" / "001_dunya_kupasi_tarihindeki_en_buyuk_surprizlerden_biri.json"
RENDERS_DIR = ROOT / "output" / "renders"
ASSETS_DIR = ROOT / "output" / "render_assets"
PHOTO_ROOT = ROOT / "assets" / "photos"
PHOTO_ATTRIBUTION = PHOTO_ROOT / "ATTRIBUTION.md"
EDITORIAL_ROOT = ROOT / "assets" / "editorial_visuals"

WIDTH = 1080
HEIGHT = 1920
FPS = 24
FONT_REGULAR = Path("C:/Windows/Fonts/arial.ttf")
FONT_BOLD = Path("C:/Windows/Fonts/arialbd.ttf")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
PALETTES = {
    "fact": {"accent": (242, 231, 86), "line": (70, 188, 133), "panel": (9, 39, 35)},
    "format": {"accent": (255, 212, 79), "line": (85, 170, 210), "panel": (13, 34, 48)},
    "stadium": {"accent": (255, 196, 92), "line": (111, 199, 146), "panel": (30, 38, 35)},
    "final": {"accent": (255, 218, 99), "line": (96, 176, 220), "panel": (22, 33, 54)},
    "map": {"accent": (205, 244, 104), "line": (92, 205, 160), "panel": (11, 42, 37)},
    "matchday": {"accent": (255, 214, 82), "line": (235, 73, 73), "panel": (24, 31, 38)},
}


@dataclass
class Segment:
    start: float
    end: float
    purpose: str
    voiceover: str
    captions: list[str]
    animation: str
    visual_asset: str | None = None


def parse_time_range(value: str) -> tuple[float, float]:
    start, end = value.split("-")
    return float(start), float(end)


def load_packet(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def packet_to_segments(packet: dict) -> list[Segment]:
    segments = []
    for scene in packet["scenes"]:
        start, end = parse_time_range(scene["time"])
        captions = scene["caption"]
        if isinstance(captions, str):
            captions = [captions]
        segments.append(
            Segment(
                start=start,
                end=end,
                purpose=scene["purpose"],
                voiceover=scene["voiceover"],
                captions=captions,
                animation=scene["animation"],
                visual_asset=scene.get("visual_asset"),
            )
        )
    return segments


def build_voiceover_text(packet: dict, segments: list[Segment]) -> str:
    parts = []
    for segment in segments:
        parts.append(segment.voiceover)
    return " ".join(parts)


async def synthesize_edge_tts(text: str, output_path: Path, voice: str, rate: str) -> bool:
    try:
        import edge_tts
    except ModuleNotFoundError:
        return False

    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(str(output_path))
    return output_path.exists() and output_path.stat().st_size > 0


def synthesize_windows_tts(text: str, output_path: Path) -> None:
    text_path = output_path.with_suffix(".txt")
    ps_path = output_path.with_suffix(".ps1")
    text_path.write_text(text, encoding="utf-8")
    ps_path.write_text(
        "\n".join(
            [
                "Add-Type -AssemblyName System.Speech",
                "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer",
                "$s.Rate = 1",
                "$s.Volume = 100",
                f"$s.SetOutputToWaveFile('{escape_ps_path(output_path)}')",
                f"$text = [IO.File]::ReadAllText('{escape_ps_path(text_path)}')",
                "$s.Speak($text)",
                "$s.Dispose()",
            ]
        ),
        encoding="utf-8",
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps_path)],
        check=True,
    )


def escape_ps_path(path: Path) -> str:
    return str(path.resolve()).replace("'", "''")


def synthesize_elevenlabs_tts(text: str, output_path: Path, voice_id: str | None, model_id: str) -> None:
    api_key = os.getenv("ELEVENLABS_API_KEY")
    selected_voice = voice_id or os.getenv("ELEVENLABS_VOICE_ID")
    if not api_key:
        raise SystemExit("ELEVENLABS_API_KEY is missing.")
    if not selected_voice:
        raise SystemExit("Set ELEVENLABS_VOICE_ID or pass --elevenlabs-voice-id.")

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{selected_voice}?output_format=mp3_44100_128"
    payload = json.dumps(
        {
            "text": text,
            "model_id": model_id,
            "voice_settings": {
                "stability": 0.42,
                "similarity_boost": 0.82,
                "style": 0.28,
                "use_speaker_boost": True,
            },
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            output_path.write_bytes(response.read())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"ElevenLabs TTS failed: {exc.code} {body}") from exc


def synthesize_piper_tts(text: str, output_path: Path, model_path: Path) -> None:
    piper_exe = ROOT / "tools" / "piper" / "piper" / "piper.exe"
    if not piper_exe.exists():
        raise SystemExit(f"Piper executable not found: {piper_exe}")
    if not model_path.exists():
        raise SystemExit(f"Piper model not found: {model_path}")

    wav_path = output_path.with_suffix(".wav")
    subprocess.run(
        [
            str(piper_exe),
            "--model",
            str(model_path),
            "--output_file",
            str(wav_path),
        ],
        input=text.encode("utf-8"),
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(wav_path), "-codec:a", "libmp3lame", "-q:a", "3", str(output_path)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def synthesize_voice(
    text: str,
    output_path: Path,
    voice: str,
    provider: str,
    elevenlabs_voice_id: str | None,
    elevenlabs_model: str,
    piper_model: Path,
    edge_rate: str,
) -> None:
    if provider == "elevenlabs":
        synthesize_elevenlabs_tts(text, output_path, elevenlabs_voice_id, elevenlabs_model)
        return
    if provider == "piper":
        synthesize_piper_tts(text, output_path, piper_model)
        return

    for attempt in range(3):
        try:
            edge_ok = asyncio.run(synthesize_edge_tts(text, output_path, voice, edge_rate))
            if edge_ok:
                return
        except Exception as exc:
            print(f"edge-tts failed on attempt {attempt + 1}: {exc}")
            if output_path.exists():
                output_path.unlink()
            time.sleep(2 + attempt * 2)

    wav_path = output_path.with_suffix(".wav")
    synthesize_windows_tts(text, wav_path)
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(wav_path), "-codec:a", "libmp3lame", "-q:a", "3", str(output_path)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def probe_duration(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(result.stdout.strip())


def render_frames(packet: dict, segments: list[Segment], frame_dir: Path, duration: float) -> None:
    frame_dir.mkdir(parents=True, exist_ok=True)
    total_frames = int(math.ceil(duration * FPS))
    fonts = {
        "title": load_font(FONT_BOLD, 54),
        "label": load_font(FONT_BOLD, 34),
        "caption": load_font(FONT_BOLD, 78),
        "small": load_font(FONT_REGULAR, 28),
        "number": load_font(FONT_BOLD, 92),
    }

    for frame_index in range(total_frames):
        t = frame_index / FPS
        segment = segment_at(segments, t)
        progress = scene_progress(segment, t)
        image = draw_frame(packet, segment, progress, t, duration, fonts)
        image.save(frame_dir / f"frame_{frame_index:05d}.jpg", quality=92)


def draw_frame(packet: dict, segment: Segment, progress: float, t: float, duration: float, fonts: dict) -> Image.Image:
    palette = get_palette(packet)
    image = build_background(packet, segment, t, palette)
    draw = ImageDraw.Draw(image)

    draw_header(draw, packet, palette)
    draw_scene_visual(draw, packet, segment, progress, t, palette)
    draw_caption(draw, active_caption(segment, progress), palette)
    draw_footer(draw, packet, t, duration, palette)
    return image


def build_background(packet: dict, segment: Segment, t: float, palette: dict) -> Image.Image:
    photo_path = find_photo(packet, segment, t)
    if photo_path:
        image = photo_background(photo_path, t, palette)
        return image

    image = Image.new("RGB", (WIDTH, HEIGHT), "#07130f")
    draw = ImageDraw.Draw(image)
    draw_background(draw, t, palette)
    return image


def draw_background(draw: ImageDraw.ImageDraw, t: float, palette: dict) -> None:
    accent = palette["line"]
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(5 + accent[0] * 0.05 * ratio)
        g = int(16 + accent[1] * 0.16 * ratio)
        b = int(17 + accent[2] * 0.12 * ratio)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))

    for i in range(22):
        x = int((i * 83 + t * 24) % (WIDTH + 160)) - 80
        y = int(220 + ((i * 137) % 1280))
        color = tuple(max(0, int(channel * (0.35 if i % 2 else 0.25))) for channel in accent)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=color)


def photo_background(photo_path: Path, t: float, palette: dict) -> Image.Image:
    base = load_cover_image(str(photo_path))
    zoom = 1.04
    zoomed = base.resize((int(WIDTH * zoom), int(HEIGHT * zoom)), Image.Resampling.LANCZOS)
    max_x = zoomed.width - WIDTH
    max_y = zoomed.height - HEIGHT
    x = int((math.sin(t * 0.18) + 1) * 0.5 * max_x)
    y = int((math.cos(t * 0.14) + 1) * 0.5 * max_y)
    image = zoomed.crop((x, y, x + WIDTH, y + HEIGHT))

    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (2, 10, 10, 145))
    image = Image.alpha_composite(image.convert("RGBA"), overlay)
    vignette = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    vdraw = ImageDraw.Draw(vignette)
    for i in range(180):
        alpha = int(i * 0.95)
        vdraw.rectangle((i, i, WIDTH - i, HEIGHT - i), outline=(0, 0, 0, max(0, 170 - alpha // 2)), width=2)
    image = Image.alpha_composite(image, vignette)

    tint = Image.new("RGBA", (WIDTH, HEIGHT), (*palette["panel"], 55))
    return Image.alpha_composite(image, tint).convert("RGB")


@lru_cache(maxsize=24)
def load_cover_image(path: str) -> Image.Image:
    image = Image.open(path).convert("RGB")
    scale = max(WIDTH / image.width, HEIGHT / image.height)
    resized = image.resize((int(image.width * scale) + 2, int(image.height * scale) + 2), Image.Resampling.LANCZOS)
    left = max(0, (resized.width - WIDTH) // 2)
    top = max(0, (resized.height - HEIGHT) // 2)
    return resized.crop((left, top, left + WIDTH, top + HEIGHT))


def find_photo(packet: dict, segment: Segment | None = None, t: float | None = None) -> Path | None:
    editorial = find_editorial_visual(packet, segment, t)
    if editorial:
        return editorial

    language = packet.get("language", "misc")
    candidates = [
        PHOTO_ROOT / language / packet.get("id", ""),
        PHOTO_ROOT / language / safe_filename(title_filename(packet)),
        PHOTO_ROOT / "shared" / packet.get("format", ""),
        PHOTO_ROOT / "shared",
    ]
    for directory in candidates:
        if not directory.exists():
            continue
        files = sorted(path for path in directory.iterdir() if path.suffix.lower() in IMAGE_EXTENSIONS)
        if files:
            return files[0]
    return None


def find_editorial_visual(packet: dict, segment: Segment | None, t: float | None) -> Path | None:
    if segment and segment.visual_asset:
        path = resolve_asset_path(segment.visual_asset)
        if path.exists():
            return path

    visuals = packet.get("editorial_visuals") or []
    if not visuals:
        return None
    for item in visuals:
        path_value = item.get("path") if isinstance(item, dict) else str(item)
        if not path_value:
            continue
        start = float(item.get("start", -1)) if isinstance(item, dict) else -1
        end = float(item.get("end", 10**9)) if isinstance(item, dict) else 10**9
        if t is not None and start >= 0 and not (start <= t < end):
            continue
        path = resolve_asset_path(path_value)
        if path.exists():
            return path
    return None


def resolve_asset_path(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return ROOT / path


def get_palette(packet: dict) -> dict:
    return PALETTES.get(packet.get("format", "fact"), PALETTES["fact"])


def dim_color(color: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(channel * factor))) for channel in color)


def draw_text_shadow(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    offset: int = 3,
) -> None:
    x, y = xy
    draw.text((x + offset, y + offset), text, font=font, fill=(0, 0, 0))
    draw.text((x, y), text, font=font, fill=fill)


def draw_pitch(draw: ImageDraw.ImageDraw, t: float, palette: dict) -> None:
    left = 74
    top = 360
    right = WIDTH - 74
    bottom = 1270
    line = palette["line"]
    dim = tuple(max(0, int(channel * 0.52)) for channel in line)
    draw.rounded_rectangle((left, top, right, bottom), radius=28, outline=line, width=5)
    draw.line((left, (top + bottom) / 2, right, (top + bottom) / 2), fill=dim, width=4)
    draw.ellipse((WIDTH / 2 - 126, (top + bottom) / 2 - 126, WIDTH / 2 + 126, (top + bottom) / 2 + 126), outline=dim, width=4)
    draw.rectangle((WIDTH / 2 - 160, top, WIDTH / 2 + 160, top + 112), outline=dim, width=4)
    draw.rectangle((WIDTH / 2 - 160, bottom - 112, WIDTH / 2 + 160, bottom), outline=dim, width=4)

    pulse = int(14 + 10 * (math.sin(t * 3.0) + 1))
    draw.ellipse((WIDTH / 2 - pulse, (top + bottom) / 2 - pulse, WIDTH / 2 + pulse, (top + bottom) / 2 + pulse), fill=palette["accent"])


def draw_header(draw: ImageDraw.ImageDraw, packet: dict, palette: dict) -> None:
    draw_text_shadow(
        draw,
        (74, 82),
        packet["channel"].upper(),
        load_font(FONT_BOLD, 34),
        fill=dim_color(palette["accent"], 1.05),
        offset=3,
    )
    topic = wrap_text(packet["topic"], load_font(FONT_BOLD, 54), WIDTH - 148, max_lines=2)
    y = 134
    for line in topic:
        draw_text_shadow(draw, (74, y), line, load_font(FONT_BOLD, 54), fill=(245, 248, 236), offset=4)
        y += 62


def draw_scene_visual(draw: ImageDraw.ImageDraw, packet: dict, segment: Segment, progress: float, t: float, palette: dict) -> None:
    video_format = packet.get("format", "fact")
    facts = packet.get("facts", [])

    if video_format == "format":
        draw_format_board(draw, packet, segment, progress, facts, palette)
    elif video_format == "stadium":
        draw_stadium_story(draw, segment, progress, facts, t, palette)
    elif video_format == "final":
        draw_final_stage(draw, packet, segment, progress, facts, t, palette)
    elif video_format == "map":
        draw_host_map(draw, segment, progress, facts, t, palette)
    elif video_format == "matchday":
        draw_matchday_story(draw, packet, segment, progress, facts, t, palette)
    else:
        draw_fact_stack(draw, segment, progress, facts, t, palette)


def draw_big_number(draw: ImageDraw.ImageDraw, number: str, label: str, progress: float, palette: dict) -> None:
    scale = 0.9 + 0.1 * ease_out(progress)
    x = int(110 + 18 * math.sin(progress * math.pi))
    y = 620
    draw.rounded_rectangle((x + 12, y + 16, x + 312, y + 246), radius=28, fill=(0, 0, 0), width=0)
    draw.rounded_rectangle((x, y, x + 300, y + 230), radius=28, fill=palette["accent"], outline=(255, 255, 255), width=3)
    draw.text((x + 42, y + 36), number, font=load_font(FONT_BOLD, int(110 * scale)), fill=(7, 22, 19))
    draw.text((x + 42, y + 150), label.upper(), font=load_font(FONT_BOLD, 26), fill=(7, 22, 19))


def draw_fact_stack(draw: ImageDraw.ImageDraw, segment: Segment, progress: float, facts: list[str], t: float, palette: dict) -> None:
    draw_pitch(draw, t, palette)
    shown = max(1, min(len(facts) or 1, int(progress * 4) + 1))
    if not facts:
        facts = ["Fact"]

    for index, fact in enumerate(facts[:shown]):
        x = 94 + index * 230
        y = 1270 - index * 42
        card_w = 205
        card_h = 126
        draw.rounded_rectangle((x + 8, y + 10, x + card_w + 8, y + card_h + 10), radius=20, fill=(0, 0, 0), width=0)
        draw.rounded_rectangle((x, y, x + card_w, y + card_h), radius=20, fill=palette["panel"], outline=palette["accent"], width=3)
        headline, label = split_fact(fact)
        draw.text((x + 22, y + 20), headline, font=load_font(FONT_BOLD, 42), fill=(248, 250, 237))
        draw.text((x + 22, y + 76), label.upper(), font=load_font(FONT_BOLD, 20), fill=dim_color(palette["line"], 1.15))

    if segment.purpose == "hook":
        draw_big_number(draw, "01", localized_label("detay", "detail", facts), progress, palette)


def draw_format_board(draw: ImageDraw.ImageDraw, packet: dict, segment: Segment, progress: float, facts: list[str], palette: dict) -> None:
    left = 94
    top = 420
    cell_w = 210
    cell_h = 122
    rows = ["A", "B", "C", "D"]
    columns = ["1", "2", "3", "+"]
    reveal = max(1, int(progress * 16))

    title = "GRUP FORMATI" if packet.get("language") == "tr" else "GROUP FORMAT"
    draw_text_shadow(draw, (left, top - 58), title, load_font(FONT_BOLD, 34), fill=dim_color(palette["line"], 1.15), offset=3)
    for row_index, row in enumerate(rows):
        for col_index, column in enumerate(columns):
            index = row_index * len(columns) + col_index
            x = left + col_index * (cell_w + 18)
            y = top + row_index * (cell_h + 18)
            active = index < reveal
            fill = palette["accent"] if active and col_index == 3 else palette["panel"]
            outline = palette["accent"] if active else dim_color(palette["line"], 0.65)
            draw.rounded_rectangle((x, y, x + cell_w, y + cell_h), radius=18, fill=fill, outline=outline, width=3)
            color = (7, 22, 19) if fill == palette["accent"] else (248, 250, 237)
            draw.text((x + 24, y + 28), f"{row}{column}", font=load_font(FONT_BOLD, 44), fill=color)

    labels = facts or ["12 groups", "4 teams", "top two", "best thirds"]
    for index, label in enumerate(labels[:4]):
        x = 92 + index * 238
        y = 1074
        card_w = 212
        card_h = 122
        draw.rounded_rectangle((x, y, x + card_w, y + card_h), radius=18, fill=dim_color(palette["panel"], 0.82), outline=dim_color(palette["line"], 0.7), width=2)
        font_size = 22
        lines = []
        while font_size >= 15:
            font = load_font(FONT_BOLD, font_size)
            lines = wrap_text(label.upper(), font, card_w - 24, max_lines=3)
            if all(text_width(line, font) <= card_w - 24 for line in lines):
                break
            font_size -= 2
        line_y = y + 15
        for line in lines[:3]:
            draw.text((x + 12, line_y), line, font=load_font(FONT_BOLD, font_size), fill=(248, 250, 237))
            line_y += int(font_size * 1.15)


def draw_stadium_story(draw: ImageDraw.ImageDraw, segment: Segment, progress: float, facts: list[str], t: float, palette: dict) -> None:
    cx = WIDTH // 2
    base_y = 900
    glow = int(30 + 25 * math.sin(t * 2.0))

    for ring in range(4):
        pad = ring * 42 + glow
        draw.ellipse(
            (cx - 310 - pad, base_y - 170 - pad, cx + 310 + pad, base_y + 170 + pad),
            outline=dim_color(palette["line"], 0.45 + ring * 0.16),
            width=4,
        )

    draw.rounded_rectangle((190, 760, 890, 1038), radius=120, fill=palette["panel"], outline=palette["accent"], width=5)
    draw.rectangle((260, 860, 820, 1030), fill=dim_color(palette["panel"], 0.62))
    draw.arc((255, 665, 825, 1095), 180, 360, fill=palette["accent"], width=6)
    draw_text_shadow(draw, (305, 884), "MEXICO CITY", load_font(FONT_BOLD, 52), fill=(248, 250, 237), offset=3)

    timeline = facts or ["1970", "1986", "2026"]
    visible = max(1, int(progress * len(timeline)) + 1)
    start_x = 160
    y = 1210
    draw.line((start_x, y, WIDTH - start_x, y), fill=palette["line"], width=6)
    for index, item in enumerate(timeline[:visible]):
        x = start_x + index * ((WIDTH - start_x * 2) / max(1, len(timeline) - 1))
        draw.ellipse((x - 22, y - 22, x + 22, y + 22), fill=palette["accent"])
        draw_text_shadow(draw, (x - 46, y + 42), item.upper(), load_font(FONT_BOLD, 26), fill=(248, 250, 237), offset=2)


def draw_final_stage(draw: ImageDraw.ImageDraw, packet: dict, segment: Segment, progress: float, facts: list[str], t: float, palette: dict) -> None:
    horizon = 1020
    draw.rectangle((0, horizon, WIDTH, 1270), fill=dim_color(palette["panel"], 0.65))
    buildings = [(90, 760, 170), (190, 690, 130), (320, 830, 220), (580, 720, 150), (730, 810, 210), (890, 660, 120)]
    for x, top, w in buildings:
        draw.rounded_rectangle((x, top, x + w, horizon), radius=8, fill=palette["panel"], outline=dim_color(palette["line"], 0.7), width=2)
        for wy in range(top + 38, horizon - 20, 58):
            draw.rectangle((x + 28, wy, x + w - 28, wy + 10), fill=palette["accent"])

    date = "19 TEMMUZ" if "tr" in str(facts).lower() or "TEMMUZ" in str(facts).upper() else "JULY 19"
    if facts:
        date = facts[0].upper() if "temmuz" in facts[0].lower() or "july" in facts[0].lower() else date
    draw.rounded_rectangle((177, 534, 927, 724), radius=36, fill=(0, 0, 0), width=0)
    draw.rounded_rectangle((165, 520, 915, 710), radius=36, fill=palette["accent"], outline=(255, 255, 255), width=4)
    draw.text((220, 570), date, font=load_font(FONT_BOLD, 78), fill=(7, 22, 19))
    label = "FİNAL SAHNESİ" if packet.get("language") == "tr" else "FINAL STAGE"
    draw_text_shadow(draw, (210, 1110), label, load_font(FONT_BOLD, 58), fill=(248, 250, 237), offset=4)


def draw_host_map(draw: ImageDraw.ImageDraw, segment: Segment, progress: float, facts: list[str], t: float, palette: dict) -> None:
    points = [
        ("VAN", 220, 590),
        ("TOR", 520, 710),
        ("MEX", 460, 1120),
        ("LA", 170, 930),
        ("NY", 750, 805),
        ("MIA", 805, 1120),
        ("DAL", 545, 1010),
        ("SEA", 190, 660),
    ]
    draw.line(
        [(160, 650), (310, 560), (520, 690), (800, 770), (830, 1120), (540, 1040), (460, 1135), (170, 930), (160, 650)],
        fill=palette["line"],
        width=6,
    )
    visible = max(1, int(progress * len(points)) + 1)
    for index, (label, x, y) in enumerate(points[:visible]):
        radius = 24 + int(5 * math.sin(t * 3 + index))
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=palette["accent"])
        draw_text_shadow(draw, (x + 28, y - 16), label, load_font(FONT_BOLD, 28), fill=(248, 250, 237), offset=2)

    badges = facts or ["3 countries", "16 cities"]
    for index, fact in enumerate(badges[:3]):
        x = 110 + index * 300
        y = 1240
        draw.rounded_rectangle((x, y, x + 260, y + 90), radius=20, fill=palette["panel"], outline=palette["accent"], width=3)
        draw.text((x + 22, y + 28), fact.upper(), font=load_font(FONT_BOLD, 26), fill=(248, 250, 237))


def draw_matchday_story(draw: ImageDraw.ImageDraw, packet: dict, segment: Segment, progress: float, facts: list[str], t: float, palette: dict) -> None:
    language = packet.get("language", "en")
    score = packet.get("score", {})
    scoreline = score.get("line", "MEX 2-0 RSA")
    match_label = score.get("label", "Mexico 2-0 South Africa")

    if segment.purpose == "hook":
        draw_red_card_stack(draw, progress, palette)
        title = "3 KIRMIZI KART" if language == "tr" else "3 RED CARDS"
        draw_center_banner(draw, title, 1110, palette)
    elif segment.purpose == "context":
        draw_score_plate(draw, scoreline, match_label, palette)
    elif segment.purpose == "first proof":
        draw_match_events(draw, packet.get("events", facts), progress, palette)
    elif segment.purpose == "story turn":
        draw_red_card_stack(draw, min(1, progress + 0.18), palette)
        label = "AÇILIŞ MAÇI KAOSA DÖNDÜ" if language == "tr" else "THE OPENER TURNED CHAOTIC"
        draw_center_banner(draw, label, 1150, palette)
    else:
        draw_score_plate(draw, scoreline, match_label, palette)
        label = "Meksika kazandı, kartlar konuşuldu" if language == "tr" else "Mexico won, the cards took over"
        draw_center_banner(draw, label.upper(), 1240, palette, font_size=38)


def draw_red_card_stack(draw: ImageDraw.ImageDraw, progress: float, palette: dict) -> None:
    base_x = 205
    base_y = 610
    card_w = 190
    card_h = 285
    labels = ["1", "2", "3"]
    for index, label in enumerate(labels):
        reveal = max(0.0, min(1.0, progress * 3 - index * 0.55))
        if reveal <= 0:
            continue
        x = base_x + index * 170 + int(14 * math.sin(progress * math.pi + index))
        y = base_y + int((1 - ease_out(reveal)) * 120) + index * 18
        angle_offset = int((index - 1) * 18)
        draw.rounded_rectangle((x + 12, y + 16, x + card_w + 12, y + card_h + 16), radius=18, fill=(0, 0, 0), width=0)
        draw.rounded_rectangle((x, y, x + card_w, y + card_h), radius=18, fill=(210, 30, 42), outline=(255, 235, 235), width=4)
        draw.text((x + 68, y + 92), label, font=load_font(FONT_BOLD, 92), fill=(255, 246, 238))
        draw.rectangle((x + 24, y + 36, x + card_w - 24, y + 48), fill=dim_color(palette["accent"], 0.95))
        if angle_offset:
            draw.line((x + 28, y + card_h - 44, x + card_w - 28, y + card_h - 44 + angle_offset), fill=(255, 235, 235), width=4)


def draw_score_plate(draw: ImageDraw.ImageDraw, scoreline: str, match_label: str, palette: dict) -> None:
    x = 122
    y = 670
    w = WIDTH - x * 2
    h = 315
    draw.rounded_rectangle((x + 14, y + 18, x + w + 14, y + h + 18), radius=26, fill=(0, 0, 0), width=0)
    draw.rounded_rectangle((x, y, x + w, y + h), radius=26, fill=dim_color(palette["panel"], 0.88), outline=palette["accent"], width=4)
    draw.text((x + 48, y + 40), match_label.upper(), font=load_font(FONT_BOLD, 34), fill=dim_color(palette["accent"], 1.05))
    font = load_font(FONT_BOLD, 98)
    bbox = draw.textbbox((0, 0), scoreline, font=font)
    draw.text((x + (w - (bbox[2] - bbox[0])) / 2, y + 128), scoreline, font=font, fill=(248, 250, 237))


def draw_match_events(draw: ImageDraw.ImageDraw, events: list[str], progress: float, palette: dict) -> None:
    if not events:
        events = ["Goal", "Red card", "Final whistle"]
    visible = max(1, min(len(events), int(progress * len(events)) + 1))
    x = 128
    y = 615
    for index, event in enumerate(events[:visible]):
        row_y = y + index * 138
        marker = "!" if "card" in event.lower() or "kart" in event.lower() else str(index + 1)
        draw.rounded_rectangle((x + 10, row_y + 10, WIDTH - x + 10, row_y + 104), radius=20, fill=(0, 0, 0), width=0)
        draw.rounded_rectangle((x, row_y, WIDTH - x, row_y + 104), radius=20, fill=dim_color(palette["panel"], 0.86), outline=dim_color(palette["line"], 0.9), width=3)
        draw.ellipse((x + 24, row_y + 24, x + 80, row_y + 80), fill=palette["line"])
        draw.text((x + 43, row_y + 34), marker, font=load_font(FONT_BOLD, 28), fill=(255, 255, 255))
        draw.text((x + 108, row_y + 30), event.upper(), font=load_font(FONT_BOLD, 34), fill=(248, 250, 237))


def draw_center_banner(draw: ImageDraw.ImageDraw, text: str, y: int, palette: dict, font_size: int = 48) -> None:
    font = load_font(FONT_BOLD, font_size)
    lines = wrap_text(text, font, WIDTH - 190, max_lines=2)
    line_height = int(font_size * 1.18)
    h = len(lines) * line_height + 46
    x = 74
    w = WIDTH - 148
    draw.rounded_rectangle((x + 10, y + 12, x + w + 10, y + h + 12), radius=22, fill=(0, 0, 0), width=0)
    draw.rounded_rectangle((x, y, x + w, y + h), radius=22, fill=dim_color(palette["panel"], 0.82), outline=palette["accent"], width=3)
    line_y = y + 22
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        draw.text((x + (w - (bbox[2] - bbox[0])) / 2, line_y), line, font=font, fill=(248, 250, 237))
        line_y += line_height


def draw_route(draw: ImageDraw.ImageDraw, progress: float) -> None:
    points = [(220, 940), (420, 740), (630, 870), (820, 650)]
    visible = max(1, int(1 + progress * (len(points) - 1)))
    for a, b in zip(points[:visible], points[1:visible + 1]):
        draw.line((a, b), fill=(230, 245, 105), width=8)
    for index, (x, y) in enumerate(points):
        radius = 18 if index <= visible else 10
        fill = (230, 245, 105) if index <= visible else (36, 110, 88)
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=fill)


def draw_three_beats(draw: ImageDraw.ImageDraw, progress: float) -> None:
    labels = ["BASKI", "FIRSAT", "TARİH"]
    for index, label in enumerate(labels):
        x = 120 + index * 305
        y = 640 + int(25 * math.sin(progress * math.pi + index))
        alpha = index / 3
        fill = (24 + index * 26, 92 + index * 28, 80)
        draw.rounded_rectangle((x, y, x + 245, y + 170), radius=24, fill=fill, outline=(216, 242, 133), width=3)
        draw.text((x + 32, y + 62), label, font=load_font(FONT_BOLD, 34), fill=(245, 248, 236))


def draw_caption(draw: ImageDraw.ImageDraw, caption: str, palette: dict) -> None:
    text = compact_caption(caption.upper())
    font_size = 76
    lines = []
    font = load_font(FONT_BOLD, font_size)
    while font_size >= 46:
        font = load_font(FONT_BOLD, font_size)
        lines = wrap_text(text, font, WIDTH - 190, max_lines=3)
        if all(text_width(line, font) <= WIDTH - 190 for line in lines):
            break
        font_size -= 4

    line_height = int(font_size * 1.22)
    block_h = len(lines) * line_height + 32
    y = 1560 - block_h
    draw.rounded_rectangle((70, y - 10, WIDTH - 54, y + block_h + 10), radius=22, fill=(0, 0, 0), width=0)
    draw.rounded_rectangle((62, y - 20, WIDTH - 62, y + block_h), radius=22, fill=dim_color(palette["panel"], 0.72), outline=palette["accent"], width=3)
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        x = (WIDTH - (bbox[2] - bbox[0])) / 2
        draw.text((x, y), line, font=font, fill=(248, 250, 237))
        y += line_height


def draw_footer(draw: ImageDraw.ImageDraw, packet: dict, t: float, duration: float, palette: dict) -> None:
    bar_w = int((WIDTH - 148) * min(1, t / duration))
    draw.rounded_rectangle((74, 1826, WIDTH - 74, 1842), radius=8, fill=dim_color(palette["panel"], 1.15))
    draw.rounded_rectangle((74, 1826, 74 + bar_w, 1842), radius=8, fill=palette["accent"])


def segment_at(segments: list[Segment], t: float) -> Segment:
    for segment in segments:
        if segment.start <= t < segment.end:
            return segment
    return segments[-1]


def fit_segments_to_duration(segments: list[Segment], duration: float) -> list[Segment]:
    if not segments:
        return segments
    original_end = max(segment.end for segment in segments)
    if original_end <= 0:
        return segments
    scale = duration / original_end
    fitted = []
    for index, segment in enumerate(segments):
        start = segment.start * scale
        end = segment.end * scale
        if index == len(segments) - 1:
            end = duration
        fitted.append(
            Segment(
                start=start,
                end=end,
                purpose=segment.purpose,
                voiceover=segment.voiceover,
                captions=segment.captions,
                animation=segment.animation,
                visual_asset=segment.visual_asset,
            )
        )
    return fitted


def scene_progress(segment: Segment, t: float) -> float:
    return max(0.0, min(1.0, (t - segment.start) / max(0.01, segment.end - segment.start)))


def active_caption(segment: Segment, progress: float) -> str:
    if not segment.captions:
        return ""
    index = min(len(segment.captions) - 1, int(progress * len(segment.captions)))
    return segment.captions[index]


def ease_out(value: float) -> float:
    return 1 - (1 - value) * (1 - value)


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(str(path), size)
    except OSError:
        return ImageFont.load_default(size=size)


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int, max_lines: int) -> list[str]:
    words = text.split()
    lines = []
    current = ""
    probe = Image.new("RGB", (10, 10))
    draw = ImageDraw.Draw(probe)

    for word in words:
        candidate = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
            if len(lines) >= max_lines:
                break

    if current and len(lines) < max_lines:
        lines.append(current)

    if len(lines) == max_lines and len(" ".join(words)) > len(" ".join(lines)):
        lines[-1] = lines[-1].rstrip(".") + "..."

    return lines or [""]


def text_width(text: str, font: ImageFont.FreeTypeFont) -> int:
    probe = Image.new("RGB", (10, 10))
    draw = ImageDraw.Draw(probe)
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def split_fact(fact: str) -> tuple[str, str]:
    pieces = fact.split(maxsplit=1)
    if len(pieces) == 1:
        return pieces[0].upper(), "fact"
    return pieces[0].upper(), pieces[1]


def localized_label(tr_value: str, en_value: str, facts: list[str]) -> str:
    joined = " ".join(facts).lower()
    if any(word in joined for word in ["team", "match", "city", "country", "group"]):
        return en_value
    return tr_value


def compact_caption(text: str) -> str:
    replacements = {
        "KONU DÜNYA KUPASI TARİHİNDEKİ": "DÜNYA KUPASI TARİHİ",
        "DÜNYA KUPASI TARİHİNDEKİ": "DÜNYA KUPASI TARİHİ",
        "EN BÜYÜK SÜRPRİZLERDEN BİRİ": "BÜYÜK SÜRPRİZ",
        "KONU DUNYA KUPASI TARIHINDEKI": "DUNYA KUPASI TARIHI",
        "DUNYA KUPASI TARIHINDEKI": "DUNYA KUPASI TARIHI",
        "EN BUYUK SURPRIZLERDEN BIRI": "BUYUK SURPRIZ",
        "KACIRAN COK KISI OLACAK": "BUNU COK KISI KACIRACAK",
    }
    compact = text
    for old, new in replacements.items():
        compact = compact.replace(old, new)
    return compact


def short_line(text: str, max_chars: int) -> str:
    return text if len(text) <= max_chars else text[: max_chars - 3].rstrip() + "..."


def combine_video_audio(frame_dir: Path, audio_path: Path, output_path: Path, duration: float) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-framerate",
            str(FPS),
            "-i",
            str(frame_dir / "frame_%05d.jpg"),
            "-i",
            str(audio_path),
            "-t",
            f"{duration:.2f}",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-r",
            "30",
            "-af",
            "apad",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            str(output_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def prepare_external_audio(audio_file: Path, output_path: Path) -> None:
    if not audio_file.exists():
        raise SystemExit(f"Audio file not found: {audio_file}")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(audio_file),
            "-codec:a",
            "libmp3lame",
            "-q:a",
            "3",
            str(output_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def write_upload_credit(packet: dict, output_path: Path) -> Path | None:
    photo_path = find_photo(packet)
    sources = packet.get("sources") or packet.get("metadata", {}).get("sources") or []
    if sources:
        credit_path = credit_output_path(output_path)
        body = ["Sources used:"]
        for source in sources:
            if isinstance(source, dict):
                label = source.get("label", "Source")
                url = source.get("url", "")
                body.append(f"- {label}: {url}")
            else:
                body.append(f"- {source}")
        if photo_path:
            body.extend(["", f"Primary visual file: {photo_path.relative_to(ROOT).as_posix() if photo_path.is_relative_to(ROOT) else photo_path}"])
        body.extend(["", "Keep these source links in the YouTube description when using this render."])
        credit_path.write_text("\n".join(body) + "\n", encoding="utf-8")
        return credit_path

    if not photo_path:
        return None

    credit = attribution_for_photo(photo_path)
    credit_path = credit_output_path(output_path)
    if credit:
        body = [
            "Background photo credit:",
            credit,
            "",
            "Keep this in the YouTube description when using this render.",
        ]
    else:
        body = [
            "Background photo credit:",
            f"{photo_path.name}",
            "",
            "License not found in assets/photos/ATTRIBUTION.md. Verify before uploading.",
        ]
    credit_path.write_text("\n".join(body) + "\n", encoding="utf-8")
    return credit_path


def credit_output_path(output_path: Path) -> Path:
    if output_path.parent.name == "videos":
        credit_dir = output_path.parent.parent / "credits"
        credit_dir.mkdir(parents=True, exist_ok=True)
        return credit_dir / f"{output_path.stem}_upload_credits.txt"
    return output_path.with_name(f"{output_path.stem}_upload_credits.txt")


def attribution_for_photo(photo_path: Path) -> str | None:
    if not PHOTO_ATTRIBUTION.exists():
        return None
    try:
        relative = photo_path.relative_to(ROOT).as_posix()
    except ValueError:
        relative = photo_path.as_posix()

    marker = f"`{relative}`"
    for line in PHOTO_ATTRIBUTION.read_text(encoding="utf-8").splitlines():
        if marker in line:
            return line.lstrip("- ").strip()
    return None


def title_filename(packet: dict) -> str:
    titles = packet.get("metadata", {}).get("title_options") or []
    title = titles[0] if titles else f"{packet['id']}_{packet['format']}"
    return safe_filename(title)


def safe_filename(value: str) -> str:
    forbidden = '<>:"/\\|?*'
    cleaned = "".join("" if char in forbidden else char for char in value)
    cleaned = " ".join(cleaned.split()).strip(" .")
    return cleaned[:120] or "video"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--packet", type=Path, default=DEFAULT_PACKET)
    parser.add_argument("--voice", default="tr-TR-EmelNeural")
    parser.add_argument("--tts-provider", choices=["edge", "elevenlabs", "piper"], default="edge")
    parser.add_argument("--elevenlabs-voice-id")
    parser.add_argument("--elevenlabs-model", default="eleven_multilingual_v2")
    parser.add_argument("--tts-rate", default="+18%", help="Edge TTS speech rate, e.g. +18%% or +0%%.")
    parser.add_argument(
        "--piper-model",
        type=Path,
        default=ROOT / "models" / "piper" / "tr_TR-dfki-medium" / "tr_TR-dfki-medium.onnx",
    )
    parser.add_argument("--audio-file", type=Path, help="Use an existing voiceover file instead of TTS.")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--keep-frames", action="store_true")
    args = parser.parse_args()

    packet = load_packet(args.packet)
    segments = packet_to_segments(packet)
    duration = float(packet.get("duration_seconds_target", 52))
    language = packet.get("language", "misc")
    output_dir = RENDERS_DIR / language / "videos"
    output_path = args.output or output_dir / f"{title_filename(packet)}.mp4"

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    audio_path = ASSETS_DIR / f"{packet['id']}_voice.mp3"
    text = build_voiceover_text(packet, segments)
    if args.audio_file:
        print(f"using external voiceover: {args.audio_file}")
        prepare_external_audio(args.audio_file, audio_path)
    else:
        print(f"synthesizing voice: {audio_path}")
        synthesize_voice(
            text,
            audio_path,
            args.voice,
            args.tts_provider,
            args.elevenlabs_voice_id,
            args.elevenlabs_model,
            args.piper_model,
            args.tts_rate,
        )

    audio_duration = probe_duration(audio_path)
    duration = min(audio_duration + 0.25, 58.0)
    segments = fit_segments_to_duration(segments, duration)

    temp_root = Path(tempfile.mkdtemp(prefix="short_frames_"))
    frame_dir = temp_root / "frames"
    try:
        print(f"rendering frames: {duration:.2f}s at {FPS}fps")
        render_frames(packet, segments, frame_dir, duration)
        print(f"combining mp4: {output_path}")
        combine_video_audio(frame_dir, audio_path, output_path, duration)
    finally:
        if args.keep_frames:
            kept = ASSETS_DIR / f"{packet['id']}_frames"
            if kept.exists():
                shutil.rmtree(kept)
            shutil.move(str(frame_dir), str(kept))
            shutil.rmtree(temp_root, ignore_errors=True)
            print(f"kept frames: {kept}")
        else:
            shutil.rmtree(temp_root, ignore_errors=True)

    credit_path = write_upload_credit(packet, output_path)
    if credit_path:
        print(f"wrote upload credits: {credit_path}")
    print(f"wrote {output_path}")


if __name__ == "__main__":
    main()

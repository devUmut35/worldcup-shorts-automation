from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "output" / "production_packets" / "worldcupfactstr_batch_001_manifest.json"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--voice", default="tr-TR-EmelNeural")
    parser.add_argument("--tts-provider", choices=["edge", "elevenlabs", "piper"], default="edge")
    parser.add_argument("--elevenlabs-voice-id")
    parser.add_argument("--elevenlabs-model", default="eleven_multilingual_v2")
    parser.add_argument("--tts-rate", default="+18%")
    parser.add_argument(
        "--piper-model",
        type=Path,
        default=ROOT / "models" / "piper" / "tr_TR-dfki-medium" / "tr_TR-dfki-medium.onnx",
    )
    parser.add_argument("--audio-dir", type=Path, help="Folder with external voiceovers named by video id or title.")
    args = parser.parse_args()

    items = json.loads(args.manifest.read_text(encoding="utf-8"))
    for item in items:
        packet_path = Path(item["packet"])
        print(f"rendering {item['id']} - {item['topic']}")
        command = [
            "py",
            str(ROOT / "scripts" / "render_short.py"),
            "--packet",
            str(packet_path),
            "--voice",
            args.voice,
            "--tts-provider",
            args.tts_provider,
            "--elevenlabs-model",
            args.elevenlabs_model,
            "--tts-rate",
            args.tts_rate,
            "--piper-model",
            str(args.piper_model),
        ]
        if args.elevenlabs_voice_id:
            command.extend(["--elevenlabs-voice-id", args.elevenlabs_voice_id])
        audio_file = find_audio_file(args.audio_dir, item)
        if audio_file:
            command.extend(["--audio-file", str(audio_file)])
        subprocess.run(command, check=True)


def find_audio_file(audio_dir: Path | None, item: dict) -> Path | None:
    if not audio_dir:
        return None
    candidates = [
        item["id"],
        safe_filename(item["topic"]),
        safe_filename(item["suggested_title"]),
    ]
    extensions = [".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"]
    for candidate in candidates:
        for extension in extensions:
            path = audio_dir / f"{candidate}{extension}"
            if path.exists():
                return path
    return None


def safe_filename(value: str) -> str:
    forbidden = '<>:"/\\|?*'
    cleaned = "".join("" if char in forbidden else char for char in value)
    cleaned = " ".join(cleaned.split()).strip(" .")
    return cleaned[:120] or "video"


if __name__ == "__main__":
    main()

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request


def main() -> None:
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        raise SystemExit("ELEVENLABS_API_KEY is missing.")

    request = urllib.request.Request(
        "https://api.elevenlabs.io/v1/voices",
        headers={"xi-api-key": api_key},
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"ElevenLabs voice list failed: {exc.code} {body}") from exc

    for voice in data.get("voices", []):
        labels = voice.get("labels") or {}
        accent = labels.get("accent", "")
        gender = labels.get("gender", "")
        use_case = labels.get("use_case", "")
        print(f"{voice.get('name')} | {voice.get('voice_id')} | {gender} {accent} {use_case}".strip())


if __name__ == "__main__":
    main()

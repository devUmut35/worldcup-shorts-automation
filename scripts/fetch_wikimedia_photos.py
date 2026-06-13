from __future__ import annotations

import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PHOTO_ROOT = ROOT / "assets" / "photos"
ATTRIBUTION_PATH = PHOTO_ROOT / "ATTRIBUTION.md"
USER_AGENT = "WorldCupFactsShorts/1.0 (local video asset helper; contact: local@example.invalid)"

TARGETS = {
    "shared/fact": [
        "association football stadium crowd",
        "soccer stadium floodlights",
        "football supporters stadium",
    ],
    "shared/format": [
        "association football pitch",
        "soccer pitch markings",
        "soccer training pitch cones",
    ],
    "shared/stadium": [
        "Azteca Stadium exterior public domain",
        "Estadio Azteca exterior",
        "Mexico City stadium",
        "Estadio Azteca football",
    ],
    "shared/final": [
        "MetLife Stadium exterior",
        "New Jersey stadium exterior",
        "New York skyline night",
    ],
    "shared/map": [
        "Vancouver skyline",
        "Toronto skyline",
        "Mexico City skyline",
        "Seattle skyline",
    ],
}

ALLOWED_LICENSE_MARKERS = ("cc0", "public domain", "cc by", "cc-by", "creative commons attribution")
BLOCKED_LICENSE_MARKERS = ("by-sa", "nc", "noncommercial", "nd", "no derivatives")
SKIP_TITLE_MARKERS = (
    ".djvu",
    ".pdf",
    "rugby",
    "protest",
    "protestas",
    "skyline drive - map",
    "plaque",
    "stamp",
    "colnect",
    "lineup",
    "shirt",
    ".svg",
)


def main() -> None:
    PHOTO_ROOT.mkdir(parents=True, exist_ok=True)
    attribution_rows: list[dict] = []

    for folder, queries in TARGETS.items():
        target_dir = PHOTO_ROOT / folder
        target_dir.mkdir(parents=True, exist_ok=True)
        downloaded = len([path for path in target_dir.iterdir() if path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}])
        if downloaded >= 3:
            safe_print(f"skip {folder}: already has {downloaded} images")
            continue

        seen_titles: set[str] = set()
        for query in queries:
            for image in search_commons(query):
                if downloaded >= 3:
                    break
                title = image["title"]
                if title in seen_titles or title_is_unwanted(title) or not license_is_allowed(image):
                    continue
                seen_titles.add(title)
                saved = download_image(image, target_dir, downloaded + 1)
                if not saved:
                    continue
                attribution_rows.append({**image, "local_path": saved.relative_to(ROOT).as_posix(), "folder": folder})
                downloaded += 1
                safe_print(f"downloaded {saved}")
                time.sleep(1.2)
            if downloaded >= 3:
                break

    write_attribution(attribution_rows)
    safe_print(f"wrote {ATTRIBUTION_PATH}")


def search_commons(query: str) -> list[dict]:
    params = {
        "action": "query",
        "generator": "search",
        "gsrnamespace": "6",
        "gsrlimit": "12",
        "gsrsearch": query,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata|mime",
        "iiurlwidth": "1800",
        "format": "json",
        "formatversion": "2",
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=45) as response:
        payload = json.loads(response.read().decode("utf-8"))

    pages = payload.get("query", {}).get("pages", [])
    results = []
    for page in pages:
        info = (page.get("imageinfo") or [{}])[0]
        if not str(info.get("mime", "")).startswith("image/"):
            continue
        if not info.get("thumburl") and not info.get("url"):
            continue
        metadata = info.get("extmetadata") or {}
        results.append(
            {
                "title": clean_text(page.get("title", "Untitled").replace("File:", "")),
                "url": info.get("thumburl") or info.get("url"),
                "source_url": info.get("descriptionurl", ""),
                "license": clean_text(meta_value(metadata, "LicenseShortName") or meta_value(metadata, "UsageTerms") or ""),
                "license_url": meta_value(metadata, "LicenseUrl") or "",
                "artist": clean_text(meta_value(metadata, "Artist") or "Unknown"),
                "credit": clean_text(meta_value(metadata, "Credit") or ""),
            }
        )
    return results


def meta_value(metadata: dict, key: str) -> str:
    value = metadata.get(key, {})
    if isinstance(value, dict):
        return str(value.get("value", ""))
    return str(value or "")


def clean_text(value: str) -> str:
    value = re.sub(r"<[^>]+>", "", value)
    value = html.unescape(value)
    return " ".join(value.split())


def license_is_allowed(image: dict) -> bool:
    license_text = f"{image.get('license', '')} {image.get('license_url', '')}".lower()
    if any(marker in license_text for marker in BLOCKED_LICENSE_MARKERS):
        return False
    return any(marker in license_text for marker in ALLOWED_LICENSE_MARKERS)


def title_is_unwanted(title: str) -> bool:
    lowered = title.lower()
    return any(marker in lowered for marker in SKIP_TITLE_MARKERS)


def download_image(image: dict, target_dir: Path, index: int) -> Path | None:
    parsed = urllib.parse.urlparse(image["url"])
    suffix = Path(parsed.path).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
        suffix = ".jpg"

    filename = f"{index:02d}_{slugify(image['title'])}{suffix}"
    path = target_dir / filename
    request = urllib.request.Request(image["url"], headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = response.read()
    except OSError as exc:
        safe_print(f"download failed: {image['title']} ({exc})")
        return None

    if len(data) < 25_000:
        safe_print(f"skip tiny file: {image['title']}")
        return None
    path.write_bytes(data)
    return path


def slugify(value: str) -> str:
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_")[:70] or "photo"


def write_attribution(rows: list[dict]) -> None:
    existing = ""
    if ATTRIBUTION_PATH.exists():
        existing = ATTRIBUTION_PATH.read_text(encoding="utf-8").strip()

    lines = []
    if not existing:
        lines.append("# Photo attribution")
        lines.append("")
        lines.append("Photos fetched from Wikimedia Commons. Check each license before publishing if you replace or edit assets.")
        lines.append("")
    else:
        lines.append(existing)
        lines.append("")

    for row in rows:
        source = row.get("source_url") or row.get("url")
        license_url = row.get("license_url")
        license_text = row.get("license") or "license"
        license_part = f"[{license_text}]({license_url})" if license_url else license_text
        lines.append(f"- `{row['local_path']}`: [{row['title']}]({source}) by {row['artist']}, {license_part}.")

    ATTRIBUTION_PATH.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def safe_print(value: str) -> None:
    print(value.encode("ascii", errors="replace").decode("ascii"))


if __name__ == "__main__":
    main()

from __future__ import annotations

import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RENDERS = ROOT / "output" / "renders"


def main() -> None:
    organize_language("tr")
    organize_language("en")
    organize_misc_root()


def organize_language(language: str) -> None:
    base = RENDERS / language
    if not base.exists():
        return

    videos = base / "videos"
    previews = base / "previews"
    credits = base / "credits"
    tests = base / "tests"
    for directory in [videos, previews, credits, tests]:
        directory.mkdir(parents=True, exist_ok=True)

    for path in list(base.iterdir()):
        if path.name in {"videos", "previews", "credits", "tests"}:
            continue
        if path.is_dir():
            move_path(path, tests / path.name)
            continue
        if path.suffix.lower() == ".mp4":
            move_path(path, videos / path.name)
        elif path.name.endswith("_upload_credits.txt"):
            move_path(path, credits / path.name)
        elif path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
            move_path(path, previews / path.name)


def organize_misc_root() -> None:
    misc = RENDERS / "misc"
    videos = misc / "videos"
    previews = misc / "previews"
    for directory in [videos, previews]:
        directory.mkdir(parents=True, exist_ok=True)

    for path in list(RENDERS.iterdir()):
        if path.name in {"tr", "en", "misc"}:
            continue
        if path.is_dir():
            continue
        if path.suffix.lower() == ".mp4":
            move_path(path, videos / path.name)
        elif path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
            move_path(path, previews / path.name)


def move_path(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        archive_dir = target.parent.parent / "archive" / target.parent.name
        archive_dir.mkdir(parents=True, exist_ok=True)
        target = unique_target(archive_dir / target.name)
    else:
        target = unique_target(target)
    shutil.move(str(source), str(target))
    print(f"moved {source.relative_to(ROOT)} -> {target.relative_to(ROOT)}")


def unique_target(path: Path) -> Path:
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    for index in range(2, 100):
        candidate = path.with_name(f"{stem}_{index}{suffix}")
        if not candidate.exists():
            return candidate
    raise RuntimeError(f"Could not find free target path for {path}")


if __name__ == "__main__":
    main()

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCHEDULES = [
    ROOT / "output" / "worldcupfactstr_batch_001_schedule.csv",
    ROOT / "output" / "worldcupfactsen_batch_001_schedule.csv",
]


def safe_filename(value: str) -> str:
    forbidden = '<>:"/\\|?*'
    cleaned = "".join("" if char in forbidden else char for char in value)
    cleaned = " ".join(cleaned.split()).strip(" .")
    return cleaned[:120] or "video"


def rename_from_schedule(schedule_path: Path) -> None:
    rows = []
    with schedule_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames or []
        for row in reader:
            old_video = Path(row["video_path"])
            new_video = old_video.with_name(f"{safe_filename(row['title'])}.mp4")
            if old_video.exists() and old_video != new_video:
                if new_video.exists():
                    print(f"target exists, leaving in place: {new_video}")
                else:
                    old_video.rename(new_video)
                    print(f"renamed {old_video.name} -> {new_video.name}")

            old_preview = old_video.with_name(f"{old_video.stem}_preview.jpg")
            new_preview = new_video.with_name(f"{new_video.stem}_preview.jpg")
            if old_preview.exists() and old_preview != new_preview:
                if new_preview.exists():
                    print(f"preview target exists, leaving in place: {new_preview}")
                else:
                    old_preview.rename(new_preview)
                    print(f"renamed {old_preview.name} -> {new_preview.name}")

            row["video_path"] = str(new_video)
            rows.append(row)

    with schedule_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"updated {schedule_path}")


def main() -> None:
    for schedule_path in SCHEDULES:
        rename_from_schedule(schedule_path)


if __name__ == "__main__":
    main()

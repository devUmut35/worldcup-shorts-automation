from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "output" / "production_packets"


FORBIDDEN_ASSETS = [
    "broadcast match footage",
    "official FIFA logo lockups",
    "commentator audio",
    "unlicensed player photos",
    "photorealistic fake match footage",
]


IDEAS = [
    {
        "id": "wcfen_001",
        "topic": "Why the 2026 World Cup is the biggest ever",
        "format": "fact",
        "source_url": "https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/match-schedule-fixtures-results-teams-stadiums",
        "title_options": [
            "Why the 2026 World Cup Is So Huge",
            "This World Cup Is Not Like the Others",
            "48 Teams, 104 Matches: The New World Cup",
        ],
        "facts": ["48 teams", "104 matches", "16 host cities", "3 countries"],
        "scenes": [
            ("0.0-3.0", "hook", "The 2026 World Cup is not just another tournament. The whole format got bigger.", ["NOT JUST A TOURNAMENT", "THE FORMAT GOT BIGGER"]),
            ("3.0-11.0", "context", "This time, forty eight teams are in. The old thirty two team setup is gone.", ["48 TEAMS", "OLD FORMAT GONE"]),
            ("11.0-23.0", "first proof", "According to FIFA, the tournament has one hundred and four matches. That makes it the biggest World Cup yet.", ["104 MATCHES", "BIGGEST VERSION"]),
            ("23.0-36.0", "story turn", "And it is not happening in one country. It stretches across Canada, Mexico, and the United States.", ["3 COUNTRIES", "16 CITIES"]),
            ("36.0-49.0", "payoff", "So this World Cup will not only decide a champion. It may change the football map.", ["FOOTBALL MAP", "CHANGES"]),
        ],
    },
    {
        "id": "wcfen_002",
        "topic": "A third-place team can still survive",
        "format": "format",
        "source_url": "https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/groups-how-teams-qualify-tie-breakers",
        "title_options": [
            "A Third-Place Team Can Survive in 2026",
            "The Weirdest Part of the New World Cup Format",
            "The 2026 World Cup Format in 30 Seconds",
        ],
        "facts": ["12 groups", "4 teams", "top two advance", "8 best thirds"],
        "scenes": [
            ("0.0-3.0", "hook", "In the 2026 World Cup, finishing third in your group might not send you home.", ["THIRD PLACE", "CAN SURVIVE"]),
            ("3.0-11.0", "context", "The new format has forty eight teams split into twelve groups of four.", ["12 GROUPS", "4 TEAMS EACH"]),
            ("11.0-23.0", "first proof", "The top two teams from every group go straight to the round of thirty two.", ["TOP TWO", "GO THROUGH"]),
            ("23.0-36.0", "story turn", "But here is the twist. The eight best third-place teams also stay alive.", ["8 THIRD-PLACE TEAMS", "STAY ALIVE"]),
            ("36.0-49.0", "payoff", "That means the last group games could turn into pure math and chaos.", ["FINAL GROUP GAMES", "CHAOS"]),
        ],
    },
    {
        "id": "wcfen_003",
        "topic": "Mexico City Stadium's World Cup record",
        "format": "stadium",
        "source_url": "https://inside.fifa.com/news/mexico-city-stadium-azteca-pele-diego-maradona-world-cup-2026",
        "title_options": [
            "This Stadium Is World Cup History",
            "Pele, Maradona, and 2026 in One Stadium",
            "Mexico City Stadium's Wild World Cup Record",
        ],
        "facts": ["1970", "1986", "2026 opener", "Pele and Maradona"],
        "scenes": [
            ("0.0-3.0", "hook", "Imagine one stadium that saw Pele, Maradona, and now the opening of 2026.", ["PELE", "MARADONA", "2026"]),
            ("3.0-11.0", "context", "Mexico City Stadium hosted iconic World Cup moments in nineteen seventy and nineteen eighty six.", ["1970", "1986"]),
            ("11.0-23.0", "first proof", "FIFA says it will also host the 2026 opening match, putting it on the World Cup stage again.", ["THIRD WORLD CUP", "OPENING MATCH"]),
            ("23.0-36.0", "story turn", "Brazil's 1970 masterpiece and Maradona's 1986 legend both live in this stadium's memory.", ["TWO LEGENDS", "ONE STAGE"]),
            ("36.0-49.0", "payoff", "Some stadiums host games. This one stores football history.", ["FOOTBALL HISTORY", "IN ONE PLACE"]),
        ],
    },
    {
        "id": "wcfen_004",
        "topic": "Why the 2026 final is in New York New Jersey",
        "format": "final",
        "source_url": "https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/new-york-new-jersey-stadium-host-world-cup-2026-final",
        "title_options": [
            "Where Is the 2026 World Cup Final?",
            "The 2026 Final Is Set for New York New Jersey",
            "The World Cup Final City Is Confirmed",
        ],
        "facts": ["July 19", "New York New Jersey", "Final", "8 matches"],
        "scenes": [
            ("0.0-3.0", "hook", "The 2026 World Cup final is not going to a classic football capital.", ["THE FINAL", "IS HERE"]),
            ("3.0-11.0", "context", "FIFA confirmed the final will be played on July nineteenth at New York New Jersey Stadium.", ["JULY 19", "NEW YORK NEW JERSEY"]),
            ("11.0-23.0", "first proof", "The stadium is set to host eight matches during the tournament, including the final.", ["8 MATCHES", "1 FINAL"]),
            ("23.0-36.0", "story turn", "That puts football's biggest night right in the middle of American sports culture.", ["FOOTBALL", "AMERICAN STAGE"]),
            ("36.0-49.0", "payoff", "Is this the right place for a World Cup final?", ["RIGHT CITY?", "COMMENT"]),
        ],
    },
    {
        "id": "wcfen_005",
        "topic": "The 2026 World Cup spreads across 16 cities",
        "format": "map",
        "source_url": "https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/host-cities",
        "title_options": [
            "The 2026 World Cup Map Is Massive",
            "A 16-City World Cup Is Coming",
            "This World Cup Is Not in One Country",
        ],
        "facts": ["Canada", "Mexico", "USA", "16 host cities"],
        "scenes": [
            ("0.0-3.0", "hook", "The easiest way to understand the 2026 World Cup is not a table. It is a map.", ["NOT A TABLE", "A MAP"]),
            ("3.0-11.0", "context", "The tournament spreads across three countries: Canada, Mexico, and the United States.", ["3 COUNTRIES", "ONE CUP"]),
            ("11.0-23.0", "first proof", "FIFA's host city list includes sixteen cities in total.", ["16 CITIES", "HUGE MAP"]),
            ("23.0-36.0", "story turn", "For teams, that means matches, travel, time zones, and climate management.", ["TRAVEL", "TIME ZONES", "CLIMATE"]),
            ("36.0-49.0", "payoff", "Sometimes the hidden opponent will not be another team. It will be the schedule.", ["HIDDEN OPPONENT", "THE SCHEDULE"]),
        ],
    },
]


def build_packet(idea: dict) -> dict:
    return {
        "id": idea["id"],
        "channel": "WorldCupFactsEn",
        "language": "en",
        "format": idea["format"],
        "topic": idea["topic"],
        "angle": "Short, sourced, copyright-safe World Cup fact video",
        "source_url": idea["source_url"],
        "duration_seconds_target": 49,
        "creative_directive": {
            "tone": "Fast, clear, warm sports documentary voice",
            "visual_style": "Format-specific editorial animation with clean captions",
            "pace": "Strong hook, source-backed fact, clean final thought",
            "human_quality_rules": [
                "Do not use broadcast footage or official logo lockups",
                "Make the main animation match the actual fact",
                "Keep captions short and readable",
            ],
        },
        "rights_and_policy": {
            "copyright_risk": "low",
            "forbidden_assets": FORBIDDEN_ASSETS,
            "ai_disclosure_decision": "No, if final video uses non-realistic animation, generated layout, TTS narration, and no realistic fake people or fake match footage.",
            "youtube_policy_note": "Original editorial script with cited FIFA source; no copied broadcast footage.",
        },
        "voice": {
            "tts_style": "en-US-AndrewMultilingualNeural",
            "energy": "Warm, confident, not a default translation voice.",
            "pause_ms": [180, 240, 280],
        },
        "facts": idea["facts"],
        "scenes": [
            {
                "time": time_range,
                "purpose": purpose,
                "voiceover": voiceover,
                "caption": captions,
                "animation": "format-specific editorial animation",
                "visual_prompt": "Vertical 9:16 clean football facts animation, no official logo, no broadcast footage, no realistic player likeness.",
            }
            for time_range, purpose, voiceover, captions in idea["scenes"]
        ],
        "metadata": {
            "title_options": idea["title_options"],
            "description": f"{idea['topic']} in a short sourced World Cup facts video. Source: {idea['source_url']}",
            "hashtags": ["#worldcup", "#football", "#soccer", "#shorts"],
            "made_for_kids": False,
        },
        "authenticity_fingerprint": f"{idea['id']}|{idea['format']}|{len(idea['topic'])}|fifa-source",
    }


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = []

    for idea in IDEAS:
        packet = build_packet(idea)
        base = f"{packet['id']}_{slugify(packet['topic'])}"
        json_path = OUTPUT_DIR / f"{base}.json"
        md_path = OUTPUT_DIR / f"{base}.md"
        json_path.write_text(json.dumps(packet, ensure_ascii=False, indent=2), encoding="utf-8")
        md_path.write_text(build_markdown(packet), encoding="utf-8")
        manifest.append(
            {
                "id": packet["id"],
                "topic": packet["topic"],
                "source_url": packet["source_url"],
                "packet": str(json_path),
                "suggested_title": packet["metadata"]["title_options"][0],
            }
        )
        print(f"wrote {json_path}")

    manifest_path = OUTPUT_DIR / "worldcupfactsen_batch_001_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {manifest_path}")

    schedule_path = ROOT / "output" / "worldcupfactsen_batch_001_schedule.csv"
    with schedule_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["id", "video_path", "title", "description", "source_url", "status"],
        )
        writer.writeheader()
        for item in manifest:
            writer.writerow(
                {
                    "id": item["id"],
                    "video_path": str(ROOT / "output" / "renders" / "en" / f"{safe_filename(item['suggested_title'])}.mp4"),
                    "title": item["suggested_title"],
                    "description": f"{item['topic']} in a short World Cup facts video. Source: {item['source_url']}\n\n#worldcup #football #soccer #shorts",
                    "source_url": item["source_url"],
                    "status": "ready_for_manual_schedule",
                }
            )
    print(f"wrote {schedule_path}")


def build_markdown(packet: dict) -> str:
    lines = [
        f"# {packet['id']} - {packet['topic']}",
        "",
        f"Source: {packet['source_url']}",
        "",
        "## Title Options",
        "",
        *[f"- {title}" for title in packet["metadata"]["title_options"]],
        "",
        "## Voiceover",
        "",
    ]
    lines.extend(f"- {scene['voiceover']}" for scene in packet["scenes"])
    lines.extend(["", "## Upload Note", "", packet["metadata"]["description"], ""])
    return "\n".join(lines)


def slugify(value: str) -> str:
    value = value.lower()
    keep = []
    for char in value:
        if char.isalnum():
            keep.append(char)
        elif char in {" ", "-", "_"}:
            keep.append("_")
    slug = "".join(keep).strip("_")
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug[:64] or "video"


def safe_filename(value: str) -> str:
    forbidden = '<>:"/\\|?*'
    cleaned = "".join("" if char in forbidden else char for char in value)
    cleaned = " ".join(cleaned.split()).strip(" .")
    return cleaned[:120] or "video"


if __name__ == "__main__":
    main()

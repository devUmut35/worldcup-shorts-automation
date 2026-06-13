from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKET_DIR = ROOT / "output" / "production_packets" / "matchday_2026-06-11"
VISUAL_DIR = ROOT / "assets" / "editorial_visuals" / "matchday_2026-06-11"

SOURCES = [
    {
        "label": "AP News - 3 red cards mar opening World Cup match",
        "url": "https://apnews.com/article/world-cup-red-cards-mexico-south-africa-fa253d79c86fcb72cb6e3056327fa999",
    },
    {
        "label": "AP News photo gallery",
        "url": "https://apnews.com/photo-gallery/photos-soccer-world-cup-shakira-opening-ceremony-608e920d1bf477e7aa544fd2b139331e",
    },
    {
        "label": "FIFA - Mexico 2-0 South Africa match report",
        "url": "https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/mexico-south-africa-highlights-match-report",
    },
]


def main() -> None:
    PACKET_DIR.mkdir(parents=True, exist_ok=True)
    packets = [build_tr_packet(), build_en_packet()]
    manifests: dict[str, list[dict]] = {"tr": [], "en": []}

    for packet in packets:
        title = packet["metadata"]["title_options"][0]
        slug = slugify(title)
        json_path = PACKET_DIR / f"{packet['id']}_{slug}.json"
        md_path = PACKET_DIR / f"{packet['id']}_{slug}.md"
        json_path.write_text(json.dumps(packet, ensure_ascii=False, indent=2), encoding="utf-8")
        md_path.write_text(packet_markdown(packet), encoding="utf-8")
        manifests[packet["language"]].append(
            {
                "id": packet["id"],
                "topic": packet["topic"],
                "source_url": packet["source_url"],
                "packet": str(json_path),
                "suggested_title": title,
            }
        )
        print(f"wrote {json_path}")

    for language, items in manifests.items():
        manifest_path = PACKET_DIR / f"matchday_2026-06-11_{language}_manifest.json"
        manifest_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"wrote {manifest_path}")
        write_schedule(language, items)


def build_tr_packet() -> dict:
    return {
        "id": "wcftr_md_001",
        "channel": "World Cup Facts TR",
        "language": "tr",
        "format": "matchday",
        "topic": "Dünya Kupası açılışında 3 kırmızı kart çıktı",
        "angle": "Meksika'nın 2-0 kazandığı açılış maçında skor kadar üç kırmızı kart konuşuldu.",
        "source_url": SOURCES[0]["url"],
        "sources": SOURCES,
        "duration_seconds_target": 33,
        "score": {"line": "MEX 2-0 RSA", "label": "Meksika 2-0 Güney Afrika"},
        "events": [
            "Quiñones erken golü attı",
            "Jiménez skoru bitirdi",
            "Üç kırmızı kart çıktı",
        ],
        "facts": ["Meksika 2-0", "3 kırmızı kart", "2 Güney Afrika", "1 Meksika"],
        "editorial_visuals": [
            visual("mexico_red_card_ap.jpg", 0, 2.4),
            visual("mexico_celebration_ap.jpg", 2.4, 8.2),
            visual("mexico_red_card_ap.jpg", 8.2, 16.2),
            visual("mexico_south_africa_duel_ap.jpg", 16.2, 24.5),
            visual("mexico_fans_ap.jpg", 24.5, 33),
        ],
        "scenes": [
            scene("0.0-2.4", "hook", "2026 açılışı kaosla başladı: üç kırmızı kart.", ["AÇILIŞTA", "3 KIRMIZI KART"], "mexico_red_card_ap.jpg"),
            scene("2.4-8.2", "context", "Meksika, Güney Afrika'yı 2-0 geçti. Goller Quiñones ve Jiménez'den.", ["MEKSİKA 2-0", "GÜNEY AFRİKA"], "mexico_celebration_ap.jpg"),
            scene("8.2-16.2", "first proof", "Skordan çok kartlar konuşuldu: iki Güney Afrikalı ve César Montes atıldı.", ["2 GÜNEY AFRİKA", "1 MEKSİKA"], "mexico_red_card_ap.jpg"),
            scene("16.2-24.5", "story turn", "İlk geceden VAR, sertlik ve disiplin turnuvanın konusu oldu.", ["İLK GECE", "KAOS BAŞLADI"], "mexico_south_africa_duel_ap.jpg"),
            scene("24.5-33.0", "payoff", "Bu sadece açılış değil; 2026'nın sert geçeceğine ilk işaret.", ["TURNUVANIN TONU", "İLK GÜNDEN BELLİ"], "mexico_fans_ap.jpg"),
        ],
        "metadata": {
            "title_options": [
                "Dünya Kupası Açılışında 3 Kırmızı Kart",
                "Meksika Kazandı Ama Kartlar Gecenin Konusu Oldu",
                "World Cup Açılışı Kaosla Başladı",
            ],
            "description": "Meksika, 2026 Dünya Kupası açılışında Güney Afrika'yı 2-0 yendi ama maç üç kırmızı kartla tarihe geçti.",
            "hashtags": ["#dunyakupasi", "#worldcup", "#mexico", "#shorts"],
            "made_for_kids": False,
        },
    }


def build_en_packet() -> dict:
    return {
        "id": "wcfen_md_001",
        "channel": "World Cup Facts EN",
        "language": "en",
        "format": "matchday",
        "topic": "Three red cards in the World Cup opener",
        "angle": "Mexico won 2-0, but the opening match was defined by three red cards.",
        "source_url": SOURCES[0]["url"],
        "sources": SOURCES,
        "duration_seconds_target": 33,
        "score": {"line": "MEX 2-0 RSA", "label": "Mexico 2-0 South Africa"},
        "events": [
            "Quinones scored early",
            "Jimenez finished it",
            "Three red cards followed",
        ],
        "facts": ["Mexico 2-0", "3 red cards", "2 South Africa", "1 Mexico"],
        "editorial_visuals": [
            visual("mexico_red_card_ap.jpg", 0, 2.4),
            visual("mexico_celebration_ap.jpg", 2.4, 8.2),
            visual("mexico_red_card_ap.jpg", 8.2, 16.2),
            visual("mexico_south_africa_duel_ap.jpg", 16.2, 24.5),
            visual("mexico_fans_ap.jpg", 24.5, 33),
        ],
        "scenes": [
            scene("0.0-2.4", "hook", "The 2026 opener started with chaos: three red cards.", ["WORLD CUP OPENER", "3 RED CARDS"], "mexico_red_card_ap.jpg"),
            scene("2.4-8.2", "context", "Mexico beat South Africa 2-0. Quinones and Jimenez scored.", ["MEXICO 2-0", "SOUTH AFRICA"], "mexico_celebration_ap.jpg"),
            scene("8.2-16.2", "first proof", "But the cards stole it: two for South Africa, then one for Cesar Montes.", ["2 SOUTH AFRICA", "1 MEXICO"], "mexico_red_card_ap.jpg"),
            scene("16.2-24.5", "story turn", "From night one, VAR, intensity, and discipline became the story.", ["FIRST NIGHT", "CHAOS STARTED"], "mexico_south_africa_duel_ap.jpg"),
            scene("24.5-33.0", "payoff", "Not just an opener. A warning that 2026 could get heated fast.", ["THE TONE", "WAS SET EARLY"], "mexico_fans_ap.jpg"),
        ],
        "metadata": {
            "title_options": [
                "3 Red Cards in the World Cup Opener",
                "Mexico Won But the Cards Stole the Night",
                "The 2026 World Cup Started With Chaos",
            ],
            "description": "Mexico beat South Africa 2-0 in the 2026 World Cup opener, but three red cards became the story of the night.",
            "hashtags": ["#worldcup", "#football", "#mexico", "#shorts"],
            "made_for_kids": False,
        },
    }


def scene(time_range: str, purpose: str, voiceover: str, captions: list[str], image_name: str) -> dict:
    return {
        "time": time_range,
        "purpose": purpose,
        "voiceover": voiceover,
        "caption": captions,
        "animation": "matchday editorial still with motion graphics",
        "visual_asset": str((VISUAL_DIR / image_name).relative_to(ROOT)).replace("\\", "/"),
        "visual_prompt": "Use the real editorial still as a cropped, zoomed, darkened background with original score/card graphics over it.",
    }


def visual(image_name: str, start: float, end: float) -> dict:
    return {
        "path": str((VISUAL_DIR / image_name).relative_to(ROOT)).replace("\\", "/"),
        "start": start,
        "end": end,
        "source": "AP News",
    }


def packet_markdown(packet: dict) -> str:
    lines = [
        f"# {packet['id']} - {packet['topic']}",
        "",
        f"Title: {packet['metadata']['title_options'][0]}",
        f"Source: {packet['source_url']}",
        "",
        "## Voiceover",
        "",
    ]
    lines.extend(f"- {item['voiceover']}" for item in packet["scenes"])
    lines.extend(["", "## Visuals", ""])
    lines.extend(f"- {item['time']}: `{item['visual_asset']}`" for item in packet["scenes"])
    lines.extend(["", "## Upload Description", "", upload_description(packet), ""])
    return "\n".join(lines)


def upload_description(packet: dict) -> str:
    source_lines = "\n".join(f"{source['label']}: {source['url']}" for source in packet["sources"])
    hashtags = " ".join(packet["metadata"]["hashtags"])
    return f"{packet['metadata']['description']}\n\nSources:\n{source_lines}\n\n{hashtags}"


def write_schedule(language: str, items: list[dict]) -> None:
    schedule_path = ROOT / "output" / f"matchday_2026-06-11_{language}_schedule.csv"
    with schedule_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["id", "video_path", "title", "description", "source_url", "status"])
        writer.writeheader()
        for item in items:
            packet = json.loads(Path(item["packet"]).read_text(encoding="utf-8"))
            title = item["suggested_title"]
            writer.writerow(
                {
                    "id": item["id"],
                    "video_path": str(ROOT / "output" / "renders" / language / "videos" / f"{safe_filename(title)}.mp4"),
                    "title": title,
                    "description": upload_description(packet),
                    "source_url": item["source_url"],
                    "status": "ready_for_manual_schedule",
                }
            )
    print(f"wrote {schedule_path}")


def slugify(value: str) -> str:
    table = str.maketrans("ğüşıöçĞÜŞİÖÇ", "gusioCGUSIOC")
    value = value.translate(table).lower()
    output = []
    for char in value:
        if char.isalnum():
            output.append(char)
        elif char in {" ", "-", "_"}:
            output.append("_")
    slug = "".join(output).strip("_")
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug[:72] or "video"


def safe_filename(value: str) -> str:
    forbidden = '<>:"/\\|?*'
    cleaned = "".join("" if char in forbidden else char for char in value)
    cleaned = " ".join(cleaned.split()).strip(" .")
    return cleaned[:120] or "video"


if __name__ == "__main__":
    main()

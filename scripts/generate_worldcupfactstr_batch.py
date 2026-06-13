from __future__ import annotations

import json
import csv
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
        "id": "wcftr_001",
        "topic": "2026 Dünya Kupası neden tarihin en büyüğü?",
        "format": "fact",
        "source_url": "https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/match-schedule-fixtures-results-teams-stadiums",
        "title_options": [
            "2026 Dünya Kupası Neden Bu Kadar Büyük?",
            "Bu Dünya Kupası Öncekilere Benzemiyor",
            "48 Takım, 104 Maç: Yeni Dünya Kupası",
        ],
        "facts": ["48 takım", "104 maç", "16 ev sahibi şehir", "3 ülke"],
        "scenes": [
            ("0.0-3.0", "hook", "2026 Dünya Kupası, sadece yeni bir turnuva değil. Format komple büyüdü.", ["SADECE TURNUVA DEĞİL", "FORMAT BÜYÜDÜ"]),
            ("3.0-11.0", "context", "Bu kez kupada kırk sekiz takım var. Yani eski otuz iki takımlı düzen artık yok.", ["48 TAKIM", "ESKİ DÜZEN BİTTİ"]),
            ("11.0-23.0", "first proof", "FIFA takvimine göre toplam yüz dört maç oynanacak. Bu, Dünya Kupası'nın en kalabalık versiyonu.", ["104 MAÇ", "EN KALABALIK KUPA"]),
            ("23.0-36.0", "story turn", "Üstelik turnuva tek ülkede değil; Kanada, Meksika ve Amerika Birleşik Devletleri'ne yayılıyor.", ["3 ÜLKE", "16 ŞEHİR"]),
            ("36.0-49.0", "payoff", "Yani bu kupa, sadece şampiyonu değil, futbol haritasını da değiştirecek. Sence bu iyi mi?", ["FUTBOL HARİTASI", "DEĞİŞİYOR"]),
        ],
    },
    {
        "id": "wcftr_002",
        "topic": "Yeni formatta üçüncü olan takım bile çıkabilir",
        "format": "format",
        "source_url": "https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/groups-how-teams-qualify-tie-breakers",
        "title_options": [
            "Dünya Kupası'nda Üçüncü Olan Takım Çıkabilir",
            "2026 Formatındaki En Garip Detay",
            "Yeni Dünya Kupası Formatı 30 Saniyede",
        ],
        "facts": ["12 grup", "4 takım", "ilk iki takım çıkar", "en iyi 8 üçüncü de çıkar"],
        "scenes": [
            ("0.0-3.0", "hook", "2026 Dünya Kupası'nda grubunu üçüncü bitirmek, eve dönmek anlamına gelmeyebilir.", ["ÜÇÜNCÜLÜK", "YETEBİLİR"]),
            ("3.0-11.0", "context", "Yeni formatta kırk sekiz takım, dörderli on iki gruba ayrılıyor.", ["12 GRUP", "4 TAKIM"]),
            ("11.0-23.0", "first proof", "Her grubun ilk iki takımı doğrudan son otuz iki turuna çıkıyor.", ["İLK İKİ", "DOĞRUDAN ÇIKAR"]),
            ("23.0-36.0", "story turn", "Ama asıl detay burada: en iyi sekiz grup üçüncüsü de turnuvada kalıyor.", ["8 ÜÇÜNCÜ", "TURNUVADA KALIR"]),
            ("36.0-49.0", "payoff", "Bu yüzden son grup maçlarında beraberlik bile büyük hesaplara dönüşebilir. Kaos seviyesi yüksek.", ["SON MAÇLAR", "KAOS OLACAK"]),
        ],
    },
    {
        "id": "wcftr_003",
        "topic": "Mexico City Stadium'un Dünya Kupası rekoru",
        "format": "stadium",
        "source_url": "https://inside.fifa.com/news/mexico-city-stadium-azteca-pele-diego-maradona-world-cup-2026",
        "title_options": [
            "Bu Stadyum Dünya Kupası Tarihine Geçti",
            "Pelé, Maradona ve 2026: Aynı Stadyum",
            "Mexico City Stadium'un İnanılmaz Rekoru",
        ],
        "facts": ["1970 Dünya Kupası", "1986 Dünya Kupası", "2026 açılış maçı", "Pelé ve Maradona mirası"],
        "scenes": [
            ("0.0-3.0", "hook", "Bir stadyum düşün: Pelé'yi de gördü, Maradona'yı da, şimdi 2026'yı da açıyor.", ["PELÉ", "MARADONA", "2026"]),
            ("3.0-11.0", "context", "Mexico City Stadium, 1970 ve 1986 Dünya Kupası'nın en ikonik sahnelerine ev sahipliği yaptı.", ["1970", "1986"]),
            ("11.0-23.0", "first proof", "FIFA'ya göre 2026'da da açılış maçını ağırlayacak ve turnuvaya üçüncü kez sahne olacak.", ["ÜÇÜNCÜ KEZ", "DÜNYA KUPASI"]),
            ("23.0-36.0", "story turn", "Brezilya'nın 1970 zaferi ve Maradona'nın 1986 efsanesi bu çimin hafızasında.", ["İKİ EFSANE", "TEK SAHNE"]),
            ("36.0-49.0", "payoff", "Bazı stadyumlar maç oynatmaz; futbol tarihini saklar. Bu da onlardan biri.", ["TARİH", "BU STADYUMDA"]),
        ],
    },
    {
        "id": "wcftr_004",
        "topic": "2026 finali neden New York New Jersey'de?",
        "format": "final",
        "source_url": "https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/new-york-new-jersey-stadium-host-world-cup-2026-final",
        "title_options": [
            "2026 Dünya Kupası Finali Nerede?",
            "Final New York New Jersey'de Oynanacak",
            "Dünya Kupası Finalinin Şehri Belli",
        ],
        "facts": ["19 Temmuz 2026", "New York New Jersey Stadium", "final", "sekiz maç"],
        "scenes": [
            ("0.0-3.0", "hook", "2026 Dünya Kupası finali, sandığın gibi klasik bir futbol şehrinde değil.", ["FİNAL", "BURADA"]),
            ("3.0-11.0", "context", "FIFA finalin 19 Temmuz 2026'da New York New Jersey Stadium'da oynanacağını açıkladı.", ["19 TEMMUZ", "NEW YORK NEW JERSEY"]),
            ("11.0-23.0", "first proof", "Bu stadyum turnuva boyunca final dahil sekiz maça ev sahipliği yapacak.", ["8 MAÇ", "1 FİNAL"]),
            ("23.0-36.0", "story turn", "Yani kupanın son gecesi, futbol ile Amerikan spor kültürünün tam ortasında yaşanacak.", ["FUTBOL", "AMERİKA SAHNESİ"]),
            ("36.0-49.0", "payoff", "Sence Dünya Kupası finali için doğru şehir burası mı?", ["DOĞRU ŞEHİR Mİ?", "YORUMA YAZ"]),
        ],
    },
    {
        "id": "wcftr_005",
        "topic": "2026 Dünya Kupası 16 şehre yayılıyor",
        "format": "map",
        "source_url": "https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/host-cities",
        "title_options": [
            "2026 Dünya Kupası'nın Haritası Çok Büyük",
            "16 Şehirlik Dünya Kupası Geliyor",
            "Bu Kupa Tek Ülkede Değil",
        ],
        "facts": ["Kanada", "Meksika", "ABD", "16 ev sahibi şehir"],
        "scenes": [
            ("0.0-3.0", "hook", "2026 Dünya Kupası'nı anlamanın en kolay yolu tablo değil, harita.", ["TABLO DEĞİL", "HARİTA"]),
            ("3.0-11.0", "context", "Turnuva üç ülkeye yayılıyor: Kanada, Meksika ve Amerika Birleşik Devletleri.", ["3 ÜLKE", "TEK KUPA"]),
            ("11.0-23.0", "first proof", "FIFA'nın ev sahibi şehir listesinde toplam on altı şehir var.", ["16 ŞEHİR", "DEV HARİTA"]),
            ("23.0-36.0", "story turn", "Bu da takımlar için sadece maç değil, zaman dilimi, yolculuk ve iklim yönetimi demek.", ["YOLCULUK", "İKLİM", "ZAMAN"]),
            ("36.0-49.0", "payoff", "Kupanın gizli rakibi bazen karşı takım değil, takvimin kendisi olacak.", ["GİZLİ RAKİP", "TAKVİM"]),
        ],
    },
]


def build_packet(idea: dict) -> dict:
    return {
        "id": idea["id"],
        "channel": "World Cup Facts TR",
        "language": "tr",
        "format": idea["format"],
        "topic": idea["topic"],
        "angle": "Kısa, kaynaklı ve telifsiz Dünya Kupası fact videosu",
        "source_url": idea["source_url"],
        "duration_seconds_target": 49,
        "creative_directive": {
            "tone": "Türkçe, hızlı ama anlaşılır, spor belgeseli tadında",
            "visual_style": "Saha çizgileri, sayı kartları, rota animasyonları ve temiz altyazı",
            "pace": "İlk 3 saniye güçlü merak, ortada net veri, sonda yorum tetikleyen kapanış",
            "human_quality_rules": [
                "Türkçe karakterleri gerçek haliyle kullan",
                "Maç görüntüsü veya resmi logo kullanma",
                "Her videoda farklı ana sayı veya hikaye açısı göster",
                "Altyazıyı 2-4 kelimelik okunabilir parçalara böl",
            ],
        },
        "rights_and_policy": {
            "copyright_risk": "low",
            "forbidden_assets": FORBIDDEN_ASSETS,
            "ai_disclosure_decision": "No, if final video uses non-realistic animation, generated layout, TTS narration, and no realistic fake people or fake match footage.",
            "youtube_policy_note": "Original editorial script with cited FIFA source; no copied broadcast footage.",
        },
        "voice": {
            "tts_style": "tr-TR-EmelNeural",
            "energy": "Kısa duraklamalı, net Türkçe telaffuz, haber spikeri gibi değil daha doğal.",
            "pause_ms": [180, 240, 280],
        },
        "facts": idea["facts"],
        "scenes": [
            {
                "time": time_range,
                "purpose": purpose,
                "voiceover": voiceover,
                "caption": captions,
                "animation": "clean editorial football animation",
                "visual_prompt": "Vertical 9:16 clean football facts animation, no official logo, no broadcast footage, no realistic player likeness.",
            }
            for time_range, purpose, voiceover, captions in idea["scenes"]
        ],
        "metadata": {
            "title_options": idea["title_options"],
            "description": f"{idea['topic']} hakkında kısa ve kaynaklı Dünya Kupası bilgisi. Kaynak: {idea['source_url']}",
            "hashtags": ["#dunyakupasi", "#worldcup", "#futbol", "#shorts"],
            "made_for_kids": False,
        },
        "authenticity_fingerprint": f"{idea['id']}|{idea['format']}|{len(idea['topic'])}|fifa-source",
    }


def build_markdown(packet: dict) -> str:
    lines = [
        f"# {packet['id']} - {packet['topic']}",
        "",
        f"Kaynak: {packet['source_url']}",
        "",
        "## Başlık Adayları",
        "",
        *[f"- {title}" for title in packet["metadata"]["title_options"]],
        "",
        "## Seslendirme",
        "",
    ]
    lines.extend(f"- {scene['voiceover']}" for scene in packet["scenes"])
    lines.extend(["", "## Yayın Notu", "", packet["metadata"]["description"], ""])
    return "\n".join(lines)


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

    manifest_path = OUTPUT_DIR / "worldcupfactstr_batch_001_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {manifest_path}")

    schedule_path = ROOT / "output" / "worldcupfactstr_batch_001_schedule.csv"
    with schedule_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["id", "video_path", "title", "description", "source_url", "status"],
        )
        writer.writeheader()
        for item in manifest:
            video_name = f"{safe_filename(item['suggested_title'])}.mp4"
            writer.writerow(
                {
                    "id": item["id"],
                    "video_path": str(ROOT / "output" / "renders" / "tr" / video_name),
                    "title": item["suggested_title"],
                    "description": f"{item['topic']} hakkında kısa Dünya Kupası bilgisi. Kaynak: {item['source_url']}\n\n#dunyakupasi #worldcup #futbol #shorts",
                    "source_url": item["source_url"],
                    "status": "ready_for_manual_schedule",
                }
            )
    print(f"wrote {schedule_path}")


def slugify(value: str) -> str:
    replacements = str.maketrans(
        {
            "ı": "i",
            "ğ": "g",
            "ü": "u",
            "ş": "s",
            "ö": "o",
            "ç": "c",
            "İ": "i",
            "Ğ": "g",
            "Ü": "u",
            "Ş": "s",
            "Ö": "o",
            "Ç": "c",
        }
    )
    value = value.translate(replacements).lower()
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

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path
from textwrap import dedent


ROOT = Path(__file__).resolve().parents[1]
QUEUE_PATH = ROOT / "content_queue.csv"
OUTPUT_DIR = ROOT / "output" / "production_packets"


@dataclass
class ContentIdea:
    id: str
    channel: str
    language: str
    format: str
    topic: str
    angle: str
    source_url: str
    status: str


FORMAT_PROFILES = {
    "bilgi_soklamasi": {
        "tone": "documentary with controlled excitement",
        "hook": "Bu Dunya Kupasi detayini kaciran cok kisi olacak.",
        "visual_style": "kinetic statistic cards, slow map push-ins, editorial lower thirds",
        "pace": "fast open, calmer middle, sharp final question",
    },
    "quiz": {
        "tone": "playful but not childish",
        "hook": "Bu Dunya Kupasi sorusunu ipuclarindan bulabilir misin?",
        "visual_style": "timer, masked answer card, clue cards, animated reveal",
        "pace": "question, three quick clues, one clean reveal",
    },
    "harita": {
        "tone": "curious travel documentary",
        "hook": "Bu hikaye haritada cok daha net gorunuyor.",
        "visual_style": "map lines, stadium silhouettes, country color accents, route dots",
        "pace": "slow reveal, then quick facts",
    },
    "mac_senaryosu": {
        "tone": "tense match preview",
        "hook": "Bu mac sadece skor tabelasindan ibaret degil.",
        "visual_style": "pitch diagram, pressure meter, group table cards",
        "pace": "urgent setup, two tactical beats, final prediction question",
    },
}


def read_queue() -> list[ContentIdea]:
    with QUEUE_PATH.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return [ContentIdea(**row) for row in reader]


def build_packet(idea: ContentIdea) -> dict:
    profile = FORMAT_PROFILES.get(idea.format, FORMAT_PROFILES["bilgi_soklamasi"])
    source = idea.source_url or "manual_fact_check_required"
    disclosure = determine_ai_disclosure(idea)
    duration = 52 if idea.format != "quiz" else 45

    scenes = [
        {
            "time": "0.0-2.5",
            "purpose": "hook",
            "voiceover": profile["hook"],
            "caption": captionize(profile["hook"]),
            "animation": "hard cut from black, 115% punch-in, one highlighted keyword",
            "visual_prompt": visual_prompt(idea, "opening curiosity frame"),
        },
        {
            "time": "2.5-10.0",
            "purpose": "context",
            "voiceover": f"Konu {idea.topic}. Buradaki asil mesele: {idea.angle}.",
            "caption": captionize(f"Konu {idea.topic}."),
            "animation": "map or pitch layer slides in, source chip appears for 1 second",
            "visual_prompt": visual_prompt(idea, "context map or pitch diagram"),
        },
        {
            "time": "10.0-24.0",
            "purpose": "first proof",
            "voiceover": "Once tek bir net veriyle basla; izleyici neden onemsemesi gerektigini hemen anlasin.",
            "caption": ["Once veri", "sonra hikaye"],
            "animation": "number counter, line trace, subtle camera drift",
            "visual_prompt": visual_prompt(idea, "statistic card without official logos"),
        },
        {
            "time": "24.0-40.0",
            "purpose": "story turn",
            "voiceover": "Sonra bunu bir insan hikayesine bagla: baski, firsat, yolculuk ya da tarihi kirilma.",
            "caption": ["Baski", "firsat", "tarih"],
            "animation": "three-beat montage, each beat has different composition",
            "visual_prompt": visual_prompt(idea, "human story represented with silhouettes and abstract football imagery"),
        },
        {
            "time": f"40.0-{duration}.0",
            "purpose": "payoff",
            "voiceover": "Kapanista tek soru sor: Sence bu Dunya Kupasi'nin unutulacak detaylarindan biri mi, yoksa turnuvanin ana hikayesi mi olacak?",
            "caption": ["Ana hikaye mi?", "yorumlara yaz"],
            "animation": "final title lockup, comment cue, no fake urgency",
            "visual_prompt": visual_prompt(idea, "final editorial question card"),
        },
    ]

    packet = {
        "id": idea.id,
        "channel": idea.channel,
        "language": idea.language,
        "format": idea.format,
        "topic": idea.topic,
        "angle": idea.angle,
        "source_url": source,
        "duration_seconds_target": duration,
        "creative_directive": {
            "tone": profile["tone"],
            "visual_style": profile["visual_style"],
            "pace": profile["pace"],
            "human_quality_rules": [
                "avoid identical hook structure across consecutive videos",
                "use one specific source-backed fact before any broad claim",
                "vary sentence length and pause positions",
                "prefer editorial animation over fake realistic football footage",
                "keep captions short enough to read at mobile speed",
            ],
        },
        "rights_and_policy": {
            "copyright_risk": "medium" if "FIFA" in idea.topic.upper() else "low_to_medium",
            "forbidden_assets": [
                "broadcast match footage",
                "official FIFA logo lockups",
                "commentator audio",
                "unlicensed player photos",
                "photorealistic fake match footage",
            ],
            "ai_disclosure_decision": disclosure,
            "youtube_policy_note": "Quality goal is original editorial value, not hiding AI use or bypassing detection.",
        },
        "voice": {
            "tts_style": profile["tone"],
            "energy": "7/10 for first 3 seconds, 5/10 middle, 8/10 final question",
            "pause_ms": [220, 280, 180, 320],
            "pronunciation_notes": ["Dunya Kupasi", "takim adlari kaynak veriye gore okunacak"],
        },
        "scenes": scenes,
        "metadata": {
            "title_options": title_options(idea),
            "description": description(idea, source),
            "hashtags": ["#dunyakupasi", "#worldcup", "#futbol", "#shorts"],
            "made_for_kids": False,
            "upload_length_policy": "Prefer under 60 seconds. If 60-180 seconds, avoid any claimed music or third-party content.",
        },
        "authenticity_fingerprint": authenticity_fingerprint(idea),
    }
    return packet


def build_markdown(packet: dict) -> str:
    scenes = "\n".join(
        dedent(
            f"""
            ### {scene['time']} - {scene['purpose']}

            Voiceover: {scene['voiceover']}

            Caption: {", ".join(scene['caption'])}

            Animation: {scene['animation']}

            Visual prompt: {scene['visual_prompt']}
            """
        ).strip()
        for scene in packet["scenes"]
    )

    titles = "\n".join(f"- {title}" for title in packet["metadata"]["title_options"])
    rules = "\n".join(f"- {rule}" for rule in packet["creative_directive"]["human_quality_rules"])
    forbidden = "\n".join(f"- {item}" for item in packet["rights_and_policy"]["forbidden_assets"])

    return "\n".join(
        [
            f"# Production Packet: {packet['id']}",
            "",
            f"Channel: {packet['channel']}",
            f"Topic: {packet['topic']}",
            f"Angle: {packet['angle']}",
            f"Target duration: {packet['duration_seconds_target']} seconds",
            "",
            "## Creative Directive",
            "",
            f"Tone: {packet['creative_directive']['tone']}",
            "",
            f"Visual style: {packet['creative_directive']['visual_style']}",
            "",
            f"Pace: {packet['creative_directive']['pace']}",
            "",
            "Human quality rules:",
            "",
            rules,
            "",
            "## Rights and Policy",
            "",
            f"Copyright risk: {packet['rights_and_policy']['copyright_risk']}",
            "",
            f"AI disclosure decision: {packet['rights_and_policy']['ai_disclosure_decision']}",
            "",
            f"Policy note: {packet['rights_and_policy']['youtube_policy_note']}",
            "",
            "Forbidden assets:",
            "",
            forbidden,
            "",
            "## Voice",
            "",
            f"TTS style: {packet['voice']['tts_style']}",
            "",
            f"Energy: {packet['voice']['energy']}",
            "",
            "## Scenes",
            "",
            scenes,
            "",
            "## Metadata",
            "",
            "Title options:",
            "",
            titles,
            "",
            "Description:",
            "",
            packet["metadata"]["description"],
            "",
            f"Hashtags: {' '.join(packet['metadata']['hashtags'])}",
            "",
            "## Authenticity Fingerprint",
            "",
            packet["authenticity_fingerprint"],
            "",
        ]
    )


def determine_ai_disclosure(idea: ContentIdea) -> str:
    if idea.format in {"harita", "quiz", "bilgi_soklamasi", "mac_senaryosu"}:
        return (
            "Likely No if final video uses non-realistic animation/infographics only. "
            "Yes if photorealistic AI scenes, fake match footage, AI music, or real-person likeness are generated."
        )
    return "Manual review required before upload."


def visual_prompt(idea: ContentIdea, scene: str) -> str:
    return (
        f"Vertical 9:16 editorial football short visual for '{idea.topic}', scene: {scene}. "
        "Use abstract pitch lines, country color accents, clean data cards, subtle film grain, "
        "no official logos, no broadcast footage, no photorealistic player likeness."
    )


def title_options(idea: ContentIdea) -> list[str]:
    clean_topic = idea.topic.strip()
    return [
        f"Bu Dunya Kupasi Detayi: {clean_topic}",
        f"{clean_topic} Hakkinda Kacirdigin Sey",
        f"Dunya Kupasi'nda Bu Hikaye Buyuyebilir",
    ]


def description(idea: ContentIdea, source: str) -> str:
    return (
        f"{idea.topic} hakkinda kisa Dunya Kupasi anlatimi. "
        f"Aci: {idea.angle}. Kaynak kontrolu: {source}. "
        "Video telifli mac goruntusu kullanmadan editorial animasyon olarak uretilmelidir."
    )


def captionize(text: str) -> list[str]:
    words = [word.strip(".,:;!?") for word in text.split()]
    chunks = []
    for index in range(0, len(words), 4):
        chunk = " ".join(words[index : index + 4])
        if chunk:
            chunks.append(chunk)
    return chunks[:4]


def authenticity_fingerprint(idea: ContentIdea) -> str:
    return (
        f"{idea.format}|{len(idea.topic)}chars|angle:{slugify(idea.angle)[:24]}|"
        f"visual:{slugify(FORMAT_PROFILES.get(idea.format, FORMAT_PROFILES['bilgi_soklamasi'])['visual_style'])[:28]}"
    )


def slugify(value: str) -> str:
    keep = []
    for char in value.lower():
        if char.isalnum():
            keep.append(char)
        elif char in {" ", "-", "_", "/"}:
            keep.append("_")
    slug = "".join(keep).strip("_")
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug[:70] or "short"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    packets = []

    for idea in read_queue():
        if idea.status.lower() not in {"draft", "ready"}:
            continue

        packet = build_packet(idea)
        packets.append(packet)
        base_name = f"{idea.id}_{slugify(idea.topic)}"
        json_path = OUTPUT_DIR / f"{base_name}.json"
        md_path = OUTPUT_DIR / f"{base_name}.md"

        json_path.write_text(json.dumps(packet, ensure_ascii=True, indent=2), encoding="utf-8")
        md_path.write_text(build_markdown(packet), encoding="utf-8")
        print(f"wrote {json_path}")
        print(f"wrote {md_path}")

    manifest_path = OUTPUT_DIR / "manifest.json"
    manifest_path.write_text(json.dumps([asdict_to_manifest(packet) for packet in packets], indent=2), encoding="utf-8")
    print(f"wrote {manifest_path}")


def asdict_to_manifest(packet: dict) -> dict:
    return {
        "id": packet["id"],
        "channel": packet["channel"],
        "topic": packet["topic"],
        "format": packet["format"],
        "target_duration": packet["duration_seconds_target"],
        "ai_disclosure_decision": packet["rights_and_policy"]["ai_disclosure_decision"],
        "authenticity_fingerprint": packet["authenticity_fingerprint"],
    }


if __name__ == "__main__":
    main()

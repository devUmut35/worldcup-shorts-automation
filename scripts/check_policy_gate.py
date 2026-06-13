from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKET_DIR = ROOT / "output" / "production_packets"
REPORT_PATH = ROOT / "output" / "policy_report.md"


BLOCKING_PHRASES = {
    "broadcast match footage",
    "official fifa logo lockups",
    "commentator audio",
    "unlicensed player photos",
    "photorealistic fake match footage",
}


def load_packets() -> list[dict]:
    packets = []
    for path in sorted(PACKET_DIR.glob("*.json")):
        if path.name == "manifest.json":
            continue
        packets.append(json.loads(path.read_text(encoding="utf-8")))
    return packets


def analyze_packet(packet: dict) -> tuple[list[str], list[str]]:
    warnings = []
    blockers = []

    source = packet.get("source_url", "")
    if not source or source == "manual_fact_check_required":
        blockers.append("source_url missing or manual fact check required")

    policy = packet.get("rights_and_policy", {})
    disclosure = policy.get("ai_disclosure_decision", "")
    if "Yes if" in disclosure:
        warnings.append("AI disclosure depends on final visual/audio implementation")

    forbidden = {item.lower() for item in policy.get("forbidden_assets", [])}
    if not BLOCKING_PHRASES.issubset(forbidden):
        warnings.append("forbidden asset list is incomplete")

    duration = packet.get("duration_seconds_target", 0)
    if duration > 60:
        warnings.append("over 60 seconds; any active Content ID claim can block a 1-3 minute Short")

    fingerprint = packet.get("authenticity_fingerprint", "")
    if not fingerprint:
        blockers.append("missing authenticity fingerprint")

    scene_prompts = " ".join(scene.get("visual_prompt", "") for scene in packet.get("scenes", [])).lower()
    if "no official logos" not in scene_prompts:
        warnings.append("visual prompts do not explicitly forbid official logos")
    if "no broadcast footage" not in scene_prompts:
        warnings.append("visual prompts do not explicitly forbid broadcast footage")
    if "no photorealistic player likeness" not in scene_prompts:
        warnings.append("visual prompts do not explicitly forbid photorealistic player likeness")

    return blockers, warnings


def build_report(packets: list[dict]) -> tuple[str, bool]:
    lines = [
        "# Policy Gate Report",
        "",
        "This report checks source, copyright, AI disclosure, and inauthentic-content risks before render/upload.",
        "",
    ]
    has_blockers = False

    if not packets:
        return "# Policy Gate Report\n\nNo production packets found.\n", True

    for packet in packets:
        blockers, warnings = analyze_packet(packet)
        has_blockers = has_blockers or bool(blockers)
        status = "BLOCKED" if blockers else "WARN" if warnings else "PASS"
        lines.extend(
            [
                f"## {packet.get('id')} - {packet.get('topic')}",
                "",
                f"Status: {status}",
                "",
            ]
        )

        if blockers:
            lines.append("Blockers:")
            lines.append("")
            lines.extend(f"- {item}" for item in blockers)
            lines.append("")

        if warnings:
            lines.append("Warnings:")
            lines.append("")
            lines.extend(f"- {item}" for item in warnings)
            lines.append("")

        lines.append(f"Authenticity fingerprint: {packet.get('authenticity_fingerprint', 'missing')}")
        lines.append("")

    return "\n".join(lines), has_blockers


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 when blockers are found.")
    args = parser.parse_args()

    packets = load_packets()
    report, has_blockers = build_report(packets)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"wrote {REPORT_PATH}")

    if args.strict and has_blockers:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

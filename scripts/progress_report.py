#!/usr/bin/env python3
"""
progress_report.py — Generate migration progress report from checklist.json.

Usage:
  python3 progress_report.py
  python3 progress_report.py --format markdown
  python3 progress_report.py --format telegram

Output: stdout (for agent to send to user)
"""

import argparse
import json
import os
import sys
from pathlib import Path
from datetime import datetime

WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", Path.home() / ".openclaw" / "workspace"))
CHECKLIST_PATH = WORKSPACE / "migration" / "progress" / "checklist.json"


def load_checklist() -> dict:
    if not CHECKLIST_PATH.exists():
        print("ERROR: checklist.json not found. Run Phase 1 first.")
        sys.exit(1)
    with open(CHECKLIST_PATH) as f:
        return json.load(f)


def calculate_stats(checklist: dict) -> dict:
    """Calculate progress statistics."""
    modules = checklist.get("modules", {})
    stats = {
        "total_modules": len(modules),
        "total_features": 0,
        "by_phase": {
            "audited": 0,
            "specced": 0,
            "built_backend": 0,
            "built_frontend": 0,
            "tested": 0,
            "verified": 0
        },
        "modules_status": {},
        "blockers": checklist.get("blockers", []),
        "open_questions": checklist.get("open_questions", [])
    }

    for mod_name, mod in modules.items():
        features = mod.get("features", {})
        feature_count = len(features)
        stats["total_features"] += feature_count

        mod_stats = {"total": feature_count}
        for phase in stats["by_phase"]:
            count = sum(1 for f in features.values() if f.get(phase))
            stats["by_phase"][phase] += count
            mod_stats[phase] = count

        # Determine module status
        if mod_stats.get("verified", 0) == feature_count and feature_count > 0:
            status = "DONE"
        elif mod_stats.get("built_backend", 0) > 0 or mod_stats.get("built_frontend", 0) > 0:
            status = "BUILDING"
        elif mod_stats.get("specced", 0) > 0:
            status = "SPECCING"
        elif mod_stats.get("audited", 0) > 0:
            status = "AUDITED"
        else:
            status = "PENDING"

        stats["modules_status"][mod_name] = {
            "status": status,
            "complexity": mod.get("complexity", "?"),
            "order": mod.get("dependency_order", 99),
            **mod_stats
        }

    return stats


def format_markdown(stats: dict, checklist: dict) -> str:
    """Format as markdown report."""
    total_f = stats["total_features"]
    verified = stats["by_phase"]["verified"]
    pct = round(verified / total_f * 100) if total_f else 0

    lines = [
        "# Migration Progress Report",
        f"\n**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"**Overall**: {verified}/{total_f} features verified ({pct}%)\n",
        "## Phase Progress\n",
        "| Phase | Done | Total | % |",
        "|---|---|---|---|"
    ]

    for phase, count in stats["by_phase"].items():
        phase_pct = round(count / total_f * 100) if total_f else 0
        lines.append(f"| {phase} | {count} | {total_f} | {phase_pct}% |")

    lines.append("\n## Modules\n")
    lines.append("| # | Module | Status | Complexity | Features | Audited | Specced | Built(B) | Built(F) | Tested | Verified |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")

    for mod_name, ms in sorted(stats["modules_status"].items(), key=lambda x: x[1]["order"]):
        icon = {"DONE": "✅", "BUILDING": "🔨", "SPECCING": "📝", "AUDITED": "🔍", "PENDING": "⏳"}.get(ms["status"], "?")
        lines.append(
            f"| {ms['order']} | {mod_name} | {icon} {ms['status']} | {ms['complexity']} | "
            f"{ms['total']} | {ms.get('audited', 0)} | {ms.get('specced', 0)} | "
            f"{ms.get('built_backend', 0)} | {ms.get('built_frontend', 0)} | "
            f"{ms.get('tested', 0)} | {ms.get('verified', 0)} |"
        )

    if stats["blockers"]:
        lines.append("\n## Blockers\n")
        for b in stats["blockers"]:
            lines.append(f"- ❌ {b}")

    if stats["open_questions"]:
        lines.append("\n## Open Questions\n")
        for q in stats["open_questions"]:
            lines.append(f"- ❓ {q}")

    return "\n".join(lines)


def format_telegram(stats: dict, checklist: dict) -> str:
    """Format as compact Telegram message."""
    total_f = stats["total_features"]
    verified = stats["by_phase"]["verified"]
    built = stats["by_phase"]["built_backend"]
    specced = stats["by_phase"]["specced"]
    audited = stats["by_phase"]["audited"]
    pct = round(verified / total_f * 100) if total_f else 0

    # Progress bar
    bar_len = 20
    filled = round(pct / 100 * bar_len)
    bar = "█" * filled + "░" * (bar_len - filled)

    lines = [
        f"📊 Migration Progress — {datetime.now().strftime('%b %d')}",
        f"\n{bar} {pct}%",
        f"\n🔍 Audited: {audited}/{total_f}",
        f"📝 Specced: {specced}/{total_f}",
        f"🔨 Built: {built}/{total_f}",
        f"✅ Verified: {verified}/{total_f}",
        "\nModules:"
    ]

    for mod_name, ms in sorted(stats["modules_status"].items(), key=lambda x: x[1]["order"]):
        icon = {"DONE": "✅", "BUILDING": "🔨", "SPECCING": "📝", "AUDITED": "🔍", "PENDING": "⏳"}.get(ms["status"], "?")
        lines.append(f"  {icon} {mod_name} ({ms.get('verified', 0)}/{ms['total']})")

    if stats["blockers"]:
        lines.append(f"\n⚠️ Blockers: {len(stats['blockers'])}")
        for b in stats["blockers"][:3]:
            lines.append(f"  - {b}")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate migration progress report")
    parser.add_argument("--format", choices=["markdown", "telegram"], default="markdown")
    args = parser.parse_args()

    checklist = load_checklist()
    stats = calculate_stats(checklist)

    if args.format == "telegram":
        print(format_telegram(stats, checklist))
    else:
        print(format_markdown(stats, checklist))


if __name__ == "__main__":
    main()

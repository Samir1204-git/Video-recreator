"""Structured recreation brief (Claude-style) — deterministic local emit."""
import json
import logging
from pathlib import Path

log = logging.getLogger(__name__)


def build_claude_brief(timeline: dict, analysis_dir: Path) -> dict:
    v = timeline.get("video", {})
    brief = {
        "global_intent": (
            f"Recreate a {v.get('duration_sec', 0)}s clip at {v.get('width', 0)}x{v.get('height', 0)} "
            f"with {timeline.get('scene_count', 1)} scene(s), preserving cinematic feel."
        ),
        "preservation_rules": [
            f"Keep dominant shot type: {timeline.get('shot_dominant', 'medium')}",
            f"Keep global camera behavior: {timeline.get('camera_global_label', 'static')}",
            f"Keep lighting mood: {timeline.get('lighting_mood', 'balanced')}",
            f"Keep composition style: {timeline.get('composition_dominant', 'rule_of_thirds')}",
        ],
        "risk_register": [
            "Monocular zoom/dolly disambiguation may be noisy.",
            "Shot type classification edge cases (medium vs medium_close_up).",
            "Scene detection threshold may over/under segment fast cuts.",
        ],
        "per_scene": [
            {
                "scene_id": s.get("scene_id"),
                "start_frame": s.get("start_frame"),
                "end_frame": s.get("end_frame"),
                "length": s.get("length"),
                "note": "Refine subject, wardrobe, environment in Claude pass.",
            }
            for s in timeline.get("scenes", [])
        ],
        "engineering_qa": [
            "Verify frame count matches expected fps*duration.",
            "Verify keyframe count > 0.",
            "Verify camera_motion.json global_label is plausible.",
        ],
        "narrative_qa": [
            "Does each scene have a clear beat?",
            "Does lighting mood remain consistent unless story demands change?",
        ],
    }

    (analysis_dir / "claude_brief.json").write_text(json.dumps(brief, indent=2))

    md_lines = [
        "# Claude Recreation Brief\n",
        f"## Global intent\n{brief['global_intent']}\n",
        "## Preservation rules",
        *[f"- {r}" for r in brief["preservation_rules"]],
        "\n## Risks",
        *[f"- {r}" for r in brief["risk_register"]],
        "\n## Per-scene",
    ]
    for s in brief["per_scene"]:
        md_lines.append(f"- Scene {s['scene_id']}: frames {s['start_frame']}–{s['end_frame']} ({s['length']} frames)")
    (analysis_dir / "claude_brief.md").write_text("\n".join(md_lines))

    log.info("[claude_brief] wrote claude_brief.json + claude_brief.md")
    return brief

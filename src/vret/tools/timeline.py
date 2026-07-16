"""Assemble a unified timeline.json combining scenes/motion/lighting/etc."""
import json
import logging
from pathlib import Path

log = logging.getLogger(__name__)


def build_timeline(analysis_dir: Path, metadata_summary: dict) -> dict:
    def _load(name):
        p = analysis_dir / name
        return json.loads(p.read_text()) if p.exists() else {}

    scenes = _load("scenes.json")
    motion = _load("motion.json")
    camera = _load("camera_motion.json")
    shot = _load("shot_type.json")
    lighting = _load("lighting.json")
    comp = _load("composition.json")

    timeline = {
        "video": metadata_summary,
        "scenes": scenes.get("scenes", []),
        "scene_count": scenes.get("count", 0),
        "motion_avg": motion.get("avg_magnitude", 0.0),
        "camera_global_label": camera.get("global_label", "static"),
        "shot_dominant": shot.get("dominant", "unknown"),
        "lighting_mood": lighting.get("mood", "balanced"),
        "composition_dominant": comp.get("dominant", "unknown"),
    }
    out = analysis_dir / "timeline.json"
    out.write_text(json.dumps(timeline, indent=2))
    log.info(f"[timeline] wrote {out.name}")
    return timeline

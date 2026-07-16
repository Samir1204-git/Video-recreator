"""Generate model-aware prompts (Veo3 / Kling / Runway / Sora / Pika)."""
import logging
from pathlib import Path

log = logging.getLogger(__name__)


def _base_fields(timeline: dict) -> dict:
    v = timeline.get("video", {})
    return {
        "duration": v.get("duration_sec", 0),
        "resolution": f"{v.get('width', 0)}x{v.get('height', 0)}",
        "fps": v.get("fps", 0),
        "camera": timeline.get("camera_global_label", "static"),
        "shot": timeline.get("shot_dominant", "medium"),
        "lighting": timeline.get("lighting_mood", "balanced"),
        "composition": timeline.get("composition_dominant", "rule_of_thirds"),
        "scenes": timeline.get("scene_count", 1),
        "motion_avg": timeline.get("motion_avg", 0.0),
    }


def generate_prompts(timeline: dict, prompts_dir: Path) -> dict:
    prompts_dir.mkdir(parents=True, exist_ok=True)
    f = _base_fields(timeline)

    veo = f"""# Veo 3 Prompt

**Subject / Scene**: [describe subject]
**Style**: cinematic, {f['lighting']} lighting
**Camera**: {f['camera']}, {f['shot']} shot
**Composition**: {f['composition']}
**Duration**: {f['duration']} seconds
**Resolution**: {f['resolution']} @ {f['fps']}fps
**Scenes**: {f['scenes']} distinct scenes
**Motion intensity**: {f['motion_avg']:.2f}

Recreate a video with the above cinematic parameters.
"""

    kling = f"""# Kling 2.x Prompt

Subject: [describe]
Camera movement: {f['camera']}
Shot size: {f['shot']}
Lighting mood: {f['lighting']}
Composition style: {f['composition']}
Duration: {f['duration']}s at {f['fps']}fps
Aspect: {f['resolution']}
"""

    runway = f"""# Runway Gen-4 Prompt

A {f['shot'].replace('_', ' ')} shot with {f['camera'].replace('_', ' ')} camera movement.
Lighting: {f['lighting'].replace('_', ' ')}.
Composition: {f['composition'].replace('_', ' ')}.
Duration: {f['duration']}s.
"""

    sora = f"""# Sora Prompt

Cinematic {f['shot'].replace('_', ' ')} shot, {f['camera'].replace('_', ' ')} camera,
{f['lighting'].replace('_', ' ')} lighting, {f['composition'].replace('_', ' ')} composition.
Sequence contains {f['scenes']} scenes over {f['duration']} seconds.
"""

    pika = f"""# Pika 2 Prompt

{f['shot'].replace('_', ' ')} | camera: {f['camera'].replace('_', ' ')} | 
lighting: {f['lighting']} | composition: {f['composition']} | 
{f['duration']}s @ {f['fps']}fps
"""

    outputs = {
        "veo3.md": veo,
        "kling.md": kling,
        "runway.md": runway,
        "sora.md": sora,
        "pika.md": pika,
    }
    for name, content in outputs.items():
        (prompts_dir / name).write_text(content)
    log.info(f"[prompts] wrote {len(outputs)} model prompts")
    return outputs

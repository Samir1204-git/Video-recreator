"""Main VRET pipeline orchestrator."""
import json
import logging
from pathlib import Path

from vret.tools.verify import verify_dependencies
from vret.tools.metadata import extract_metadata
from vret.tools.extract_frames import extract_frames
from vret.tools.keyframes import extract_keyframes
from vret.tools.scene_detector import detect_scenes
from vret.tools.motion import analyze_motion
from vret.tools.camera_motion import analyze_camera_motion
from vret.tools.shot_type import analyze_shot_types
from vret.tools.lighting import analyze_lighting
from vret.tools.composition import analyze_composition
from vret.tools.timeline import build_timeline
from vret.tools.storyboard import build_storyboard
from vret.tools.prompt_engine import generate_prompts
from vret.tools.claude_brief import build_claude_brief

log = logging.getLogger(__name__)


def run_pipeline(video_path: Path, output_root: Path, resume: bool = True, fps: int = 1) -> dict:
    # setup output dirs
    dirs = {
        "metadata": output_root / "metadata",
        "frames": output_root / "frames",
        "keyframes": output_root / "keyframes",
        "analysis": output_root / "analysis",
        "storyboard": output_root / "storyboard",
        "prompts": output_root / "prompts",
        "reports": output_root / "reports",
        "logs": output_root / "logs",
    }
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)

    log.info("=" * 60)
    log.info(f"VRET pipeline start: {video_path}")
    log.info("=" * 60)

    # stage 1: verify
    deps = verify_dependencies()
    if not all(deps.values()):
        raise RuntimeError(f"Missing dependencies: {deps}")

    # stage 2: metadata
    meta = extract_metadata(video_path, dirs["metadata"])

    # stage 3: frames
    frame_count = extract_frames(video_path, dirs["frames"], fps=fps, resume=resume)

    # stage 4: keyframes
    key_count = extract_keyframes(video_path, dirs["keyframes"], resume=resume)

    # stage 5-11: analysis
    scenes = detect_scenes(dirs["frames"], dirs["analysis"])
    motion = analyze_motion(dirs["frames"], dirs["analysis"])
    camera = analyze_camera_motion(dirs["frames"], dirs["analysis"])
    shot = analyze_shot_types(dirs["frames"], dirs["analysis"])
    lighting = analyze_lighting(dirs["frames"], dirs["analysis"])
    comp = analyze_composition(dirs["frames"], dirs["analysis"])

    # stage 12: timeline
    timeline = build_timeline(dirs["analysis"], meta)

    # stage 13: storyboard
    build_storyboard(dirs["frames"], dirs["storyboard"])

    # stage 14: prompts + claude brief
    generate_prompts(timeline, dirs["prompts"])
    build_claude_brief(timeline, dirs["analysis"])

    # final report
    summary = {
        "video": meta,
        "frame_count": frame_count,
        "keyframe_count": key_count,
        "scene_count": scenes["count"],
        "motion_avg": motion["avg_magnitude"],
        "camera_global_label": camera["global_label"],
        "shot_dominant": shot["dominant"],
        "lighting_mood": lighting["mood"],
        "composition_dominant": comp["dominant"],
    }
    (dirs["reports"] / "run_summary.json").write_text(json.dumps(summary, indent=2))

    md = f"""# VRET Run Report

**Video**: {meta.get('filename')}
**Duration**: {meta.get('duration_sec')} s
**Resolution**: {meta.get('width')}x{meta.get('height')}
**FPS**: {meta.get('fps')}

## Extraction
- Frames extracted: {frame_count}
- Keyframes extracted: {key_count}

## Analysis
- Scenes: {scenes['count']}
- Motion avg: {motion['avg_magnitude']:.3f}
- Global camera: **{camera['global_label']}**
- Dominant shot: **{shot['dominant']}**
- Lighting mood: **{lighting['mood']}**
- Composition: **{comp['dominant']}**

## Outputs
- `output/analysis/timeline.json`
- `output/analysis/claude_brief.md`
- `output/storyboard/storyboard.jpg`
- `output/prompts/veo3.md`, `kling.md`, `runway.md`, `sora.md`, `pika.md`
"""
    (dirs["reports"] / "run_report.md").write_text(md)

    log.info("VRET pipeline complete")
    return summary

# Changelog

## v0.4.0
### Added
- `shot_type.py` — 7-way shot-size classifier (Canny + largest contour saliency)
- `camera_motion.py` — ORB + RANSAC homography ? pan/tilt/roll/zoom
- `prompt_engine.py` — 5 model-aware templates (Veo3, Kling, Runway, Sora, Pika)
- `claude_brief.py` — structured recreation brief (JSON + Markdown)
- Extended `config/defaults.json` with camera_intrinsics + shot_buckets

### Changed
- `pipeline.py` orchestrates 14 stages
- `run_report.md` includes global camera label + shot type

### Known limitations
- Zoom/dolly disambiguation is monocular; may be noisy on fast cuts
- Shot-type edge cases (medium vs medium_close_up) can flip
- `claude_brief.py` emits deterministic local draft — no external LLM call

## v0.3.0
- Base pipeline: metadata, frames, keyframes, scenes, motion, lighting, composition, timeline, storyboard, single-template prompts

## v0.2.0
- Added scene detection + motion + storyboard

## v0.1.0
- Foundation: metadata + frames + keyframes + reports

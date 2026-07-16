# VRET — Video Reverse Engineering Toolkit (v0.4.0)

A modular pipeline that takes a source video and produces:
- metadata + frames + I-frame keyframes
- scene / motion / camera-motion / shot-type / lighting / composition analysis
- unified timeline JSON
- storyboard contact sheet
- model-aware prompts (Veo 3, Kling, Runway, Sora, Pika)
- structured recreation brief (Claude-style)

## Quick start (Ubuntu)

```bash
sudo apt update && sudo apt install -y ffmpeg python3-pip
unzip video-recreator-v0.4.0.zip
cd vret_v040
python3 -m pip install -e .
python3 run.py /full/path/to/source.mp4
```

## Outputs

```
output/
  metadata/       - ffprobe metadata + summary
  frames/         - sampled frames (fps=1 by default)
  keyframes/      - I-frame keyframes
  analysis/       - scenes, motion, camera_motion, shot_type,
                    lighting, composition, timeline, claude_brief
  storyboard/     - storyboard.jpg contact sheet
  prompts/        - veo3.md, kling.md, runway.md, sora.md, pika.md
  reports/        - run_summary.json + run_report.md
  logs/           - vret.log
```

## Resume mode

Existing frames are reused by default. To force re-extraction:

```bash
python3 run.py video.mp4 --no-resume
```

## Options

```
python3 run.py VIDEO [--output DIR] [--fps N] [--no-resume] [--verbose]
```

## License

MIT

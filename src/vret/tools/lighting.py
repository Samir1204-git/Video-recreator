"""Lighting summary: brightness / contrast / saturation."""
import json
import logging
from pathlib import Path

import cv2
import numpy as np

log = logging.getLogger(__name__)


def analyze_lighting(frames_dir: Path, analysis_dir: Path) -> dict:
    analysis_dir.mkdir(parents=True, exist_ok=True)
    frames = sorted(frames_dir.glob("frame_*.jpg"))
    per_frame = []
    for i, fp in enumerate(frames):
        img = cv2.imread(str(fp))
        if img is None:
            continue
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        per_frame.append({
            "frame": i,
            "brightness": float(np.mean(gray)),
            "contrast": float(np.std(gray)),
            "saturation": float(np.mean(hsv[:, :, 1])),
        })

    if per_frame:
        avg = {
            "brightness": float(np.mean([p["brightness"] for p in per_frame])),
            "contrast": float(np.mean([p["contrast"] for p in per_frame])),
            "saturation": float(np.mean([p["saturation"] for p in per_frame])),
        }
    else:
        avg = {"brightness": 0.0, "contrast": 0.0, "saturation": 0.0}

    # heuristic mood
    if avg["brightness"] < 60:
        mood = "low_key_dark"
    elif avg["brightness"] > 180:
        mood = "high_key_bright"
    else:
        mood = "balanced"

    result = {"per_frame": per_frame, "average": avg, "mood": mood}
    (analysis_dir / "lighting.json").write_text(json.dumps(result, indent=2))
    log.info(f"[lighting] mood={mood}, brightness={avg['brightness']:.1f}")
    return result

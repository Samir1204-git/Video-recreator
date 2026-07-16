"""Heuristic scene boundary detection using frame histogram difference."""
import json
import logging
from pathlib import Path

import cv2
import numpy as np

log = logging.getLogger(__name__)


def detect_scenes(frames_dir: Path, analysis_dir: Path, threshold: float = 0.35) -> dict:
    analysis_dir.mkdir(parents=True, exist_ok=True)
    frames = sorted(frames_dir.glob("frame_*.jpg"))
    if len(frames) < 2:
        log.warning("[scenes] not enough frames")
        result = {"scenes": [], "count": 0}
        (analysis_dir / "scenes.json").write_text(json.dumps(result, indent=2))
        return result

    scenes = []
    current_start = 0
    prev_hist = None

    for i, fp in enumerate(frames):
        img = cv2.imread(str(fp))
        if img is None:
            continue
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [50, 60], [0, 180, 0, 256])
        cv2.normalize(hist, hist)
        if prev_hist is not None:
            diff = 1.0 - cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL)
            if diff > threshold:
                scenes.append({
                    "scene_id": len(scenes) + 1,
                    "start_frame": current_start,
                    "end_frame": i - 1,
                    "length": i - current_start,
                })
                current_start = i
        prev_hist = hist

    scenes.append({
        "scene_id": len(scenes) + 1,
        "start_frame": current_start,
        "end_frame": len(frames) - 1,
        "length": len(frames) - current_start,
    })

    result = {"scenes": scenes, "count": len(scenes), "threshold": threshold}
    (analysis_dir / "scenes.json").write_text(json.dumps(result, indent=2))
    log.info(f"[scenes] detected {len(scenes)} scenes")
    return result

"""Shot-size classification using saliency (Canny + largest contour)."""
import json
import logging
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

log = logging.getLogger(__name__)


def _classify(saliency_ratio: float) -> str:
    if saliency_ratio > 0.55:
        return "extreme_close_up"
    if saliency_ratio > 0.35:
        return "close_up"
    if saliency_ratio > 0.20:
        return "medium_close_up"
    if saliency_ratio > 0.10:
        return "medium"
    if saliency_ratio > 0.05:
        return "medium_long"
    if saliency_ratio > 0.02:
        return "long"
    return "extreme_long"


def analyze_shot_types(frames_dir: Path, analysis_dir: Path) -> dict:
    analysis_dir.mkdir(parents=True, exist_ok=True)
    frames = sorted(frames_dir.glob("frame_*.jpg"))
    per_frame = []
    for i, fp in enumerate(frames):
        img = cv2.imread(str(fp), cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue
        edges = cv2.Canny(img, 80, 180)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        h, w = img.shape
        total = h * w
        largest = max((cv2.contourArea(c) for c in contours), default=0.0)
        ratio = float(largest) / float(total) if total > 0 else 0.0
        per_frame.append({
            "frame": i,
            "saliency_ratio": round(ratio, 4),
            "label": _classify(ratio),
        })

    counter = Counter(x["label"] for x in per_frame)
    summary = {"per_frame": per_frame, "distribution": dict(counter),
               "dominant": counter.most_common(1)[0][0] if counter else "unknown"}
    (analysis_dir / "shot_type.json").write_text(json.dumps(summary, indent=2))
    log.info(f"[shot_type] dominant={summary['dominant']}")
    return summary

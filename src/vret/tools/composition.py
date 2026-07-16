"""Composition heuristic: center-bias vs rule-of-thirds."""
import json
import logging
from pathlib import Path

import cv2
import numpy as np

log = logging.getLogger(__name__)


def analyze_composition(frames_dir: Path, analysis_dir: Path) -> dict:
    analysis_dir.mkdir(parents=True, exist_ok=True)
    frames = sorted(frames_dir.glob("frame_*.jpg"))
    per_frame = []
    for i, fp in enumerate(frames):
        img = cv2.imread(str(fp), cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue
        h, w = img.shape
        edges = cv2.Canny(img, 80, 180)
        ys, xs = np.where(edges > 0)
        if len(xs) == 0:
            per_frame.append({"frame": i, "type": "empty"})
            continue
        cx, cy = float(np.mean(xs)) / w, float(np.mean(ys)) / h
        # thirds points at 1/3 and 2/3
        thirds_dist = min(
            abs(cx - 1/3), abs(cx - 2/3)
        ) + min(abs(cy - 1/3), abs(cy - 2/3))
        center_dist = abs(cx - 0.5) + abs(cy - 0.5)
        style = "rule_of_thirds" if thirds_dist < center_dist else "center_bias"
        per_frame.append({
            "frame": i,
            "cx": round(cx, 3),
            "cy": round(cy, 3),
            "style": style,
        })

    from collections import Counter
    styles = Counter(p.get("style", "empty") for p in per_frame)
    dominant = styles.most_common(1)[0][0] if styles else "unknown"
    result = {"per_frame": per_frame, "distribution": dict(styles), "dominant": dominant}
    (analysis_dir / "composition.json").write_text(json.dumps(result, indent=2))
    log.info(f"[composition] dominant={dominant}")
    return result

"""Optical flow based motion magnitude estimate."""
import json
import logging
from pathlib import Path

import cv2
import numpy as np

log = logging.getLogger(__name__)


def analyze_motion(frames_dir: Path, analysis_dir: Path) -> dict:
    analysis_dir.mkdir(parents=True, exist_ok=True)
    frames = sorted(frames_dir.glob("frame_*.jpg"))
    if len(frames) < 2:
        result = {"pairs": [], "avg_magnitude": 0.0}
        (analysis_dir / "motion.json").write_text(json.dumps(result, indent=2))
        return result

    prev = cv2.imread(str(frames[0]), cv2.IMREAD_GRAYSCALE)
    pairs = []
    for i in range(1, len(frames)):
        cur = cv2.imread(str(frames[i]), cv2.IMREAD_GRAYSCALE)
        if cur is None or prev is None:
            continue
        if prev.shape != cur.shape:
            cur = cv2.resize(cur, (prev.shape[1], prev.shape[0]))
        flow = cv2.calcOpticalFlowFarneback(prev, cur, None,
                                            0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.linalg.norm(flow, axis=2)
        pairs.append({
            "pair": [i - 1, i],
            "mean_magnitude": float(np.mean(mag)),
            "max_magnitude": float(np.max(mag)),
        })
        prev = cur

    avg = float(np.mean([p["mean_magnitude"] for p in pairs])) if pairs else 0.0
    result = {"pairs": pairs, "avg_magnitude": avg}
    (analysis_dir / "motion.json").write_text(json.dumps(result, indent=2))
    log.info(f"[motion] analyzed {len(pairs)} pairs, avg_mag={avg:.3f}")
    return result

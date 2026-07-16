"""Camera motion decomposition: pan/tilt/roll/zoom/dolly via RANSAC homography."""
import json
import logging
from pathlib import Path

import cv2
import numpy as np

log = logging.getLogger(__name__)


def _label(pan, tilt, zoom, roll):
    parts = []
    if abs(pan) > 0.5:
        parts.append("pan_right" if pan > 0 else "pan_left")
    if abs(tilt) > 0.5:
        parts.append("tilt_down" if tilt > 0 else "tilt_up")
    if abs(zoom - 1.0) > 0.02:
        parts.append("zoom_in" if zoom > 1.0 else "zoom_out")
    if abs(roll) > 0.5:
        parts.append("roll_cw" if roll > 0 else "roll_ccw")
    return "+".join(parts) if parts else "static"


def analyze_camera_motion(frames_dir: Path, analysis_dir: Path) -> dict:
    analysis_dir.mkdir(parents=True, exist_ok=True)
    frames = sorted(frames_dir.glob("frame_*.jpg"))
    if len(frames) < 2:
        result = {"pairs": [], "global_label": "static"}
        (analysis_dir / "camera_motion.json").write_text(json.dumps(result, indent=2))
        return result

    orb = cv2.ORB_create(1500)
    matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

    pairs = []
    labels = []
    prev = cv2.imread(str(frames[0]), cv2.IMREAD_GRAYSCALE)
    prev_kp, prev_des = orb.detectAndCompute(prev, None)

    for i in range(1, len(frames)):
        cur = cv2.imread(str(frames[i]), cv2.IMREAD_GRAYSCALE)
        if cur is None:
            continue
        cur_kp, cur_des = orb.detectAndCompute(cur, None)
        pan = tilt = roll = 0.0
        zoom = 1.0
        label = "static"
        try:
            if prev_des is not None and cur_des is not None and len(prev_kp) > 10 and len(cur_kp) > 10:
                matches = matcher.match(prev_des, cur_des)
                matches = sorted(matches, key=lambda m: m.distance)[:200]
                if len(matches) >= 8:
                    src = np.float32([prev_kp[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
                    dst = np.float32([cur_kp[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)
                    H, _ = cv2.findHomography(src, dst, cv2.RANSAC, 3.0)
                    if H is not None:
                        pan = float(H[0, 2])
                        tilt = float(H[1, 2])
                        # roll from rotation part
                        roll = float(np.degrees(np.arctan2(H[1, 0], H[0, 0])))
                        # zoom from average scale
                        zoom = float((np.linalg.norm(H[:, 0]) + np.linalg.norm(H[:, 1])) / 2.0)
                        label = _label(pan, tilt, zoom, roll)
        except Exception as e:
            log.warning(f"[camera] frame pair {i-1}->{i} failed: {e}")

        pairs.append({
            "pair": [i - 1, i],
            "pan_px": round(pan, 3),
            "tilt_px": round(tilt, 3),
            "roll_deg": round(roll, 3),
            "zoom_factor": round(zoom, 4),
            "label": label,
        })
        labels.append(label)
        prev_kp, prev_des = cur_kp, cur_des

    # global label = most common non-static
    non_static = [l for l in labels if l != "static"]
    global_label = max(set(non_static), key=non_static.count) if non_static else "static"

    result = {"pairs": pairs, "global_label": global_label}
    (analysis_dir / "camera_motion.json").write_text(json.dumps(result, indent=2))
    log.info(f"[camera] global={global_label}, pairs={len(pairs)}")
    return result

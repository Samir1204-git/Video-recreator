"""Build a storyboard contact-sheet from frames."""
import logging
import math
from pathlib import Path

import cv2
import numpy as np

log = logging.getLogger(__name__)


def build_storyboard(frames_dir: Path, storyboard_dir: Path,
                     tile_w: int = 320, tile_h: int = 180, cols: int = 4) -> Path:
    storyboard_dir.mkdir(parents=True, exist_ok=True)
    frames = sorted(frames_dir.glob("frame_*.jpg"))
    if not frames:
        log.warning("[storyboard] no frames")
        return storyboard_dir / "storyboard.jpg"

    # sample max 24 frames evenly
    n = min(24, len(frames))
    step = max(1, len(frames) // n)
    sampled = frames[::step][:n]

    rows = math.ceil(len(sampled) / cols)
    canvas = np.zeros((rows * tile_h, cols * tile_w, 3), dtype=np.uint8)

    for idx, fp in enumerate(sampled):
        img = cv2.imread(str(fp))
        if img is None:
            continue
        img = cv2.resize(img, (tile_w, tile_h))
        r, c = idx // cols, idx % cols
        canvas[r*tile_h:(r+1)*tile_h, c*tile_w:(c+1)*tile_w] = img

    out = storyboard_dir / "storyboard.jpg"
    cv2.imwrite(str(out), canvas)
    log.info(f"[storyboard] wrote {out}")
    return out

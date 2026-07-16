"""Extract I-frame keyframes via ffmpeg."""
import subprocess
import logging
from pathlib import Path

log = logging.getLogger(__name__)


def extract_keyframes(video_path: Path, keyframes_dir: Path, resume: bool = True) -> int:
    keyframes_dir.mkdir(parents=True, exist_ok=True)
    existing = sorted(keyframes_dir.glob("key_*.jpg"))
    if resume and existing:
        log.info(f"[keyframes] resume: {len(existing)} existing keyframes")
        return len(existing)

    out_pattern = str(keyframes_dir / "key_%03d.jpg")
    cmd = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-vf", "select='eq(pict_type,I)'",
        "-vsync", "vfr", "-q:v", "2", out_pattern,
    ]
    log.info(f"[keyframes] extracting I-frames into {keyframes_dir}")
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    keys = sorted(keyframes_dir.glob("key_*.jpg"))
    log.info(f"[keyframes] extracted {len(keys)} keyframes")
    return len(keys)

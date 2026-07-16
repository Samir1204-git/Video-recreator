"""Extract frames at a given fps using ffmpeg."""
import subprocess
import logging
from pathlib import Path

log = logging.getLogger(__name__)


def extract_frames(video_path: Path, frames_dir: Path, fps: int = 1, resume: bool = True) -> int:
    """Extract frames at fps into frames_dir. Returns count of frames present."""
    frames_dir.mkdir(parents=True, exist_ok=True)
    existing = sorted(frames_dir.glob("frame_*.jpg"))
    if resume and existing:
        log.info(f"[frames] resume: {len(existing)} existing frames found, skipping extraction")
        return len(existing)

    out_pattern = str(frames_dir / "frame_%04d.jpg")
    cmd = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-vf", f"fps={fps}",
        "-q:v", "2", out_pattern,
    ]
    log.info(f"[frames] extracting at fps={fps} into {frames_dir}")
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    frames = sorted(frames_dir.glob("frame_*.jpg"))
    log.info(f"[frames] extracted {len(frames)} frames")
    return len(frames)

"""Extract video metadata via ffprobe."""
import json
import subprocess
import logging
from pathlib import Path

log = logging.getLogger(__name__)


def extract_metadata(video_path: Path, output_dir: Path) -> dict:
    """Run ffprobe and dump full metadata + a summary."""
    output_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffprobe", "-v", "error",
        "-show_format", "-show_streams",
        "-of", "json", str(video_path),
    ]
    log.info(f"[metadata] running ffprobe on {video_path.name}")
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(result.stdout)

    full_path = output_dir / f"{video_path.stem}_metadata.json"
    full_path.write_text(json.dumps(data, indent=2))

    # summary
    video_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    fmt = data.get("format", {})
    fps_str = video_stream.get("r_frame_rate", "0/1")
    try:
        num, den = fps_str.split("/")
        fps = float(num) / float(den) if float(den) else 0.0
    except Exception:
        fps = 0.0

    summary = {
        "filename": video_path.name,
        "duration_sec": float(fmt.get("duration", 0)),
        "size_bytes": int(fmt.get("size", 0)),
        "bit_rate": int(fmt.get("bit_rate", 0)) if fmt.get("bit_rate") else 0,
        "width": video_stream.get("width", 0),
        "height": video_stream.get("height", 0),
        "codec": video_stream.get("codec_name", "unknown"),
        "fps": round(fps, 3),
        "pix_fmt": video_stream.get("pix_fmt", "unknown"),
    }
    summary_path = output_dir / f"{video_path.stem}_metadata_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2))
    log.info(f"[metadata] wrote {summary_path.name}")
    return summary

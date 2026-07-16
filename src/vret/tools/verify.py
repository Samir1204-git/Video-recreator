"""Verify system dependencies (ffmpeg, ffprobe)."""
import shutil
import subprocess
import logging

log = logging.getLogger(__name__)


def check_binary(name: str) -> bool:
    """Check if a binary is available on PATH."""
    path = shutil.which(name)
    if path:
        log.info(f"[verify] {name} found at {path}")
        return True
    log.error(f"[verify] {name} NOT found on PATH")
    return False


def verify_dependencies() -> dict:
    """Verify all required dependencies."""
    results = {
        "ffmpeg": check_binary("ffmpeg"),
        "ffprobe": check_binary("ffprobe"),
    }

    for tool in ("ffmpeg", "ffprobe"):
        if results[tool]:
            try:
                out = subprocess.run(
                    [tool, "-version"],
                    capture_output=True, text=True, timeout=10
                )
                first_line = out.stdout.splitlines()[0] if out.stdout else "unknown"
                log.info(f"[verify] {tool} version: {first_line}")
            except Exception as e:
                log.warning(f"[verify] could not read {tool} version: {e}")

    return results

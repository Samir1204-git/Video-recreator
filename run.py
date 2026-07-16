#!/usr/bin/env python3
"""VRET entrypoint. Usage: python3 run.py /path/to/video.mp4 [--output DIR] [--no-resume] [--fps N]"""
import argparse
import logging
import sys
from pathlib import Path

# Make src/ importable when running directly from repo root
_repo_root = Path(__file__).resolve().parent
_src = _repo_root / "src"
if _src.exists():
    sys.path.insert(0, str(_src))

from vret.pipeline import run_pipeline
from vret import __version__


def main():
    ap = argparse.ArgumentParser(
        description=f"VRET v{__version__} — Video Reverse Engineering Toolkit"
    )
    ap.add_argument("video", type=Path, help="Path to source video (mp4/mov/etc)")
    ap.add_argument("--output", type=Path, default=Path("output"),
                    help="Output root directory (default: ./output)")
    ap.add_argument("--no-resume", action="store_true",
                    help="Force re-extraction (do not reuse existing frames)")
    ap.add_argument("--fps", type=int, default=1,
                    help="Frame extraction fps (default: 1)")
    ap.add_argument("--verbose", "-v", action="store_true")
    args = ap.parse_args()

    log_level = logging.DEBUG if args.verbose else logging.INFO
    args.output.mkdir(parents=True, exist_ok=True)
    log_dir = args.output / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(log_dir / "vret.log"),
        ],
    )

    if not args.video.exists():
        logging.error(f"Video not found: {args.video}")
        sys.exit(1)

    try:
        summary = run_pipeline(
            args.video.resolve(),
            args.output.resolve(),
            resume=not args.no_resume,
            fps=args.fps,
        )
        print("\n" + "=" * 60)
        print("VRET run complete")
        print("=" * 60)
        for k, v in summary.items():
            if k == "video":
                continue
            print(f"  {k}: {v}")
        print(f"\nReport: {args.output}/reports/run_report.md")
    except Exception as e:
        logging.exception(f"Pipeline failed: {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()

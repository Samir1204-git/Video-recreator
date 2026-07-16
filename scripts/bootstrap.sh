#!/usr/bin/env bash
# Bootstrap script for Ubuntu
set -e
echo "[bootstrap] Installing system deps..."
sudo apt update
sudo apt install -y ffmpeg python3-pip python3-venv

echo "[bootstrap] Installing Python deps..."
python3 -m pip install --upgrade pip
python3 -m pip install -e .

echo "[bootstrap] Done. Run: python3 run.py /path/to/video.mp4"

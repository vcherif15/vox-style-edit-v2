#!/usr/bin/env bash
# vox-style-edit-v2 setup: python deps + fonts. Ask the user before running.
set -e
python3 -m pip install --user pillow numpy opencv-python-headless faster-whisper kokoro-onnx
echo "Also need: ffmpeg on PATH."
echo "Kokoro voice model: download kokoro-v1.0.int8.onnx + voices-v1.0.bin"
echo "from the kokoro-onnx releases into ~/.cache/mg-voice/"
echo "Fonts (OFL): Inter Display Black/SemiBold + Instrument Serif into engine/fonts/"
echo "  https://github.com/rsms/inter  https://fonts.google.com/specimen/Instrument+Serif"

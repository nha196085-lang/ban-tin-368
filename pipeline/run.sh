#!/bin/bash
# Dựng bản tin từ content.json: cài đặt (nếu thiếu) -> giọng đọc -> hình -> âm thanh -> thumbnail
set -e
cd "$(dirname "$0")"
M=~/models; mkdir -p $M
python3 -c "import piper, sherpa_onnx, soundfile" 2>/dev/null || pip install -q --break-system-packages piper-tts sherpa-onnx soundfile numpy pillow
REL=https://github.com/k2-fsa/sherpa-onnx/releases/download
[ -f $M/vits-piper-vi_VN-vais1000-medium/vi_VN-vais1000-medium.onnx ] || (wget -q $REL/tts-models/vits-piper-vi_VN-vais1000-medium.tar.bz2 -O /tmp/tts.tar.bz2 && tar xjf /tmp/tts.tar.bz2 -C $M)
[ -f $M/sherpa-onnx-zipformer-vi-2025-04-20/tokens.txt ] || (wget -q $REL/asr-models/sherpa-onnx-zipformer-vi-2025-04-20.tar.bz2 -O /tmp/asr.tar.bz2 && tar xjf /tmp/asr.tar.bz2 -C $M)
[ "$1" = keep ] || rm -rf build; mkdir -p build
python3 voice.py 2>/dev/null
python3 render.py
python3 mix.py 2>&1 | tail -2
python3 thumb.py

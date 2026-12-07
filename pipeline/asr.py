"""Nghe lại giọng đọc bằng ASR tiếng Việt (zipformer-vi) để tìm chữ bị mất/đọc sai."""
import re, difflib, numpy as np, soundfile as sf, sherpa_onnx
import os
D = os.path.expanduser("~/models/sherpa-onnx-zipformer-vi-2025-04-20/")
_rec = None
def rec():
    global _rec
    if _rec is None:
        _rec = sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=D + "encoder-epoch-12-avg-8.onnx", decoder=D + "decoder-epoch-12-avg-8.onnx",
            joiner=D + "joiner-epoch-12-avg-8.onnx", tokens=D + "tokens.txt", num_threads=4, decoding_method="greedy_search")
    return _rec
def transcribe(a, sr):
    a = np.concatenate([np.zeros(int(0.3 * sr), "float32"), a.astype("float32"), np.zeros(int(0.5 * sr), "float32")])
    s = rec().create_stream(); s.accept_waveform(sr, a); rec().decode_stream(s)
    return s.result.text
def norm(t): return re.sub(r"[^\w\s]", " ", t.lower()).split()
def missing(expected, heard):
    e, h = norm(expected), norm(heard)
    sm = difflib.SequenceMatcher(a=e, b=h, autojunk=False)
    miss = [" ".join(e[i1:i2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op in ("delete", "replace")]
    miss += ["+" + " ".join(h[j1:j2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op == "insert"]
    return miss, sm.ratio()

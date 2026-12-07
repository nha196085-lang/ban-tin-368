"""Tạo giọng đọc tiếng Việt (Piper vi_VN-vais1000), ngắt theo cụm ý, kiểm tra bằng ASR.
Ghi build/voice/<cảnh>.wav và build/voice.json (thời lượng + mốc phụ đề)."""
import json, os, re, sys, warnings
import numpy as np, soundfile as sf
warnings.filterwarnings("ignore")
from piper import PiperVoice, SynthesisConfig
import content as C
from asr import transcribe, missing

MODEL = os.path.expanduser("~/models/vits-piper-vi_VN-vais1000-medium/vi_VN-vais1000-medium.onnx")
OUT = "build/voice"
BASE_SCALE = 1.36          # chậm hơn ~10% so với bản trước
TARGET_RATE = 3.9          # âm tiết/giây tối đa cho mỗi cụm
MIN_WORDS = 6              # cụm ngắn hơn được gộp với cụm kế tiếp (cụm quá ngắn dễ bị đọc sai)
TRIES = 10

# ASR viết tên riêng / chữ viết tắt theo cách khác: quy đổi trước khi so
ASR_FORM = [("vờ la đi mia pu tin", "vladimir putin"), ("pu tin", "putin"), ("đô nan trăm", "donald trump"),
            ("gờ hai mươi", "g hai mươi"), ("vê tê vê", "vtv"), ("độ xê", "độ c"), ("ét giây xi", "sjc")]
LOOSE = ["vladimir", "putin", "donald", "trump", "sjc", "vtv", "mai", "mi", "crem", "lin", "xéc", "gây", "la", "vờ", "rốp", "g", "c", "ét", "giây", "giầy", "xi", "xy", "sc"]

SPOKEN_ONLY = set()   # chữ phiên âm (tên riêng, viết tắt) chỉ có trong bản đọc: ASR viết khác, không tính lỗi
voice = PiperVoice.load(MODEL)
SR = voice.config.sample_rate

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.:])\s+", text.strip()) if s.strip()]

def phrases(sent):
    raw = [p.strip() for p in re.split(r"(?<=,)\s+", sent) if p.strip()]
    out = []
    for p in raw:
        if out and len(out[-1].split()) < MIN_WORDS:
            out[-1] = out[-1] + " " + p
        else:
            out.append(p)
    if len(out) > 1 and len(out[-1].split()) < 4:        # đuôi quá ngắn: gộp ngược
        tail = out.pop(); out[-1] = out[-1] + " " + tail
    assert " ".join(out) == " ".join(raw), (out, raw)   # không được mất / lặp cụm nào
    return out

def trim(a):
    nz = np.where(np.abs(a) > 0.004)[0]
    if not len(nz): return a
    a = a[max(0, nz[0] - int(0.05 * SR)): nz[-1] + int(0.15 * SR)].copy()
    f = int(0.008 * SR); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    return a

def synth(text, scale, ns, nw):
    text = text.replace("⸴", ",")   # dấu phẩy "mềm": đọc tách chữ nhưng không chia cụm
    cfg = SynthesisConfig(length_scale=scale, noise_scale=ns, noise_w_scale=nw)
    return trim(np.concatenate([c.audio_float_array for c in voice.synthesize(text, syn_config=cfg)]).astype("float32"))

def score(text, a):
    exp = text.lower().replace("⸴", "")
    for x, y in ASR_FORM: exp = exp.replace(x, y)
    miss, ratio = missing(exp, transcribe(a, SR))
    real = [m for m in miss if not all(w in LOOSE or w in SPOKEN_ONLY for w in m.lstrip("+").split())]
    return real, ratio

CACHE = "build/voice/ok"
def best_take(text):
    import hashlib
    os.makedirs(CACHE, exist_ok=True)
    key_path = f"{CACHE}/{hashlib.md5(text.encode()).hexdigest()}.wav"
    if os.path.exists(key_path):
        a, _ = sf.read(key_path, dtype="float32"); return a, [], len(text.split()) / (len(a) / SR), 0
    a, real, rate, tries = _best_take(text)
    if not real: sf.write(key_path, a, SR)
    return a, real, rate, tries

def _best_take(text):
    n = len(text.split())
    settings = [(0.667, 0.8), (0.5, 0.6), (0.6, 0.7), (0.4, 0.5), (0.667, 0.8), (0.5, 0.6)]
    best = None
    for t in range(TRIES):
        ns, nw = settings[t % len(settings)]
        scale = BASE_SCALE + 0.03 * (t // 2)
        a = synth(text, scale, ns, nw)
        rate = n / (len(a) / SR)
        if rate > TARGET_RATE:                       # vẫn nhanh: kéo chậm thêm
            a = synth(text, scale * rate / TARGET_RATE, ns, nw); rate = n / (len(a) / SR)
        real, ratio = score(text, a)
        key = (len(real), -ratio)
        if best is None or key < best[0]: best = (key, a, real, rate)
        if not real: break
    return best[1], best[2], best[3], t + 1

def comma_pause(prev):
    n = len(prev.split())
    return min(0.46, 0.29 + 0.011 * n)

def sentence_gap(sent):
    if sent.endswith(":"): return 0.45
    n = len(sent.split())
    if n <= 4: return 0.8
    return round(0.6 + min(0.22, n * 0.0055), 3)

def main():
    os.makedirs(OUT, exist_ok=True)
    items = [("00_intro", C.INTRO)] + [(f"{i+1:02d}_tin{i+1}", s) for i, s in enumerate(C.STORIES)] + [("99_outro", C.OUTRO)]
    seg = [(n, it["script"]) for n, it in items]
    SPOKEN = {n: it.get("spoken") or it["script"] for n, it in items}
    import asr
    for n, it in items:
        SPOKEN_ONLY.update(set(asr.norm(SPOKEN[n])) - set(asr.norm(it["script"])))
    info, report = {}, []
    for name, text in seg:
        orig, say = sentences(text), sentences(SPOKEN[name])
        assert len(orig) == len(say), (name, len(orig), len(say))
        parts, subs, t = [], [], 0.0
        for sent, said in zip(orig, say):
            ph = phrases(said); pieces = []
            for q, p in enumerate(ph):
                a, real, rate, tries = best_take(p)
                report.append((name, p, real, round(rate, 2), tries))
                pieces.append(a)
                if q < len(ph) - 1: pieces.append(np.zeros(int(comma_pause(p) * SR), "float32"))
            a = np.concatenate(pieces); gap = sentence_gap(sent)
            subs.append({"start": round(t, 3), "end": round(t + len(a) / SR, 3), "text": sent})
            parts += [a, np.zeros(int(gap * SR), "float32")]; t += len(a) / SR + gap
        full = np.concatenate(parts[:-1]); full = full / (np.abs(full).max() + 1e-9) * 0.9
        sf.write(f"{OUT}/{name}.wav", full, SR)
        info[name] = {"dur": round(len(full) / SR, 3), "subs": subs, "sr": SR}
        print(name, info[name]["dur"], flush=True)
    json.dump(info, open("build/voice.json", "w"), ensure_ascii=False, indent=1)
    json.dump(report, open("build/voice_check.json", "w"), ensure_ascii=False, indent=1)
    bad = [r for r in report if r[2]]
    print("cụm:", len(report), "còn lỗi:", len(bad))
    for r in bad: print("  ", r)
    print("tốc độ TB:", round(float(np.mean([r[3] for r in report])), 2), "âm tiết/giây")

if __name__ == "__main__":
    main()

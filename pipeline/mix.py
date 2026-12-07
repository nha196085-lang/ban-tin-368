"""Ghép giọng đọc + nhạc nền vào video, xuất bản hoàn chỉnh và phụ đề .srt."""
import json, os, re, subprocess
import numpy as np, soundfile as sf
import content as C

SR = 22050
OUT = "build"
LEAD = 1.0
marks = json.load(open(f"{OUT}/marks.json"))
voice = json.load(open(f"{OUT}/voice.json"))

def probe(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode())

# thời điểm bắt đầu thực của từng cảnh (theo file đã encode)
t, starts = 0.0, {}
for m in marks:
    starts[m["name"]] = t
    t += probe(f"{OUT}/{m['name']}.mp4")
TOTAL = probe(f"{OUT}/video_noaudio.mp4")
N = int(TOTAL * SR) + SR

# ---- giọng đọc
vo = np.zeros(N, dtype="float32"); active = np.zeros(N, dtype="float32")
for name, v in voice.items():
    src = f"{OUT}/voice/{name}.wav"
    a, sr = sf.read(src, dtype="float32"); assert sr == SR   # giữ giọng gốc (không lọc ấm)
    a = a / (np.abs(a).max() + 1e-9) * 0.9
    i = int((starts[name] + LEAD) * SR)
    vo[i:i + len(a)] += a; active[i:i + len(a)] = 1

# ---- nhạc nền tự tổng hợp (pad + arpeggio nhẹ, 96 bpm, Am–F–C–G)
def hz(n): return 440 * 2 ** ((n - 69) / 12)
tt = np.arange(N) / SR
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
bar = 60 / 96 * 4
music = np.zeros(N, dtype="float32")
nb = int(TOTAL / bar) + 2
for b in range(nb):
    ch = chords[b % 4]; s0 = b * bar
    i0, i1 = int(s0 * SR), min(N, int((s0 + bar + 0.6) * SR))
    if i0 >= N: break
    seg = tt[i0:i1] - s0
    env = np.clip(seg / 0.6, 0, 1) * np.clip((bar + 0.6 - seg) / 0.6, 0, 1)
    pad = sum(np.sin(2 * np.pi * hz(n - 12) * seg) + 0.5 * np.sin(2 * np.pi * hz(n - 12) * 1.003 * seg) for n in ch)
    music[i0:i1] += 0.10 * env * pad
    bass = np.sin(2 * np.pi * hz(ch[0] - 24) * seg) * env
    music[i0:i1] += 0.18 * bass
    step = bar / 8
    for k in range(8):
        n = ch[[0, 1, 2, 1, 0, 2, 1, 2][k]] + 12
        j0 = int((s0 + k * step) * SR); j1 = min(N, j0 + int(0.9 * SR))
        if j0 >= N: break
        ss = tt[j0:j1] - (s0 + k * step)
        music[j0:j1] += 0.07 * np.exp(-ss * 5) * (np.sin(2 * np.pi * hz(n) * ss) + 0.3 * np.sin(4 * np.pi * hz(n) * ss))
music /= np.abs(music).max() + 1e-9

# tiếng chuông chuyển tin ngắn, nhẹ ở đầu mỗi tin
chime = np.zeros(N, dtype="float32")
for name in starts:
    if name in ("00_intro", "99_outro"): continue
    i = int((starts[name] + 0.2) * SR); L = int(1.2 * SR); x = np.arange(L) / SR
    tone = (np.sin(2*np.pi*hz(76)*x) + 0.5*np.sin(2*np.pi*hz(83)*x) + 0.25*np.sin(2*np.pi*hz(88)*x)) * np.exp(-x * 3.5)
    tone *= np.clip(x / 0.01, 0, 1)
    chime[i:i+L] += (0.16 * tone[:N-i]).astype("float32")

# ducking: nhạc nhỏ khi có giọng, to hơn lúc mở đầu / góc nhìn / kết
win = int(0.35 * SR)
act = np.convolve(active, np.ones(win) / win, mode="same")
gain = 0.11 - 0.08 * np.clip(act * 1.5, 0, 1)
fade = np.clip(tt / 1.5, 0, 1) * np.clip((TOTAL - tt) / 2.5, 0, 1)
mixw = vo + music * gain * fade + chime
mixw = (mixw / (np.abs(mixw).max() + 1e-9) * 0.95).astype("float32")
sf.write(f"{OUT}/mix.wav", mixw[:int(TOTAL * SR)], SR)

meas = subprocess.run(["ffmpeg", "-i", f"{OUT}/mix.wav", "-af", "ebur128", "-f", "null", "-"],
                      capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", meas)[-1])
final = C.SLUG + ".mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{OUT}/video_noaudio.mp4", "-i", f"{OUT}/mix.wav",
                "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", f"volume={-15 - I:.2f}dB,alimiter=limit=0.85:level=false,aresample=48000", "-c:a", "aac", "-b:a", "160k",
                "-shortest", "final.tmp.mp4"], check=True)
os.replace("final.tmp.mp4", final)

# ---- phụ đề .srt (chia câu dài theo dấu phẩy)
def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
cues = []
for name, v in voice.items():
    base = starts[name] + LEAD
    for sub in v["subs"]:
        chunks, cur = [], ""
        for piece in re.split(r"(?<=,)\s+", sub["text"]):
            if cur and len((cur + " " + piece).split()) > 14:
                chunks.append(cur); cur = piece
            else:
                cur = (cur + " " + piece).strip()
        chunks.append(cur)
        dur = sub["end"] - sub["start"]; tot = sum(len(c) for c in chunks); t0 = sub["start"]
        for c in chunks:
            d = dur * len(c) / tot
            cues.append((base + t0, base + t0 + d, c)); t0 += d
with open(final.replace(".mp4", ".srt"), "w", encoding="utf-8") as f:
    for k, (a, b, c) in enumerate(cues, 1):
        f.write(f"{k}\n{ts(a)} --> {ts(b)}\n{c}\n\n")
print(final, round(TOTAL, 2), len(cues), "cues")
print({k: round(v, 1) for k, v in starts.items()})

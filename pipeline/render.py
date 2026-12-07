import os, re, subprocess, json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import content as C

W, H = 1920, 1080
FPS = 30
RATE = 3.6          # âm tiết / giây (giọng đọc AI tiếng Việt khoảng 3,5–4)
PAD = 1.5           # nghỉ cuối mỗi đoạn
XF = 0.4            # crossfade giữa các trạng thái trong một cảnh
OUT = "build"
os.makedirs(OUT, exist_ok=True)

GF = "/usr/share/fonts/truetype/google-fonts/ofl"
F_ANTON = f"{GF}/anton/Anton-Regular.ttf"
F_BLACK = f"{GF}/firasans/FiraSans-Black.ttf"
F_BOLD = f"{GF}/firasans/FiraSans-Bold.ttf"
F_SEMI = f"{GF}/firasans/FiraSans-SemiBold.ttf"
F_MED = f"{GF}/firasans/FiraSans-Medium.ttf"
F_REG = f"{GF}/firasans/FiraSans-Regular.ttf"

def font(p, s): return ImageFont.truetype(p, s)

NAVY1 = (9, 22, 48); NAVY2 = (20, 44, 86)
RED = (214, 40, 57); GOLD = (242, 184, 75); WHITE = (255, 255, 255)
MUTED = (178, 192, 214)
TAGCOL = {"TRONG NƯỚC": RED, "VĨ MÔ": (224, 150, 30), "KINH TẾ": (224, 150, 30), "NGÂN HÀNG": (36, 150, 214),
          "LÃI SUẤT": (36, 150, 214), "BẤT ĐỘNG SẢN": (140, 90, 200), "ĐẦU TƯ CÔNG": (46, 170, 90),
          "CHỨNG KHOÁN": (200, 90, 40), "TIỀN TỆ": (36, 150, 214), "MỸ": (40, 90, 190), "TRUNG QUỐC": (190, 40, 40),
          "NGA – UKRAINE": (90, 110, 140), "TRUNG ĐÔNG": (170, 120, 50), "THẾ GIỚI": (20, 160, 130),
          "QUỐC TẾ": (20, 160, 130), "VIỆT NAM": RED}
def tagcol(t): return TAGCOL.get(t.upper(), (20, 160, 130))
N = len(C.STORIES)

def syl(s): return len(re.findall(r"\w+", s))
LEAD, TAIL = 1.0, 1.5   # nghỉ trước / sau giọng đọc trong mỗi cảnh (chuyển tin rõ ràng)
VOICE = json.load(open("build/voice.json")) if os.path.exists("build/voice.json") else {}
def dur_for(script, name=None):
    if name in VOICE: return round(LEAD + VOICE[name]["dur"] + TAIL, 3)
    return round(syl(script) / RATE + PAD, 2)

_bg = None
def background():
    global _bg
    if _bg is None:
        im = Image.new("RGB", (W, H))
        px = im.load()
        for y in range(H):
            for x in range(0, W):
                t = (x / W) * 0.55 + (y / H) * 0.45
                px[x, y] = tuple(int(NAVY1[i] + (NAVY2[i] - NAVY1[i]) * t) for i in range(3))
        d = ImageDraw.Draw(im, "RGBA")
        for k in range(-H, W, 90):   # sọc chéo mờ
            d.line([(k, H), (k + H, 0)], fill=(255, 255, 255, 10), width=28)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([W - 900, -500, W + 500, 700], fill=(60, 110, 200, 70))
        glow = glow.filter(ImageFilter.GaussianBlur(160))
        im.paste(glow, (0, 0), glow)
        _bg = im
    return _bg.copy()

def chrome(im, idx=None):
    d = ImageDraw.Draw(im)
    # thanh trên
    d.rectangle([0, 0, W, 96], fill=(6, 15, 34))
    d.rectangle([0, 0, 430, 96], fill=RED)
    d.text((40, 48), f"BẢN TIN {C.EDITION}", font=font(F_ANTON, 56), fill=WHITE, anchor="lm")
    d.text((W - 40, 48), f"{C.WEEKDAY} · {C.DATE_LABEL}", font=font(F_SEMI, 40), fill=WHITE, anchor="rm")
    d.rectangle([0, 96, W, 102], fill=GOLD)
    # thanh dưới
    d.rectangle([0, H - 84, W, H], fill=(6, 15, 34))
    if idx is not None:
        d.text((40, H - 42), f"TIN {idx}/{N}", font=font(F_BOLD, 34), fill=GOLD, anchor="lm")
        x0 = 230; step = min(74, 560 // N); pw = int(step * 0.8)
        for i in range(1, N + 1):
            c = GOLD if i <= idx else (70, 85, 112)
            d.rounded_rectangle([x0 + (i - 1) * step, H - 48, x0 + (i - 1) * step + pw, H - 36], 6, fill=c)
    d.text((W - 40, H - 42), "Tổng hợp từ báo chí chính thống · nguồn trong phần mô tả",
           font=font(F_REG, 28), fill=MUTED, anchor="rm")
    return d

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def _layout_story(d, s, k, tsz, bsz, draw=True):
    fT = font(F_BLACK, tsz); fB = font(F_MED, bsz)
    y = 260
    for line in wrap(d, s["title"], fT, W - 240):
        if draw: d.text((120, y), line, font=fT, fill=WHITE)
        y += int(tsz * 1.24)
    y += 24
    if draw: d.rectangle([120, y, 300, y + 8], fill=GOLD)
    y += 48
    lh = int(bsz * 1.32)
    for b in s["bullets"][:k]:
        lines = wrap(d, b, fB, W - 320)
        if draw: d.rounded_rectangle([124, y + int(bsz*0.38), 146, y + int(bsz*0.38) + 22], 4, fill=GOLD)
        for ln in lines:
            if draw: d.text((180, y), ln, font=fB, fill=WHITE)
            y += lh
        y += 18
    return y

def story_states(i, s):
    states = []
    n = len(s["bullets"])
    probe = ImageDraw.Draw(Image.new("RGB", (W, H)))
    for tsz, bsz in [(84, 48), (78, 44), (72, 41), (66, 38)]:
        if _layout_story(probe, s, n, tsz, bsz, draw=False) <= H - 110: break
    for k in range(n + 1):
        im = background(); d = chrome(im, i + 1)
        col = tagcol(s["tag"])
        ft = font(F_BOLD, 36)
        tw = d.textlength(s["tag"], font=ft)
        d.rounded_rectangle([120, 160, 120 + tw + 56, 220], 10, fill=col)
        d.text((148, 190), s["tag"], font=ft, fill=WHITE, anchor="lm")
        _layout_story(d, s, k, tsz, bsz)
        states.append(im)
    return states

def intro_states():
    states = []
    hl = C.INTRO["headlines"]
    rows = (len(hl) + 1) // 2
    rh = min(120, 470 // max(rows, 1)); bx = min(70, rh - 22); fs = 44 if rows <= 3 else 36
    for k in range(0, len(hl) + 1, 2):
        im = background(); d = chrome(im)
        d.text((120, 150), f"BẢN TIN {C.EDITION}", font=font(F_ANTON, 140), fill=WHITE)
        d.text((124, 340), f"{C.WEEKDAY}, ngày {C.DATE_LABEL}  ·  {len(hl)} tin đáng chú ý", font=font(F_SEMI, 48), fill=GOLD)
        y = 440
        fH = font(F_MED, fs)
        for j, h in enumerate(hl[:k]):
            col = j % 2
            x = 120 + col * 860
            yy = y + (j // 2) * rh
            d.rounded_rectangle([x, yy, x + bx, yy + bx], 10, fill=RED)
            d.text((x + bx // 2, yy + bx // 2), str(j + 1), font=font(F_BLACK, int(bx * 0.6)), fill=WHITE, anchor="mm")
            lines = wrap(d, h, fH, 720)[:2]
            ly = yy + bx // 2 - (len(lines) - 1) * int(fs * 0.58)
            for ln in lines:
                d.text((x + bx + 24, ly), ln, font=fH, fill=WHITE, anchor="lm"); ly += int(fs * 1.16)
        states.append(im)
    return states

def outro_state():
    im = background(); d = chrome(im)
    d.text((W // 2, 400), "CẢM ƠN QUÝ VỊ ĐÃ THEO DÕI", font=font(F_ANTON, 120), fill=WHITE, anchor="mm")
    d.rounded_rectangle([W // 2 - 420, 520, W // 2 + 420, 640], 60, fill=RED)
    d.text((W // 2, 580), "ĐĂNG KÝ KÊNH", font=font(F_BLACK, 60), fill=WHITE, anchor="mm")
    d.text((W // 2, 730), ("Bản tin sáng 5:15 · tối 21:15 · Hẹn gặp lại tối nay" if C.EDITION == "SÁNG" else "Bản tin sáng 5:15 · tối 21:15 · Hẹn gặp lại sáng mai"), font=font(F_SEMI, 48), fill=GOLD, anchor="mm")
    return [im]

def encode_scene(name, imgs, total, first_frac=None):
    paths = []
    for j, im in enumerate(imgs):
        p = f"{OUT}/{name}_{j}.png"; im.save(p); paths.append(p)
    n = len(imgs)
    if n == 1:
        ds = [total]
    else:
        f0 = first_frac if first_frac else 1 / n
        rest = (total - total * f0) / (n - 1)
        ds = [total * f0] + [rest] * (n - 1)
    # mỗi đoạn (trừ đoạn cuối) dài thêm XF để bù phần chồng lên nhau
    seg = [d + (XF if j < n - 1 else 0) for j, d in enumerate(ds)]
    args = ["ffmpeg", "-y", "-v", "error"]
    for p in paths: args += ["-framerate", str(FPS), "-i", p]
    fc = []
    for j in range(n):
        fc.append(f"[{j}:v]format=yuv420p,loop=-1:1,trim=duration={seg[j]:.3f},setpts=PTS-STARTPTS[v{j}]")
    last = "v0"; off = 0.0
    for j in range(1, n):
        off += ds[j - 1]
        fc.append(f"[{last}][v{j}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{j}]")
        last = f"x{j}"
    fc.append(f"[{last}]fade=t=in:st=0:d=0.3,fade=t=out:st={total - 0.3:.3f}:d=0.3,trim=duration={total:.3f}[out]")
    tmp = f"{OUT}/{name}.tmp.mp4"
    args += ["-filter_complex", ";".join(fc), "-map", "[out]", "-r", str(FPS),
             "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr); sys.exit(1)
    os.replace(tmp, f"{OUT}/{name}.mp4")
    return f"{OUT}/{name}.mp4"

def main(preview_only=False):
    plan = []
    _sp = re.split(r"(?<=[.:])\s+", C.INTRO["spoken"].strip())
    _w = [len(x.split()) for x in _sp]
    _frac = min(0.4, max(0.1, sum(_w[:2]) / max(1, sum(_w)))) if len(_sp) > 2 else 0.3
    plan.append(("00_intro", intro_states(), dur_for(C.INTRO["script"], "00_intro"), _frac, "Mở đầu"))
    for i, s in enumerate(C.STORIES):
        plan.append((f"{i+1:02d}_tin{i+1}", story_states(i, s), dur_for(s["script"], f"{i+1:02d}_tin{i+1}"), 0.22, f"Tin {i+1}: {s['title']}"))
    plan.append(("99_outro", outro_state(), dur_for(C.OUTRO["script"], "99_outro"), None, "Kết"))
    if preview_only:
        for name, imgs, *_ in plan:
            imgs[-1].save(f"{OUT}/preview_{name}.png")
        return
    files, marks, t = [], [], 0.0
    for name, imgs, total, f0, label in plan:
        files.append(encode_scene(name, imgs, total, f0))
        marks.append((t, label, total, name)); t += total
    with open(f"{OUT}/list.txt", "w") as f:
        for p in files: f.write(f"file '{os.path.basename(p)}'\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt",
                    "-c", "copy", f"{OUT}/video_noaudio.mp4"], check=True)
    final = C.SLUG + ".mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{OUT}/video_noaudio.mp4",
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "64k", "-shortest", "final.tmp.mp4"], check=True)
    os.replace("final.tmp.mp4", final)
    json.dump([{"start": round(a, 3), "label": b, "dur": c, "name": n} for a, b, c, n in marks],
              open(f"{OUT}/marks.json", "w"), ensure_ascii=False, indent=1)
    print(final, round(t, 1))

if __name__ == "__main__":
    main(preview_only="--preview" in sys.argv)

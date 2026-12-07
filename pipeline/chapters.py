"""In mốc chương YouTube + tổng thời lượng từ build/marks.json."""
import json, subprocess, content as C
m = json.load(open("build/marks.json"))
f = lambda s: f"{int(s // 60):02d}:{int(s % 60):02d}"
tot = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", C.SLUG + ".mp4"]))
print("THOI_LUONG", f(tot))
for x in m: print(f(x["start"]), x["label"])

#!/usr/bin/env python3
"""Tạo file mô tả YouTube (tiêu đề, mô tả có mục lục + nguồn, tags, kịch bản) từ content.json + chapters.py.
Chạy trong thư mục pipeline sau khi dựng xong: python3 make_description.py
Ghi: "Ban tin <toi|sang> YYYY-MM-DD.txt" và /tmp/desc.txt, /tmp/title.txt, /tmp/tags.json"""
import json, re, subprocess
d = json.load(open('content.json', encoding='utf-8'))
ed = 'tối' if d['edition'].lower().startswith('t') else 'sáng'
slug = 'toi' if ed == 'tối' else 'sang'
y, m, dd = d['date'].split('-')
ch = subprocess.run(['python3', 'chapters.py'], capture_output=True, text=True).stdout.strip().splitlines()
chap = [l for l in ch if re.match(r'\d\d:\d\d ', l)]
st = d['stories']
summary = f"Bản tin {ed} {dd}/{m}/{y} tổng hợp {len(st)} tin chính: " + "; ".join(d['intro']['headlines']) + "."
src = [f"Tin {i} – {s['title']}\n" + "\n".join(f"- {x['name']}: {x['url']}" for x in s['sources']) for i, s in enumerate(st, 1)]
disc = "Nội dung được tổng hợp và biên tập lại từ các nguồn trên. Video không phải lời khuyên đầu tư."
tags = ["bản tin " + ed, "tin tức 368", "tin kinh tế", "tin thời sự", "lãi suất", "tỷ giá", "bất động sản", "đầu tư công", "Fed", "thuế Mỹ", "Việt Nam", "Trung Quốc", "Nga Ukraine", "Trung Đông"]
title = d.get('title') or f"Bản tin {ed} {dd}/{m}: " + ", ".join(h.split(':')[0].split(',')[0].lower() if False else h for h in d['intro']['headlines'][:0]) 
t1 = d.get('thumb', {}); line = f"{t1.get('line1','').capitalize()}, {t1.get('line2','').lower()}".strip(', ')
title = f"Bản tin {ed} {dd}/{m}: {line}"[:100]
desc = f"{summary}\n\nMỤC LỤC\n" + "\n".join(chap) + "\n\nNGUỒN\n" + "\n\n".join(src) + f"\n\n{disc}\n\n#bantin #tintuc #kinhte #batdongsan #thoisu"
body = f"TIÊU ĐỀ\n{title}\n\nMÔ TẢ\n{desc}\n\nTAGS\n{', '.join(tags)}\n\nKỊCH BẢN\n"
body += f"[Mở đầu] {d['intro']['script']}\n\n" + "\n\n".join(f"[Tin {i}] {s['script']}" for i, s in enumerate(st, 1)) + f"\n\n[Kết] {d['outro']['script']}\n"
open(f"Ban tin {slug} {d['date']}.txt", 'w', encoding='utf-8').write(body)
open('/tmp/desc.txt', 'w', encoding='utf-8').write(desc)
open('/tmp/title.txt', 'w', encoding='utf-8').write(title)
json.dump(tags, open('/tmp/tags.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(title); print(len(desc), 'ký tự mô tả')

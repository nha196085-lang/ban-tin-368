"""Đọc content.json của bản tin hôm nay (do phiên chạy viết ra)."""
import json, datetime, os
_d = json.load(open(os.environ.get("BANTIN_CONTENT", "content.json"), encoding="utf-8"))
DATE = datetime.date.fromisoformat(_d["date"])
DATE_LABEL = DATE.strftime("%d/%m/%Y")
WEEKDAY = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"][DATE.weekday()]
EDITION = _d["edition"].upper()          # "SÁNG" | "TỐI"
INTRO = _d["intro"]; STORIES = _d["stories"]; OUTRO = _d["outro"]; THUMB = _d.get("thumb", {})
SLUG = f"Ban tin {'sang' if EDITION == 'SÁNG' else 'toi'} {DATE.isoformat()}"

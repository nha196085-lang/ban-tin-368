"""Thumbnail 1280x720 từ content.json (thumb.line1 / thumb.line2)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import content as C
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
A = f"{GF}/anton/Anton-Regular.ttf"; B = f"{GF}/firasans/FiraSans-Black.ttf"; S = f"{GF}/firasans/FiraSans-SemiBold.ttf"
W, H = 1280, 720
im = Image.new("RGB", (W, H)); px = im.load()
for y in range(H):
    for x in range(W):
        t = x / W * 0.6 + y / H * 0.4
        px[x, y] = (int(9 + 14 * t), int(22 + 26 * t), int(48 + 44 * t))
g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([700, -300, 1500, 500], fill=(80, 130, 220, 90))
g = g.filter(ImageFilter.GaussianBlur(120)); im.paste(g, (0, 0), g)
d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 110], fill=(214, 40, 57))
d.text((50, 55), f"BẢN TIN {C.EDITION} · {C.DATE_LABEL[:5]}", font=ImageFont.truetype(A, 72), fill="white", anchor="lm")
d.rectangle([0, 110, W, 118], fill=(242, 184, 75))
def fit(text, path, maxw, start):
    s = start
    while s > 40 and d.textlength(text, font=ImageFont.truetype(path, s)) > maxw: s -= 4
    return ImageFont.truetype(path, s)
l1, l2 = C.THUMB.get("line1", C.STORIES[0]["title"]).upper(), C.THUMB.get("line2", "").upper()
f1 = fit(l1, A, W - 100, 150); d.text((50, 300), l1, font=f1, fill=(242, 184, 75), anchor="lm")
if l2:
    f2 = fit(l2, A, W - 100, 130); d.text((50, 470), l2, font=f2, fill="white", anchor="lm")
sub = C.THUMB.get("sub", "Kinh tế · Lãi suất · Bất động sản · Thế giới")
d.rectangle([0, H - 110, W, H], fill=(6, 15, 34))
d.text((50, H - 55), sub, font=fit(sub, S, W - 100, 48), fill="white", anchor="lm")
im.save(C.SLUG.replace("Ban tin", "Thumbnail") + ".png")
print("thumb ok")

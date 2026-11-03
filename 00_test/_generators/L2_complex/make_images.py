"""L2 문서용 그림 4장. 모두 서로 다른 바이트."""
import os
import sys

from PIL import Image, ImageDraw

out = sys.argv[1]
os.makedirs(out, exist_ok=True)


def canvas(w, h, bg):
    im = Image.new("RGB", (w, h), bg)
    return im, ImageDraw.Draw(im)


# 그림 1: 구조 단면 (PNG)
im, d = canvas(800, 360, (246, 246, 242))
d.rectangle((120, 120, 640, 240), outline=(40, 40, 40), width=4, fill=(200, 210, 220))
d.rectangle((300, 125, 340, 235), fill=(110, 120, 140))
d.rectangle((340, 170, 760, 190), fill=(150, 150, 150))
d.rectangle((90, 110, 120, 250), fill=(120, 130, 150))
d.rectangle((640, 110, 670, 250), fill=(120, 130, 150))
im.save(os.path.join(out, "fig1.png"), "PNG")

# 그림 2: 출력-압력 특성 (PNG)
im, d = canvas(560, 360, (255, 255, 255))
d.line((60, 320, 520, 320), fill="black", width=2)
d.line((60, 320, 60, 30), fill="black", width=2)
for k, c in enumerate([(200, 60, 60), (60, 120, 200), (60, 160, 90)]):
    d.line((60, 320, 520, 300 - 90 * (k + 1)), fill=c, width=4)
im.save(os.path.join(out, "fig2.png"), "PNG")

# 그림 3: 공기 소비량 특성 (JPEG)
im, d = canvas(560, 360, (252, 252, 252))
d.line((60, 320, 520, 320), fill="black", width=2)
d.line((60, 320, 60, 30), fill="black", width=2)
for x in range(80, 520, 60):
    h = 40 + (x - 80) * 0.5
    d.rectangle((x, 320 - h, x + 36, 320), fill=(90, 130, 180))
im.save(os.path.join(out, "fig3.jpg"), "JPEG", quality=88)

# 그림 4: 장착 형식 (PNG, 부동 배치용)
im, d = canvas(360, 300, (240, 244, 248))
d.rectangle((40, 220, 320, 260), fill=(160, 160, 160), outline=(40, 40, 40))
d.rectangle((90, 120, 270, 200), fill=(190, 200, 215), outline=(40, 40, 40), width=3)
for x in (90, 240):
    d.rectangle((x, 200, x + 30, 220), fill=(110, 110, 110))
im.save(os.path.join(out, "fig4.png"), "PNG")

for f in sorted(os.listdir(out)):
    print(f, os.path.getsize(os.path.join(out, f)))

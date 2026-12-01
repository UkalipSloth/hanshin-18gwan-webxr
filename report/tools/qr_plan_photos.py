# 문 사진에 실제 인쇄용 QR을 합성해 "어디에 어떤 QR을 붙일지" 보여 주는 부착 계획 사진을 만든다.
# 사용: python qr_plan_photos.py <확인용 시트.jpg>  (결과: report/figures/site/*_QR계획.jpg)
from PIL import Image, ImageDraw, ImageFont
import sys
R = "D:/UNITY-HANSHIN-PD/"
F = R + "report/figures/site/"
Q = R + "QR/ukalipsloth.github.io/"
font = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 34)
PURPLE, NAVY = (124, 86, 216), (18, 17, 79)
plans = [  # 사진, QR 파일, 위치(x,y), 이름표, 색
    ("18207_문", "QR_2", (955, 130), "2단계 진짜 QR", PURPLE),
    ("18314_문", "QR_3", (840, 440), "3단계 진짜 QR", PURPLE),
    ("18414_문", "QR_4", (840, 420), "4단계 진짜 QR", PURPLE),
    ("18308_문", "QR_5", (150, 360), "5단계 진짜 QR", PURPLE),
    ("18517_문", "QR_5b", (900, 280), "가짜 QR 5b", NAVY),
]
S = 200
for photo, qr, (x, y), label, col in plans:
    im = Image.open(F + photo + "_43.jpg").convert("RGB")
    q0 = Image.open(Q + qr + ".png").convert("RGBA"); q = Image.new("RGBA", q0.size, "white"); q.alpha_composite(q0); q = q.convert("RGB")
    # 인쇄용 QR 파일에서 QR 부분만(흰 여백 포함) 정사각형으로 맞춤
    q = q.resize((S, S), Image.NEAREST)
    d = ImageDraw.Draw(im)
    # 그림자 + 흰 받침 + 색 테두리
    d.rectangle((x - 22 + 6, y - 22 + 6, x + S + 22 + 6, y + S + 22 + 6), fill=(90, 90, 90))
    d.rectangle((x - 22, y - 22, x + S + 22, y + S + 22), fill="white", outline=col, width=6)
    im.paste(q, (x, y))
    tw = d.textlength(label, font=font)
    lx = x + S / 2 - tw / 2 - 14
    d.rounded_rectangle((lx, y + S + 30, lx + tw + 28, y + S + 82), radius=12, fill=col)
    d.text((lx + 14, y + S + 34), label, font=font, fill="white")
    im.save(F + photo + "_QR계획.jpg", quality=88)
    print(photo, q.size)
# 확인용 시트
names = [p[0] for p in plans]
tiles = [Image.open(F + n + "_QR계획.jpg").resize((480, 360)) for n in names]
s = Image.new("RGB", (480 * 3, 360 * 2), "white")
for i, t in enumerate(tiles): s.paste(t, ((i % 3) * 480, (i // 3) * 360))
s.save(sys.argv[1])

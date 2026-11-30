"""계정 소개(첫 게시물) 표지 한 장 만들기 — 카드뉴스와 같은 디자인
사용법: python3 intro_card.py out/intro
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_cards as mc  # noqa: E402


def intro():
    """썸네일 느낌: 진한 남색 바탕, 큰 글자 몇 개만. 작게 보여도 읽히게."""
    from PIL import Image, ImageDraw
    W, H = mc.W, mc.H
    NAVY, IVORY, GOLD = (18, 26, 46), (248, 246, 241), (214, 178, 106)
    im = Image.new("RGB", (W, H), NAVY)
    dr = ImageDraw.Draw(im)
    # 옅은 스카이라인(배경 무늬)
    import random
    random.seed(11)
    base, x = H - 190, 40
    while x < W - 40:
        bw, bh = random.randint(50, 110), random.randint(50, 160)
        if x + bw > W - 40:
            bw = W - 40 - x
            if bw < 30:
                break
        dr.rectangle((x, base - bh, x + bw, base), outline=(38, 50, 78), width=3)
        for wy in range(base - bh + 20, base - 10, 34):
            dr.line((x + 14, wy, x + bw - 14, wy), fill=(38, 50, 78), width=2)
        x += bw + random.randint(6, 18)
    dr.line((40, base, W - 40, base), fill=(58, 70, 98), width=2)
    # 위: 작은 머리말
    dr.line((80, 120, W - 80, 120), fill=IVORY, width=4)
    dr.text((80, 142), "출근길 3분", font=mc.font(mc.SANS_B, 40), fill=GOLD)
    # 가운데: 큰 제목
    fbig = mc.font(mc.SERIF_B, 168)
    dr.text((72, 250), "오늘의", font=fbig, fill=IVORY)
    dr.text((72, 450), "핵심", font=fbig, fill=IVORY)
    dr.text((72, 650), "뉴스", font=fbig, fill=GOLD)
    dr.line((80, 880, 300, 880), fill=GOLD, width=8)
    dr.text((80, 912), "매일 아침, 꼭 알아야 할 뉴스만", font=mc.font(mc.SANS_M, 44), fill=IVORY)
    # 아래: 계정
    dr.text((80, H - 160), "@onul_ns", font=mc.font(mc.SANS_B, 52), fill=IVORY)
    fs = mc.font(mc.SANS_M, 30)
    t = "오류 제보는 DM으로"
    dr.text((W - 80 - dr.textlength(t, font=fs), H - 146), t, font=fs, fill=(170, 178, 196))
    return im


CAPTION = """안녕하세요, 오늘의 핵심 뉴스예요.

📌 매일 아침 출근길 3분
그날 꼭 알아야 할 뉴스 6~7개를 골라 정리해요. 정치·경제·사회·생활/문화·IT/과학·세계를 고르게 담아요.

📌 카드엔 핵심, 캡션엔 자세히
카드를 넘기면 핵심과 숫자가, 캡션 '더 보기'를 누르면 배경과 앞으로의 일정이 나와요.

📌 확인한 것만 올려요
언론사 2곳 이상이 같은 내용을 보도한 뉴스만 다뤄요. 틀린 내용이 있으면 바로 정정할게요. 오류 제보는 DM으로 부탁드립니다.

#오늘의뉴스 #뉴스요약"""


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out/intro"
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, "intro.jpg")
    intro().save(p, "JPEG", quality=92)
    print(p)
    open(os.path.join(out, "caption.txt"), "w", encoding="utf-8").write(CAPTION)
    print("\n[소개 게시물 캡션]\n" + CAPTION)

"""계정 소개(첫 게시물) 표지 한 장 만들기 — 카드뉴스와 같은 디자인
사용법: python3 intro_card.py out/intro
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_cards as mc  # noqa: E402


def intro():
    """썸네일(시안 4번): 위는 남색 바탕에 큰 제목, 아래는 아이보리 바탕에 6개 분야 태그."""
    from PIL import Image, ImageDraw
    W, H = mc.W, mc.H
    NAVY, IVORY, GOLD = (18, 26, 46), (248, 246, 241), (214, 178, 106)
    F = mc.font
    im = Image.new("RGB", (W, H), IVORY)
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, W, 760), fill=NAVY)
    dr.text((80, 110), "TODAY'S BRIEFING", font=F(mc.SANS_B, 36), fill=GOLD)
    dr.text((72, 190), "오늘의", font=F(mc.SERIF_B, 150), fill=IVORY)
    dr.text((72, 370), "핵심 뉴스", font=F(mc.SERIF_B, 150), fill=GOLD)
    dr.text((80, 600), "출근길 3분, 꼭 알아야 할 뉴스만", font=F(mc.SANS_M, 42), fill=IVORY)
    x, y, fc = 80, 830, F(mc.SANS_B, 40)
    for t in ["#정치", "#경제", "#사회", "#생활/문화", "#IT/과학", "#세계"]:
        tw = dr.textlength(t, font=fc)
        if x + tw + 48 > W - 80:
            x, y = 80, y + 96
        dr.rectangle((x, y, x + tw + 44, y + 72), outline=mc.BLUE, width=3)
        dr.text((x + 22, y + 10), t, font=fc, fill=mc.BLUE)
        x += tw + 44 + 18
    dr.text((80, y + 120), "매일 아침 6~7개 분야별 정리", font=F(mc.SANS_M, 36), fill=mc.SUB)
    dr.text((80, H - 160), "@onul_ns", font=F(mc.SANS_B, 52), fill=NAVY)
    fs, t = F(mc.SANS_M, 30), "오류 제보는 DM으로"
    dr.text((W - 80 - dr.textlength(t, font=fs), H - 146), t, font=fs, fill=mc.LABEL)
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

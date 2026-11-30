"""@onul_ns 카드뉴스 이미지 생성기 (밝은 격식체 디자인)
이슈에 "visual"이 있으면 위쪽 절반 그래픽 + 아래쪽 절반 글 카드(visuals.py), 없으면 상자형 카드.
사용법: python3 make_cards.py cards.json 출력폴더
→ 1080x1350 JPEG(표지 + 이슈 카드 + 마무리)와 휴대폰 크기 미리보기(preview_phone.jpg)
"""
import json, sys, os, random
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visuals  # noqa: E402

W, H = 1080, 1350
PAPER = (248, 246, 241)
CARD = (255, 255, 255)
INK = (18, 26, 46)
SUB = (64, 74, 96)
LINE = (214, 210, 200)
BLUE = (30, 64, 140)
GOLD = (176, 138, 60)
SKY = (226, 230, 238)
TINT = (236, 241, 250)
LABEL = (112, 118, 132)

# 글꼴: 이 파일 옆 fonts 폴더의 Noto 한국어 글꼴 사용(무료 글꼴, SIL OFL)
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
SERIF_B = os.path.join(FONT_DIR, "NotoSerifKR-Bold.otf")
SANS_B = os.path.join(FONT_DIR, "NotoSansKR-Bold.otf")
SANS_M = os.path.join(FONT_DIR, "NotoSansKR-Medium.otf")
_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split(" "):
        test = (cur + " " + word).strip()
        if draw.textlength(test, font=fnt) <= max_w:
            cur = test
            continue
        if cur:
            lines.append(cur)
        cur = ""
        for ch in word:
            if draw.textlength(cur + ch, font=fnt) <= max_w:
                cur += ch
            else:
                lines.append(cur)
                cur = ch
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, xy, text, fnt, fill, max_w, gap=1.35):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(fnt.size * gap)
    return y


def background():
    random.seed(11)
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    base = H - 150
    x = 40
    while x < W - 40:
        bw = random.randint(50, 110)
        bh = random.randint(60, 230)
        if x + bw > W - 40:
            bw = W - 40 - x
            if bw < 30:
                break
        d.rectangle((x, base - bh, x + bw, base), outline=SKY, width=3)
        for wy in range(base - bh + 20, base - 10, 34):
            d.line((x + 14, wy, x + bw - 14, wy), fill=SKY, width=2)
        x += bw + random.randint(6, 18)
    d.line((40, base, W - 40, base), fill=LINE, width=2)
    return im


BG = None
SKY_TOP = H - 150 - 230  # 스카이라인 그림에서 가장 높은 건물의 윗선


class TooLong(Exception):
    pass


def page(plain=False):
    global BG
    if plain:
        im = Image.new("RGB", (W, H), PAPER)
        return im, ImageDraw.Draw(im)
    if BG is None:
        BG = background()
    im = BG.copy()
    return im, ImageDraw.Draw(im)


def masthead(dr, d, right_text):
    dr.line((80, 96, W - 80, 96), fill=INK, width=4)
    dr.text((80, 112), "오늘의 핵심 뉴스", font=font(SERIF_B, 34), fill=INK)
    fs = font(SANS_M, 28)
    dr.text((W - 80 - dr.textlength(right_text, font=fs), 120), right_text, font=fs, fill=SUB)
    dr.line((80, 172, W - 80, 172), fill=LINE, width=2)


def footer(dr, handle, right=""):
    f = font(SANS_M, 28)
    dr.line((80, H - 130, W - 80, H - 130), fill=LINE, width=2)
    left = f"@{handle}" if handle else "오늘의 핵심 뉴스"
    dr.text((80, H - 100), left, font=f, fill=INK)
    if right:
        fr = font(SANS_M, 26)
        dr.text((W - 80 - dr.textlength(right, font=fr), H - 98), right, font=fr, fill=LABEL)


def cover(d, total):
    """표지(소개 표지 4번 시안과 같은 디자인): 위는 남색 바탕에 큰 제목, 아래는 그날 뉴스 목록(분야 태그 + 제목)."""
    NAVY, IVORY, GOLDL = (18, 26, 46), (248, 246, 241), (214, 178, 106)
    im = Image.new("RGB", (W, H), IVORY)
    dr = ImageDraw.Draw(im)
    issues = d.get("issues", [])
    top = 640
    dr.rectangle((0, 0, W, top), fill=NAVY)
    dr.text((80, 104), f"TODAY'S BRIEFING  ·  {d.get('date', '')}", font=font(SANS_B, 32), fill=GOLDL)
    dr.text((72, 176), "오늘의", font=font(SERIF_B, 140), fill=IVORY)
    dr.text((72, 346), "핵심 뉴스", font=font(SERIF_B, 140), fill=GOLDL)
    dr.text((80, 552), f"출근길 3분, 꼭 알아야 할 뉴스 {len(issues)}개", font=font(SANS_M, 38), fill=IVORY)
    y = top + 56
    many = len(issues) > 4
    ft, fl = font(SANS_B, 26 if many else 28), font(SANS_B, 36 if many else 40)
    step = 112 if not many else 84
    for i, it in enumerate(issues, 1):
        tag = it.get("tag", "")
        tw = dr.textlength(tag, font=ft)
        dr.rectangle((80, y + 4, 80 + tw + 32, y + 52), outline=BLUE, width=3)
        dr.text((96, y + 9), tag, font=ft, fill=BLUE)
        title = it.get("title", "")
        maxw = W - 80 - (80 + tw + 56)
        tl = wrap(dr, title, fl, maxw)
        if len(tl) > 1:
            raise TooLong(f"표지 {i}번 제목이 한 줄을 넘습니다(표지에는 카드 제목이 그대로 들어가요). 제목을 줄이세요: {title}")
        dr.text((80 + tw + 56, y + 2), tl[0], font=fl, fill=INK)
        y += step
        if i < len(issues):
            dr.line((80, y - 22, W - 80, y - 22), fill=LINE, width=1)
    if y > H - 150:
        raise TooLong("표지 뉴스 목록이 넘칩니다. 제목을 줄이세요.")
    footer(dr, d.get("handle"))
    return im


POLL_LAW = "자세한 사항은 중앙선거여론조사심의위원회 홈페이지 참조"


def poll_line(p):
    """여론조사 표기: 조사기관(의뢰자) · 기간 · 방법 · 표본 · 오차 · 응답률"""
    parts = [f"{p.get('by', '')}" + (f"(의뢰: {p['client']})" if p.get("client") else ""),
             p.get("period", ""), p.get("method", ""),
             f"{p['n']}명" if p.get("n") else "", f"표본오차 {p['moe']}" if p.get("moe") else "",
             f"응답률 {p['rate']}" if p.get("rate") else ""]
    return "여론조사: " + " · ".join(x for x in parts if x) + ". " + POLL_LAW


def rich_words(text):
    out = []
    for i, part in enumerate(text.split("**")):
        if i % 2 == 1:  # 강조 숫자(예: "1조 원")는 줄바꿈으로 쪼개지 않게 한 덩어리로
            if part.strip():
                out.append((part.strip(), True))
            continue
        for w in part.split(" "):
            if w:
                out.append((w, False))
    plain = text.replace("**", "")
    merged, pos = [], 0
    for w, e in out:
        idx = plain.find(w, pos)
        if merged and idx == pos and plain[pos - 1] != " ":
            merged[-1].append((w, e))
        else:
            merged.append([(w, e)])
        pos = idx + len(w)
    return merged


def wrap_rich(draw, text, fn, fe, max_w):
    def wlen(word):
        return sum(draw.textlength(t, font=fe if e else fn) for t, e in word)
    space = draw.textlength(" ", font=fn)
    lines, cur, cur_w = [], [], 0
    for word in rich_words(text):
        ww = wlen(word)
        add = ww if not cur else cur_w + space + ww
        if add <= max_w or not cur:
            cur.append(word)
            cur_w = add
        else:
            lines.append(cur)
            cur, cur_w = [word], ww
    if cur:
        lines.append(cur)
    return lines


def draw_rich_line(draw, x, y, line, fn, fe, color, ecolor):
    space = draw.textlength(" ", font=fn)
    for word in line:
        for t, e in word:
            f = fe if e else fn
            draw.text((x, y), t, font=f, fill=ecolor if e else color)
            x += draw.textlength(t, font=f)
        x += space


def short_source(src):
    """카드 아래 출처는 간단하게: 언론사 2곳까지만, 더 있으면 '외'를 붙인다. 전체 목록은 보관함 사실 확인에 남는다."""
    import re as _re
    names = [x for x in _re.split(r"\s*[·,]\s*", src or "") if x]
    if not names:
        return ""
    return "출처 " + "·".join(names[:2]) + (" 외" if len(names) > 2 else "")


def issue(d, it, idx, n_issues, total):
    im, dr = page(plain=True)
    masthead(dr, d, f"{idx:02d} / {n_issues:02d}")
    ft = font(SANS_B, 30)
    tag = it["tag"]
    tw = dr.textlength(tag, font=ft)
    dr.rectangle((80, 214, 80 + tw + 40, 266), outline=BLUE, width=3)
    dr.text((100, 220), tag, font=ft, fill=BLUE)
    labels = ["무슨 일", "왜 중요한가", "앞으로"]
    sections = [b if isinstance(b, list) else [b] for b in it["lines"]]
    limit = H - 160
    fitted = False
    for ts, bs in [(72, 40), (68, 39), (64, 38), (60, 37), (58, 36)]:
        ftitle, fb, fe = font(SERIF_B, ts), font(SANS_M, bs), font(SANS_B, bs)
        tl = wrap(dr, it["title"], ftitle, W - 160)
        lh = int(bs * 1.5)
        wrapped = []
        h = 300 + len(tl) * int(ts * 1.3) + 36
        for items in sections:
            bullet = len(items) > 1
            maxw = W - 240 - (34 if bullet else 0)
            ws = [wrap_rich(dr, t, fb, fe, maxw) for t in items]
            wrapped.append(ws)
            h += 66 + sum(len(w) for w in ws) * lh + (len(items) - 1) * 12 + 24 + 22
        if h <= limit:
            fitted = True
            break
    if not fitted:
        raise TooLong(f"이슈 {idx} 카드 글이 너무 깁니다. 제목이나 문장을 줄이세요.")
    y = draw_lines(dr, (80, 300), it["title"], ftitle, INK, W - 160, 1.3) + 36
    fl = font(SANS_B, 30)
    for k, (label, ws) in enumerate(zip(labels, wrapped)):
        bullet = len(ws) > 1
        box_h = 66 + sum(len(w) for w in ws) * lh + (len(ws) - 1) * 12 + 24
        key = (k == 1)
        dr.rectangle((80, y, W - 80, y + box_h), fill=TINT if key else CARD)
        dr.rectangle((80, y, 86, y + box_h), fill=GOLD if key else BLUE)
        dr.text((114, y + 20), label, font=fl, fill=GOLD if key else BLUE)
        yy = y + 66
        for w in ws:
            for li, line in enumerate(w):
                x = 114
                if bullet:
                    if li == 0:
                        dr.text((114, yy), "·", font=fe, fill=GOLD)
                    x = 148
                draw_rich_line(dr, x, yy, line, fb, fe, INK, BLUE)
                yy += lh
            yy += 12
        y += box_h + 22
    src = it.get("source")
    footer(dr, d.get("handle"), short_source(src))
    return im


PANEL = (80, 196, W - 80, 736)  # 그래픽 카드의 위쪽 절반


def issue_visual(d, it, idx, n_issues, total, progress=1.0):
    """그래픽 카드: 위쪽 절반 그래픽(visuals.py) + 아래쪽 절반 작은 글씨"""
    im, dr = page(plain=True)
    masthead(dr, d, f"{idx:02d} / {n_issues:02d}")
    x0, y0, x1, y1 = PANEL
    try:
        im.paste(visuals.draw_panel(it["visual"], x1 - x0, y1 - y0, progress), (x0, y0))
    except visuals.VisualError as e:
        raise TooLong(f"이슈 {idx} 그래픽: {e}")
    labels = ["무슨 일", "왜 중요한가", "앞으로"]
    sections = [b if isinstance(b, list) else [b] for b in it["lines"]]
    tx = 250
    maxw = W - 80 - tx
    for ts, bs in [(50, 29), (47, 28), (44, 27), (42, 26)]:
        ftitle, fb, fe = font(SERIF_B, ts), font(SANS_M, bs), font(SANS_B, bs)
        tl = wrap(dr, it["title"], ftitle, W - 160)
        lh = int(bs * 1.5)
        wrapped = [[wrap_rich(dr, t, fb, fe, maxw - (18 if len(items) > 1 else 0)) for t in items]
                   for items in sections]
        h = y1 + 30 + 44 + 22 + len(tl) * int(ts * 1.25) + 18
        h += sum(sum(len(w) for w in ws) * lh + 30 for ws in wrapped)
        if h <= H - 150 and len(tl) <= 2:
            break
    else:
        raise TooLong(f"이슈 {idx} 카드 글이 너무 깁니다. 제목이나 문장을 줄이세요.")
    y = y1 + 30
    ft = font(SANS_B, 26)
    tw = dr.textlength(it["tag"], font=ft)
    dr.rectangle((80, y, 80 + tw + 32, y + 44), outline=BLUE, width=3)
    dr.text((96, y + 4), it["tag"], font=ft, fill=BLUE)
    y += 44 + 22
    y = draw_lines(dr, (80, y), it["title"], ftitle, INK, W - 160, 1.25) + 18
    fl = font(SANS_B, 26)
    for k, (label, ws) in enumerate(zip(labels, wrapped)):
        dr.line((80, y - 12, W - 80, y - 12), fill=LINE, width=1)
        dr.text((80, y + 2), label, font=fl, fill=GOLD if k == 1 else BLUE)
        yy = y
        for w in ws:
            for li, line in enumerate(w):
                x = tx
                if len(ws) > 1:
                    if li == 0:
                        dr.text((tx, yy), "·", font=fe, fill=GOLD)
                    x = tx + 18
                draw_rich_line(dr, x, yy, line, fb, fe, INK, BLUE)
                yy += lh
        y = yy + 30
    src = it.get("source")
    footer(dr, d.get("handle"), short_source(src))
    if it.get("poll"):  # 여론조사 표기: 바닥 줄 아래 작은 글씨 두 줄
        fp = font(SANS_M, 18)
        lines = wrap(dr, poll_line(it["poll"]), fp, W - 160)
        if len(lines) > 2:
            raise TooLong(f"이슈 {idx} 여론조사 표기가 두 줄을 넘습니다. 조사 방법·기간을 짧게 쓰세요.")
        py = H - 64
        for ln in lines:
            dr.text((80, py), ln, font=fp, fill=LABEL)
            py += 24
    return im


def issue_card(d, it, idx, n_issues, total):
    """visual이 있으면 그래픽 카드, 없으면 예전 상자형 카드"""
    if it.get("visual"):
        return issue_visual(d, it, idx, n_issues, total)
    return issue(d, it, idx, n_issues, total)


def outro(d, total):
    im, dr = page()
    masthead(dr, d, d["date"])
    dr.text((80, 300), "오늘의 한 줄", font=font(SANS_B, 32), fill=GOLD)
    y = draw_lines(dr, (80, 352), d["outro_line"], font(SERIF_B, 68), INK, W - 160, 1.35)
    dr.line((80, y + 40, 200, y + 40), fill=BLUE, width=5)
    cta = d.get("cta", "매일 아침, 핵심 뉴스를 정리해 드립니다")
    y = draw_lines(dr, (80, y + 80), cta, font(SANS_M, 40), SUB, W - 160, 1.4)
    if d.get("handle"):
        dr.text((80, y + 20), f"@{d['handle']}", font=font(SANS_B, 46), fill=BLUE)
        y += 20 + int(46 * 1.35)
    if y > SKY_TOP:
        raise TooLong("마무리 한 줄(outro_line)이 너무 깁니다. 문장을 줄이세요.")
    footer(dr, d.get("handle"))
    return im


def detail_card(d, it, idx, n_issues):
    """'자세히 보기' 카드: 뉴스 카드 바로 뒤에 붙는 설명 한 장(it["detail"]: 3~4문장)."""
    import re as _re
    im, dr = page(plain=True)
    masthead(dr, d, f"{idx:02d} / {n_issues:02d}  자세히")
    ft = font(SANS_B, 30)
    tag = it.get("tag", "")
    tw = dr.textlength(tag, font=ft)
    dr.rectangle((80, 214, 80 + tw + 40, 266), outline=BLUE, width=3)
    dr.text((100, 220), tag, font=ft, fill=BLUE)
    y = draw_lines(dr, (80, 300), it["title"], font(SERIF_B, 58), INK, W - 160, 1.3) + 22
    dr.text((80, y), "자세히 보기", font=font(SANS_B, 30), fill=GOLD)
    y += 56
    dr.line((80, y, W - 80, y), fill=LINE, width=2)
    y += 34
    sents = [x for x in _re.split(r"(?<=[.?!])\s+", it.get("detail", "").strip()) if x]
    for bs in (38, 36, 34, 32):
        fb = font(SANS_M, bs)
        blocks = [wrap(dr, s_, fb, W - 160 - 34) for s_ in sents]
        h = sum(len(b) * int(bs * 1.55) + 26 for b in blocks)
        if y + h <= H - 160:
            break
    else:
        raise TooLong(f"이슈 {idx} 자세히 카드 글이 너무 깁니다. detail을 줄이세요.")
    for b in blocks:
        dr.ellipse((86, y + bs * 0.45, 98, y + bs * 0.45 + 12), fill=GOLD)
        for ln in b:
            dr.text((114, y), ln, font=fb, fill=INK)
            y += int(bs * 1.55)
        y += 26
    footer(dr, d.get("handle"), short_source(it.get("source")))
    return im


def main(src, out):
    d = json.load(open(src, encoding="utf-8"))
    os.makedirs(out, exist_ok=True)
    n = len(d["issues"])
    total = n + 2
    pages = [cover(d, total)]
    for i, it in enumerate(d["issues"], 1):
        pages.append(issue_card(d, it, i, n, total))
        if it.get("detail"):  # 뉴스 카드 바로 뒤에 '자세히 보기' 카드
            pages.append(detail_card(d, it, i, n))
    pages.append(outro(d, total))
    for i, p in enumerate(pages, 1):
        path = os.path.join(out, f"card_{i:02d}.jpg")
        p.save(path, "JPEG", quality=92)
        print(path)
    pw, ph = 390, int(390 * H / W)
    sheet = Image.new("RGB", (len(pages) * (pw + 12), ph), (200, 200, 200))
    for i, p in enumerate(pages):
        sheet.paste(p.resize((pw, ph), Image.LANCZOS), (i * (pw + 12), 0))
    if d.get("caption"):  # 인스타그램 '여러 캡션'용: 사진마다 붙일 캡션을 나눠서 저장
        cap = d["caption"]
        tags = " ".join(t for t in cap.split() if t.startswith("#"))
        paras = [p_.strip() for p_ in cap.split("\n\n") if p_.strip().startswith("📌")]
        rows = [f"[1장 · 표지]\n오늘의 핵심 뉴스 {n}개예요. 넘기면서 뉴스마다 자세한 설명을 보세요.\n\n{tags}"]
        for k, para in enumerate(paras, 2):
            rows.append(f"[{k}장]\n{para}")
        rows.append(f"[{len(pages)}장 · 마무리]\n{d.get('outro_line', '')}\n매일 아침, 핵심 뉴스를 정리해 드려요.")
        cpath = os.path.join(out, "captions_by_slide.txt")
        open(cpath, "w", encoding="utf-8").write("\n\n".join(rows) + "\n")
        print(cpath)
    prev = os.path.join(out, "preview_phone.jpg")
    sheet.save(prev, "JPEG", quality=90)
    print(prev)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

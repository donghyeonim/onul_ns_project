"""정정 카드 만들기 + 보관함에 정정 기록

사용법: python3 correction.py correction.json out/정정_2026-12-02 [--archive]
  → out/.../correction.jpg (1080x1350, 카드와 같은 디자인), 캡션 예시 출력
  → --archive: archive/<원래 날짜>/README.md 끝에 "## 정정" 기록, 목차 상태에 "정정" 표시

correction.json 예시
{
  "date": "2026년 12월 2일 (수)",          # 정정을 올리는 날
  "original_date": "2026-12-01",            # 틀린 카드가 나간 날
  "items": [                                # 1~3개
    {"card": 3, "wrong": "기준금리 3.50%로 인상", "right": "기준금리 3.25%로 인상",
     "source": "한국은행 보도자료 · 연합뉴스"}
  ],
  "how": "독자 제보(DM)로 알게 됐어요"        # 선택: 어떻게 알게 됐는지
}
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_cards as mc  # noqa: E402

BAD = (179, 54, 47)


def card(c):
    im, dr = mc.page(plain=True)
    mc.masthead(dr, c, "정정")
    y = 214
    dr.text((80, y), "바로잡습니다", font=mc.font(mc.SERIF_B, 72), fill=mc.INK)
    y += 108
    od = c["original_date"].split("-")
    dr.text((80, y), f"{int(od[1])}월 {int(od[2])}일 카드뉴스에 잘못된 내용이 있었어요.",
            font=mc.font(mc.SANS_M, 32), fill=mc.SUB)
    y += 76
    items = c.get("items", [])
    if not 1 <= len(items) <= 3:
        raise mc.TooLong("정정 항목은 1~3개로 만들어요")
    fl, fb, fw = mc.font(mc.SANS_B, 26), mc.font(mc.SANS_B, 38), mc.font(mc.SANS_M, 34)
    for it in items:
        dr.line((80, y, mc.W - 80, y), fill=mc.LINE, width=2)
        y += 24
        dr.text((80, y), f"{it.get('card', '')}번 카드", font=fl, fill=mc.GOLD)
        y += 46
        dr.text((80, y + 2), "잘못", font=fl, fill=BAD)
        for ln in mc.wrap(dr, it["wrong"], fw, mc.W - 260):
            dr.text((180, y), ln, font=fw, fill=mc.LABEL)
            tw = dr.textlength(ln, font=fw)
            dr.line((180, y + 26, 180 + tw, y + 26), fill=BAD, width=3)  # 취소선
            y += 50
        y += 6
        dr.text((80, y + 4), "바르게", font=fl, fill=mc.BLUE)
        for ln in mc.wrap(dr, it["right"], fb, mc.W - 260):
            dr.text((180, y), ln, font=fb, fill=mc.INK)
            y += 54
        if it.get("source"):
            dr.text((180, y + 2), f"확인: {it['source']}", font=mc.font(mc.SANS_M, 24), fill=mc.LABEL)
            y += 44
        y += 18
    dr.line((80, y, mc.W - 80, y), fill=mc.LINE, width=2)
    y += 30
    tail = (c.get("how", "").strip() + " " if c.get("how") else "") + "확인이 부족했던 점 사과드려요."
    for ln in mc.wrap(dr, tail, mc.font(mc.SANS_M, 30), mc.W - 160):
        dr.text((80, y), ln, font=mc.font(mc.SANS_M, 30), fill=mc.SUB)
        y += 44
    if y > mc.H - 150:
        raise mc.TooLong("정정 카드가 넘칩니다. 항목 수나 문장을 줄이세요.")
    mc.footer(dr, c.get("handle", "onul_ns"), "오류 제보는 DM으로 받아요")
    return im


def caption(c):
    od = c["original_date"].split("-")
    lines = [f"[정정] {int(od[1])}월 {int(od[2])}일 카드뉴스를 바로잡아요."]
    for it in c["items"]:
        lines.append(f"{it.get('card', '')}번 카드: '{it['wrong']}'은(는) 틀렸고, '{it['right']}'이(가) 맞아요.")
    lines += ["", "확인이 부족했던 점 사과드려요. 원래 게시물 캡션에도 정정 내용을 덧붙였어요.",
              "오류 제보는 DM으로 받아요.", "", "#오늘의뉴스 #정정"]
    return "\n".join(lines)


def archive(c):
    import archive_day as ad
    date = c["original_date"]
    p = os.path.join(ad.ARCH, date, "README.md")
    if not os.path.exists(p):
        sys.exit(f"archive/{date}/README.md 가 없어요")
    rows = [f"\n## 정정 ({c['date']})\n"]
    for it in c["items"]:
        rows.append(f"- {it.get('card', '')}번 카드: ~~{it['wrong']}~~ → **{it['right']}** (확인: {it.get('source', '')})")
    if c.get("how"):
        rows.append(f"- 알게 된 경로: {c['how']}")
    open(p, "a", encoding="utf-8").write("\n".join(rows) + "\n")
    idx = open(ad.INDEX, encoding="utf-8").read().split("\n")
    for i, ln in enumerate(idx):
        if ln.startswith(f"| [{date}]") and "정정" not in ln.rsplit("|", 2)[-2]:
            head, status, _ = ln.rsplit("|", 2)
            idx[i] = f"{head}|{status.rstrip()} · 🔁 정정 |"
    open(ad.INDEX, "w", encoding="utf-8").write("\n".join(idx))
    print(f"보관함 기록: archive/{date}/README.md, 목차에 정정 표시")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    c = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "correction.jpg")
    card(c).save(path, "JPEG", quality=92)
    print(path)
    print("\n[정정 캡션]\n" + caption(c))
    if "--archive" in sys.argv[3:]:
        archive(c)


if __name__ == "__main__":
    main()

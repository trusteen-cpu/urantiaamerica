# -*- coding: utf-8 -*-
# 본문 리더(site/<l>/book/)에 공식 번역의 이탤릭을 넣는다 (2026-11-30 사용자 지시: 해설 말고 본문만).
#   python tools/patch_book_italics.py [es fr pt]
#   - 이탤릭 구간: tools/data/<l>_italics.json = {"절 번호": [[시작, 끝], ...]} (리더 절 텍스트 기준 글자 위치)
#     만드는 도구: 유란시아 작업\america-site\italics_extract.py <l>  (공식 번역 PDF 의 Georgia-Italic 글꼴 구간)
#   - 절 텍스트(text)는 그대로 두고 it 필드만 더한다 → 듣기·검색·인용 대조는 전과 같다.
#   - 여러 번 돌려도 된다. america-site\build_reader.py 로 리더를 다시 만들면 이 도구를 다시 돌린다.
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site")
FN = ("function fmtIt(q){if(!q.it)return esc(q.text);var o='',c=0;"
      "q.it.forEach(function(r){o+=esc(q.text.slice(c,r[0]))+'<i>'+esc(q.text.slice(r[0],r[1]))+'</i>';c=r[1];});"
      "return o+esc(q.text.slice(c));}\n")

for l in (sys.argv[1:] or ["es", "fr", "pt"]):
    IT = json.load(open(os.path.join(HERE, "data", f"{l}_italics.json"), encoding="utf-8"))
    p = os.path.join(SITE, l, "book", "book.js")
    js = open(p, encoding="utf-8", newline="").read()
    a, b = js.index("(") + 1, js.rindex(")")
    book = json.loads(js[a:b]); n = spans = bad = 0
    for pp in book["papers"]:
        for s in pp["sections"]:
            for q in s["paras"]:
                q.pop("it", None)
                r = IT.get(q["cit"])
                if not r: continue
                L = len(q["text"]); ok = []; cur = 0
                for x, y in r:
                    if not (cur <= x < y <= L): bad += 1; continue
                    ok.append([x, y]); cur = y
                if ok: q["it"] = ok; n += 1; spans += len(ok)
    open(p, "w", encoding="utf-8", newline="").write(js[:a] + json.dumps(book, ensure_ascii=False, separators=(",", ":")) + js[b:])

    p = os.path.join(SITE, l, "book", "index.html")
    t = open(p, encoding="utf-8", newline="").read()
    if "function fmtIt(" not in t:
        x = """<div class="t">'+esc(q.text)+"""
        assert t.count(x) == 1, "본문 그리는 곳을 못 찾음: " + l
        t = t.replace(x, """<div class="t">'+fmtIt(q)+""")
        y = "function esc(t){"
        assert t.count(y) == 1, "esc 함수를 못 찾음: " + l
        t = t.replace(y, FN + y)
        open(p, "w", encoding="utf-8", newline="").write(t)
    print(f"{l}: 이탤릭 넣은 절 {n}, 구간 {spans}, 범위 밖이라 뺀 구간 {bad}")

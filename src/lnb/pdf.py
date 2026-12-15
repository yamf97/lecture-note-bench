"""lnb pdf — 책 노트(md)를 인쇄용 PDF로. pandoc(KaTeX) → headless Chrome.

  lnb pdf ch01/1.3-core.md                 → 같은 폴더 1.3-core.pdf (해설형 노트 판형)
  lnb pdf --workbook ch01/1.9-exercises.md → 연습문제 학습지 (문제마다 쓰는 줄, 힌트·풀이는 뒤쪽 모음)

책마다 다른 값은 책 폴더의 book.json 에서 읽는다 (노트 폴더에서 위로 올라가며 찾는다. --book 으로 직접 줄 수도 있다):
  {"kicker": "Blitzstein & Hwang · Introduction to Probability 2e · {chapter}장"}
  {chapter} 는 노트가 든 폴더 이름의 숫자 (ch01 → 1).

PDF에서만 바꾸는 것: 영어 원문 접힘(<details><summary>원문…) 제거 · 검산 주석 제거 · 나머지 접힘은 펼침 ·
강의 시각 `[N강 mm:ss]` → 오른쪽 여백 방주 · `[외부 추론]` → † · 그림 경로를 절대 경로로.
중간 파일(md·html)은 임시 폴더에만 만든다. 쪽 수·표 나눔·학습지 쪽 번호를 맞추려고 두세 번 다시 만들 수 있다.

사용자의 이전 PDF 도구 두 개(책 노트용 빌드 스크립트와 그것이 부르던 공용 변환기)를 원본 하나로 합쳐 옮겨 왔다.
"""
import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ASSETS = pathlib.Path(__file__).resolve().parent / "pdf_assets"
MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def find_chrome():
    """Chrome 실행 파일. macOS 기본 자리 → PATH 의 chrome·chromium 순."""
    if pathlib.Path(MAC_CHROME).exists():
        return MAC_CHROME
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    return None


# ---------------------------------------------------------------- 표지·상자 (옮겨 온 공용 변환기의 prepare())

def prepare(text, a):
    t = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)

    # --cut은 **줄 머리**에서만 찾는다. 본문 중간에 같은 제목을 언급해도 거기서 잘리지 않게.
    cuts = {c: re.search(rf"(?m)^{re.escape(c)}", t) for c in a.cut}
    missing = [c for c, m in cuts.items() if m is None]
    if missing:
        sys.exit(f"--cut 제목을 줄 머리에서 찾지 못함: {missing}")
    found = [m.start() for m in cuts.values() if m is not None]
    if found:
        t = t[: min(found)].rstrip().rstrip("-").rstrip()

    m = re.search(r"(?m)^# .*$", t)
    if m is None:
        sys.exit("H1 제목이 없음")
    cover = (
        f'<div class="cover"><div class="kicker">{a.kicker}</div><h1 class="ttl">{a.title}</h1>'
        f'<div class="sub">{a.sub}</div><div class="meta">{a.meta}</div></div>'
    )
    t = t[: m.start()] + cover + t[m.end():]

    def to_bridge(mm):
        lines = mm.group(0).rstrip("\n").split("\n")
        body = "\n".join(l[2:] if l.startswith("> ") else l[1:] for l in lines)
        return "::: bridge\n" + body + "\n:::\n"

    t, nb = re.subn(r"(?m)^> \*\*(Lambert|해설).*\n(?:>.*\n)*", to_bridge, t)

    def to_pause(mm):
        lines = mm.group(0).rstrip("\n").split("\n")
        body = "\n".join(l[2:] if l.startswith("> ") else l[1:] for l in lines)
        return "::: pause\n" + body + "\n:::\n"

    t, npz = re.subn(r"(?m)^> \*\*⏸.*\n(?:>.*\n)*", to_pause, t)
    nb += npz

    nk = 0
    for rx in a.keep:
        t, n = re.subn(rf"(?m)^({rx}.*)$", r"::: keep\n\1\n:::", t)
        nk += n
    npb = 0
    for rx in a.page_break:
        t, n = re.subn(rf"(?m)^({rx})", r'<div style="break-before:page"></div>\n\n\1', t)
        npb += n

    if "# 한 장 요약" in t:
        t = t.replace("# 한 장 요약", "::: summary\n\n# 한 장 요약", 1) + "\n\n:::\n"

    print(f"해설 상자 {nb} · keep {nk} · 쪽 나눔 {npb}")
    return t


# ---------------------------------------------------------------- 코드 블록 가르기

FENCE_OPEN = re.compile(r"[ \t]*(`{3,}|~{3,})(.*)")


def split_code(t):
    """본문과 fenced code block 을 가른다 → [(코드인가, 글자), …]. 이어 붙이면 원문 그대로.
    여는 줄: 앞 공백 아무만큼(목록 안 코드 블록) + ``` 이나 ~~~ 셋 이상. 백틱 fence 의 정보 문자열엔 백틱이 없어야 한다.
    닫는 줄: 같은 문자로 여는 것 이상 길이, 뒤에는 공백만. 닫히지 않으면 문서 끝까지 코드 (CommonMark 와 같다).
    코드 조각은 닫는 줄의 줄바꿈 앞에서 끝난다."""
    segs, buf, fence = [], "", None
    for line in t.splitlines(keepends=True):
        if fence is None:
            m = FENCE_OPEN.fullmatch(line.rstrip("\n"))
            if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                segs.append((False, buf))
                buf, fence = line, m.group(1)
            else:
                buf += line
        else:
            body = line.rstrip("\n")
            if re.fullmatch(rf"[ \t]*{re.escape(fence[0])}{{{len(fence)},}}[ \t]*", body):
                segs.append((True, buf + body))
                buf, fence = line[len(body):], None
            else:
                buf += line
    segs.append((fence is not None, buf))
    return [(c, x) for c, x in segs if x]


def mask_code(t):
    """코드 블록을 한 줄짜리 자리표로 바꾼다 → (가린 글자, 되돌리는 정보).
    PDF 변환 단계는 모두 가린 글자에 건다 — 코드 안의 `[외부 추론]`·강의 시각·`(a)`·표 줄·제목 꼴을 건드리지 않게.
    접힘을 옮기거나 지우면 자리표도 함께 옮겨지거나 지워진다.
    자리표의 앞뒤 글자는 원문에 없는 사용자 영역 문자를 골라 쓴다 — 원문의 같은 문자와 섞이지 않게."""
    used = set(t)
    a, b = next((chr(c), chr(c + 1)) for c in range(0xE000, 0xF8FF, 2) if chr(c) not in used and chr(c + 1) not in used)
    codes, out = [], []
    for code, x in split_code(t):
        if code:
            out.append(f"{a}{len(codes)}{b}")
            codes.append(x)
        else:
            out.append(x)
    return "".join(out), (a, b, codes)


def unmask_code(t, restore):
    a, b, codes = restore
    return re.sub(f"{re.escape(a)}(\\d+){re.escape(b)}", lambda m: codes[int(m.group(1))], t)


# ---------------------------------------------------------------- 인쇄본 다듬기

MATH = re.compile(r"(\$\$.*?\$\$|(?<!\$)\$(?!\$)[^$\n]+?\$)", re.S)   # 수식 조각 (split 하면 홀수 자리)


def pdf_polish(t, workbook, side=True):
    """인쇄본 다듬기 (2026-12-14 GPT·Gemini 디자인 검토 반영).
    - 문장 안 수식의 \\dfrac → \\frac: 큰 분수가 그 줄만 높여 행간·자간이 무너진다
    - 「이 노트를 쓰는 법」 같은 안내 인용은 .guide 상자로 — 책 인용(왼쪽 선)과 구별
    - 제목 아래 영문 제목·쪽·강의 줄은 표지와 겹치므로 뺀다
    - 종이에서 할 수 없는 「눌러 펼친다」 안내를 고친다
    - 풀이의 출처 줄은 작게(.src), **답** 문단은 상자(.answer)로"""
    t = re.sub(r"(?<!\$)\$(?!\$)([^$\n]+?)\$", lambda m: "$" + m.group(1).replace("\\dfrac", "\\frac") + "$", t)

    def guide(m):
        body = re.sub(r"(?m)^> ?", "", m.group(0))
        return "::: {.guide}\n" + body.rstrip("\n") + "\n:::\n"
    t = re.sub(r"(?m)^> \*\*이 (?:노트|파일)를 쓰는 법\.\*\*.*\n(?:>.*\n)*", guide, t)
    t = re.sub(r"(?m)^\*[A-Z][^*\n]*\* · 책 [^\n]*\n", "", t, count=1)
    # 「(a) …」로 시작하는 줄을 pandoc이 a. b. 목록으로 바꾼다 — 원래 표기 (a) 를 굵게 지킨다
    t = re.sub(r"(?m)^(\s*)\(([a-e])\)(?=[ \t]|$)", r"\1**(\2)**", t)   # 줄 끝의 (a)도 (수식이 다음 줄)
    t = t.replace("영어 원문은 「원문」을 눌러 펼친다.", "영어 원문은 마크다운 판에 있다.")
    t = t.replace("영어 원문은 「원문」을 눌러 펼친다(PDF에는 없다).", "영어 원문은 마크다운 판에 있다.")
    # 그림 캡션의 [외부 추론]은 본문과 같이 † 하나로
    if side:
        t = re.sub(r"(?m)^(!\[[^\n]*?) \[외부 추론\]", r"\1†", t)
    t = re.sub(r"(?m)^(Claude 풀이 \[외부 추론\][^\n]*)$", r'<p class="src">\1</p>', t)
    t = re.sub(r"(?m)^(\*\*답\*\*[^\n]*(?:\n(?!\n|</details>)[^\n]*)*)",
               lambda m: "::: {.answer}\n" + m.group(1) + "\n:::", t)
    if side:
        # 남은 [외부 추론] 꼴도 †로 — 백틱 없는 것, 「[외부 추론 — 근거]」처럼 덧붙인 것,
        # 「[보충: … — 외부 추론]」처럼 대괄호 끝에 붙은 것 (대괄호 끝이 「외부 추론」이면 전부 †).
        # 링크 [글](주소)·참조형 [글][ref] 와 수식 $…$ 안은 건드리지 않는다. 코드 블록은 mask_code 가 가린다
        def dag(seg):
            seg = re.sub(r"`?\[외부 추론(?: — |, )([^\]]+)\](?![(\[])`?", r'<sup class="ext">†</sup>(\1)', seg)
            seg = re.sub(r"`?\[([^\[\]`]+?)(?: — |, )외부 추론\](?![(\[])`?", r'<sup class="ext">†</sup>(\1)', seg)
            return re.sub(r"\s?`?\[외부 추론\](?![(\[])`?", '<sup class="ext">†</sup>', seg)
        # 수식은 자리표로 가린 채 건다 — 수식 안의 [ ] 는 건드리지 않고, 수식을 품은 주석(`[외부 추론 — $x$를 가정]`)도 통째로 맞는다
        used = set(t)
        c, d = next((chr(k), chr(k + 1)) for k in range(0xF000, 0xF8FF, 2) if chr(k) not in used and chr(k + 1) not in used)
        maths = []

        def hide(m):
            maths.append(m.group(0))
            return f"{c}{len(maths) - 1}{d}"
        t = dag(MATH.sub(hide, t))
        t = re.sub(f"{re.escape(c)}(\\d+){re.escape(d)}", lambda m: maths[int(m.group(1))], t)
    return t


def add_lines(t, pg=None):
    """연습문제 학습지 배치.
    문제 덩어리(### N.)마다: 힌트·풀이 접힘을 떼어 내 뒤쪽 「책 힌트」「힌트 k단계」「풀이」 모음으로 옮기고,
    문제 자리에는 빈 줄 칸과 쪽 번호 붙은 링크를 남긴다. 줄 수는 소문항 수로 정한다."""
    parts = re.split(r"(?m)^(?=### |## |---$)", t)
    pg = pg or {}

    def at(k):
        return f" {pg[k]}쪽" if k in pg else ""
    out, hints, sols, books = [], [[], [], []], [], []
    det = re.compile(r"<details open><summary>(책 힌트[^<]*|힌트 (?:\([a-e]\) )?\d|풀이[^<]*)</summary>(.*?)</details>\n?", re.S)
    for blk in parts:
        m = re.match(r"### (\d+)\.", blk)
        if m:
            n_ = m.group(1)
            back = f'<p class="jump">[◁ 문제 {n_}{at("p-" + n_)}](#p-{n_})'
            found = det.findall(blk)
            blk = det.sub("", blk)
            blk = re.sub(r"\A(### [^\n]*)", rf"\1 {{#p-{n_}}}", blk)
            body = re.sub(r"<details.*?</details>", "", blk, flags=re.S)
            n_sub = len(set(re.findall(r"(?m)^(?:\*\*)?\(([a-e])\)", body))) or 1
            story = any(w in body for w in ("이야기로 증명", "보여라", "증명하라"))
            n = max(6, min(5 * n_sub + (4 if story else 1), 22))
            hs = [(s, c.strip()) for s, c in found if s.startswith("힌트")]
            bk = [(s, c.strip()) for s, c in found if s.startswith("책 힌트")]
            ss = [(s, c.strip()) for s, c in found if s.startswith("풀이")]
            if bk:   # 책 원문 힌트 — 문제에서 떼어 맨 앞 「책 힌트」 모음으로
                nx = f" · [풀이{at('s-' + n_)} ▷](#s-{n_})" if ss else ""
                body_b = "\n\n".join((f"**{s[5:].strip()}** " if s != "책 힌트" else "") + c for s, c in bk)
                books.append(f"### {n_}번 {{#b-{n_}}}\n\n{body_b}\n\n{back}{nx}</p>\n\n")
            links = []
            if bk:
                links.append(f"[책 힌트{at('b-' + n_)} ▷](#b-{n_})")
            # 힌트를 소문항별로 묶는다: 「힌트 k」는 문제 전체, 「힌트 (a) k」는 그 소문항
            byp = {}
            for s, c in hs:
                mm = re.match(r"힌트 (?:\(([a-e])\) )?(\d)", s)
                byp.setdefault(mm.group(1) or "", []).append(c)
            plink = {}
            for part, cs in byp.items():
                key, lab = n_ + part, f" ({part})" if part else ""
                plink[part] = f"[힌트{at('h1-' + key)} ▷](#h1-{key})"
                for i, c in enumerate(cs, 1):   # 단계마다 다른 모음에 — 인쇄본에서 다음 단계가 함께 보이지 않게
                    nxt = (f" · [힌트 {i + 1}{at(f'h{i + 1}-' + key)} ▷](#h{i + 1}-{key})" if i < len(cs)
                           else f" · [풀이{at('s-' + n_)} ▷](#s-{n_})" if ss else "")
                    hints[i - 1].append(f"### {n_}번{lab} {{#h{i}-{key}}}\n\n{c}\n\n{back}{nxt}</p>\n\n")
            subs_ = set(re.findall(r"(?m)^(?:\*\*)?\(([a-e])\)", body))
            for part in plink:   # 칸 머리에 못 다는 링크(문제 전체·칸이 없는 소문항)는 문제 머리 링크 줄로
                if part == "" or len(subs_) < 2 or part not in subs_:
                    links.append(plink[part].replace("[힌트", f"[{'(' + part + ') ' if part else ''}힌트", 1))
            if ss:
                links.append(f"[풀이{at('s-' + n_)} ▷](#s-{n_})")
                sols.append(f"### {n_}번 {ss[0][0]} {{#s-{n_}}}\n\n{ss[0][1]}\n\n{back}</p>\n\n")
            head, _, rest = blk.partition("\n")
            blk = head + "\n\n::: {.prob}\n" + rest.strip("\n") + "\n:::\n\n"
            if links:
                blk = head + "\n\n" + '<p class="jump">' + " · ".join(links) + "</p>\n\n" + blk[len(head):].lstrip("\n")
            subs = sorted(set(re.findall(r"(?m)^(?:\*\*)?\(([a-e])\)", body)))
            per = 6 if story else 5
            if len(subs) > 1:
                for s in subs:
                    hl = (" " + re.sub(r"\[([^\]]*)\]\((#[^)]*)\)", r'<a class="jump" href="\2">\1</a>', plink[s])) if s in plink else ""
                    blk += f'<div class="lines"><span class="part">({s}){hl}</span>' + '<i></i>' * per + "</div>\n\n"
            else:
                blk += '<div class="lines">' + '<i></i>' * n + "</div>\n\n"
        out.append(blk)
    t = "".join(out)
    lead = ["막힌 문제만 본다. 한 단계를 읽고 다시 풀어 본 뒤, 그래도 막히면 다음 단계로.",
            "1단계로도 안 풀릴 때. 쓸 도구를 알려 준다.", "2단계로도 안 풀릴 때. 첫 줄의 식이다."]
    if books:
        t += "\n\n## 책 힌트\n\n> 책 원문에 붙어 있던 힌트다. 혼자 먼저 풀어 보고, 막히면 여기부터 본다.\n\n" + "".join(books)
    for i, hs_ in enumerate(hints):
        if hs_:
            t += f"\n\n## 힌트 {i + 1}단계\n\n> {lead[i]}\n\n" + "".join(hs_)
    if sols:
        t += "\n\n## 풀이\n\n> 다 풀었거나 힌트를 다 본 뒤에 맞춰 본다. ☺ 문제는 저자 풀이의 번역, 나머지는 Claude 풀이다.\n\n" + "".join(sols)
    return t


STAMP = re.compile(r"\s?`\[(\d+)강 (\d\d:\d\d)\]`")


def side_notes(t, restore=None):
    """강의 시각 `[1강 06:58]`을 본문에서 빼서 문단 옆 여백에 한 줄로 모은다 (방주).
    같은 강의의 시각이 여럿이면 처음–끝으로 줄인다. 표 행·HTML 줄은 건드리지 않는다 (코드 블록은 mask_code 가 가린다).
    코드 자리표 줄은 빈 줄 없이 붙은 글과도 다른 문단으로 본다 — 방주가 자리표 앞에 붙으면 여는 fence 가 줄 머리를 잃는다."""
    out = []
    sep = r"(\n\s*\n)"
    if restore:
        a, b = map(re.escape, restore[:2])
        sep = rf"(\n\s*\n|\n(?=[ \t]*{a}\d+{b})|(?<={b})\n)"
    for blk in re.split(sep, t):
        if STAMP.search(blk) and not blk.lstrip().startswith(("|", "<", "#", "```")):   # 표·HTML·제목·코드는 그대로
            stamps = STAMP.findall(blk)
            blk = STAMP.sub("", blk)
            by = {}
            for lec, tm in stamps:
                by.setdefault(lec, []).append(tm)
            label = " · ".join(f"{l}강 {min(v)}" + (f"–{max(v)}" if max(v) != min(v) else "") for l, v in by.items())
            note = f'<span class="side">{label}</span>'
            m = re.match(r"(\s*(?:> )?(?:[-*] |\d+\. )?)", blk)
            blk = blk[:m.end()] + note + blk[m.end():]
        out.append(blk)
    t = "".join(out)
    t = re.sub(r"\s?`\[외부 추론\]`", '<sup class="ext">†</sup>', t)
    return t


# ---------------------------------------------------------------- 1차 PDF 읽기 (2단 빌드)

TABLE = re.compile(r"(?m)(?:^\|.*\n)+")


def page_count(pdf):
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", out).group(1))


def table_cuts(t, pdf):
    """1차 PDF에서 쪽을 넘어간 표와 넘어간 첫 행을 찾는다 (표의 「(계속)」).
    행마다 셀에서 한글만 뽑아 쪽 글자(공백 없앰)에서 찾는다. 반환: {표 순번: 넘어간 첫 자료 행 번호(0부터)}"""
    n = page_count(pdf)
    pages = [re.sub(r"\s+", "", subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), str(pdf), "-"],
             capture_output=True, text=True).stdout) for i in range(1, n + 1)]
    cuts, last = {}, 0     # 표는 문서 순서대로 나오므로 찾기 시작 쪽을 표 사이에서도 되돌리지 않는다
    for ti, m in enumerate(TABLE.finditer(t)):
        rows = m.group(0).rstrip("\n").split("\n")[2:]
        where = []
        for r in rows:
            # 셀마다 한글만 뽑아(수식 제외) 가장 드물게 나오는 것을 열쇠로 — 행 전체를 이으면 PDF 읽기 순서와 어긋난다
            cands = []
            for c in re.split(r"(?<!\\)\|", re.sub(r"\$[^$]*\$", "", r).strip("|")):
                key = "".join(re.findall(r"[가-힣]+", re.sub(r"\$[^$]*\$", "", c)))[:10]
                hits = [i for i in range(last, n) if len(key) >= 3 and key in pages[i]]
                if hits:
                    cands.append((len(hits), hits[0]))
            pg = min(cands)[1] if cands else None
            where.append(pg)
            if pg is not None:
                last = pg
        known = [(k, p) for k, p in enumerate(where) if p is not None]
        if len(known) < 2 or known[0][1] == known[-1][1]:
            continue
        k = next(k for k, p in known if p > known[0][1])
        k = min(k, len(rows) - 2)          # 마지막 한 행만 넘어가지 않게 — 적어도 두 행을 함께 넘긴다
        if k >= 1:
            cuts[ti] = k
    return cuts


def apply_cuts(t, cuts):
    """넘어간 자리에서 표를 둘로 나누고, 뒤 표 위에 「<제목> (계속)」을 단다. 머리줄은 되풀이."""
    out, pos = [], 0
    for ti, m in enumerate(TABLE.finditer(t)):
        if ti not in cuts:
            continue
        lines = m.group(0).rstrip("\n").split("\n")
        head, rows, k = lines[:2], lines[2:], cuts[ti]
        title = re.findall(r"(?m)^#{2,4} (.*?)(?: \{#[^}]*\})?$", t[:m.start()])
        title = re.sub(r"[*`]", "", title[-1]) if title else "표"
        new = "\n".join(head + rows[:k]) + "\n\n" + '<div style="break-before:page"></div>\n\n' \
              + f'<p class="cont">{title} (계속)</p>\n\n' + "\n".join(head + rows[k:]) + "\n"
        out.append(t[pos:m.start()])
        out.append(new)
        pos = m.end()
    return "".join(out) + t[pos:]


def find_pages(pdf):
    """학습지 1차 PDF에서 문제·힌트·풀이 머리가 몇 쪽에 있는지 찾는다 (Chrome은 target-counter를 못 쓴다)."""
    n = page_count(pdf)
    txt = [subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-layout", str(pdf), "-"],
                          capture_output=True, text=True).stdout for i in range(1, n + 1)]
    pos, sec = {}, "p"
    for i, pg in enumerate(txt, 1):
        for line in pg.splitlines():
            s = line.strip()
            m = re.match(r"힌트 ([123])단계$", s)
            if m:
                sec = "h" + m.group(1)
                continue
            if s == "풀이":
                sec = "s"
                continue
            if s == "책 힌트":
                sec = "b"
                continue
            m = re.match(r"(\d+)\. (?:☺ )?→ §", s) if sec == "p" else re.match(r"(\d+)번(?: \(([a-e])\))?(?: |$)", s)
            if m:
                pos.setdefault(f"{sec}-{m.group(1)}" + ((m.group(2) or "") if sec != "p" and m.lastindex and m.lastindex > 1 else ""), i)
    return pos


# ---------------------------------------------------------------- 책 설정

def find_book(src, given=None):
    """book.json: --book 으로 준 것, 없으면 노트 폴더에서 위로 올라가며 처음 만나는 것."""
    if given:
        return json.loads(pathlib.Path(given).read_text())
    for d in [src.parent, *src.parent.parents]:
        f = d / "book.json"
        if f.is_file():
            return json.loads(f.read_text())
    return {}


# ---------------------------------------------------------------- md 바꾸기 (PDF용)

def front_matter(t):
    """frontmatter 의 section·source·date 와 첫 H1. 빠지면 무엇이 없는지 알리고 멈춘다."""
    m = re.search(r"\A---\n(.*?)\n---\n", t, re.S)
    if not m:
        sys.exit("frontmatter(--- … ---)가 없다")
    fm, got = m.group(1), {}
    for key, rx in (("section", r'^section: "?(.*?)"?$'), ("source", r'^source: "?(.*?)"?$'), ("date", r"^date: (.*)$")):
        mm = re.search(rx, fm, re.M)
        if not mm:
            sys.exit(f"frontmatter 에 {key} 가 없다")
        got[key] = mm.group(1)
    h1 = re.search(r"(?m)^# (.*)$", t)
    if not h1:
        sys.exit("H1 제목이 없음")
    got["h1"] = h1.group(1)
    return got


def drop_for_print(t, keep_original):
    """영어 원문 접힘(--keep-original 이면 남김)과 검산 주석을 뺀다."""
    if not keep_original:
        t = re.sub(r"\n?<details><summary>원문[^<]*</summary>.*?</details>\n", "\n", t, flags=re.S)
    return re.sub(r"<!-- 검산:.*?-->\n", "", t)


def move_after_check(t):
    """「쓰고 나서 확인할 것」은 물음 바로 밑에 펼쳐 두면 답을 미리 보게 된다 — 노트 맨 끝 새 쪽으로 옮긴다
    (체크칸 + 고쳐 쓸 줄 넷). 본문 자리에는 링크 한 줄."""
    after = re.findall(r"<details><summary>쓰고 나서 확인할 것</summary>(.*?)</details>\n?", t, re.S)
    if not after:
        return t
    t = re.sub(r"<details><summary>쓰고 나서 확인할 것</summary>.*?</details>\n?",
               '<p class="jump">다 쓴 뒤에 — 맨 끝 「쓰고 나서 확인할 것」 [▷](#after-check)</p>\n', t, flags=re.S)
    return t.rstrip("\n") + '\n\n<div style="break-before:page"></div>\n\n## 쓰고 나서 확인할 것 {#after-check}\n\n' \
        + "> 「내 말로 설명하기」를 다 쓴 뒤에 본다.\n\n" \
        + re.sub(r"(?m)^- ", "- ☐ ", "\n".join(x.strip() for x in after)) + "\n\n" \
        + "**내 설명에서 고쳐 쓸 한 문장**\n\n" + '<div class="lines">' + "<i></i>" * 4 + "</div>\n"


def move_python_refs(t):
    """「Python 참고본」 접힘도 바로 밑에 펼쳐 두면 먼저 보게 된다 — 노트 맨 끝 「Python 참고본」 쪽에 번호 붙여 모은다.
    이름은 각 참고본 앞의 가장 가까운 ##·### 제목(앞 번호 「1-1.」은 뗀다)."""
    refs = re.findall(r"<details><summary>Python 참고본</summary>(.*?)</details>\n?", t, re.S)
    if not refs:
        return t
    k = iter(range(1, len(refs) + 1))

    def mark(m):
        i = next(k)
        return f'<p class="jump">직접 옮긴 뒤에 — 맨 끝 「Python 참고본」 [{i}번 ▷](#py-{i})</p>\n'
    names = []
    for m in re.finditer(r"<details><summary>Python 참고본</summary>", t):
        hs = re.findall(r"(?m)^#{2,3} (.*)$", t[:m.start()])
        names.append(re.sub(r"^[\d-]+\.\s*", "", hs[-1]) if hs else "")
    t = re.sub(r"<details><summary>Python 참고본</summary>.*?</details>\n?", mark, t, flags=re.S)
    return t.rstrip("\n") + '\n\n<div style="break-before:page"></div>\n\n## Python 참고본 {#py-refs}\n\n' \
        + "> 먼저 직접 옮겨 본 뒤에 비교한다. 모두 Python 표준 라이브러리만 쓴다.\n\n" \
        + "".join(f"### {i}. {nm} {{#py-{i}}}\n\n{c.strip()}\n\n" for i, (nm, c) in enumerate(zip(names, refs), 1))


def print_wording(t):
    """노트 머리 안내 문장의 md 표기 설명을 PDF 표기(방주·†)로 바꾼다."""
    t = re.sub(r"강의에서 온 문장 끝에는 `\[\d+강 \d\d:\d\d\]`처럼 (?:강의 번호와 )?시각을 단다\. `\[외부 추론\]`은",
               "강의에서 온 문단은 오른쪽 여백에 강의 번호와 시각을 작게 단다(방주). 문장 끝의 †는", t)
    return re.sub(r"`\[외부 추론\]`은", "문장 끝의 †는", t)   # 강의 시각 안내가 없는 노트의 안내 문장


def absolute_images(t, folder):
    """그림 상대 경로 → 절대 file:// (pandoc 결과 html 은 임시 폴더에 있다)."""
    return re.sub(r"!\[((?:[^\[\]]|\[[^\]]*\])*)\]\((?!/|http|file:)([^)]+)\)",
                  lambda m: f"![{m.group(1)}]({(folder / m.group(2)).as_uri()})", t)


def render(text, opts, folder, kicker="", pages=None, tcuts=None):
    """노트 md → pandoc 에 줄 md. 반환 (md, 표 찾기용 글자 — 코드는 가린 채).
    opts: workbook·keep_original·side. pages: 학습지 링크 쪽 번호, tcuts: 넘어간 표 자를 자리 (2단 빌드에서 채운다).
    모든 단계는 코드 블록을 가린 글자에 걸고, 마지막에 되돌린다."""
    meta = front_matter(text)
    t, restore = mask_code(text)
    t = drop_for_print(t, opts.keep_original)
    if not opts.workbook:
        t = move_after_check(t)
        t = move_python_refs(t)
    if opts.side:
        t = side_notes(print_wording(t), restore)
    t = t.replace("<details>", "<details open>")
    t = pdf_polish(t, opts.workbook, opts.side)
    if opts.workbook:
        t = add_lines(t, pages)
    elif tcuts:
        t = apply_cuts(t, tcuts)
    t_tables = t
    t = absolute_images(t, folder)
    kind = "연습문제" if opts.workbook else "해설형 노트"
    ns = argparse.Namespace(kicker=kicker, title=meta["h1"], sub=meta["section"],
                            meta=f"{kind} · {meta['date']} · 근거: {meta['source']} · 작성 Claude",
                            cut=[], page_break=[r"## (?!#)"] if opts.workbook else [], keep=[])
    return unmask_code(prepare(t, ns), restore), t_tables


# ---------------------------------------------------------------- 만들기

def to_html(md_text, html, title, a):
    md = html.with_suffix(".md")
    md.write_text(md_text)
    subprocess.run(["pandoc", str(md), "-f", "markdown+tex_math_dollars+implicit_figures", "-t", "html5", "-s",
                    "--katex", "--columns=10000",
                    "--css", (ASSETS / "style.css").as_uri(), "--css", (ASSETS / "note.css").as_uri(),
                    "--include-after-body", str(ASSETS / "fit-math.html"),
                    *(["--css", (ASSETS / f"{a.style}.css").as_uri()] if a.style else []),
                    *(["--css", (ASSETS / "workbook.css").as_uri()] if a.workbook else []),
                    "--metadata", f"title={title}", "--metadata", "lang=ko", "-o", str(html)], check=True)


def print_scales(html, chrome, a):
    """PDF 대신 줄어든 수식의 배율만 출력 (창 폭 = 본문 폭)."""
    width = 537 if a.style == "book" and not a.workbook else 627
    dom = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--virtual-time-budget=15000",
                          f"--window-size={width},1123", "--dump-dom", html.as_uri()],
                         check=True, capture_output=True, text=True).stdout
    print("scaled", dom.count("data-scale"), "displays", dom.count("katex-display"))
    for m in re.finditer(r'data-scale="([0-9.]+)"', dom):
        ann = re.search(r'<annotation[^>]*>(.*?)</annotation>', dom[m.end():], re.S)
        print(m.group(1), (ann.group(1) if ann else "?")[:100].replace("\n", " "))


def to_pdf(html, out, chrome):
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--run-all-compositor-stages-before-draw", "--virtual-time-budget=15000",
                    f"--print-to-pdf={out}", html.as_uri()], check=True, capture_output=True)


def build(a, chrome, book):
    """노트 하나를 PDF로. 2단 빌드: 노트는 넘어간 표를 찾아 한 번 더, 학습지는 링크 쪽 번호가 멈출 때까지(최대 4번)."""
    src = a.src.resolve()
    text = src.read_text()
    title = front_matter(text)["h1"]
    chapter = int(re.sub(r"\D", "", src.parent.name) or 0)
    kicker = book.get("kicker", "").replace("{chapter}", str(chapter))
    out = a.out.resolve() if a.out else src.with_suffix(".pdf")
    pages, tcuts, rounds = {}, None, 0
    with tempfile.TemporaryDirectory() as tmp:
        html = pathlib.Path(tmp) / "doc.html"
        while True:
            md, t_tables = render(text, a, src.parent, kicker, pages, tcuts)
            to_html(md, html, title, a)
            if a.scales:
                print_scales(html, chrome, a)
                return None
            to_pdf(html, out, chrome)
            if not a.workbook:
                if tcuts is None:
                    tcuts = table_cuts(t_tables, out)
                    if tcuts:
                        print("표 (계속):", tcuts)
                        continue
                return out
            # 쪽 번호를 넣으면 줄이 늘어 쪽이 밀릴 수 있다 — 찾은 쪽이 더 바뀌지 않을 때까지 다시 만든다
            found, rounds = find_pages(out), rounds + 1
            if found == pages:
                return out
            if rounds > 3:
                print("경고: 쪽 번호가 3번 다시 만들어도 맞지 않는다")
                return out
            pages = found


def main(argv=None, prog=None):
    ap = argparse.ArgumentParser(prog=prog, description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=pathlib.Path, help="노트 .md")
    ap.add_argument("--workbook", action="store_true", help="연습문제 학습지: 문제마다 쓰는 줄, 묶음(##)마다 새 쪽")
    ap.add_argument("--out", type=pathlib.Path, help="PDF 경로 (기본: 원본 옆 .pdf)")
    ap.add_argument("--book", help="book.json 경로 (기본: 노트 폴더에서 위로 찾는다)")
    ap.add_argument("--keep-original", action="store_true", help="영어 원문 접힘을 남긴다")
    ap.add_argument("--no-side", dest="side", action="store_false", help="강의 시각 방주·† 변환을 끈다")
    ap.add_argument("--style", default="book", help="덧씌울 판형 css 이름 (기본 book). 빈 문자열이면 판형 없이")
    ap.add_argument("--scales", action="store_true",
                    help="PDF 대신 줄어든 수식의 배율만 출력 (md에서 두 줄로 나눌 후보 찾기)")
    a = ap.parse_args(argv)
    if not a.src.is_file():
        ap.error(f"노트 파일이 없다: {a.src}")
    if a.style and not (ASSETS / f"{a.style}.css").is_file():
        ap.error(f"판형 css 가 없다: {a.style}")
    missing = [p for p in ("pandoc", "pdfinfo", "pdftotext") if not shutil.which(p)]
    chrome = find_chrome()
    if not chrome:
        missing.append("Chrome")
    if missing:
        print(f"없는 프로그램: {', '.join(missing)} — lnb doctor 로 설치법을 본다", file=sys.stderr)
        return 1
    out = build(a, chrome, find_book(a.src.resolve(), a.book))
    if out:
        print("ok", out)
    return 0

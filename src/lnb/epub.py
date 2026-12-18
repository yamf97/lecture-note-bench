"""EPUB → 절 제목 표시가 든 원문 md — `lnb pages 책.epub` 의 본체.

    lnb pages 책.epub --section "Sampling" -o 원문.md
    lnb pages 책.epub -o 책.md                       (책 전체)

표준 라이브러리만 쓴다 (zipfile · html.parser · xml.etree). 변환기는 부르지 않는다.

- 절: `<section>` 으로 감싼 책이면 그 겹(깊이)이 절의 급이고, 바로 안의 첫 제목이 절 제목이다.
  `<section>` 이 없으면 h1–h6 숫자가 급이다. 상자(aside) 안의 제목은 절이 아니다.
- `--section 글`: 제목에 글이 들어 있는 절(대소문자 무시). 정확히 같은 제목이 있으면 그것만.
  그 제목부터 같은 급 이상의 다음 제목 직전까지 (아래 급은 포함). 0개·여럿이면 멈추고 후보를 보인다.
- 각주: 본문의 각주 링크(data-type / epub:type = noteref)를 따라가 고른다. 기본은 그 구간에서 부른 것만,
  `--all-notes` 면 그 구간이 든 장(파일)의 각주 전부. 각주 줄의 꼴(번호 앞 공백 등)에 기대지 않는다.

결과 꼴:

    <!-- § Chapter 2. Understanding Foundation Models › Training Data -->

    ## Training Data
    본문 … [^1]

    <!-- 각주 -->
    [^1]: 각주 글

이 파일은 교재 원문이다 — 자료 폴더(git 밖)에 두고 공개 저장소에 넣지 않는다.
"""
import os
import posixpath
import re
import sys
import zipfile
from html.parser import HTMLParser
from urllib.parse import unquote
from xml.etree import ElementTree

HEADINGS = ("h1", "h2", "h3", "h4", "h5", "h6")
BLOCKS = {"p", "li", "pre", "table", "figure", "blockquote", "dt", "dd", "caption", "figcaption"} | set(HEADINGS)
LI_BLOCKS = {"ul", "ol", "table", "figure", "pre", "div", "aside", "blockquote", "section"}
INLINE_BREAKS = {"p", "div", "li", "blockquote", "pre", "tr", "dt", "dd"} | set(HEADINGS)
SKIP_TAGS = {"script", "style", "head", "title"}
VOID = {"br", "img", "hr", "meta", "link", "input", "col", "area", "base", "source", "wbr"}


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs=None, parent=None):
        self.tag, self.attrs, self.children, self.parent = tag, dict(attrs or {}), [], parent

    def kind(self):
        """data-type 또는 epub:type (O'Reilly · EPUB3 둘 다)."""
        return f"{self.attrs.get('data-type') or ''} {self.attrs.get('epub:type') or ''}".split()

    def elements(self):
        return [c for c in self.children if isinstance(c, Node)]


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("#root")

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:  # 닫는 태그가 빠진 html 도 받는다
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse_html(text):
    b = TreeBuilder()
    b.feed(text)
    b.close()
    return b.root


def is_noteref(n):
    return any("noteref" in k for k in n.kind())


def is_footnote(n):
    return any(k in ("footnote", "endnote", "rearnote") for k in n.kind())


def is_footnotes_block(n):
    return any(k in ("footnotes", "endnotes", "rearnotes") for k in n.kind())


BOX_KINDS = ("note", "tip", "warning", "caution", "important")


def is_box(n):
    """상자 — aside(각주 aside 제외)와 note·tip·warning 류 div."""
    if n.tag == "aside":
        return not is_footnote(n)
    return n.tag == "div" and any(k in BOX_KINDS for k in n.kind())


def is_indexterm(n):
    return "indexterm" in n.kind()


FN_LABEL = re.compile(r"^[\[(]?(?:[0-9]{1,3}|[*†‡§¶]{1,3})[.)\]]?$")  # 1 · [2] · * — 어느 꼴이든 표시
FN_LETTER = re.compile(r"^[\[(]?[A-Za-z][.)\]]?$")  # a · (b) — <sup>·되돌아가는 링크(#)일 때만 (본문 A·I 와 구별)


def squash(s):
    return re.sub(r"[ \t\r\f\v]*\n[ \t\r\f\v]*", "\n", re.sub(r"[ \t\r\f\v]+", " ", s)).strip()


class Doc:
    """한 장(spine 파일)을 블록 목록으로 — ("sec", 급, 제목) · ("text", 글, [각주 열쇠…])."""

    def __init__(self, name, text):
        self.name = name
        self.entries = []
        self.notes = {}  # (파일, id) → (표시, 글)
        self.note_refs = {}  # (파일, id) → 그 각주 안에서 부른 각주 열쇠들
        self.ref_labels = {}  # (파일, id) → 본문 링크 글자
        root = parse_html(text)
        self.section_mode = self._has_sections(root)
        self._fn_done = set()
        self._sec_depth = 0  # 지금 <section> 몇 겹 안인가
        self._outer = 0  # 절 밖 장 제목을 냈으면 1 — 뒤의 절을 그 아래로 (섞인 꼴 <h1>장</h1><section><h2>…)
        self._walk(root, 0, False)

    # ---- 글 모으기
    def _has_sections(self, root):
        """상자·각주 안은 보지 않는다 — 거기 든 <section> 은 절이 아니다 (_walk 와 같은 기준)."""
        stack = [root]
        while stack:
            n = stack.pop()
            if is_box(n) or is_footnote(n) or is_footnotes_block(n):
                continue
            if n.tag == "section" and self._section_heading(n) is not None:
                return True
            stack += n.elements()
        return False

    @staticmethod
    def _section_heading(sec):
        """절 바로 안의 첫 제목 — <div class="chapter"><h1> · <header><h1> 처럼 감싼 겹은 내려간다.
        하위 절·상자 안으로는 들어가지 않는다."""
        stack = list(reversed(sec.elements()))
        while stack:
            c = stack.pop()
            if c.tag in HEADINGS:
                return c
            if c.tag in ("div", "header", "hgroup") and not any(k in ("note", "tip", "warning", "caution", "important")
                                                                  for k in c.kind()):
                stack += list(reversed(c.elements()))
        return None

    def resolve(self, href):
        path, _, frag = unquote(href).partition("#")
        target = posixpath.normpath(posixpath.join(posixpath.dirname(self.name), path)) if path else self.name
        return target, frag

    def inline(self, node, refs):
        out = []

        def go(n):
            if isinstance(n, str):
                out.append(n)
                return
            if n.tag in SKIP_TAGS or is_indexterm(n):
                return
            if is_footnote(n) and n is not node:  # 인용문 등 블록 안에 든 각주 정의 — 본문에 섞지 않고 거둔다
                self.footnote(n)
                return
            if n.tag == "br":
                out.append("\n")
            elif n.tag in INLINE_BREAKS:  # 인용문·각주 안의 문단 — 경계를 남긴다 (원문 단어가 붙지 않게)
                out.append("\n")
                for c in n.children:
                    go(c)
                out.append("\n")
            elif n.tag == "img":
                out.append(f"[그림 {n.attrs.get('src', '')}]")
            elif n.tag == "math":
                alt = n.attrs.get("alttext")
                out.append(f"[수식: {alt}]" if alt else "[수식: " + squash(self.inline_plain(n)) + "]")
            elif n.tag == "a" and is_noteref(n) and n.attrs.get("href"):
                key = self.resolve(n.attrs["href"])
                refs.append(key)
                self.ref_labels.setdefault(key, squash(self.inline_plain(n)))
                out.append(f"\x00{key[0]}#{key[1]}\x00")  # 출력 때 고유 식별자로 바꾼다 (render)
            else:
                for c in n.children:
                    go(c)

        go(node)
        return squash("".join(out))

    def inline_plain(self, node):
        if isinstance(node, str):
            return node
        if node.tag in SKIP_TAGS or is_indexterm(node):
            return ""
        return "".join(self.inline_plain(c) for c in node.children)

    def text(self, s, refs=()):
        if s:
            self.entries.append(("text", s, list(refs)))

    def footnote(self, n):
        if id(n) in self._fn_done:  # 표 칸처럼 먼저 거둔 뒤 비워 둔 것 — 다시 거두면 빈 글로 덮인다
            return
        self._fn_done.add(id(n))
        refs = []
        label, body = "", []
        for c in n.children:
            if not label and isinstance(c, Node) and c.tag in ("sup", "a", "span") and not body:
                t = squash(self.inline_plain(c))
                href = c.attrs.get("href", "")
                marker = c.tag == "sup" or (c.tag == "a" and "#" in href and not re.match(r"^[a-z][a-z0-9+.-]*:", href, re.I))
                if FN_LABEL.match(t) or (marker and FN_LETTER.match(t)):  # 번호·기호만 뗀다. 그 밖은 원문
                    label = t
                    continue
            body.append(c)
        holder = Node("#fn")
        holder.children = body
        fid = n.attrs.get("id")
        if not fid:  # <aside epub:type="footnote"><p id=…> 꼴도 받는다
            for c in n.elements():
                if c.attrs.get("id"):
                    fid = c.attrs["id"]
                    break
        if fid:
            self.notes[(self.name, fid)] = (label or fid, self.inline(holder, refs))
            self.note_refs[(self.name, fid)] = refs

    def table(self, n, refs):
        rows, caption = [], ""

        def walk(x, head):
            nonlocal caption
            for c in x.elements():
                if c.tag == "caption":
                    caption = self.inline(c, refs)
                elif c.tag == "thead":
                    walk(c, True)
                elif c.tag == "tr":
                    for td in c.elements():  # 칸 안의 각주(표 아래 각주)는 거두고 칸 글에서 뺀다
                        for g in self._all(td):
                            if is_footnote(g):
                                self.footnote(g)
                                g.children = []
                    cells = [self.inline(td, refs).replace("|", "\\|").replace("\n", " ")
                             for td in c.elements() if td.tag in ("td", "th")]
                    if not any(cells):
                        continue
                    rows.append((cells, head or all(td.tag == "th" for td in c.elements() if td.tag in ("td", "th"))))
                elif is_footnote(c):
                    self.footnote(c)
                elif c.tag not in ("td", "th"):
                    walk(c, head)

        walk(n, False)
        lines = [caption] if caption else []
        head_done = False
        for cells, head in rows:
            lines.append("| " + " | ".join(cells) + " |")
            if head and not head_done:
                lines.append("|" + "---|" * len(cells))
                head_done = True
        return "\n".join(lines)

    def _walk(self, n, depth, in_box):
        for c in n.children:
            if isinstance(c, str):
                if c.strip():
                    self.text(squash(c))
                continue
            if c.tag in SKIP_TAGS or is_indexterm(c):
                continue
            if is_footnotes_block(c):
                for f in self._all(c):
                    if is_footnote(f):
                        self.footnote(f)
                continue
            if is_footnote(c):
                self.footnote(c)
                continue
            if c.tag == "section":
                h = self._section_heading(c) if not in_box else None
                if h is not None and self.section_mode:
                    lvl = depth + 1 + (self._outer if self._sec_depth == 0 else 0)
                    self.entries.append(self.sec_entry(lvl, h))
                    self._sec_depth += 1
                    self._walk_section(c, h, lvl, in_box)
                    self._sec_depth -= 1
                else:
                    self._walk(c, depth + (1 if self.section_mode and not in_box else 0), in_box)
                continue
            if is_box(c):
                kind = "상자" if c.tag == "aside" else (c.kind() or ["상자"])[0]
                self.text(f"[{kind}]")
                self._walk(c, depth, True)
                self.text(f"[{kind} 끝]")
                continue
            if c.tag in HEADINGS:
                title = self.inline_plain_title(c)
                if not self.section_mode and not in_box:
                    self.entries.append(self.sec_entry(int(c.tag[1]), c))
                elif not in_box and self._sec_depth == 0:  # 절 밖 제목 — 섞인 꼴의 장 제목. 절로 남긴다
                    self.entries.append(self.sec_entry(depth + 1, c))
                    self._outer = 1
                else:
                    refs = []
                    self.text("**" + self.inline(c, refs) + "**", refs)
                continue
            if c.tag == "table":
                refs = []
                self.text(self.table(c, refs), refs)
                continue
            if c.tag == "figure":
                refs = []
                for g in self._all(c):  # 그림 안의 각주 정의 — 설명 글에 섞이지 않게 먼저 거둔다
                    if is_footnote(g):
                        self.footnote(g)
                # 그림 전체를 한 줄로 — 이미지 자리표시 + figcaption·h5·h6·<p>·<div> 어디에 둔 설명이든
                self.text(re.sub(r"\s*\n\s*", " ", self.inline(c, refs)), refs)
                continue
            if c.tag == "pre":
                self.text("```\n" + self.inline_plain(c).strip("\n") + "\n```")
                continue
            if c.tag in ("ul", "ol"):
                for i, li in enumerate((x for x in c.elements() if x.tag == "li"), 1):
                    self._list_item(li, ("- " if c.tag == "ul" else f"{i}. "), depth, in_box)
                continue
            if c.tag in ("blockquote", "dd") and any(x.tag in ("table", "ul", "ol", "pre", "figure") for x in self._all(c)):
                # 안에 표·목록·코드·그림이 든 인용문 — 글 조각은 묶고 블록만 따로 (칸이 붙지 않게).
                # 상자 안처럼 다룬다: 안의 제목은 절이 아니다
                self._mixed(c, "", "", depth, True, LI_BLOCKS | BLOCKS)
                continue
            if c.tag in BLOCKS:
                refs = []
                self.text(self.inline(c, refs), refs)
                continue
            if c.tag in ("div", "body", "html", "header", "footer", "main", "article", "nav", "span", "dl"):
                self._walk(c, depth, in_box)
                continue
            refs = []  # 인라인 꼴이 블록 밖에 바로 놓인 경우
            self.text(self.inline(c, refs), refs)

    def _list_item(self, li, bullet, depth, in_box):
        """목록 항목 — 글 조각과 안의 표·그림·코드·하위 목록을 원래 순서대로. 첫 조각에 글머리."""
        if self._mixed(li, bullet, "  ", depth, in_box):
            self.text(bullet.rstrip())

    def _mixed(self, node, first_prefix, next_prefix, depth, in_box, blocks=LI_BLOCKS):
        """이어진 글·인라인은 한 조각으로 묶고, 블록(LI_BLOCKS·각주)에서만 끊는다. 글이 하나도 없었으면 True."""
        run, first = [], [True]

        def flush():
            holder = Node("#li")
            holder.children = run[:]
            run.clear()
            refs = []
            t = self.inline(holder, refs)
            if t:
                self.text((first_prefix if first[0] else next_prefix) + t, refs)
                first[0] = False

        for x in node.children:
            if isinstance(x, Node) and (x.tag in blocks or is_footnotes_block(x) or is_footnote(x)):
                flush()
                holder = Node("#li")
                holder.children = [x]
                self._walk(holder, depth, in_box)
            else:
                run.append(x)
        flush()
        return first[0]

    def _walk_section(self, sec, heading, depth, in_box):
        heading.parent.children = [y for y in heading.parent.children if y is not heading]  # 제목은 절 표시로 이미 냈다
        holder = Node("#sec")
        holder.children = sec.children
        self._walk(holder, depth, in_box)

    def sec_entry(self, level, h):
        """("sec", 급, 표시용 제목(각주 링크 뺌), 제목 줄 글(각주 자리표시 포함), [각주 열쇠…])."""
        refs = []
        shown = self.inline(h, refs)
        return ("sec", level, self.inline_plain_title(h), shown, refs)

    def inline_plain_title(self, h):
        return squash(re.sub(r"\s+", " ", re.sub(r"\x00[^\x00]*\x00", "", self.inline(h, []))))  # 제목 속 각주 링크는 뺀다

    @staticmethod
    def _all(n):
        out, stack = [], list(reversed(n.elements()))
        while stack:
            x = stack.pop()
            out.append(x)
            stack += list(reversed(x.elements()))
        return out


class Section:
    __slots__ = ("doc", "index", "level", "path")

    def __init__(self, doc, index, level, path):
        self.doc, self.index, self.level, self.path = doc, index, level, path


class Book:
    def __init__(self, docs, extra=()):
        self.docs = docs
        self.notes, self.ref_labels, self.note_refs = {}, {}, {}
        for d in list(docs) + list(extra):
            self.notes.update(d.notes)
            self.note_refs.update(d.note_refs)
            for k, v in d.ref_labels.items():
                self.ref_labels.setdefault(k, v)
        self.sections = []
        for d in docs:
            stack = []
            for i, e in enumerate(d.entries):
                if e[0] == "sec":
                    while stack and stack[-1][0] >= e[1]:
                        stack.pop()
                    stack.append((e[1], e[2]))
                    self.sections.append(Section(d, i, e[1], tuple(t for _, t in stack)))

    def find(self, query):
        """제목 일부. `Chapter 2 > Summary` 처럼 > (또는 ›) 로 윗 제목을 앞에 붙여 좁힐 수 있다."""
        parts = [p.casefold().strip() for p in re.split(r"[>›]", query) if p.strip()]
        if not parts:
            return []
        *up, q = parts

        def ancestors_ok(path):
            i = 0
            for t in path[:-1]:
                if i < len(up) and up[i] in t.casefold():
                    i += 1
            return i == len(up)

        hits = [s for s in self.sections if q in s.path[-1].casefold() and ancestors_ok(s.path)]
        exact = [s for s in hits if s.path[-1].casefold().strip() == q]
        return exact or hits

    def span(self, sec):
        """그 절의 항목 — 같은 급 이상의 다음 제목 직전까지, 장(파일) 밖으로 넘지 않는다."""
        es = sec.doc.entries
        end = len(es)
        for j in range(sec.index + 1, len(es)):
            if es[j][0] == "sec" and es[j][1] <= sec.level:
                end = j
                break
        return es[sec.index:end]


def read_epub(path):
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        cont = ElementTree.fromstring(z.read("META-INF/container.xml"))
        rootfile = next(e for e in cont.iter() if e.tag.endswith("rootfile")).get("full-path")
        opf = ElementTree.fromstring(z.read(rootfile))
        base = posixpath.dirname(rootfile)
        manifest = {}
        for e in opf.iter():
            if e.tag.endswith("}item") or e.tag == "item":
                manifest[e.get("id")] = (e.get("href"), e.get("media-type", ""))
        docs, spine = [], set()
        for e in opf.iter():
            if e.tag.endswith("}itemref") or e.tag == "itemref":
                href, mt = manifest.get(e.get("idref"), (None, ""))
                if not href or "html" not in mt:
                    continue
                name = posixpath.normpath(posixpath.join(base, unquote(href)))
                if name not in names:
                    continue
                docs.append(Doc(name, z.read(name).decode("utf-8", errors="replace")))
                spine.add(name)
        extra = []  # spine 밖 html(미주 파일 등) — 본문으로는 내지 않고 각주만 거둔다
        for href, mt in manifest.values():
            name = posixpath.normpath(posixpath.join(base, unquote(href or "")))
            if href and "html" in mt and name in names and name not in spine:
                extra.append(Doc(name, z.read(name).decode("utf-8", errors="replace")))
    return docs, extra


def load(path):
    docs, extra = read_epub(path)
    return Book(docs, extra)


def marker(path):
    return "<!-- § " + " › ".join(path) + " -->"


class NoteIds:
    """각주 열쇠 (파일, id) → 출력 식별자. 본문 링크 글자를 쓰되, 한 결과 파일 안에서 겹치면
    장 파일 이름을 붙인다 (장마다 1부터 다시 세는 책). 참조와 정의가 같은 식별자를 쓴다."""

    def __init__(self, book):
        self.book, self.ids, self.used, self.emitted = book, {}, set(), set()

    def get(self, key):
        if key not in self.ids:
            base = (self.book.ref_labels.get(key) or (self.book.notes.get(key) or ("", ""))[0] or key[1])
            base = re.sub(r"[\s\[\]^]+", "-", base).strip("-") or key[1]
            cand = base
            if cand in self.used:
                stem = posixpath.splitext(posixpath.basename(key[0]))[0]
                cand = f"{stem}-{base}"
                n = 2
                while cand in self.used:
                    cand, n = f"{stem}-{base}-{n}", n + 1
            self.ids[key] = cand
            self.used.add(cand)
        return self.ids[key]

    def fill(self, text):
        def sub(m):
            path, _, frag = m.group(1).partition("#")
            return f"[^{self.get((path, frag))}]"
        return re.sub(r"\x00([^\x00]*)\x00", sub, text)


def note_line(nid, text):
    """여러 문단 각주는 이어지는 줄을 들여 써 정의 안에 둔다 (Markdown 각주 규칙)."""
    lines = [ln for ln in text.split("\n") if ln.strip()]
    return f"[^{nid}]: " + "\n    ".join(lines)


def render_entries(book, entries, path_of, all_notes_doc=None, ids=None):
    out, refs = [], []
    for k, e in enumerate(entries):
        if e[0] == "sec":
            p = path_of(k)
            out += [marker(p), "", "#" * min(len(p), 6) + " " + ids.fill(e[3]), ""]
            refs += [r for r in e[4] if r not in refs]
        else:
            out += [ids.fill(e[1]), ""]
            refs += [r for r in e[2] if r not in refs]
    queue = refs[:]
    if all_notes_doc:  # 그 장 전부 + 구간에서 부른 다른 파일(미주 파일 등)의 각주
        queue = [key for key in book.notes if key[0] == all_notes_doc.name] + queue
    keys, missing, seen = [], [], set()
    while queue:  # 각주 안에서 부른 각주도 따라간다 (순환은 seen 이 끊는다)
        k = queue.pop(0)
        if k in seen:
            continue
        seen.add(k)
        if k not in book.notes:
            missing.append(k)
            continue
        keys.append(k)
        queue += book.note_refs.get(k, [])
    keys = [k for k in keys if k not in ids.emitted]
    ids.emitted.update(keys)  # 여러 --section 이어도 정의는 결과 파일에 한 번만
    if keys:
        out += ["<!-- 각주 -->", ""] + [note_line(ids.get(k), ids.fill(book.notes[k][1])) for k in keys] + [""]
    return out, missing


def render(book, source, queries=(), all_notes=False):
    """(md 글, 경고 목록). queries 가 맞지 않으면 ValueError(후보 설명)."""
    head = f"<!-- lnb pages: {os.path.basename(source)} · 절 표시 = 제목 경로 (EPUB) -->"
    out, warn = [head, ""], []
    ids = NoteIds(book)
    secs_by_doc = {}
    for s in book.sections:
        secs_by_doc.setdefault(id(s.doc), {})[s.index] = s
    if not queries:
        for d in book.docs:
            if not d.entries:
                continue
            by = secs_by_doc.get(id(d), {})
            path_of = (lambda k, by=by: by[k].path)
            body, missing = render_entries(book, d.entries, path_of, d if all_notes else None, ids)
            out += body
            warn += missing
        return "\n".join(out).rstrip() + "\n", warn
    chosen = []
    for q in queries:
        hits = book.find(q)
        if not hits:
            raise ValueError(f"맞는 제목이 없다: {q!r} — 제목 일부를 다시 (대소문자 무시)")
        if len(hits) > 1:
            cand = "\n".join("  " + " › ".join(s.path) for s in hits[:30])
            raise ValueError(f"제목이 여럿 맞는다: {q!r} — 더 길게, 또는 윗 제목을 붙여 (예: \"Chapter 2 > Summary\")\n{cand}")
        chosen.append(hits[0])
    for s in chosen:
        by = secs_by_doc[id(s.doc)]
        entries = book.span(s)
        path_of = (lambda k, s=s, by=by: by[s.index + k].path)
        body, missing = render_entries(book, entries, path_of, s.doc if all_notes else None, ids)
        out += body
        warn += missing
    return "\n".join(out).rstrip() + "\n", warn


def main_epub(a):
    try:
        book = load(a.source)
    except (zipfile.BadZipFile, KeyError, StopIteration, ElementTree.ParseError) as e:
        sys.exit(f"EPUB 을 읽지 못했다: {a.source} ({type(e).__name__}: {e})")
    if not book.sections:
        print("경고: 절 제목을 하나도 찾지 못했다 — 제목 없는 글만 나간다", file=sys.stderr)
    try:
        text, missing = render(book, a.source, a.section or (), a.all_notes)
    except ValueError as e:
        sys.exit(str(e))
    for k in missing[:10]:
        print(f"경고: 각주 링크의 대상이 없다: {k[0]}#{k[1]}", file=sys.stderr)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"완료: {a.out} — {len(text):,}자" + (f" · 절 {len(a.section)}" if a.section else f" · 장 {len(book.docs)}"))
    return 0

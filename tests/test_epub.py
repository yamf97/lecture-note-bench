"""lnb pages — EPUB 입력 (slmkit HANDOFF epub-pages D1–D4). 지어낸 문장만 쓴다.

    python3 -m unittest discover -s tests
"""
import io
import os
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from lnb import epub, pages  # noqa: E402

CH1 = """<html xmlns="http://www.w3.org/1999/xhtml"><body>
<section data-type="chapter"><div class="chapter"><h1><span class="label">Chapter 1. </span>Foxes</h1>
<p>Intro text.<a data-type="noteref" href="ch01.html#n1" id="n1-marker">1</a></p>
<section data-type="sect1"><h1>Sampling</h1>
<p>Sampling para.<a data-type="noteref" href="ch01.html#n2" id="n2-marker">2</a></p>
<aside data-type="sidebar"><div class="sidebar"><h1>Box Title</h1><p>Box para.</p></div></aside>
<section data-type="sect2"><h2>Temperature</h2><p>Temp para.</p></section>
</section>
<section data-type="sect1"><h1>Sampling Strategies</h1>
<p>Strategy para.<a data-type="noteref" href="ch01.html#n3" id="n3-marker">3</a></p>
<table><caption><span class="label">Table 1-1. </span>Small table.</caption>
<thead><tr><th>Name</th><th>Size</th></tr></thead>
<tbody><tr><td>alpha<a data-type="noteref" href="ch01.html#ta" id="ta-marker">a</a></td><td>1</td></tr><tr><td>beta</td><td>2</td></tr>
<tr class="footnotes"><td colspan="2"><p data-type="footnote" id="ta"><sup><a href="ch01.html#ta-marker">a</a></sup> Cell note.</p></td></tr></tbody></table>
<figure><div class="figure"><img alt="x" src="assets/f1.png"/>
<h6><span class="label">Figure 1-1. </span>A fox figure.</h6></div></figure>
<ul><li>first item</li><li>second item</li>
<li><p>list table:</p><table><tbody><tr><td>gamma<a data-type="noteref" href="ch01.html#tb" id="tb-marker">b</a></td></tr></tbody>
<tbody><tr class="footnotes"><td><p data-type="footnote" id="tb"><sup><a href="ch01.html#tb-marker">b</a></sup> List note.</p></td></tr></tbody></table><p>after table.</p></li></ul>
</section>
<div data-type="footnotes">
<p data-type="footnote" id="n1"><sup><a href="ch01.html#n1-marker">1</a></sup> Note one.</p>
<p data-type="footnote" id="n2"><sup><a href="ch01.html#n2-marker">2</a></sup> Note two.</p>
<p data-type="footnote" id="n3"><sup><a href="ch01.html#n3-marker">3</a></sup> Note three.</p>
</div></div></section></body></html>"""

CH2 = """<html xmlns="http://www.w3.org/1999/xhtml"><body>
<h1>Plain Chapter</h1><p>Plain intro.</p>
<h2>Part A</h2><p>A para.</p>
<h3>Part A sub</h3><p>A sub para.</p>
<aside data-type="sidebar"><section><h2>Boxed Section</h2><p>Boxed para.</p></section></aside>
<blockquote><p>First.</p><p>Second.</p></blockquote>
<h2>Part B<a epub:type="noteref" href="ch02.html#hq">4</a></h2><p>B para.<a epub:type="noteref" href="ch02.html#q1">1</a> Aside ref.<a epub:type="noteref" href="ch02.html#fnx">2</a> Far ref.<a epub:type="noteref" href="../notes.xhtml#far1">3</a></p>
<aside epub:type="footnote" id="q1"><p><sup>1</sup> Restart note.</p></aside>
<aside epub:type="footnote" id="fnx"><p>Unlabeled note.</p></aside>
<aside epub:type="footnote" id="hq"><p>Heading note.</p><p>More.</p></aside>
</body></html>"""

NOTES = """<html><body><aside epub:type="endnote" id="far1"><p>3. Far note.</p></aside></body></html>"""

OPF = """<?xml version="1.0"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0">
<manifest><item id="c1" href="ch01.html" media-type="application/xhtml+xml"/>
<item id="c2" href="text/ch02.html" media-type="application/xhtml+xml"/>
<item id="nt" href="notes.xhtml" media-type="application/xhtml+xml"/></manifest>
<spine><itemref idref="c1"/><itemref idref="c2"/></spine></package>"""

CONTAINER = """<?xml version="1.0"?><container xmlns="urn:oasis:names:tc:opendocument:xmlns:container" version="1.0">
<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>"""


def make_epub(folder):
    path = os.path.join(folder, "book.epub")
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("mimetype", "application/epub+zip")
        z.writestr("META-INF/container.xml", CONTAINER)
        z.writestr("OEBPS/content.opf", OPF)
        z.writestr("OEBPS/ch01.html", CH1)
        z.writestr("OEBPS/text/ch02.html", CH2)
        z.writestr("OEBPS/notes.xhtml", NOTES)
    return path


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            code = pages.main(argv)
        except SystemExit as e:
            code = e.code
    msg = out.getvalue() + err.getvalue()
    if isinstance(code, str):  # sys.exit("말") — 셸에서는 stderr 로 나가고 종료 코드 1
        msg, code = msg + code, 1
    return code, msg


class Epub(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.book = make_epub(self.d.name)
        self.out = os.path.join(self.d.name, "out.md")

    def tearDown(self):
        self.d.cleanup()

    def pages(self, *args):
        code, msg = run([self.book, "-o", self.out, "--force", *args])
        text = ""
        if code == 0:
            with open(self.out, encoding="utf-8") as f:
                text = f.read()
        return code, msg, text

    def test_whole_book_has_section_markers_in_spine_order(self):
        code, _, t = self.pages()
        self.assertEqual(code, 0)
        self.assertIn("<!-- § Chapter 1. Foxes › Sampling -->", t)
        self.assertIn("<!-- § Chapter 1. Foxes › Sampling › Temperature -->", t)
        self.assertLess(t.index("Foxes"), t.index("Plain Chapter"))

    def test_sidebar_heading_is_not_a_section(self):
        _, _, t = self.pages()
        self.assertNotIn("§ Chapter 1. Foxes › Sampling › Box Title", t)
        self.assertIn("Box Title", t)
        self.assertIn("Box para.", t)

    def test_section_exact_title_wins_and_stops_at_next_sibling(self):
        code, _, t = self.pages("--section", "sampling")
        self.assertEqual(code, 0)
        self.assertIn("Sampling para.", t)
        self.assertIn("Temp para.", t)  # 아래 급은 포함
        self.assertNotIn("Strategy para.", t)
        self.assertNotIn("Intro text.", t)

    def test_section_substring_unique(self):
        code, _, t = self.pages("--section", "strateg")
        self.assertEqual(code, 0)
        self.assertIn("Strategy para.", t)
        self.assertNotIn("Sampling para.", t)

    def test_section_ambiguous_stops_with_candidates(self):
        code, msg, _ = self.pages("--section", "part")  # Part A · Part A sub · Part B, 정확히 같은 제목 없음
        self.assertNotEqual(code, 0)
        self.assertIn("Part A sub", msg)
        self.assertIn("Part B", msg)

    def test_section_none_stops(self):
        code, msg, _ = self.pages("--section", "no such title")
        self.assertNotEqual(code, 0)
        self.assertIn("맞는 제목이 없다", msg)

    def test_footnotes_only_referenced_by_default(self):
        _, _, t = self.pages("--section", "sampling")
        self.assertIn("[^2]", t)
        self.assertIn("[^2]: Note two.", t)
        self.assertNotIn("Note one.", t)
        self.assertNotIn("Note three.", t)

    def test_all_notes(self):
        _, _, t = self.pages("--section", "sampling", "--all-notes")
        for n in ("Note one.", "Note two.", "Note three."):
            self.assertIn(n, t)

    def test_footnote_block_not_repeated_as_body(self):
        _, _, t = self.pages()
        self.assertEqual(t.count("Note two."), 1)

    def test_table_rows_and_caption(self):
        _, _, t = self.pages("--section", "strateg")
        self.assertIn("Table 1-1. Small table.", t)
        self.assertIn("| Name | Size |", t)
        self.assertIn("| beta | 2 |", t)

    def test_figure_placeholder_and_caption(self):
        _, _, t = self.pages("--section", "strateg")
        self.assertIn("[그림 assets/f1.png] Figure 1-1. A fox figure.", t)
        self.assertIn("- second item", t)

    def test_fallback_heading_levels_without_sections(self):
        code, _, t = self.pages("--section", "part a")  # 'Part A sub' 도 맞지만 정확히 같은 제목이 이긴다
        self.assertEqual(code, 0)
        self.assertIn("A sub para.", t)
        self.assertNotIn("B para.", t)
        self.assertIn("<!-- § Plain Chapter › Part A › Part A sub -->", t)

    def test_parent_title_narrows(self):
        code, _, t = self.pages("--section", "plain > part a sub")
        self.assertEqual(code, 0)
        self.assertIn("A sub para.", t)
        code, msg, _ = self.pages("--section", "foxes > part a")
        self.assertNotEqual(code, 0)
        self.assertIn("맞는 제목이 없다", msg)

    def test_table_cell_footnote_collected_not_inlined(self):
        _, _, t = self.pages("--section", "strateg")
        self.assertIn("[^a]: Cell note.", t)
        self.assertEqual(t.count("Cell note."), 1)

    def test_table_inside_list_item(self):
        _, _, t = self.pages("--section", "strateg")
        self.assertIn("- list table:", t)
        self.assertIn("| gamma[^b] |", t)
        self.assertIn("[^b]: List note.", t)
        self.assertLess(t.index("| gamma"), t.index("after table."))  # 목록 안 순서 그대로 (5차)

    def test_chapter_title_inside_wrapper_div(self):
        _, _, t = self.pages()
        self.assertIn("<!-- § Chapter 1. Foxes -->", t)
        self.assertEqual(t.count("\n# Chapter 1. Foxes\n"), 1)  # 제목 줄은 한 번, 본문으로 또 나가지 않는다
        self.assertNotIn("**Chapter 1. Foxes**", t)

    def test_notes_file_outside_spine(self):  # F1 (Codex 2026-12-17)
        code, msg, t = self.pages("--section", "part b")
        self.assertEqual(code, 0)
        self.assertIn("Far note.", t)
        self.assertNotIn("대상이 없다", msg)

    def test_ref_and_definition_share_id(self):  # F2
        _, _, t = self.pages("--section", "part b")
        import re
        refs = set(re.findall(r"\[\^([^\]]+)\](?!:)", t))
        defs = set(re.findall(r"^\[\^([^\]]+)\]:", t, re.M))
        self.assertEqual(refs, defs)
        self.assertIn("Unlabeled note.", t)

    def test_whole_book_footnote_ids_unique(self):  # F2 — 장마다 1부터
        _, _, t = self.pages()
        import re
        defs = re.findall(r"^\[\^([^\]]+)\]:", t, re.M)
        self.assertEqual(len(defs), len(set(defs)))
        refs = set(re.findall(r"\[\^([^\]]+)\](?!:)", t))
        self.assertEqual(refs, set(defs))

    def test_noteref_in_heading_not_in_marker(self):
        _, _, t = self.pages("--section", "part b")
        self.assertIn("<!-- § Plain Chapter › Part B -->", t)
        self.assertNotIn("\x00", t)

    def test_all_notes_keeps_referenced_outside_file(self):  # F1 (2차)
        _, _, t = self.pages("--section", "part b", "--all-notes")
        self.assertIn("Far note.", t)
        self.assertIn("Restart note.", t)

    def test_heading_only_noteref_kept(self):  # F2 (2차)
        _, _, t = self.pages("--section", "part b")
        self.assertIn("Heading note.", t)
        self.assertRegex(t, r"\n## Part B\[\^[^\]]+\]\n")

    def test_multiple_sections_define_once(self):  # F3 (2차)
        import re
        for extra in ((), ("--all-notes",)):
            code, _, t = self.pages("--section", "sampling", "--section", "temperature", "--section", "strateg", *extra)
            self.assertEqual(code, 0)
            defs = re.findall(r"^\[\^([^\]]+)\]:", t, re.M)
            self.assertEqual(len(defs), len(set(defs)), extra)

    def test_section_inside_box_keeps_heading_mode(self):  # F1 (3차)
        code, _, t = self.pages("--section", "part b")
        self.assertEqual(code, 0)
        self.assertIn("<!-- § Plain Chapter › Part B -->", t)

    def test_paragraph_breaks_in_quote_and_note(self):  # F2 (3차)
        _, _, t = self.pages("--section", "part a")
        self.assertNotIn("First.Second.", t)
        self.assertRegex(t, r"First\.\n+Second\.")
        _, _, t = self.pages("--section", "part b")
        self.assertNotIn("Heading note.More.", t)
        self.assertRegex(t, r"\]: Heading note\.\n    More\.")  # 이어지는 문단은 정의 안 (4차)

    def test_header_line_names_source(self):
        _, _, t = self.pages("--section", "strateg")
        self.assertTrue(t.startswith("<!-- lnb pages: book.epub"))

    def test_sections_listed(self):
        titles = [s.path[-1] for s in epub.load(self.book).sections]
        self.assertIn("Temperature", titles)
        self.assertNotIn("Box Title", titles)


if __name__ == "__main__":
    unittest.main()


class Round6(unittest.TestCase):
    """6차 검토 — F1 절 밖 장 제목 · F2 각주 첫 조각 손실."""

    def test_loose_chapter_heading_before_sections_is_kept_as_parent(self):  # F1
        d = epub.Doc("x.html", "<body><h1>Mixed Chapter</h1><p>m.</p>"
                               "<section><h2>Inner</h2><p>i.</p></section>"
                               "<section><h2>Other</h2><p>o.</p></section></body>")
        paths = [s.path for s in epub.Book([d]).sections]
        self.assertEqual(paths, [("Mixed Chapter",), ("Mixed Chapter", "Inner"), ("Mixed Chapter", "Other")])

    def test_wrapped_loose_heading_also_parent(self):  # F1 — <header><h1> 로 감싼 꼴
        d = epub.Doc("x.html", "<body><header><h1>Wrapped</h1></header>"
                               "<section><h2>Inner</h2><p>i.</p></section></body>")
        paths = [s.path for s in epub.Book([d]).sections]
        self.assertEqual(paths, [("Wrapped",), ("Wrapped", "Inner")])

    def test_footnote_leading_span_or_link_is_body_not_label(self):  # F2
        d = epub.Doc("x.html", '<body><section><h1>S</h1><p>t.</p></section>'
                               '<p data-type="footnote" id="z1"><span>Lead words</span> rest one.</p>'
                               '<p data-type="footnote" id="z2"><a href="http://ex.org">Site name</a> rest two.</p>'
                               '<p data-type="footnote" id="z3"><sup><a href="x.html#z3-marker">3</a></sup> rest three.</p>'
                               '</body>')
        self.assertIn("Lead words", d.notes[("x.html", "z1")][1])
        self.assertIn("Site name", d.notes[("x.html", "z2")][1])
        self.assertEqual(d.notes[("x.html", "z3")], ("3", "rest three."))


class Round7(unittest.TestCase):
    """7차 검토 — F1 짧은 영단어를 각주 번호로 오인 · F2 각주 안에서 부른 각주 누락."""

    def test_short_word_at_footnote_start_is_body(self):  # F1
        d = epub.Doc("x.html", '<body><p data-type="footnote" id="w1"><span>The</span> rest.</p>'
                               '<p data-type="footnote" id="w2"><a href="http://ex.org">See</a> rest.</p></body>')
        self.assertIn("The", d.notes[("x.html", "w1")][1])
        self.assertIn("See", d.notes[("x.html", "w2")][1])

    def test_one_letter_word_kept_but_sup_letter_is_label(self):  # 8차 F1
        d = epub.Doc("x.html", '<body><p data-type="footnote" id="w3"><span>A</span> useful example.</p>'
                               '<p data-type="footnote" id="w4"><a href="http://ex.org">I</a> said.</p>'
                               '<p data-type="footnote" id="w5"><sup><a href="x.html#w5-marker">b</a></sup> Letter note.</p></body>')
        self.assertIn("A useful", d.notes[("x.html", "w3")][1])
        self.assertIn("I said", d.notes[("x.html", "w4")][1])
        self.assertEqual(d.notes[("x.html", "w5")], ("b", "Letter note."))

    def test_nested_and_cyclic_footnote_refs_emitted(self):  # F2
        d = epub.Doc("x.html", '<body><h1>S</h1><p>t.<a data-type="noteref" href="#n1">1</a></p>'
                               '<p data-type="footnote" id="n1"><sup>1</sup> one <a data-type="noteref" href="#n2">2</a></p>'
                               '<p data-type="footnote" id="n2"><sup>2</sup> two <a data-type="noteref" href="#n1">1</a>'
                               '<a data-type="noteref" href="#gone">9</a></p></body>')
        text, warn = epub.render(epub.Book([d]), "b.epub")
        self.assertIn("[^1]: one [^2]", text)
        self.assertIn("[^2]: two [^1]", text)
        self.assertEqual(text.count("[^1]:"), 1)
        self.assertEqual(warn, [("x.html", "gone")])


class Round9(unittest.TestCase):
    """9차 검토 — F1 조각(#) 있는 외부 링크 · F2 인용문 안의 각주 정의."""

    def test_external_link_with_fragment_is_body(self):  # F1
        d = epub.Doc("x.html", '<body><p data-type="footnote" id="e1"><a href="https://ex.org/#topic">A</a> useful.</p></body>')
        self.assertIn("A useful", d.notes[("x.html", "e1")][1])

    def test_footnote_inside_blockquote_collected(self):  # F2
        d = epub.Doc("x.html", '<body><h1>S</h1><blockquote><p>Quoted.<a epub:type="noteref" href="#bq">1</a></p>'
                               '<aside epub:type="footnote" id="bq"><p>Quote note.</p></aside></blockquote></body>')
        text, warn = epub.render(epub.Book([d]), "b.epub")
        self.assertEqual(warn, [])
        self.assertIn("[^1]: Quote note.", text)
        self.assertEqual(text.count("Quote note."), 1)


class Round10(unittest.TestCase):
    """10차 검토 — 그림 안의 각주 정의."""

    def test_footnote_inside_figure_collected(self):
        d = epub.Doc("x.html", '<body><h1>S</h1><figure><img src="f.png"/>'
                               '<figcaption>Cap.<a epub:type="noteref" href="#f1">1</a></figcaption>'
                               '<aside epub:type="footnote" id="f1"><p>Figure note.</p></aside></figure></body>')
        text, warn = epub.render(epub.Book([d]), "b.epub")
        self.assertEqual(warn, [])
        self.assertIn("[^1]: Figure note.", text)
        self.assertEqual(text.count("Figure note."), 1)


class PostCommit61630c2(unittest.TestCase):
    """커밋 뒤 검토 61630c2 — figure 안 <p> 설명 · 인용문 안 표."""

    def test_figure_paragraph_description_kept(self):
        d = epub.Doc("x.html", '<body><figure><img src="x.png"/><p>Figure 1. Essential caption.'
                               '<a epub:type="noteref" href="#fp">1</a></p></figure>'
                               '<aside epub:type="footnote" id="fp"><p>Fig note.</p></aside></body>')
        self.assertEqual(d.entries[0][1], "[그림 x.png] Figure 1. Essential caption.\x00x.html#fp\x00")
        self.assertEqual(d.entries[0][2], [("x.html", "fp")])

    def test_table_inside_blockquote_keeps_cells(self):
        d = epub.Doc("x.html", '<body><blockquote><p>Lead.</p><table><tr><td>Alpha</td><td>Beta</td></tr></table>'
                               '</blockquote></body>')
        texts = [e[1] for e in d.entries if e[0] == "text"]
        self.assertIn("Lead.", texts)
        self.assertIn("| Alpha | Beta |", texts)


class PostCommitFb4741c(unittest.TestCase):
    """커밋 뒤 검토 fb4741c — 인용문 안 제목이 절이 됨 · 섞인 글이 문단으로 쪼개짐."""

    def test_quoted_heading_with_table_is_not_a_section(self):
        d = epub.Doc("x.html", '<body><h1>Real</h1><blockquote><h2>Quoted</h2>'
                               '<table><tr><td>A</td><td>B</td></tr></table></blockquote><p>After.</p></body>')  # 제목 기준 책
        self.assertEqual([s.path for s in epub.Book([d]).sections], [("Real",)])
        self.assertIn(("text", "**Quoted**", []), d.entries)

    def test_inline_run_before_table_stays_one_paragraph(self):
        d = epub.Doc("x.html", '<body><blockquote>Use <em>not</em> this.<table><tr><td>A</td><td>B</td></tr></table>'
                               '</blockquote></body>')
        texts = [e[1] for e in d.entries if e[0] == "text"]
        self.assertEqual(texts, ["Use not this.", "| A | B |"])

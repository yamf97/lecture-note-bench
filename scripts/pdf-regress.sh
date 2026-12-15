#!/usr/bin/env bash
# lnb pdf 회귀 검사: 노트 옆에 커밋된 PDF(기준)와 지금 코드로 다시 만든 PDF를 쪽 이미지로 비교한다.
#
#   scripts/pdf-regress.sh <노트 폴더> [book.json]
#
# 폴더 안의 X.md 중 옆에 X.pdf 가 있는 것만 본다. 이름이 *-exercises.md 이면 --workbook.
# 쪽 수 → 글자(pdftotext) → 쪽 이미지(40dpi) 해시 순으로 비교하고, 기준 PDF는 건드리지 않는다.
# Chrome·pandoc·poppler 가 필요하고 느려서(파일당 수십 초) 커밋 전 hook 에는 넣지 않는다.
# 종료 코드: 0 전부 같음 · 1 다른 것이 있음 · 2 사용법 오류
set -uo pipefail

dir="${1:-}"
[ -d "$dir" ] || { echo "사용: $0 <노트 폴더> [book.json]" >&2; exit 2; }
book=(); [ -n "${2:-}" ] && book=(--book "$2")
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d "${TMPDIR:-/tmp}/lnb-pdf-regress-XXXXXX")"
trap 'rm -rf "$T"' EXIT

for tool in python3 pdfinfo pdftotext pdftoppm shasum; do
  command -v "$tool" > /dev/null || { echo "없는 프로그램: $tool (lnb doctor)" >&2; exit 2; }
done

# 비교 도구가 실패하면 빈 출력끼리 「같음」이 되지 않게, 결과를 파일로 받고 종료 상태와 내용을 확인한다
pages() { local n; n="$(pdfinfo "$1" | awk '/^Pages/{print $2}')" && [ -n "$n" ] && echo "$n"; }
text()  { pdftotext -layout "$1" "$2" && [ -s "$2" ]; }
imgs()  { rm -rf "$2"; mkdir -p "$2" && pdftoppm -r 40 -png "$1" "$2/p" || return 1
          (cd "$2" && ls ./*.png > /dev/null 2>&1 && shasum ./*.png) > "$3" && [ -s "$3" ]; }

fail=0; n=0
for md in "$dir"/*.md; do
  ref="${md%.md}.pdf"; [ -f "$ref" ] || continue
  name="$(basename "${md%.md}")"; n=$((n + 1))
  wb=(); case "$name" in *-exercises) wb=(--workbook) ;; esac
  out="$T/$name.pdf"
  if ! python3 "$ROOT/tools/pdf.py" ${wb[@]+"${wb[@]}"} ${book[@]+"${book[@]}"} --out "$out" "$md" > "$T/$name.log" 2>&1; then
    echo "  FAIL  $name — 만들기 실패 (log: $(tail -1 "$T/$name.log"))"; fail=1; continue
  fi
  if ! a="$(pages "$ref")" || ! b="$(pages "$out")"; then echo "  FAIL  $name — 쪽 수를 못 읽음"; fail=1; continue; fi
  if [ "$a" != "$b" ]; then echo "  FAIL  $name — 쪽 수 ${a} → ${b}"; fail=1; continue; fi
  if ! text "$ref" "$T/a.txt" || ! text "$out" "$T/b.txt"; then echo "  FAIL  $name — 글자를 못 뽑음"; fail=1; continue; fi
  if ! diff -q "$T/a.txt" "$T/b.txt" > /dev/null; then
    echo "  FAIL  $name — 글자가 다르다 (${a}쪽)"; diff "$T/a.txt" "$T/b.txt" | head -6
    fail=1; continue
  fi
  if ! imgs "$ref" "$T/a" "$T/a.sha" || ! imgs "$out" "$T/b" "$T/b.sha"; then
    echo "  FAIL  $name — 쪽 이미지를 못 만듦"; fail=1; continue
  fi
  if ! diff -q "$T/a.sha" "$T/b.sha" > /dev/null; then
    echo "  FAIL  $name — 쪽 이미지가 다르다 (${a}쪽, 글자는 같음)"; fail=1; continue
  fi
  echo "  ok    $name (${a}쪽)"
done
[ "$n" -gt 0 ] || { echo "비교할 md+pdf 쌍이 없다: $dir" >&2; exit 2; }
exit "$fail"

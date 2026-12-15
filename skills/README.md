# 스킬 — Claude Code가 lnb로 노트를 만드는 절차

[English](#english)

이 폴더의 스킬 셋은 Claude Code가 `lnb` 명령을 순서대로 부르며 노트를 만들고 검토하게 하는 안내서입니다. 노트는 한국어로 씁니다.

| 스킬 | 이렇게 말하면 | 만드는 것 |
|---|---|---|
| [`lecture-note`](#lecture-note--강의-영상-노트) | 「이 강의 노트 만들어 줘」, 「영상 주소 줄게 노트로」 | 강의 영상 한 편의 노트 — 자막 인용, 판서 옮김, 검사 결과 |
| [`book-note`](#book-note--교재-노트) | 「이 책 3장 2절 노트 써 줘」, 「이 장 연습문제 학습지로」 | 교재 절마다 해설형 노트, 연습문제 학습지, 인쇄용 PDF |
| [`ask-other-models`](#ask-other-models--다른-모델에게-묻기) | 「다른 모델한테도 물어봐」, 「이 노트 다른 모델 검토 받자」 | 다른 회사 모델 둘의 답을 원문 그대로, 노트 검토 판정 |

**책과 강의를 함께 쓸 때** — 두 스킬을 같이 켤 필요는 없습니다. 노트의 뼈대로 하나를 고르면 그 스킬이 다른 쪽 절차를 가져다 씁니다.
- 책의 절 순서를 따라가면 `book-note` — 「이 책 3.4절 노트 써 줘, 18.06 9강도 같이」. 강의 받기는 `lecture-note`의 단계를 그대로 쓰고, 강의 말은 `[9강 mm:ss]`로 들어갑니다
- 강의 순서를 따라가면 `lecture-note` — 「18.06 9강 노트 만들어 줘, 교재 3.4절 참고해서」. 교재는 md로 바꿔 인용합니다
- Claude가 말에서 뼈대를 읽어 고릅니다. 애매하면 「book-note로 써 줘」처럼 이름을 부르세요

## 설치

```bash
pipx install git+https://github.com/yamf97/lecture-note-bench                      # 도구 lnb
claude plugin install lecture-note-bench --marketplace yamf97/lecture-note-bench   # 스킬 셋 (Claude Code 2.1.292 이상)
```

- 열려 있는 Claude Code 세션에서는 설치 뒤 `/reload-plugins`
- 업데이트: `pipx upgrade lecture-note-bench` · `claude plugin update lecture-note-bench@lecture-note-bench`
- 처음이면 `lnb doctor` — 빠진 프로그램과 설치 명령을 알려 줍니다
- 플러그인 없이 하나만 쓰려면 링크: `ln -s "$PWD/lecture-note-bench/skills/book-note" ~/.claude/skills/book-note`

---

## `lecture-note` — 강의 영상 노트

강의 주소나 영상 파일을 주면 받기부터 검사까지 잇습니다. 전문: [lecture-note/SKILL.md](lecture-note/SKILL.md)

```
주소 ─ lnb fetch ─┬─ 자막 있음 ───────────────┐
                  └─ 없음 → lnb transcribe ───┼─ lnb text ─ 노트 쓰기 ─ lnb check
  영상 ─ lnb frames (판서·슬라이드 장면) ─────┘
```

1. **시작 전에 확인** — 받아도 되는 자료인가, 노트를 어디에 어떤 규칙으로, 판서가 중요한가(그러면 영상도 받음), 교재·슬라이드가 있나
2. **받기** `lnb fetch` — 자막이 없으면 이 컴퓨터에서 받아쓰기(whisper). 사이트가 막으면 멈추고 알립니다. 우회하지 않습니다
3. **읽기** `lnb text` — 흐름은 30초 문단으로, 인용 시각은 `--cues`로
4. **판서** `lnb frames` — 칠판을 지우기 직전 같은 장면을 뽑아 직접 보고 LaTeX로 옮김. 애매한 글자는 `[원문 미확인]`
5. **노트** — 인용은 글자 그대로 + 시각, 원문 밖 설명은 `[외부 추론]` ([METHOD.md](../METHOD.md))
6. **검사** `lnb check` — 인용·시각·계산. 돌려 보지 않고 「통과」라고 하지 않습니다
7. **보고** — 자동으로 된 것과 **사람이 볼 것**(판서 옮김, 판독 불확실, 전사 오인식)을 나눠 보여 줍니다

자막·영상·장면은 저작물이라 노트와 분리해 두고 공개 저장소에 넣지 않습니다.

---

## `book-note` — 교재 노트

교재 한 권을 절마다 공부용 노트로 만듭니다. 전문: [book-note/SKILL.md](book-note/SKILL.md)

**만드는 것**

| 파일 | 내용 |
|---|---|
| `ch03/3.4-core.md` | 절 노트 — 책 문장을 번역해 인용하고 영어 원문은 접어 둠, 강의가 딸려 있으면 강의 말과 시각, 끝에 「내 말로 설명하기」 |
| `ch01/1.9-exercises.md` | 연습문제 — 문제 번역은 바로 보이고, 영어 원문·1–3단계 힌트·풀이(저자 풀이가 있으면 번역)는 접어 둠. 스스로 푼 뒤 힌트부터 하나씩 펼침 |
| `ch01/1.8-r-python.md` | 코드 노트 — 책의 코드를 학습자가 쓸 언어로 옮겨 보기(책에 코드가 있을 때) |
| `*.pdf` | `lnb pdf`로 만든 인쇄본. 연습문제는 손으로 쓸 줄이 있는 학습지(`--workbook`) |

**책 폴더**

```
books/Strang_2023_ILA/
  README.md      이 책만의 결정, 「## 용어」 표 (원어 | 번역어 | 정한 곳·이유)
  book.json      {"kicker": "… · {chapter}장", "lecture": {"course": "18.06"}}
  ch03/3.4-core.md
  qa/2026-12-15.md   검토 질문·답·판정
```

`kicker`는 PDF 표지 윗줄, `lecture.course`는 `lnb check`가 강의 시각을 대조할 강좌입니다(`check_note.json`의 강좌 키).

**쓰는 규칙 (요점)**
- 책의 예제는 **모두 펼친다** — 무엇을 묻나 → 계산 단계 → 결론 → 왜. 줄일 때는 사유를 적는다
- 그 절까지 책에 나온 도구로만 설명하고 푼다
- 쉽게 풀어 써도 정의의 조건(「원점을 지나는」 등)은 빼지 않는다
- 용어는 책 README의 용어 표를 따르고, 새로 정한 용어는 표에 더한다
- 책·강의에 없는 설명은 `[외부 추론]`(PDF에서 †), 강의 말에는 `[9강 mm:ss]`(PDF에서 오른쪽 여백 방주)
- 계산은 검산식 `<!-- 검산: … -->`으로 남긴다

**순서**: 노트 쓰기 → `lnb check`(인용·강의 시각·검산) → 다른 회사 모델 둘에게 검토(`ask-other-models`) → 지적마다 원문으로 확인해 판정 → `lnb pdf`.

`lnb pdf`는 이 꼴로 쓴 노트만 받습니다. 안내 상자 같은 정해진 한국어 문구를 찾아 바꾸므로 한국어 노트 전용입니다.

---

## `ask-other-models` — 다른 모델에게 묻기

Claude 혼자 쓰고 혼자 확인하면 같은 맹점을 공유합니다. 같은 질문을 다른 회사 모델 둘에게 **읽기 전용으로** 묻고, 답을 결론이 아니라 확인할 거리로 다룹니다. 전문: [ask-other-models/SKILL.md](ask-other-models/SKILL.md)

- **필요한 것**: `codex`(OpenAI Codex CLI)와 `agy`(Antigravity CLI), 각자 로그인. 하나가 없으면 있는 쪽만 부르고 빠졌다고 알립니다
- **언제**: 요청할 때, 설명이 충돌하거나 오류가 의심될 때(먼저 「물어볼까요?」), 노트 절차의 검토 단계
- **어떻게**: 질문문에 맥락을 직접 넣고(상대는 저장소를 모름), 중립 폴더에서 두 모델을 동시에 부름. 「맞는가」가 아니라 빠진 가정·반례·비약을 찾게 함
- **보이는 법**: 답을 요약·평가하지 않고 모델 이름과 함께 원문 그대로. 겹치는 것·갈리는 것·한쪽만 말한 것을 사실로만
- **노트 검토**: 오역 · 개념 오류(빠진 조건, 한 예를 일반 사실처럼) · 잘못 굳을 표현, 연습문제면 답이 새는 힌트와 문제 머리의 스포일러까지. 지적은 하나씩 원문·계산으로 확인한 뒤 판정 표(반영 · 부분 반영 · 기각 · 보류)
- **두 모델이 같은 답을 냈다는 것은 근거가 아닙니다.** 근거는 원문 정의, 저자 자료, 직접 계산입니다

---

## English

These skills have Claude Code run `lnb` in order to make and review study notes. **Notes are written in Korean.** Install with `pipx install git+https://github.com/yamf97/lecture-note-bench` (the `lnb` tool) and `claude plugin install lecture-note-bench --marketplace yamf97/lecture-note-bench` (the skills, Claude Code 2.1.292+), then `/reload-plugins` in an open session.

- **`lecture-note`**: from a lecture URL or video file: captions (or local whisper transcription), readable text, board and slide frames, a note with verbatim quotes and times, then `lnb check`. It reports separately what a person must still check (board transcriptions, unclear readings). [SKILL.md](lecture-note/SKILL.md)
- **`book-note`**: per textbook section: an explanatory note (translated quotes with the English folded away, lecture remarks with times, a "explain it in your own words" ending), an exercise file (the translated problem shown; the English original, hints in 1–3 levels and the solution folded, to open one at a time after trying) and optionally a code note; then `lnb check`, review by two models, verdicts, and `lnb pdf`. A `book.json` holds the PDF cover line and the lecture course key; the book README keeps a `## 용어` (terms) table. Rules include: expand every worked example, use only tools the book has introduced so far, keep a definition's conditions. [SKILL.md](book-note/SKILL.md)
- **Book and lecture together**: pick by the note's backbone. Following the book's sections → `book-note` (it reuses `lecture-note`'s download steps); following the lecture → `lecture-note` (the textbook is converted and quoted). Claude picks from your wording; name the skill if it is ambiguous.
- **`ask-other-models`**: asks the same question, read-only, to two models from other companies (Codex CLI and Antigravity CLI) and shows their answers verbatim, without summary or judgment. Also used to review a finished note; each point is checked against the source or by calculation before it is accepted. Two models agreeing is not evidence. [SKILL.md](ask-other-models/SKILL.md)

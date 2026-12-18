# Changelog · 바뀐 점

버전마다 한국어를 먼저, 이어서 English를 적습니다. Each version lists Korean first, then English.

**버전 규칙**: `MAJOR.MINOR.PATCH`. 앞자리가 0인 동안 가운데 자리(0.1 → 0.2)는 새 기능이나 검사 결과가 달라지는 변경, 끝자리(0.2.0 → 0.2.1)는 버그 수정만입니다. 문서만 바뀌면 버전을 올리지 않습니다.

**Versioning**: `MAJOR.MINOR.PATCH`. While the major version is 0, a minor bump (0.1 → 0.2) means new features or changed check results, and a patch bump (0.2.0 → 0.2.1) means bug fixes only. Documentation-only changes do not bump the version.

특정 버전 설치 · Install a specific version: `pipx install --force git+https://github.com/yamf97/lecture-note-bench@v0.8.0`

## 0.8.0 — 2026-12-17

### 한국어

**새 기능**
- `lnb pages 책.epub` — EPUB을 절 제목 표시(`<!-- § 장 › 절 -->`)가 든 원문 md로 만듭니다. `--section "제목"`으로 절 하나만(같은 급의 다음 제목 직전까지, 아래 절 포함), `Chapter 2 > Summary`처럼 윗 제목으로 좁힐 수 있습니다. 맞는 제목이 없거나 여럿이면 멈추고 후보를 보입니다.
- 각주는 본문의 각주 링크를 따라가 그 구간에서 부른 것만 붙입니다. `--all-notes`면 그 장 전부. 표는 행·칸을, 그림은 자리표시와 캡션을, 상자·팁은 `[상자]…[상자 끝]`으로 남깁니다. 표준 라이브러리만 씁니다.
- EPUB 결과에는 쪽 번호가 없어 `lnb check`의 쪽 대조에는 아직 쓸 수 없습니다.

**스킬**
- `book-note`·`ask-other-models`: 다른 모델에게 노트 검토를 맡길 때 그 절의 책 원문(강의 노트면 그 구간 자막)을 근거로 함께 보내고, 원문과 다른 곳·원문에 없는 덧붙임·빠진 조건을 따로 묻습니다. 유료 교재는 책마다 한 번 동의를 받아 책 README에 적습니다. 원문을 못 보냈으면 그 한계를 알립니다.
- 검토를 마치기 전에는 노트를 커밋하지 않습니다. 검토를 못 돌렸으면 사용자 답을 받은 뒤에만 커밋하고 커밋 메시지에 `검토 미완`을 적습니다.

### English

**New**
- `lnb pages book.epub` — turns an EPUB into source md with section-title markers (`<!-- § Chapter › Section -->`). `--section "title"` extracts one section (up to the next heading of the same or higher level, subsections included); narrow with parent titles like `Chapter 2 > Summary`. Stops and lists candidates when no title or several titles match.
- Footnotes are picked by following the in-text note links: only those referenced in the extracted span, or the whole chapter with `--all-notes`. Tables keep rows and cells, figures keep a placeholder and caption, sidebars and tips are wrapped in `[상자]…[상자 끝]`. Standard library only.
- EPUB output has no page numbers, so it cannot yet be used for `lnb check` page matching.

**Skills**
- `book-note`, `ask-other-models`: a note sent to another model for review now carries the section's source text (for lecture notes, the captions for that stretch), with extra questions on places that differ from the source, additions not in it, and dropped conditions. For a paid textbook, consent is asked once per book and recorded in the book's README. If no source was sent, the limit is reported.
- A note is not committed before its review is done. If the review could not run, commit only after the user answers, and write `검토 미완` in the commit message.

## 0.7.1 — 2026-12-15

### 한국어

**고침**
- `lnb check 노트.md`처럼 상대 경로로 불러도 노트 위 폴더의 `book.json`을 찾아 짧은 강의 시각을 대조합니다. 0.7.0에서는 강좌를 모른다며 실패했습니다.
- `lnb pdf`: 코드 블록 바로 다음 줄에 강의 시각이 오면 방주가 코드 블록을 깨뜨리던 문제를 고쳤습니다.
- `lnb pdf`: 수식이 든 `[외부 추론 — $x$ …]`도 †로 바뀝니다.

### English

**Fixed**
- `lnb check note.md` with a relative path now finds the `book.json` above the note and checks short lecture stamps; 0.7.0 failed with an unknown course.
- `lnb pdf`: a lecture stamp on the line right after a code block no longer breaks the code block.
- `lnb pdf`: `[외부 추론 — $x$ …]` containing math now becomes †.

## 0.7.0 — 2026-12-15

### 한국어

**바뀜**
- `lnb check`가 교재 노트의 짧은 강의 시각 `[9강 mm:ss]`(PDF의 오른쪽 여백 방주)도 자막과 대조합니다. 그 강에 그 시각에 시작하는 자막 줄이 있어야 통과합니다. 강좌는 노트 위 폴더 `book.json`의 `"lecture": {"course": "<강좌 키>"}`나 `--course`로 정합니다. 짧은 시각이 있는데 강좌를 모르면 실패로 알립니다 — 0.6.0까지는 이 시각을 보지 않았으므로, 예전에 통과하던 노트가 실패할 수 있습니다.

**스킬 (`book-note`)**
- 책의 예제는 기본으로 모두 펼칩니다(무엇을 묻나 → 계산 단계 → 결론 → 왜). 줄일 때는 사유를 적습니다.
- 그 절까지 책에 나온 도구로만 설명하고 풉니다. 쉽게 풀어 써도 정의의 조건은 빼지 않습니다.
- 책 README의 `## 용어` 표로 같은 책 노트끼리 용어를 맞춥니다.
- 다음 절 노트가 아직 없을 때의 머리 링크, 강의 두 편에 걸친 절, 다음 강의에서 바로잡은 내용을 적는 법을 더했습니다.

### English

**Changed**
- `lnb check` now also checks the short lecture stamps `[9강 mm:ss]` in textbook notes (the right-margin notes in the PDF): a caption cue must start at that time in that lecture. The course comes from `"lecture": {"course": "<key>"}` in a `book.json` above the note, or from `--course`. Short stamps with no known course fail. Up to 0.6.0 these stamps were not checked, so notes that passed before may now fail.

**Skill (`book-note`)**
- Every worked example in the book is expanded by default (what it asks → steps → result → why); shortening one needs a stated reason.
- Explain and solve with only the tools the book has introduced so far, and keep the conditions of a definition when rephrasing it.
- A `## 용어` (terms) table in the book README keeps translations consistent across notes.
- Added forms for linking a section not yet written, a section spanning two lectures, and corrections made in the next lecture.

## 0.6.0 — 2026-12-15

### 한국어

**추가**
- **`lnb pdf`**: 교재 노트를 인쇄용 PDF로 만듭니다. 표지, 안내 상자, 강의 시각은 오른쪽 여백 방주, `[외부 추론]`은 †, 「쓰고 나서 확인할 것」은 맨 끝 새 쪽(체크칸·고쳐 쓸 줄)으로 갑니다. 쪽을 넘는 표는 한 번 더 빌드해 「(계속)」으로 나눕니다. 코드 블록 안은 건드리지 않습니다.
- `lnb pdf --workbook`: 연습문제 학습지. 문제마다 손으로 쓸 줄을 두고, 힌트는 단계별 모음, 풀이는 맨 뒤 모음으로 옮기며 서로 쪽 번호 링크를 겁니다. `--scales`는 너무 넓어 줄어든 수식을 알려 줍니다.
- 책마다 다른 값(표지 윗줄)은 노트 위 폴더의 `book.json`에서 읽습니다.
- **Claude Code 플러그인**: `/plugin install yamf97/lecture-note-bench`(Claude Code 2.1.337 이상)로 스킬 셋을 한 번에 설치합니다 — `lecture-note`(강의 영상 노트), 새 `book-note`(교재 해설형 노트·연습문제 학습지·PDF), 새 `ask-other-models`(Codex·Antigravity CLI에 읽기 전용으로 묻기).
- `lnb doctor`가 `lnb pdf`에 필요한 pandoc·pdfinfo·Chrome도 확인합니다.

**알아 둘 점**
- `lnb pdf`는 `book-note` 꼴로 쓴 노트만 받습니다(frontmatter `section`·`source`·`date` 필수). 정해진 한국어 문구를 찾아 바꾸므로 한국어 노트 전용입니다.

### English

**Added**
- **`lnb pdf`**: prints a textbook note to PDF: a cover, a guide box, lecture times as right-margin notes, `[외부 추론]` as †, and the self-check list on a new last page. Tables that cross a page are split with "(계속)" on a second build. Code blocks are left untouched.
- `lnb pdf --workbook`: an exercise workbook with lines to write on under each problem, hints collected by level and solutions at the back, linked by page number. `--scales` lists display math that had to shrink.
- Per-book values (the cover kicker) come from a `book.json` above the note.
- **Claude Code plugin**: `/plugin install yamf97/lecture-note-bench` (Claude Code 2.1.337+) installs three skills: `lecture-note`, the new `book-note` (textbook notes, workbooks and PDFs) and the new `ask-other-models` (read-only questions to the Codex and Antigravity CLIs).
- `lnb doctor` also checks pandoc, pdfinfo and Chrome for `lnb pdf`.

**Note**
- `lnb pdf` accepts only notes written in the `book-note` format (frontmatter `section`, `source` and `date` required). It matches fixed Korean phrases, so it is for Korean notes only.

## 0.5.0 — 2026-11-19

### 한국어

**추가**
- **VAD(말소리 구간 찾기)**: `lnb transcribe`가 기본으로 Silero VAD를 켜서 말소리가 있는 구간만 받아씁니다. 조용한 구간에 whisper가 "아 아 아 …" 같은 말을 지어내거나 30초 분량을 한 덩어리로 뭉치는 일이 줄어듭니다. 30분 강의 하나로 비교했을 때 VAD를 끈 쪽에만 그런 구간이 두 곳 생겼고, 켠 쪽이 약 25% 빨랐습니다. 끄려면 `--no-vad`. VAD를 모르는 옛 whisper-cli면 시작 전에 `brew upgrade whisper-cpp`를 안내하고 멈춥니다.
- `lnb setup`이 VAD 모델(`ggml-silero-v6.2.0.bin`, 약 0.9MB)도 받습니다. 주소는 한 커밋에 고정돼 있고 SHA256이 맞을 때만 둡니다. `lnb doctor`도 VAD 모델을 확인합니다.

**바뀜**
- 자막 이름에 VAD 모델이 붙습니다: `<이름> (whisper <모델> vad-<VAD 모델>).srt`. VAD 모델을 바꾸면 다른 판으로 보고 새로 만듭니다. VAD 없이 만든 0.4.0 자막과는 다른 판으로 보고 새로 만듭니다. VAD 모델이 없으면 `lnb setup`을 하거나 `--no-vad`를 쓰라고 알리고 멈춥니다.

### English

**Added**
- **VAD (voice activity detection)**: `lnb transcribe` turns on Silero VAD by default and transcribes only speech. This cuts down on whisper inventing text ("ah ah ah …") or lumping 30 seconds together in quiet stretches. On one 30-minute lecture, only the run without VAD had such stretches (two), and the VAD run was about 25% faster. Turn it off with `--no-vad`. With an old whisper-cli that lacks VAD, the run stops up front and suggests `brew upgrade whisper-cpp`.
- `lnb setup` also downloads the VAD model (`ggml-silero-v6.2.0.bin`, about 0.9 MB), pinned to one commit and kept only if its SHA256 matches. `lnb doctor` checks for it too.

**Changed**
- Caption names include the VAD model: `<name> (whisper <model> vad-<VAD model>).srt`; a different VAD model makes a new caption. Captions made by 0.4.0 without VAD count as a different version and are made again. Without the VAD model, the run stops and points to `lnb setup` or `--no-vad`.

## 0.4.0 — 2026-11-19

### 한국어

**추가**
- `lnb transcribe`가 폴더를 받습니다. 하위 폴더까지 음성·영상을 찾고, `-o`를 주면 그 아래에 같은 폴더 구조로 자막을 만듭니다. 원래 폴더는 건드리지 않습니다.
- 진행 상황(몇 번째인지, 남은 시간 어림)을 보여 주고, 실패한 파일을 끝에 모아 보여 주며 `-o`가 있으면 `failed.txt`에 적습니다.

**바뀜**
- 자막 이름에 모델 이름이 들어갑니다: `<이름> (whisper <모델>).srt`. 같은 모델의 자막이 있으면 건너뛰어 끊긴 곳부터 이어서 하고, 모델을 바꾸면 새 자막을 따로 만들고 예전 것은 남깁니다.
- 자막은 다 만든 뒤에야 제 이름이 됩니다. 도중에 끊겨 반쪽 자막이 남지 않습니다.
- 이미 있는 자막도 끝 시각이 음성보다 10초 넘게 짧으면 경고합니다.
- 같은 폴더에 `1강.mp4`와 `1강.m4a`처럼 이름만 같은 파일이 있으면 자막 이름에 확장자까지 넣어 서로 덮어쓰지 않습니다. 그래도 겹치면 시작 전에 멈추고 이름을 바꿀 파일을 알려 줍니다.
- 0.3.0까지 만든 `<이름> (whisper).srt`는 "이미 있음"으로 보지 않습니다. 그 강의를 `lnb transcribe`로 다시 돌리면 새 이름으로 다시 받아씁니다.

**문서**
- README에 Whisper·whisper.cpp가 무엇인지, 누가 만들었고 어떤 라이선스인지, 왜 쓰는지를 적었습니다. `docs/roadmap.md`에 앞으로 할 일을 적었습니다.

### English

**Added**
- `lnb transcribe` accepts folders. It finds audio and video in subfolders, and with `-o` it writes captions under that folder in the same structure. The source folder is left untouched.
- Progress (item count and estimated time left), a list of failed files at the end, and `failed.txt` under `-o`.

**Changed**
- Caption names include the model: `<name> (whisper <model>).srt`. An existing caption from the same model is skipped, so a rerun resumes; a different model writes a new caption and keeps the old one.
- A caption gets its final name only when complete, so an interrupted run leaves no half-written caption.
- Existing captions are also warned about when they end more than 10 seconds before the audio.
- Files that differ only by extension in one folder (`1.mp4`, `1.m4a`) get the extension in the caption name, so neither overwrites the other. If names still clash, the run stops before starting and names the files to rename.
- Captions named `<name> (whisper).srt` from 0.3.0 and earlier are not treated as done; running `lnb transcribe` on those lectures again transcribes them under the new name.

**Docs**
- README explains what Whisper and whisper.cpp are, who makes them, their licenses, and why lnb uses them. `docs/roadmap.md` lists planned work.

## 0.3.0 — 2026-11-18

### 한국어

**추가**
- **`lnb setup`**: 받아쓰기(transcribe) 준비를 한 번에 합니다.
  - whisper-cli·ffmpeg가 없으면 설치 명령(`brew install …`)을 알려 줍니다. 프로그램을 직접 깔지는 않습니다.
  - whisper 모델 `ggml-large-v3-turbo-q5_0.bin`(약 574MB)을 받을지 묻고 받습니다. 주소는 Hugging Face의 한 커밋에 고정돼 있고, **크기와 SHA256이 맞을 때만** `~/.cache/whisper.cpp/`에 둡니다. 틀리면 받은 파일을 지우고 멈춥니다.
  - 모델이 이미 있으면 해시만 확인하고 덮어쓰지 않습니다. 그 자리가 폴더이거나 읽을 수 없는 파일이면 건드리지 않고 알립니다.
  - `--yes`면 묻지 않고 받습니다.

**바뀜**
- 모델이 없을 때 `lnb doctor`·`lnb transcribe`가 커밋에 고정되지 않은 `curl` 명령 대신 `lnb setup`을 안내합니다.

### English

**Added**
- **`lnb setup`** prepares transcription.
  - It prints the install command for whisper-cli and ffmpeg when they are missing. It never installs programs.
  - It asks before downloading the whisper model `ggml-large-v3-turbo-q5_0.bin` (about 574 MB). The URL is pinned to one Hugging Face commit, and the file is kept in `~/.cache/whisper.cpp/` **only if its size and SHA256 match**; otherwise it is deleted.
  - An existing model is hash-checked and never overwritten. A directory or unreadable file at that path is reported and left alone.
  - `--yes` skips the question.

**Changed**
- When the model is missing, `lnb doctor` and `lnb transcribe` point to `lnb setup` instead of an unpinned `curl` command.

## 0.2.0 — 2026-11-18

### 한국어

**추가**
- **`lnb pages`**: 교재·강의록을 쪽 표시가 든 md(`<!-- p.68 (PDF 78) -->`)로 만듭니다. MinerU의 `*_content_list.json`이나 글자 층이 있는 PDF를 받고, 인쇄된 쪽 번호가 `--offset`과 어긋나면 경고합니다.
- **`lnb check`의 교재 인용 검사**: `check_note.json`에 `"books"`가 있으면 ``"…" `책 §x p.N` `` 꼴 인용을 그 쪽에서 찾습니다. 수식은 무시하고, 다음 쪽으로 넘어가는 인용도 찾으며, 틀리면 맞는 쪽을 알려 줍니다. 검사할 수 없는 인용은 따로 세고 통과로 치지 않습니다. `"books"`가 없는 저장소는 출력이 전과 똑같습니다.
- `lnb check --help`가 `check_note.json` 형식을 보여 줍니다.

**바뀜**
- **설치한 `lnb check`가 더는 이 저장소의 `lectures/` 폴더를 가정하지 않습니다.** 이 저장소를 포함해 저장소마다 뿌리의 `check_note.json`에 강좌 목록을 적습니다. 0.1.0에서는 설치한 `lnb`가 엉뚱한 곳에서 강의를 찾았습니다.
- `lnb transcribe`가 개인 앱 폴더에서 whisper 모델을 찾지 않습니다. `-m`, `WHISPER_MODEL`, `~/.cache/whisper.cpp/`, `~/models/whisper/`를 씁니다.

**고침**
- `lnb fetch`가 모든 받기 경로(영상 하나의 정보, 음성, 영상, 재생목록 `--video`)에서 차단 응답을 받으면 종료 코드 2로 멈춥니다. 전에는 일부 경로에서만 그랬습니다. 제목에 "bot"이 든 강의(예: *Robotics*)를 차단으로 오인하지 않습니다.

**문서**
- README: 노트 쓰는 단계, 교재·슬라이드 재료 단계(MinerU `-b pipeline`, MarkItDown), 버전별 MinerU 라이선스, macOS 전용 상태, Claude Code로 코드를 썼다는 설명, 정리된 영문 절.

### English

**Added**
- **`lnb pages`**: turns a textbook or handout into page-marked md (`<!-- p.68 (PDF 78) -->`). It takes MinerU's `*_content_list.json` or a PDF with a text layer, and warns when the printed page numbers disagree with `--offset`.
- **Textbook quote check in `lnb check`**: with `"books"` in `check_note.json`, the check looks up each quote written as ``"…" `Book §x p.N` `` on that page. Math is ignored, quotes may run onto the next page, and a mismatch points to the right page. Quotes that cannot be checked are counted separately and never as passes. Repositories without `"books"` get exactly the same output as before.
- `lnb check --help` shows the `check_note.json` format.

**Changed**
- **Installed `lnb check` no longer assumes this repository's `lectures/` folder.** Each repository, including this one, maps its courses in a `check_note.json` at its root. In 0.1.0, an installed `lnb` looked for lectures in the wrong place.
- `lnb transcribe` no longer searches a personal app folder for whisper models. Use `-m`, `WHISPER_MODEL`, `~/.cache/whisper.cpp/` or `~/models/whisper/`.

**Fixed**
- `lnb fetch` stops with exit code 2 on a block in every download path (single-video metadata, audio, video, and playlist `--video`), not only in some of them. A title containing "bot" (such as *Robotics*) is no longer mistaken for a block.

**Docs**
- README: note-writing steps, the textbook and slide material step (MinerU `-b pipeline`, MarkItDown), MinerU license by version, macOS-only status, a statement that the code was written with Claude Code, and a structured English section.

## 0.1.0 — 2026-11-17

### 한국어

처음으로 설치할 수 있게 된 판입니다. `tools/`의 스크립트가 `lnb` 명령이 되었고(`pipx install`), `tools/`는 `src/lnb/`를 부르는 얇은 껍데기가 되었습니다.

- 하위 명령: `fetch`, `transcribe`, `text`, `frames`, `check`, `doctor`.
- `lnb check`: 자막과 글자 그대로 맞는지 보는 인용 검사, 큐 시작 시각, 노트에 심은 검산식(허용 목록으로 제한한 식).
- Claude Code 스킬 `skills/lecture-note/`.

### English

First installable release. The scripts in `tools/` became the `lnb` command (`pipx install`), and `tools/` now holds thin wrappers around `src/lnb/`.

- Subcommands: `fetch`, `transcribe`, `text`, `frames`, `check`, `doctor`.
- `lnb check`: verbatim quotes against the captions, cue start times, and embedded calculations (with a restricted expression allowlist).
- Claude Code skill `skills/lecture-note/`.

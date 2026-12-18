# lecture-note-bench

[English](#english)

> **0.8.0 버전이 나왔습니다** (2026-12-17)
>
> 좋아진 점
> - **0.8.0**: `lnb pages`가 EPUB을 받습니다 — 쪽 대신 절 제목을 표시하고, `--section "절 제목"`으로 절 하나와 그 절이 부른 각주만 뽑습니다. 스킬(`book-note`·`ask-other-models`)은 다른 모델에게 노트 검토를 맡길 때 그 절의 원문을 근거로 함께 보내고, 검토를 마치기 전에는 노트를 커밋하지 않습니다.
>
> 업데이트: `pipx upgrade lecture-note-bench` · 버전별 바뀐 점 전체: [CHANGELOG.md](CHANGELOG.md)

강의 영상으로 학습 노트를 만들 때, **노트에 옮긴 말이 정말 강의·교재에 있는지 확인할 수 있게** 돕는 도구입니다.
노트의 인용마다 영상 시각이나 교재 쪽을 달아 두면, 그 인용이 원문과 글자 그대로 맞는지 프로그램이 대조합니다.

이 저장소에는 세 가지가 있습니다.

- **명령줄 도구 `lnb`**: 강의 자막·영상을 받고, 읽기 좋은 본문과 판서 장면을 만들고, 다 쓴 노트를 원문과 대조합니다. AI 없이도 씁니다
- **Claude Code 스킬** ([`skills/`](skills/README.md)): Claude Code가 위 도구를 순서대로 부르며 노트를 만들게 하는 안내서. 강의 영상 노트(`lecture-note`), 교재 해설형 노트·연습문제 학습지·PDF(`book-note`), 다른 계열 모델 검토(`ask-other-models`). 플러그인으로 한 번에 설치합니다
- **실험**: 공개 모델 다섯 개에게 같은 지시로 노트를 쓰게 하고, 모델 이름을 가린 채 비교한 기록 — [docs/experiment.md](docs/experiment.md)

**한국어 노트 전용입니다.** 강의·교재 원문은 어느 언어든 되지만, 명령 안내·노트 형식·PDF 판형은 한국어 노트를 기준으로 만들었습니다.

선형대수·계량경제학을 다시 공부하면서 실제로 쓰는 방법을 정리했습니다. 노트 작성 규칙은 [METHOD.md](METHOD.md)에 있습니다.

코드는 Claude Code(AI)로 작성했습니다. 무엇을 만들지, 검증 규칙, 실험 설계와 판정은 제가 했습니다. 바뀐 코드는 다른 회사 모델(Codex)이 검토하고, 자동 시험으로 기존 기능이 깨지지 않았는지 확인한 뒤 반영합니다. AI가 쓴 커밋에는 `[AI:<모델>]` 표시가 있습니다.

## 설치

```bash
pipx install git+https://github.com/yamf97/lecture-note-bench
lnb --help      # 명령 목록과 흐름
lnb doctor      # 필요한 바깥 프로그램이 있는지 점검하고, 없으면 설치 명령을 알려 줍니다
```

자막이 없는 강의를 받아쓰려면(전사) 한 번 더 실행합니다.

```bash
lnb setup       # 음성인식 모델(약 574MB)을 받을지 묻고, 받은 파일이 원본과 같은지 확인합니다
```

- 명령은 `lnb`, 패키지 이름은 `lecture-note-bench`입니다. Python 3.9 이상이 필요합니다
- **macOS에서만 만들고 시험했습니다.** 리눅스·윈도우에서는 아직 확인하지 않았습니다
- 바깥 프로그램(ffmpeg·whisper-cli·pdftotext)은 따로 설치합니다. macOS: `brew install ffmpeg whisper-cpp poppler`
- `lnb pdf`를 쓰려면 pandoc과 Chrome도 필요합니다. macOS: `brew install pandoc` + Google Chrome
- 특정 버전 설치: `pipx install --force git+https://github.com/yamf97/lecture-note-bench@v0.8.0`
- 받아쓰기 모델(Whisper)이 무엇이고 어디서 실행되는지: [docs/sources.md](docs/sources.md#받아쓰기에-쓰는-프로그램--whisper)

## 빠른 시작 — 강의 한 편

```bash
# 1. 받기: 자막과 영상. 자막이 없으면 이 컴퓨터에서 받아씁니다
lnb fetch --url <영상 주소> -o 강의자료 --video --transcribe-missing -l ko

# 2. 읽기: 자막을 30초마다 시각이 붙은 본문으로
lnb text 강의자료/raw/<자막 파일>

# 3. 판서·슬라이드 장면 뽑기 → 강의자료/video/<이름>_frames/
lnb frames 강의자료/video/<이름>.mp4

# 4. 위 재료를 보며 노트를 씁니다 (docs/guide.md 「노트 쓰기」)

# 5. 검사: 노트의 인용·시각·계산이 원문과 맞는지
lnb check 노트.md
```

5번 검사는 노트가 있는 저장소에 **`check_note.json`** 을 두어, 노트의 강의 이름이 어느 자막 폴더인지 알려 줘야 합니다. 형식은 `lnb check --help`에 있습니다. 이 저장소의 [check_note.json](check_note.json)이 가장 작은 예입니다.

## Claude Code 스킬로 쓰기

스킬 셋을 Claude Code 플러그인으로 설치합니다(Claude Code 2.1.292 이상). 명령줄 도구 `lnb`는 따로 설치합니다.

```bash
pipx install git+https://github.com/yamf97/lecture-note-bench    # 도구 (lnb)
claude plugin install lecture-note-bench --marketplace yamf97/lecture-note-bench   # 스킬 셋
```

설치한 뒤 열려 있는 Claude Code 세션에서는 `/reload-plugins`. 업데이트는 `claude plugin update lecture-note-bench@lecture-note-bench`.

| 스킬 | 이렇게 말하면 | 하는 일 |
|---|---|---|
| `lecture-note` | 「이 강의 노트 만들어 줘」 | 받기 → 읽기 → 판서 장면 → 노트 → 검사. 사람이 확인할 곳(판서 옮김 등)은 따로 모아 보여 줍니다 |
| `book-note` | 「이 책 3장 2절 노트 써 줘」 | 교재 절마다 해설형 노트(번역 인용·강의 말·내 말로 설명하기), 연습문제 학습지(1–3단계 힌트·풀이), 검사·검토 뒤 `lnb pdf`로 인쇄본 |
| `ask-other-models` | 「다른 모델한테도 물어봐」 | Codex·Antigravity CLI에 읽기 전용으로 묻고 답을 원문 그대로 보입니다. 노트 검토 단계에서도 씁니다 |

스킬마다 무엇을 만들고 어떤 순서·규칙으로 쓰는지는 **[skills/README.md](skills/README.md)** 에 있습니다.

플러그인 대신 스킬 하나만 쓰려면 저장소를 받아 링크합니다: `ln -s "$PWD/lecture-note-bench/skills/lecture-note" ~/.claude/skills/lecture-note`. 링크 대신 폴더를 복사했다면, `SKILL.md` 안의 `T=` 줄을 저장소를 받은 경로의 `tools`로 바꾸세요(`lnb`를 설치하지 않았을 때 쓰는 경로입니다).

## 자세한 안내

| 문서 | 내용 |
|---|---|
| [docs/guide.md](docs/guide.md) | 흐름과 명령 표, 노트 쓰기, 교재·슬라이드·강의록(EPUB 포함), 가지고 있는 녹음 받아쓰기, 알아 둘 점 |
| [docs/sources.md](docs/sources.md) | 자료를 받을 때(받을 권리·속도 제한), 받아쓰기 모델 Whisper |
| [docs/experiment.md](docs/experiment.md) | 공개 모델 다섯 개 비교 실험 |
| [METHOD.md](METHOD.md) | 노트 작성 규칙 |
| [skills/README.md](skills/README.md) | 스킬마다 만드는 것과 순서·규칙 |
| [CHANGELOG.md](CHANGELOG.md) | 버전별 바뀐 점 |

## 출처와 라이선스

- 강의 자막과 슬라이드 내용: Gilbert Strang, *A 2020 Vision of Linear Algebra* (MIT OpenCourseWare RES.18-010, Spring 2020), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). `lectures/`의 자막은 OCW 자막에서 문장 시작 시각을 살려 다시 만든 것입니다
- 지시서, 실험 기록, 모델이 쓴 노트(`experiments/`)도 강의 내용을 담고 있어 같은 CC BY-NC-SA 4.0으로 공개합니다
- 도구 코드(`src/lnb/`·`tools/`)와 스킬(`skills/`)은 MIT License입니다
- `lnb frames`의 장면 고르기는 [claude-video](https://github.com/bradautomates/claude-video)(Bradley Bonanno, MIT)의 방식(ffmpeg 장면 점수 + 썸네일 비교)을 참고해, 판서 강의에 맞게 「바뀌기 직전」 장면을 고르도록 바꿨습니다
- 교재(*Introduction to Linear Algebra*)는 절 제목만 참고했고 본문은 싣지 않았습니다
- 받아쓰기: [Whisper](https://github.com/openai/whisper)(OpenAI, MIT)와 [whisper.cpp](https://github.com/ggml-org/whisper.cpp)(ggml-org, MIT). lnb는 이 프로그램을 설치하지 않고 불러 쓰기만 하며, 모델 파일은 `lnb setup`이 Hugging Face의 `ggerganov/whisper.cpp`에서 받습니다
- 말소리 구간 찾기(VAD): [Silero VAD](https://github.com/snakers4/silero-vad)(MIT). whisper.cpp용 파일은 `lnb setup`이 Hugging Face의 `ggml-org/whisper-vad`에서 받습니다
- 함께 쓰는 도구의 라이선스: MarkItDown은 MIT입니다. MinerU는 버전마다 다릅니다(3.4.5는 「MinerU Open Source License」 — Apache 2.0에 상업 이용 조건 등이 더해짐). 설치한 버전의 LICENSE를 확인하세요. 모델 가중치에는 따로 조건이 붙을 수 있습니다

---

## English

> **Version 0.8.0 is out** (2026-12-17)
>
> What got better:
> - **0.8.0**: `lnb pages` reads EPUB — section-title markers instead of pages, and `--section "title"` extracts one section with only the footnotes it cites. The skills (`book-note`, `ask-other-models`) now send the section's source text along when another model reviews a note, and a note is not committed before its review is done.
>
> Update with `pipx upgrade lecture-note-bench`. All changes by version: [CHANGELOG.md](CHANGELOG.md)

Tools for making study notes from lecture videos **so that everything quoted in a note can be checked against the lecture or textbook**. Each quote carries its video time or textbook page, and the tool checks that the quote matches the source word for word.

- **`lnb` command-line tool**: downloads captions and video, makes readable text and board frames, and checks finished notes against the sources. Works without any AI.
- **Claude Code skills** (`skills/`, installed together as a plugin): lecture notes from video (`lecture-note`), textbook notes, exercise workbooks and PDFs (`book-note`), and read-only review by models from other companies (`ask-other-models`). What each skill makes and how: [skills/README.md](skills/README.md).
- **Experiment**: five open models wrote a note from the same instructions, and the results were compared with the model names hidden: [docs/experiment.md](docs/experiment.md).

**Korean only:** messages, the note format (fold titles, guide phrases, markers like `[외부 추론]`) and the PDF layout assume notes written in Korean. Lectures and textbooks can be in any language. Note-writing rules are in [METHOD.md](METHOD.md) (Korean). The code was written with Claude Code; I decided what to build, the verification rules, and the experiment design and judging. Changes are reviewed by a model from another company (Codex) and by automated tests before they go in. AI-written commits are marked `[AI:<model>]`.

### Install

```bash
pipx install git+https://github.com/yamf97/lecture-note-bench
lnb --help
lnb doctor   # checks for the external programs and prints install commands for missing ones
lnb setup    # only for transcription: downloads the speech model (about 574 MB) after asking, and verifies it
```

- Requires Python 3.9+. **Built and tested on macOS only.**
- External programs are installed separately. macOS: `brew install ffmpeg whisper-cpp poppler`
- `lnb pdf` also needs pandoc and Chrome: `brew install pandoc`, plus Google Chrome
- Claude Code skills as a plugin (Claude Code 2.1.292+): `claude plugin install lecture-note-bench --marketplace yamf97/lecture-note-bench`, then `/reload-plugins` in an open session
- To pin a version: `pipx install --force git+https://github.com/yamf97/lecture-note-bench@v0.8.0`
- About Whisper (transcription): [docs/sources.md](docs/sources.md#transcription--whisper)

### Quick start: one lecture

```bash
lnb fetch --url <video URL> -o material --video --transcribe-missing -l en   # captions and video
lnb text material/raw/<caption file>                                         # readable text with times
lnb frames material/video/<name>.mp4                                         # board and slide frames
# write the note (see docs/guide.md)
lnb check note.md                                                            # check quotes, times, math
```

`lnb check` needs a `check_note.json` in the note's repository that maps lecture names to caption folders. See `lnb check --help`; this repository's [check_note.json](check_note.json) is the smallest example.

### More

- [docs/guide.md](docs/guide.md): commands, writing a note, textbooks and slides (including EPUB)
- [docs/sources.md](docs/sources.md): downloading responsibly, Whisper
- [docs/experiment.md](docs/experiment.md): the five-model experiment
- [skills/README.md](skills/README.md), [METHOD.md](METHOD.md) (Korean), [CHANGELOG.md](CHANGELOG.md)

### License

- Lecture content and `experiments/`: CC BY-NC-SA 4.0 (MIT OpenCourseWare RES.18-010).
- Tool code (`src/lnb/`, `tools/`) and skills (`skills/`): MIT. Frame selection in `lnb frames` was adapted from [claude-video](https://github.com/bradautomates/claude-video) (MIT).
- Transcription uses [Whisper](https://github.com/openai/whisper) (OpenAI, MIT) via [whisper.cpp](https://github.com/ggml-org/whisper.cpp) (ggml-org, MIT). lnb calls them but does not install them. Voice activity detection: [Silero VAD](https://github.com/snakers4/silero-vad) (MIT).

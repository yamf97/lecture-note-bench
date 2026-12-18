# 사용 안내 · Guide

[English](#english) · [← README](../README.md)

## 흐름과 명령

```
강의 주소 ─ fetch ─┬─ 자막 있음 ─────────────┐
                   └─ 없음 → transcribe ─────┼─ text ─ 노트 쓰기 ─ check
          영상 ─ frames (판서·슬라이드) ─────┤
  교재·슬라이드 PDF ─ md 변환 ─ pages ───────┘
```

노트는 사람(또는 AI)이 씁니다. 도구는 쓰기 전의 재료를 만들고, 쓴 뒤에 근거를 확인합니다.

| 명령 | 하는 일 |
|---|---|
| `lnb fetch` | 영상 사이트에서 강의 자막을 받습니다. 필요하면 영상·음성도. **먼저 [자료를 받을 때](sources.md#자료를-받을-때)를 읽어 주세요** |
| `lnb transcribe` | 자막이 없는 음성·영상을 이 컴퓨터에서 받아써 자막(`.srt`)을 만듭니다. 파일을 밖으로 보내지 않습니다. 폴더를 통째로 줄 수도 있습니다 |
| `lnb text` | 자막을 30초마다 `[mm:ss]` 시각이 붙은 읽기 좋은 본문으로 바꿉니다. `--cues`는 자막 줄마다 정확한 시각 |
| `lnb frames` | 영상에서 판서·슬라이드 장면을 뽑습니다. 칠판을 지우기 직전처럼 화면이 크게 바뀌기 직전을 고릅니다 |
| `lnb pages` | 교재·강의록을 쪽 번호가 표시된 글로 만듭니다. 교재 인용 검사에 씁니다. EPUB은 쪽 대신 절 제목을 표시하고, `--section`으로 절 하나만 뽑습니다(다른 모델 검토에 근거로 붙일 때) |
| `lnb check` | 다 쓴 노트를 검사합니다. 인용이 자막·교재에 글자 그대로 있는지, 적은 시각·쪽이 맞는지(교재 노트의 `[9강 mm:ss]` 포함), 계산이 맞는지 |
| `lnb pdf` | `book-note` 꼴로 쓴 교재 노트를 인쇄용 PDF로 만듭니다. `--workbook`은 연습문제 학습지(문제마다 손으로 쓸 줄, 힌트·풀이는 뒤쪽 모음). pandoc과 Chrome이 필요합니다 |
| `lnb setup` | 받아쓰기 준비. 음성인식 모델을 받고 원본과 같은지 확인합니다 |
| `lnb doctor` | 필요한 바깥 프로그램과 모델이 있는지 점검합니다 |

명령마다 자세한 옵션은 `lnb <명령> --help`. 설치하지 않고 저장소에서 `python3 tools/<파일>.py`로 불러도 같게 실행됩니다. 파일 이름: `fetch.py` · `transcribe.py` · `vtt_text.py`(`text`) · `frames.py` · `pages.py` · `check_note.py`(`check`) · `pdf.py`(`pdf`). `setup`·`doctor`는 설치한 `lnb`로만 됩니다.

## 노트 쓰기

자세한 규칙은 [METHOD.md](../METHOD.md). 사람이 써도 AI에게 맡겨도 규칙은 같습니다.

1. **읽기** — `lnb text` 본문으로 흐름을 잡고, 인용할 곳은 `lnb text --cues`로 정확한 시각을 찾습니다. 판서는 장면 사진으로, 교재는 md로 바꾼 본문으로 읽습니다
2. **옮기기** — 인용은 글자 그대로 옮기고, 바로 뒤에 출처를 답니다

   | 출처 | 적는 법 | 검사 |
   |---|---|---|
   | 영상 | `"…" [Vision 00 01:47]` — 그 말이 시작되는 시각 | 자막과 대조 |
   | 교재 | ``"…" `Strang ILA §3.2 p.24` `` — 원본 책의 절·쪽 | `lnb pages` 본문과 대조 |
   | 판서 | 장면 시각 `mm:ss` | 사람이 사진과 대조 |

   판서·교재의 수식은 LaTeX로 옮깁니다. 읽기 애매한 글자는 추측하지 말고 `[원문 미확인]`을 달고, 노트 끝 「판독 불확실 모음」 표에 모읍니다
3. **설명 붙이기** — 원문에 없는 내 설명에는 `[외부 추론]`, 근거를 못 찾은 곳에는 `[정보 없음]`
4. **계산 심기** — 계산한 곳마다 검산식을 주석으로 남깁니다. 예: `<!-- 검산: F(1,2) + F(1,3) == F(5,6) -->` (`F`는 분수, `M([[1,2],[3,4]])`은 행렬)
5. **검사** — `lnb check 노트.md`가 통과할 때까지 고칩니다
6. **사람·다른 모델이 볼 것** — 판서·수식 옮김, 판독 불확실 모음, 번역, 개념이 맞는지는 검사기가 못 봅니다. 노트를 쓴 모델이 아닌 다른 모델에게 검토를 맡기고, 지적은 원문으로 확인합니다

## 교재·슬라이드·강의록

노트는 영상만으로 쓰지 않습니다. 교재, 슬라이드, 강의록 PDF도 md(글)로 바꿔 함께 읽습니다. 변환은 공개 도구를 씁니다.

```bash
# PDF → md (수식은 LaTeX). -s/-e는 0부터 세는 PDF 쪽. 필요한 쪽만 바꾸세요
mineru -p 교재.pdf -o 강의자료/md -s 40 -e 52 -b pipeline
# 오피스 문서(pptx·docx·xlsx) → md. 수식은 깨집니다 (수식이 있으면 PDF로 바꿔 MinerU로)
markitdown 슬라이드.pptx -o 강의자료/md/슬라이드.md
```

- [MinerU](https://github.com/opendatalab/MinerU)는 `-b pipeline` 방식이 기본 방식보다 훨씬 빠릅니다. [MarkItDown](https://github.com/microsoft/markitdown). 설치는 각 저장소 안내를 따릅니다
- **변환 결과를 그대로 믿지 마세요.** 한글 깨짐, 표 무너짐, 빈 수식(`$$ $$`)이 없는지 열어 보고, 노트에 옮긴 수식은 원본 쪽 그림과 대조합니다
- 몇 쪽만 급하게 바꿀 때는 큰 AI 모델(Claude·GPT·Gemini)에게 쪽 그림을 주고 옮기게 해도 됩니다. 이렇게 지시하세요:
  - 한 글자도 고치지 말 것
  - 읽기 애매하면 `[?]`
  - 식 번호 `(7)`은 수식 밖에
  - 쪽마다 `<!-- p.N (PDF M) -->`
- 교재 변환본은 저작물입니다. git 밖 자료 폴더에 두고 공개 저장소에 넣지 마세요

**교재 인용 검사.** 변환기는 쪽 번호를 남기지 않습니다. 그래서 `lnb pages`가 쪽 표시를 붙인 본문을 만들고, `lnb check`는 노트의 교재 인용을 그 쪽에서 찾습니다.

```bash
# MinerU 결과에서 (폴더 이름은 방식마다 다릅니다: pipeline이면 auto)
lnb pages 강의자료/md/교재/auto/교재_content_list.json --pdf-start 41 --offset 10 -o 강의자료/strang-ila.md
# 글자를 복사할 수 있는 PDF라면 MinerU 없이 바로
lnb pages 강의록.pdf --first 1 --last 30 -o 강의자료/강의록.md
# EPUB이면 쪽 대신 절 제목 표시. --section으로 절 하나만 (각주는 그 절이 부른 것만, --all-notes면 장 전부)
lnb pages 교재.epub --section "Training Data" -o 강의자료/절.md
```

- `--pdf-start`: 변환한 첫 쪽이 PDF로 몇 쪽인지(1부터)
- `--offset`: PDF 쪽과 책 쪽의 차이. 책 24쪽이 PDF 34쪽이면 `--offset 10`
- 만든 파일을 `check_note.json`에 등록합니다: `"books": {"Strang ILA": "~/강의자료/strang-ila.md"}`
- EPUB 결과에는 쪽 번호가 없어 `lnb check`의 쪽 대조에는 아직 쓸 수 없습니다. 다른 모델에게 노트 검토를 맡길 때 근거 원문으로 붙이는 데 씁니다
- 대조는 글자만 봅니다. 수식이 맞는지는 검산식으로 따로 확인합니다. 변환하지 않은 쪽, 번역한 문장, 너무 짧은 인용은 「교재 대조 불가」로 따로 세고 통과로 치지 않습니다

## 가지고 있는 녹음·영상 받아쓰기

```bash
lnb transcribe ~/강의 -o ~/강의자막 -l ko
```

- `~/강의` 안의 음성·영상을 하위 폴더까지 찾아 받아쓰고, `~/강의자막` 아래에 같은 폴더 구조로 자막을 만듭니다. 원래 폴더는 건드리지 않습니다. `-o`를 빼면 강의 파일 바로 옆에 만듭니다
- 자막 이름에 모델 이름이 들어갑니다. 예: `1강 (whisper large-v3-turbo-q5_0 vad-silero-v6.2.0).srt`
- **VAD가 기본으로 켜집니다.** 말소리가 있는 구간만 받아써서, 조용한 구간에 whisper가 "아 아 아 …" 같은 말을 지어내거나 30초 분량을 한 덩어리로 뭉치는 일을 막습니다. 30분 강의로 비교했을 때 VAD를 끈 쪽에만 이런 구간이 두 곳 생겼고, VAD를 켠 쪽이 더 빨리 끝났습니다. 끄려면 `--no-vad`(자막 이름에서 `vad`가 빠집니다)
- 도중에 멈춰도 같은 명령을 다시 치면 끝난 것은 건너뛰고 이어서 합니다. 다른 모델로 다시 하면 새 자막이 따로 생기고 예전 자막은 남습니다
- 실패한 파일은 끝에 모아 보여 주고 `~/강의자막/failed.txt`에도 적습니다

## 알아 둘 점

- **한국어 전용입니다.** 명령 안내, 노트 형식(접힘 제목·안내 문구·`[외부 추론]` 같은 표기), PDF 판형 모두 한국어 노트를 기준으로 만들었습니다. 강의·교재 원문은 어느 언어든 되지만, 노트는 한국어로 쓴다는 전제입니다
- **받아쓰기는 틀립니다.** 특히 전문용어(예: "선형대수"를 "선형태수"로)와 숫자. 받아쓴 자막을 인용할 때는 판서·교재와 맞춰 보세요
- **판서 장면 기준은 강의마다 다릅니다.** 펜으로 천천히 쓰는 강의는 화면 변화가 작아 장면이 적게 잡힙니다. 그래서 변화가 없어도 30초마다 한 장씩 채웁니다. 처음 쓰는 강좌는 `lnb frames --scores`로 기준을 맞춰 보세요
- 다른 음성인식 모델을 쓰려면 `~/.cache/whisper.cpp/`에 두거나, `WHISPER_MODEL=<파일 경로>` 또는 `lnb transcribe -m <파일 경로>`

---

## English

## Commands

| Command | What it does |
|---|---|
| `lnb fetch` | Downloads captions, plus video or audio if needed. **Read [Downloading responsibly](sources.md#downloading-responsibly) first.** |
| `lnb transcribe` | Transcribes audio or video on this machine when a lecture has no captions. Nothing is uploaded. Accepts a whole folder: `lnb transcribe ~/lectures -o ~/captions` mirrors its subfolders, names each file after the model, and resumes where it stopped. |
| `lnb text` | Turns captions into readable text with a `[mm:ss]` time every 30 seconds; `--cues` gives exact times. |
| `lnb frames` | Picks board and slide frames just before each large change, such as a full board before erasing. |
| `lnb pages` | Turns a textbook or handout into text marked with page numbers, for quote checking. An EPUB gets section-title markers instead of pages; `--section` extracts one section (to attach as the source when another model reviews a note). |
| `lnb check` | Checks a finished note: quotes match the captions or textbook word for word, times and pages are right (including `[9강 mm:ss]` stamps in textbook notes), and calculations hold. |
| `lnb pdf` | Prints a textbook note written in the `book-note` format to PDF; `--workbook` makes an exercise workbook (lines to write on, hints and solutions collected at the back). Needs pandoc and Chrome. |
| `lnb setup` | Prepares transcription: downloads the speech model and verifies it. |
| `lnb doctor` | Checks for the external programs and the model. |

Each command has `lnb <command> --help`. Without installing, run `python3 tools/<file>.py` from the repository: `fetch.py`, `transcribe.py`, `vtt_text.py` (`text`), `frames.py`, `pages.py`, `check_note.py` (`check`), `pdf.py` (`pdf`). `setup` and `doctor` need the installed `lnb`.

## Writing a note

1. **Read** the text from `lnb text`; find exact times with `--cues`.
2. **Quote** verbatim, followed by the source: video `"…" [Vision 00 01:47]`, textbook ``"…" `Strang ILA §3.2 p.24` ``, or board frame `mm:ss`. Mark unclear readings `[원문 미확인]` (unverified) instead of guessing.
3. **Explain**: tag your own explanations `[외부 추론]` (outside inference) and points with no source `[정보 없음]` (not in source).
4. **Embed checks** for calculations, such as `<!-- 검산: F(1,2) + F(1,3) == F(5,6) -->` (`F` is a fraction, `M(...)` a matrix).
5. **Check** with `lnb check note.md` until it passes.
6. **Review**: board math, translations and correctness are beyond the checker; have a different model review them and verify its points against the source.

**Textbooks and slides**: convert them to md with [MinerU](https://github.com/opendatalab/MinerU) (PDF; `-b pipeline` is much faster) or [MarkItDown](https://github.com/microsoft/markitdown) (Office files). Converters drop page numbers, so run `lnb pages` on MinerU's `*_content_list.json` or on a PDF with selectable text, and register the result under `books` in `check_note.json`. An EPUB goes to `lnb pages` directly: it gets section-title markers instead of pages, and `--section "title"` extracts one section with the footnotes it cites; without page numbers it cannot be used for page matching yet, but it serves as the source text when another model reviews a note. Do not trust conversions blindly, and keep converted textbooks out of public repositories.

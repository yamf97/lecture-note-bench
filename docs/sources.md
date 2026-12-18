# 자료 받기와 받아쓰기 모델 · Downloading and transcription

[English](#english) · [← README](../README.md)

## 자료를 받을 때

`lnb fetch`는 영상 사이트(YouTube 등)에서 자막·영상·음성을 받습니다. **받을 권리가 있거나 허락된 자료에만** 쓰세요.

- 예: 이 저장소의 Strang 강의처럼 내려받기와 재사용을 허락한 강의(MIT OpenCourseWare, CC BY-NC-SA), 직접 만든 영상, 저작권자가 허락한 영상
- 사이트 이용약관과 각 영상의 라이선스를 지키는 것은 쓰는 사람의 책임입니다
- 받은 자막·영상·장면 사진은 개인 공부에만 쓰고 다시 배포하지 마세요
- `lnb fetch`는 일부러 천천히 받습니다. 강의 하나에 요청 한 번, 요청 사이 20–40초 대기, 사이트가 막으면 즉시 멈춥니다(종료 코드 2). 다시 실행하면 받지 못한 강의부터 이어받습니다. 사이트에 부담을 주지 않기 위한 것이니 우회하지 마세요
- 재생목록을 한꺼번에 받으려면 강좌 폴더에 `fetch.json`을 둡니다. 형식은 `lnb fetch --help`

`text`·`transcribe`·`frames`·`check`는 이미 가진 파일만 다룹니다.

## 받아쓰기에 쓰는 프로그램 — Whisper

- **무엇인가:** 말소리를 글자로 바꾸는 음성인식 모델입니다. OpenAI가 만들어 공개했고, 한국어·영어를 포함한 여러 언어를 받아씁니다
- **공개 형식:** 코드와 모델 모두 MIT 라이선스입니다. 누구나 무료로 내려받아 쓰고 고칠 수 있습니다
- **whisper-cli:** 원래 Whisper는 Python으로 실행합니다. lnb는 ggml-org가 이를 C/C++로 다시 만든 [whisper.cpp](https://github.com/ggml-org/whisper.cpp)(MIT)를 씁니다. Python 환경 없이 `brew install whisper-cpp` 한 줄로 설치되고, 맥에서 가볍게 실행됩니다. whisper-cli는 그 안에 든 명령 이름입니다
- **왜 필요한가:** YouTube 강의는 자막을 받으면 되지만, 가지고 있는 녹음·영상 파일에는 자막이 없습니다. 노트에 옮긴 말이 강의에 정말 있는지 확인하려면 시각이 붙은 대본이 필요해서, 그 대본을 만드는 데 씁니다
- **어디서 실행되나:** 이 컴퓨터 안에서만 실행되고 음성은 밖으로 나가지 않습니다. 인터넷은 모델을 처음 받을 때만 씁니다
- **`lnb setup`이 받는 모델:** OpenAI의 large-v3-turbo를 whisper.cpp용으로 바꾸고 크기를 줄인 파일(`ggml-large-v3-turbo-q5_0.bin`, 약 574MB)입니다. 정확도는 조금 낮아지지만 맥에서 쓰기에 알맞습니다. 함께 받는 **VAD 모델**(`ggml-silero-v6.2.0.bin`, 약 0.9MB)은 녹음에서 말소리가 있는 구간만 골라 줍니다
- **쓰는 법:** 파일 하나는 `lnb transcribe 강의.mp4 -l ko`, 폴더 통째는 `lnb transcribe ~/강의 -o ~/강의자막 -l ko`. 자세한 것은 [사용 안내 「가지고 있는 녹음·영상 받아쓰기」](guide.md#가지고-있는-녹음영상-받아쓰기)

---

## English

## Downloading responsibly

Use `lnb fetch` only for material you have the right or permission to download, such as CC-licensed OCW lectures or your own videos. Follow each site's terms and each video's license, and do not redistribute what you download. `lnb fetch` is deliberately slow (one request per lecture, 20–40 s between requests, stops at once if blocked) to spare the site; do not work around it.

## Transcription — Whisper

Whisper is OpenAI's speech-recognition model, released with its code under MIT. lnb runs it through [whisper.cpp](https://github.com/ggml-org/whisper.cpp) (ggml-org, MIT), a C/C++ reimplementation installed with `brew install whisper-cpp` that needs no Python environment; `whisper-cli` is its command. It is used to make timestamped transcripts for recordings that have no captions, so quotes in a note can be checked. It runs on this computer only; nothing is uploaded. `lnb setup` downloads `ggml-large-v3-turbo-q5_0.bin` (about 574 MB), a size-reduced build of large-v3-turbo, and the Silero VAD model (about 0.9 MB). VAD is on by default: only speech is transcribed, which stops whisper from inventing text ("ah ah ah …") in quiet stretches. Turn it off with `--no-vad`.

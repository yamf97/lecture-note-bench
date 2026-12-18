# 실험: 모델 다섯 개 비교 · Experiment

[English](#english) · [← README](../README.md)

Gilbert Strang의 MIT OCW 강의 *A 2020 Vision of Linear Algebra* 00번 영상(4분)으로, 같은 지시서를 누구나 내려받아 쓸 수 있는 공개 모델 다섯 개에 보내고, 결과를 모델 이름을 가린 채 읽어 비교했습니다.

| 라벨 | 모델 | 읽어 본 평가 | 검사기가 찾은 문제 |
|---|---|---|---|
| E | qwen/qwen3.8-27b | 가장 나음 | 0 |
| A | qwen/qwen3.5-122b-a10b | 두 번째 | 3 |
| D | qwen/qwen3.6-35b-a3b | A와 비슷 | 3 |
| B | qwen/qwen3.8-flash | 수식이 제대로 표시되지 않음 | 2 |
| C | openai/gpt-oss-120b | 가장 부족 | 1 |

「검사기가 찾은 문제」는 `lnb check`가 원문·시각·계산과 맞지 않는다고 찾은 줄의 수입니다.

- 다섯 모델 모두 노트의 틀은 채웠습니다. 남은 흠은 뜻을 바꿔 옮긴 인용, 근거보다 먼저 나온 결론, 형식 위반처럼 **사람이 읽어야 잡히는 것**이었습니다
- 가장 작은 27B 모델이 가장 나았습니다. 모델 크기와 노트 품질이 비례하지 않았습니다
- 과제 하나, 모델마다 한 번씩 돌린 결과라 결론이 아니라 관찰입니다

| 위치 | 내용 |
|---|---|
| `experiments/2026-09-22_vision00_directive-prompt.md` | 모델에 보낸 지시서 |
| `experiments/results/A.md` ~ `E.md` | 다섯 모델이 쓴 노트. 어느 모델인지는 `labels.json` |
| `experiments/2026-09-23_blind-read.md` | 이름을 가리고 읽은 소감, 이름 공개, 원문과 대조한 문제점, 결론 |
| `lectures/Strang_2020_vision_LA/` | 검사에 쓰는 00번 영상 자막 |

같은 지시서를 다른 모델에 보내려면 `tools/run_gateway.py`를 씁니다(`lnb`에는 넣지 않은 실험용 도구, `OPENROUTER_API_KEY` 필요). API 키는 환경변수·설정 파일에서만 읽고 출력하지 않습니다.

```bash
python3 tools/run_gateway.py --base-url https://openrouter.ai/api/v1 \
  --model qwen/qwen3.8-27b --reasoning high --stream \
  --prompt experiments/2026-09-22_vision00_directive-prompt.md \
  --out experiments/results/new.md
```

---

## English

Five open models received the same instructions for a note on Gilbert Strang's *A 2020 Vision of Linear Algebra*, video 00 (MIT OCW), and I read the results with the model names hidden. The smallest, `qwen/qwen3.8-27b`, did best; size did not track quality. All five filled the structure, and the remaining flaws (paraphrased quotes, conclusions before evidence, format errors) were the kind a human reader has to catch. One task, one run per model: an observation, not a conclusion. Details are in `experiments/` (Korean).

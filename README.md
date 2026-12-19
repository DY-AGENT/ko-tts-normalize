# ko-tts-normalize

[![tests](https://github.com/DY-AGENT/ko-tts-normalize/actions/workflows/test.yml/badge.svg)](https://github.com/DY-AGENT/ko-tts-normalize/actions/workflows/test.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**Make Korean text-to-speech read numbers correctly: `사과 3개` → `사과 세 개`, not `사과 삼 개`.**

Korean uses two number systems, and which one is right depends on the word that follows. Many TTS engines and LLM voice pipelines get this wrong, so the voice says "삼 개", "육월" or "공일공 다시 일이삼사" where a person would say "세 개", "유월" and "공일공 일이삼사". `ko-tts-normalize` rewrites the numbers in a sentence into the words a Korean speaker would actually say, before the text reaches the TTS model.

```python
>>> from ko_tts_normalize import normalize
>>> normalize("회의는 2026-12-13 15:30, 참석자 21명, 회비 12,500원입니다.")
'회의는 이천이십육 년 십이월 십삼 일 열다섯 시 삼십 분, 참석자 스물한 명, 회비 만이천오백 원입니다.'
```

- No dependencies, Python 3.10+, pure functions
- Native vs Sino-Korean chosen by the counter: `3개 → 세 개`, `3개월 → 삼 개월`, `20살 → 스무 살`, `1번째 → 첫 번째`
- Dates and times: `2026. 6. 1.`, `2026-12-13`, `15:30`, `09:05:07`, `6월 → 유월`, `10월 → 시월`
- Money: `12,500원`, `$20`, `₩5,000`, `€3.5`
- Units: `5kg`, `3.5 L`, `256GB`, `50%`, `-5℃`, `100km/h → 시속 백 킬로미터`
- Ranges: `3~5개 → 세 개에서 다섯 개`
- Phone numbers digit by digit: `010-1234-5678`, `1588-1234`; leading zeros: `007 → 공공칠`
- Standard spacing between a number and its counter (`세 개`, `십 년`), month names kept as one word (`십이월`)

## 한국어 소개

한국어 음성 합성(TTS)이 숫자를 잘못 읽는 문제를 고치는 작은 라이브러리입니다. 숫자 뒤에 오는 말(단위·세는 말)을 보고 고유어(한, 두, 세…)로 읽을지 한자어(일, 이, 삼…)로 읽을지 정합니다. 날짜·시각·돈·단위·전화번호도 사람이 읽는 대로 바꿉니다. TTS 모델에 글을 넣기 직전에 `normalize()` 한 번만 부르면 됩니다.

## Install

```bash
pip install git+https://github.com/DY-AGENT/ko-tts-normalize
```

Command line:

```console
$ ko-tts-normalize "사과 3개와 배 21개"
사과 세 개와 배 스물한 개
$ cat script.txt | ko-tts-normalize > script_for_tts.txt
```

## Examples

| Input | Output |
| --- | --- |
| 강아지 1마리, 학생 20명 | 강아지 한 마리, 학생 스무 명 |
| 3시간 동안, 3개월 동안 | 세 시간 동안, 삼 개월 동안 |
| 1번째, 11번째 | 첫 번째, 열한 번째 |
| 123개 | 백스물세 개 |
| 6~8월 | 유월에서 팔월 |
| 3시 15분 | 세 시 십오 분 |
| 원주율은 3.14 | 원주율은 삼 점 일사 |
| 10000명, 1억 2천만 | 만 명, 일억 이천만 |
| 02-123-4567 | 공이 일이삼 사오육칠 |

## Customize

Counters are context-dependent: `3번` is usually "세 번" (three times) but "삼 번 출구" is Sino. The defaults pick the more common reading; adjust them for your text:

```python
from ko_tts_normalize import Normalizer, NATIVE_COUNTERS, SINO_COUNTERS, UNITS

n = Normalizer(
    native_counters=NATIVE_COUNTERS | {"게임", "세트"},
    sino_counters=SINO_COUNTERS | {"번"},          # move 번 to Sino
    units={**UNITS, "kg": "킬로"},                  # shorter spoken unit
)
n.normalize("3세트 5kg")   # '세 세트 오 킬로'
```

The number functions are exported too: `sino(12345)`, `native(21, attributive=True)`, `digits("010")`, `decimal("3.14")`, `month(6)`.

## Known limits

- It does not understand meaning. `3번` (times vs. number), `4대` (four cars vs. "the four great…"), and numbers inside names (`RTX 5060`) follow fixed rules.
- English words, abbreviations and symbols other than the listed units are left as they are.
- Times are read with the hour as written (`15:30 → 열다섯 시`); `오후 세 시` style is not inferred.

Issues with sentences it reads wrongly are welcome; please include the input and what a speaker would say.

## License

MIT

"""Read numbers the way Korean speakers say them.

Two number systems are in use:
* Sino-Korean (일, 이, 삼 …) for money, dates, minutes, measurements;
* native Korean (하나, 둘, 셋 … / 한, 두, 세 before a counter) for counting
  things, people, hours, age, and so on, up to 99.
"""

from __future__ import annotations

_SINO_DIGITS = ["", "일", "이", "삼", "사", "오", "육", "칠", "팔", "구"]
_SMALL_UNITS = ["", "십", "백", "천"]
_LARGE_UNITS = ["", "만", "억", "조", "경", "해"]
_DIGIT_NAMES = ["영", "일", "이", "삼", "사", "오", "육", "칠", "팔", "구"]

_NATIVE_ONES = ["", "하나", "둘", "셋", "넷", "다섯", "여섯", "일곱", "여덟", "아홉"]
_NATIVE_ONES_ATTR = ["", "한", "두", "세", "네", "다섯", "여섯", "일곱", "여덟", "아홉"]
_NATIVE_TENS = ["", "열", "스물", "서른", "마흔", "쉰", "예순", "일흔", "여든", "아흔"]


def sino(n: int) -> str:
    """Sino-Korean reading of an integer: 12345 -> 만이천삼백사십오."""
    if n < 0:
        return "마이너스 " + sino(-n)
    if n == 0:
        return "영"
    if n >= 10 ** (4 * len(_LARGE_UNITS)):
        return digits(str(n))
    parts = []
    group_index = 0
    while n > 0:
        group = n % 10000
        if group:
            text = _sino_group(group)
            # "만" not "일만"; but "일억", "일조" keep the 일
            if group == 1 and group_index == 1:
                text = ""
            parts.append(text + _LARGE_UNITS[group_index])
        n //= 10000
        group_index += 1
    return "".join(reversed(parts))


def _sino_group(n: int) -> str:
    out = []
    for pos in range(3, -1, -1):
        d = (n // 10 ** pos) % 10
        if d == 0:
            continue
        if d == 1 and pos > 0:
            out.append(_SMALL_UNITS[pos])  # 십, 백, 천 without 일
        else:
            out.append(_SINO_DIGITS[d] + _SMALL_UNITS[pos])
    return "".join(out)


def native(n: int, attributive: bool = False) -> str:
    """Native Korean reading for 1..99; larger numbers use Sino hundreds.

    attributive=True gives the form used before a counter (한 개, 스무 살).
    """
    if n <= 0:
        return sino(n)
    if n >= 100:
        rest = n % 100
        return sino(n - rest) + (native(rest, attributive) if rest else "")
    tens, ones = divmod(n, 10)
    if attributive:
        if ones == 0:
            return "스무" if tens == 2 else _NATIVE_TENS[tens]
        return _NATIVE_TENS[tens] + _NATIVE_ONES_ATTR[ones]
    return _NATIVE_TENS[tens] + _NATIVE_ONES[ones]


def digits(text: str, zero: str = "공") -> str:
    """Digit by digit: '010' -> 공일공. Non-digits are dropped."""
    names = list(_DIGIT_NAMES)
    names[0] = zero
    return "".join(names[int(ch)] for ch in text if ch.isdigit())


def decimal(text: str) -> str:
    """'3.14' -> 삼 점 일사, '-0.5' -> 마이너스 영 점 오."""
    neg = text.startswith("-")
    text = text.lstrip("+-").replace(",", "")
    whole, _, frac = text.partition(".")
    out = sino(int(whole or "0"))
    if frac:
        out += " 점 " + digits(frac, zero="영")
    return ("마이너스 " if neg else "") + out


def month(n: int) -> str:
    """Month names: 6 -> 유월, 10 -> 시월, others Sino + 월."""
    return {6: "유월", 10: "시월"}.get(n, sino(n) + "월")

"""Turn numbers, dates, times, money and units in Korean text into words."""

from __future__ import annotations

import re
from typing import Iterable, Optional

from .numbers import decimal, digits, month, native, sino

# Counters read with native numbers (한 개, 두 명, 세 시). Longest match wins,
# so 개월 / 개국 (Sino) are listed separately and beat 개.
NATIVE_COUNTERS = {
    "개", "명", "마리", "살", "시", "시간", "번", "잔", "병", "권", "장", "대", "벌", "켤레",
    "송이", "그루", "채", "척", "군데", "가지", "달", "곳", "통", "줄", "쌍", "봉지", "사람",
    "그릇", "접시", "판", "모금", "알", "자루", "포기", "덩어리", "조각", "방울", "걸음", "바퀴",
    "번째", "째", "개째",
}

# Counters that look native but are Sino (listed so the longer form matches).
SINO_COUNTERS = {
    "개월", "개국", "개년", "번지", "번호", "번길", "년", "월", "일", "분", "초", "원", "층", "호", "회", "세",
    "학년", "점", "등", "도", "주", "주년", "주일", "인분", "인", "킬로", "퍼센트", "프로", "배", "위", "차", "편",
}

# Latin / symbol units -> Korean reading (read with Sino numbers).
UNITS = {
    "km": "킬로미터", "cm": "센티미터", "mm": "밀리미터", "m": "미터",
    "kg": "킬로그램", "mg": "밀리그램", "g": "그램",
    "L": "리터", "l": "리터", "mL": "밀리리터", "ml": "밀리리터",
    "TB": "테라바이트", "GB": "기가바이트", "MB": "메가바이트", "KB": "킬로바이트",
    "GHz": "기가헤르츠", "MHz": "메가헤르츠", "Hz": "헤르츠",
    "kW": "킬로와트", "W": "와트", "V": "볼트", "mAh": "밀리암페어시",
    "%": "퍼센트", "℃": "도", "°C": "도", "°": "도", "℉": "화씨 도", "°F": "화씨 도",
    "fps": "프레임", "px": "픽셀", "x": "배",
    "min": "분", "ms": "밀리초", "kcal": "킬로칼로리", "cal": "칼로리",
}

CURRENCY_PREFIX = {"₩": "원", "$": "달러", "€": "유로", "¥": "엔", "£": "파운드"}

_NUM = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?"


def _alternation(words: Iterable[str]) -> str:
    return "|".join(re.escape(w) for w in sorted(set(words), key=len, reverse=True))


class Normalizer:
    """Configurable normalizer. ``normalize(text)`` uses a default instance."""

    def __init__(self, native_counters: Optional[Iterable[str]] = None,
                 sino_counters: Optional[Iterable[str]] = None,
                 units: Optional[dict] = None, phone_zero: str = "공"):
        self.native_counters = set(NATIVE_COUNTERS if native_counters is None else native_counters)
        self.sino_counters = set(SINO_COUNTERS if sino_counters is None else sino_counters)
        self.units = dict(UNITS if units is None else units)
        self.phone_zero = phone_zero
        self._compile()

    def _compile(self) -> None:
        hangul_units = _alternation(self.native_counters | self.sino_counters)
        latin_units = _alternation(self.units)
        # Latin units must not be followed by another ASCII letter ("5min" is not "5m" + "in").
        unit = rf"(?P<hunit>{hangul_units})|(?P<lunit>{latin_units})(?![A-Za-z])"
        self._number_re = re.compile(
            rf"(?P<neg>(?<![\w)])-)?(?P<num>{_NUM})(?P<sp>[ \t]?)(?:{unit})?"
        )
        self._range_re = re.compile(
            rf"(?P<a>{_NUM})\s*[~∼〜]\s*(?P<b>{_NUM})(?P<sp>[ \t]?)(?:{unit})?"
        )
        currency = "".join(re.escape(c) for c in CURRENCY_PREFIX)
        self._currency_re = re.compile(rf"(?P<cur>[{currency}])\s?(?P<num>{_NUM})")

    # ------------------------------------------------------------------
    def normalize(self, text: str) -> str:
        text = _PHONE_RE.sub(lambda m: " ".join(digits(p, self.phone_zero) for p in m.group(0).split("-")), text)
        text = _DATE_RE.sub(self._date, text)
        text = _TIME_RE.sub(self._time, text)
        text = _SPEED_RE.sub(lambda m: f"시속 {self._read(m.group('num'), None)} 킬로미터", text)
        text = self._currency_re.sub(lambda m: f"{self._read(m.group('num'), None)} {CURRENCY_PREFIX[m.group('cur')]}", text)
        text = self._range_re.sub(self._range, text)
        text = self._number_re.sub(self._number, text)
        return text

    def _date(self, m: re.Match) -> str:
        y, mo, d = int(m.group("y")), int(m.group("m")), int(m.group("d"))
        if not (1 <= mo <= 12 and 1 <= d <= 31):
            return m.group(0)
        return f"{sino(y)} 년 {month(mo)} {sino(d)} 일"

    def _time(self, m: re.Match) -> str:
        h, mi = int(m.group("h")), int(m.group("mi"))
        if h > 24 or mi > 59:
            return m.group(0)
        out = f"{native(h, attributive=True) if h else '영'} 시"
        if mi:
            out += f" {sino(mi)} 분"
        if m.group("s") and int(m.group("s")):
            out += f" {sino(int(m.group('s')))} 초"
        return out

    def _unit_text(self, m: re.Match) -> tuple[Optional[str], str]:
        """(counter-or-unit as written, how it is read)."""
        if m.group("hunit"):
            return m.group("hunit"), m.group("hunit")
        if m.group("lunit"):
            return m.group("lunit"), self.units[m.group("lunit")]
        return None, ""

    def _read(self, num: str, unit: Optional[str]) -> str:
        """Read ``num`` as it would be said before ``unit``."""
        clean = num.replace(",", "")
        if "." in clean:
            return decimal(clean)
        if len(clean) > 1 and clean.startswith("0"):
            return digits(clean, zero="공")
        n = int(clean)
        if unit == "월":
            return month(n)[:-1] if n in (6, 10) else sino(n)
        if unit in ("번째", "째") and n == 1:
            return "첫"
        if unit in self.native_counters and unit not in self.sino_counters and n > 0:
            return native(n, attributive=True)
        return sino(n)

    def _number(self, m: re.Match) -> str:
        raw_unit, spoken_unit = self._unit_text(m)
        reading = self._read(m.group("num"), raw_unit)
        if m.group("neg"):
            reading = "마이너스 " + reading
        if raw_unit is None:
            return reading + m.group("sp")
        return reading + self._sep(m, raw_unit) + spoken_unit

    def _range(self, m: re.Match) -> str:
        raw_unit, spoken_unit = self._unit_text(m)
        a = self._read(m.group("a"), raw_unit)
        b = self._read(m.group("b"), raw_unit)
        if raw_unit is None:
            return f"{a}에서 {b}" + m.group("sp")
        sep = self._sep(m, raw_unit)
        return f"{a}{sep}{spoken_unit}에서 {b}{sep}{spoken_unit}"

    @staticmethod
    def _sep(m: re.Match, raw_unit: str) -> str:
        # Standard spacing: a counter is written apart from a number in
        # Hangul (세 개, 십 년). Month names stay one word (유월, 십이월).
        if raw_unit == "월":
            return ""
        return m.group("sp") or " "


_PHONE_RE = re.compile(r"(?<![\d-])(?:0\d{1,2}-\d{3,4}-\d{4}|1[5-9]\d{2}-\d{4})(?![\d-])")
_DATE_RE = re.compile(r"(?<!\d)(?P<y>\d{4})(?P<sep>[-/]|\.\s?)(?P<m>\d{1,2})(?P=sep)(?P<d>\d{1,2})(?![\d.]\d)")
_TIME_RE = re.compile(r"(?<![\d:])(?P<h>\d{1,2}):(?P<mi>\d{2})(?::(?P<s>\d{2}))?(?![\d:])")
_SPEED_RE = re.compile(rf"(?:시속\s*)?(?P<num>{_NUM})\s?(?:km/h|㎞/h|kph)(?![A-Za-z])")

_DEFAULT: Optional[Normalizer] = None


def normalize(text: str) -> str:
    """Normalize ``text`` with the default rules."""
    global _DEFAULT
    if _DEFAULT is None:
        _DEFAULT = Normalizer()
    return _DEFAULT.normalize(text)

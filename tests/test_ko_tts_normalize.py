import os
import subprocess
import sys
import unittest

from ko_tts_normalize import Normalizer, decimal, digits, month, native, normalize, sino

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class NumberTests(unittest.TestCase):
    def test_sino(self):
        cases = {
            0: "영", 1: "일", 10: "십", 11: "십일", 20: "이십", 100: "백", 101: "백일", 110: "백십",
            1000: "천", 1001: "천일", 1234: "천이백삼십사", 10000: "만", 10001: "만일", 11000: "만천",
            12500: "만이천오백", 100000: "십만", 110000: "십일만", 1000000: "백만", 20260000: "이천이십육만",
            100000000: "일억", 120000000: "일억이천만", 1000000000000: "일조", 2026: "이천이십육",
        }
        for n, want in cases.items():
            self.assertEqual(sino(n), want, n)
        self.assertEqual(sino(-5), "마이너스 오")

    def test_native(self):
        self.assertEqual(native(1), "하나")
        self.assertEqual(native(1, attributive=True), "한")
        self.assertEqual(native(20), "스물")
        self.assertEqual(native(20, attributive=True), "스무")
        self.assertEqual(native(21, attributive=True), "스물한")
        self.assertEqual(native(34, attributive=True), "서른네")
        self.assertEqual(native(99), "아흔아홉")
        self.assertEqual(native(100, attributive=True), "백")
        self.assertEqual(native(123, attributive=True), "백스물세")
        self.assertEqual(native(220, attributive=True), "이백스무")

    def test_digits_decimal_month(self):
        self.assertEqual(digits("010"), "공일공")
        self.assertEqual(digits("2-0", zero="영"), "이영")
        self.assertEqual(decimal("3.14"), "삼 점 일사")
        self.assertEqual(decimal("0.05"), "영 점 영오")
        self.assertEqual(decimal("-1.5"), "마이너스 일 점 오")
        self.assertEqual(month(6), "유월")
        self.assertEqual(month(10), "시월")
        self.assertEqual(month(12), "십이월")


class NormalizeTests(unittest.TestCase):
    def check(self, cases):
        for text, want in cases:
            self.assertEqual(normalize(text), want, text)

    def test_native_counters(self):
        self.check([
            ("사과 3개와 배 21개", "사과 세 개와 배 스물한 개"),
            ("학생 20명", "학생 스무 명"),
            ("강아지 1마리", "강아지 한 마리"),
            ("올해 25살", "올해 스물다섯 살"),
            ("2시간씩", "두 시간씩"),
            ("4번 시도", "네 번 시도"),
            ("1번째, 2번째, 11번째", "첫 번째, 두 번째, 열한 번째"),
            ("123개", "백스물세 개"),
        ])

    def test_sino_counters(self):
        self.check([
            ("3개월 동안", "삼 개월 동안"),
            ("5개국", "오 개국"),
            ("10년", "십 년"),
            ("15분", "십오 분"),
            ("3층", "삼 층"),
            ("2배", "이 배"),
            ("30세", "삼십 세"),
            ("101호", "백일 호"),
        ])

    def test_money(self):
        self.check([
            ("12,500원", "만이천오백 원"),
            ("100000원", "십만 원"),
            ("$20", "이십 달러"),
            ("₩5,000", "오천 원"),
            ("€3.5", "삼 점 오 유로"),
        ])

    def test_dates_and_times(self):
        self.check([
            ("2026-12-13", "이천이십육 년 십이월 십삼 일"),
            ("2026. 6. 1.", "이천이십육 년 유월 일 일."),
            ("2026/10/09", "이천이십육 년 시월 구 일"),
            ("2026년 12월 13일", "이천이십육 년 십이월 십삼 일"),
            ("6월과 10월", "유월과 시월"),
            ("15:30", "열다섯 시 삼십 분"),
            ("09:05:07", "아홉 시 오 분 칠 초"),
            ("3시 15분", "세 시 십오 분"),
            ("12:00", "열두 시"),
        ])

    def test_units_and_symbols(self):
        self.check([
            ("5kg", "오 킬로그램"),
            ("3.5 L", "삼 점 오 리터"),
            ("256GB", "이백오십육 기가바이트"),
            ("50% 할인", "오십 퍼센트 할인"),
            ("-5℃", "마이너스 오 도"),
            ("시속 100km/h", "시속 백 킬로미터"),
            ("100km/h로", "시속 백 킬로미터로"),
            ("5min", "오 분"),
            ("3.14", "삼 점 일사"),
        ])

    def test_ranges(self):
        self.check([
            ("3~5개", "세 개에서 다섯 개"),
            ("6~8월", "유월에서 팔월"),
            ("10~20", "십에서 이십"),
            ("1 ~ 2kg", "일 킬로그램에서 이 킬로그램"),
        ])

    def test_phone_and_leading_zero(self):
        self.check([
            ("010-1234-5678로 연락", "공일공 일이삼사 오육칠팔로 연락"),
            ("02-123-4567", "공이 일이삼 사오육칠"),
            ("1588-1234번으로", "일오팔팔 일이삼사번으로"),
            ("007 요원", "공공칠 요원"),
        ])

    def test_leaves_other_text_alone(self):
        self.check([
            ("숫자가 없는 문장", "숫자가 없는 문장"),
            ("3-5", "삼-오"),
            ("Version 2", "Version 이"),
        ])

    def test_hyphen_is_not_minus_after_word(self):
        self.assertEqual(normalize("A-1"), "A-일")
        self.assertEqual(normalize("(3)-2"), "(삼)-이")

    def test_custom_counters(self):
        n = Normalizer(native_counters={"개", "판"} | {"게임"})
        self.assertEqual(n.normalize("3게임"), "세 게임")
        from ko_tts_normalize import SINO_COUNTERS
        n3 = Normalizer(sino_counters=SINO_COUNTERS | {"번"})
        self.assertEqual(n3.normalize("3번 출구"), "삼 번 출구")
        n2 = Normalizer(units={"kg": "킬로"})
        self.assertEqual(n2.normalize("5kg"), "오 킬로")

    def test_cli(self):
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH=ROOT)
        out = subprocess.run([sys.executable, "-m", "ko_tts_normalize", "사과 3개"], capture_output=True,
                             env=env, cwd=ROOT).stdout.decode("utf-8").strip()
        self.assertEqual(out, "사과 세 개")


if __name__ == "__main__":
    unittest.main()

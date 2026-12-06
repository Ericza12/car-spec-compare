"""car_compare 单元测试：优胜判定、差值计算、none 项不判优胜。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from car_compare import determine_winner, fmt_num, load_car, top_differences


class TestDetermineWinner(unittest.TestCase):
    def test_higher_wins(self):
        self.assertEqual(determine_winner([700, 634], "higher"), 0)
        self.assertEqual(determine_winner([634, 700], "higher"), 1)

    def test_lower_wins(self):
        self.assertEqual(determine_winner([21.59, 23.55], "lower"), 0)
        self.assertEqual(determine_winner([6.1, 5.28], "lower"), 1)

    def test_none_never_wins(self):
        self.assertIsNone(determine_winner([4997, 4720], "none"))
        self.assertIsNone(determine_winner([4720, 4997], "none"))

    def test_tie_no_winner(self):
        self.assertIsNone(determine_winner([200, 200], "higher"))

    def test_missing_value_ignored(self):
        self.assertIsNone(determine_winner([700, None], "higher"))
        self.assertEqual(determine_winner([None, 634, 700], "higher"), 2)


class TestFmtNum(unittest.TestCase):
    def test_integer(self):
        self.assertEqual(fmt_num(700), "700")
        self.assertEqual(fmt_num(700.0), "700")

    def test_decimal(self):
        self.assertEqual(fmt_num(21.59), "21.59")
        self.assertEqual(fmt_num(0.82), "0.82")
        self.assertEqual(fmt_num(6.1), "6.1")


class TestTopDifferences(unittest.TestCase):
    def _cars(self):
        base = Path(__file__).resolve().parent.parent / "data"
        return [load_car(base / "su7-standard.json"),
                load_car(base / "model3-rwd.json")]

    def test_diff_values(self):
        cars = self._cars()
        keys = list(cars[0]["specs"].keys())
        # 放开条数上限，验证差值计算本身
        diffs = top_differences(cars, keys, limit=20)
        joined = "\n".join(diffs)
        # 续航差 700-634=66 km，售价差 23.55-21.59=1.96 万元
        self.assertIn("66 km", joined)
        self.assertIn("1.96", joined)

    def test_diff_count_within_3_to_5(self):
        cars = self._cars()
        keys = list(cars[0]["specs"].keys())
        diffs = top_differences(cars, keys)
        self.assertTrue(3 <= len(diffs) <= 5)

    def test_none_items_not_in_differences(self):
        cars = self._cars()
        keys = list(cars[0]["specs"].keys())
        diffs = top_differences(cars, keys)
        joined = "\n".join(diffs)
        # 车长/车宽/车高是 none 项，不应出现在差异要点里
        self.assertNotIn("车长", joined)
        self.assertNotIn("车宽", joined)
        self.assertNotIn("车高", joined)


if __name__ == "__main__":
    unittest.main()

import csv
from pathlib import Path
import tempfile
import unittest

from scripts import review


ROOT = Path(__file__).resolve().parents[1]
HEADER = ["主题编号", "主题输入", "版本", *review.DIMS, "评审依据", "硬伤"]


def sample(version, points, defect="", topic="01", label="松林"):
    return [topic, label, version, *points, "评审记录", defect]


class ReviewTests(unittest.TestCase):
    def calculate(self, rows):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.csv"
            with path.open("w", newline="", encoding="utf-8-sig") as stream:
                csv.writer(stream).writerows([HEADER, *rows])
            return review.report(*review.read(path))

    def test_example_selects_different_versions_and_separates_groups(self):
        text = review.report(*review.read(ROOT / "examples/scores.csv"))
        self.assertEqual(text + "\n", (ROOT / "examples/review.md").read_text(encoding="utf-8"))
        self.assertIn("V2 候选", text)
        self.assertIn("V3 候选", text)
        self.assertIn("品牌辨识 -5、缩图可读 -4、画面氛围 +2", text)
        self.assertIn("纯文字实测（1 张）", text)

    def test_incomplete_theme_excluded_only_from_comparable_means(self):
        text = self.calculate([sample("V1", [4]*5), sample("V3", [5]*5),
                               sample("V1", [1]*5, topic="02", label="夏夜")])
        self.assertIn("各版共同覆盖 1 个主题。V1 均分 80.0，V3 均分 100.0", text)
        self.assertIn("夏夜|V1 20|无合格版本", text)

    def test_explicit_defect_overrides_total(self):
        text = self.calculate([sample("V1", [5]*5, "错标"), sample("V2", [4]*5)])
        self.assertIn("|V2 备选|", text)
        self.assertNotIn("V1 候选", text)

    def test_aliases_and_ties(self):
        text = self.calculate([sample("V2", [5]*5), sample("V1", [5]*5),
                               sample("APIMart V1", [2]*5)])
        self.assertIn("V1、V2 候选", text)
        self.assertIn("APIMart（1 张）", text)

    def test_invalid_records_are_rejected(self):
        row = sample("V1", [4]*5)
        for bad in [row, sample("V2", [0]*5), sample("V2", [4]*5, label="其他输入")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.calculate([row, bad])


if __name__ == "__main__":
    unittest.main()

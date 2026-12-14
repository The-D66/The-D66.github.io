import unittest
from convert import metadata, convert, read_post
from pathlib import Path
from tempfile import TemporaryDirectory


class Conversion(unittest.TestCase):
    def test_multiple_categories(self):
        data = {"category": ["游戏", "攻略", "攻略", "随笔"], "tags": ["FF14", "攻略"]}
        info = metadata(data, "2024-05-01-记录")
        self.assertEqual(info["category"], "游戏")
        self.assertEqual(info["tags"], ["FF14", "攻略", "随笔"])
        self.assertEqual(info["title"], "记录")
        self.assertEqual(str(info["published"]), "2024-05-01")
        self.assertEqual(len(data["category"]), 4)

    def test_single(self):
        self.assertEqual(metadata({"category":"文章"}, "2024-05-01-A")["category"], "文章")

    def test_unpublished(self):
        with TemporaryDirectory() as directory:
            p = Path(directory) / "test.md"
            for front in ("share: false", "share: true\ndraft: true", "title: Example"):
                p.write_text("---\n" + front + "\n---\ncontent")
                self.assertIsNone(read_post(p))

    def test_links(self):
        body = "[[A|read]] [go](./A.md) `[[A]]` [[missing|label]]"
        self.assertEqual(convert(body, {"A":"a"}), "[read](/posts/a/) [go](/posts/a/) `[[A]]` label")

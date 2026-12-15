"""scripts/update_zenn.py の検査。

    python3 -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from update_zenn import parse_feed, render, replace_section, to_jst_date  # noqa: E402

FEED = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
<title><![CDATA[テストさんのフィード]]></title>
<link>https://zenn.dev/example</link>
<item><title><![CDATA[1本目]]></title><link>https://zenn.dev/example/articles/a</link><pubDate>Mon, 14 Dec 2026 14:14:11 GMT</pubDate></item>
<item><title><![CDATA[<b>タグ</b> & 記号入りの記事]]></title><link>https://zenn.dev/example/articles/b</link><pubDate>Fri, 11 Dec 2026 15:07:06 GMT</pubDate></item>
<item><title><![CDATA[3本目]]></title><link>https://zenn.dev/example/articles/c</link><pubDate>Thu, 26 Nov 2026 16:48:14 GMT</pubDate></item>
<item><title><![CDATA[4本目]]></title><link>https://zenn.dev/example/articles/d</link><pubDate>Fri, 20 Nov 2026 00:01:03 GMT</pubDate></item>
<item><title><![CDATA[5本目]]></title><link>https://zenn.dev/example/articles/e</link><pubDate>Thu, 19 Nov 2026 13:06:59 GMT</pubDate></item>
</channel></rss>"""

PAGE = """<h3>NEW</h3>
            <!-- ZENN:START -->
            <a class="post" href="https://zenn.dev/example/articles/old">古い記事</a>
            <!-- ZENN:END -->
          </div>
          <div><h3>POPULAR</h3><a class="post" href="https://zenn.dev/example/articles/popular">人気</a></div>
"""


class ParseFeedTest(unittest.TestCase):
    def test_題名とURLと投稿日を新しい順に読む(self):
        items = parse_feed(FEED)
        self.assertEqual(len(items), 5)
        self.assertEqual(items[0], ("1本目", "https://zenn.dev/example/articles/a", "Mon, 14 Dec 2026 14:14:11 GMT"))

    def test_フィード全体の題名は記事に含めない(self):
        self.assertNotIn("テストさんのフィード", [t for t, _, _ in parse_feed(FEED)])


class ToJstDateTest(unittest.TestCase):
    def test_日本時間の日付にする(self):
        self.assertEqual(to_jst_date("Mon, 14 Dec 2026 14:14:11 GMT"), "2026-12-14")

    def test_GMTの15時以降は日本では翌日になる(self):
        self.assertEqual(to_jst_date("Fri, 11 Dec 2026 15:07:06 GMT"), "2026-12-12")


class RenderTest(unittest.TestCase):
    def test_4件だけ出す(self):
        html = render(parse_feed(FEED))
        self.assertEqual(html.count('<a class="post"'), 4)
        self.assertNotIn("5本目", html)

    def test_手書きのときと同じ形の行にする(self):
        first = render(parse_feed(FEED)).splitlines()[0]
        self.assertEqual(
            first,
            '            <a class="post" href="https://zenn.dev/example/articles/a" target="_blank" rel="noopener">'
            '<div><time datetime="2026-12-14">2026.12.14</time><b>1本目</b></div><i>↗</i></a>',
        )

    def test_題名の記号をエスケープする(self):
        html = render(parse_feed(FEED))
        self.assertIn("<b>&lt;b&gt;タグ&lt;/b&gt; &amp; 記号入りの記事</b>", html)


class ReplaceSectionTest(unittest.TestCase):
    def test_目印の間だけを書き換える(self):
        result = replace_section(PAGE, "            新しい行")
        self.assertIn("<!-- ZENN:START -->\n            新しい行\n            <!-- ZENN:END -->", result)
        self.assertNotIn("古い記事", result)
        self.assertIn("人気", result)

    def test_目印がなければエラーにする(self):
        with self.assertRaises(ValueError):
            replace_section("<p>目印なし</p>", "x")


if __name__ == "__main__":
    unittest.main()

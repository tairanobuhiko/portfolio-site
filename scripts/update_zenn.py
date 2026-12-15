"""Zenn の RSS から新しい記事を読み、index.html の目印の間を書き換える。

使い方: リポジトリの直下で python3 scripts/update_zenn.py
"""
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import timedelta, timezone
from email.utils import parsedate_to_datetime

FEED_URL = "https://zenn.dev/no215/feed"
PAGE_PATH = "index.html"
LIMIT = 4
INDENT = " " * 12
START = "<!-- ZENN:START -->"
END = "<!-- ZENN:END -->"
JST = timezone(timedelta(hours=9))


def parse_feed(xml_text):
    root = ET.fromstring(xml_text)
    return [
        (
            item.findtext("title", "").strip(),
            item.findtext("link", "").strip(),
            item.findtext("pubDate", "").strip(),
        )
        for item in root.iter("item")
    ]


def to_jst_date(pub_date):
    return parsedate_to_datetime(pub_date).astimezone(JST).strftime("%Y-%m-%d")


def render(items, limit=LIMIT):
    lines = []
    for title, link, pub_date in items[:limit]:
        day = to_jst_date(pub_date)
        lines.append(
            f'{INDENT}<a class="post" href="{html.escape(link)}" target="_blank" rel="noopener">'
            f'<div><time datetime="{day}">{day.replace("-", ".")}</time>'
            f"<b>{html.escape(title, quote=False)}</b></div><i>↗</i></a>"
        )
    return "\n".join(lines)


def replace_section(page, block):
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(page):
        raise ValueError("index.html に目印（ZENN:START と ZENN:END）が見つかりません")
    return pattern.sub(lambda _: f"{START}\n{block}\n{INDENT}{END}", page, count=1)


def main():
    req = urllib.request.Request(FEED_URL, headers={"User-Agent": "zenn-portfolio-updater"})
    with urllib.request.urlopen(req, timeout=30) as res:
        items = parse_feed(res.read().decode("utf-8"))
    if not items:
        sys.exit("記事が 1 本も読めなかったので、index.html は書き換えません")

    with open(PAGE_PATH, encoding="utf-8") as f:
        page = f.read()
    updated = replace_section(page, render(items))
    if updated != page:
        with open(PAGE_PATH, "w", encoding="utf-8") as f:
            f.write(updated)
        print("index.html の新しい記事を更新しました")
    else:
        print("新しい記事に変更はありません")


if __name__ == "__main__":
    main()

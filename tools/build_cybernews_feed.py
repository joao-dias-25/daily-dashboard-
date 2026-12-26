"""Download Cybernews RSS and write the static feed consumed by the free dashboard."""

import json
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from xml.etree import ElementTree

FEED_URL = "https://cybernews.com/feed/"
OUTPUT = Path(__file__).resolve().parent.parent / "free" / "news.json"
MAX_FEED_BYTES = 2_000_000
MAX_ARTICLES = 8
MAX_SUMMARY_LENGTH = 220


class _TextOnly(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def _plain_text(value: str) -> str:
    parser = _TextOnly()
    parser.feed(value)
    parser.close()
    return re.sub(r"\s+", " ", " ".join(parser.parts)).strip()


def _child_text(element: ElementTree.Element, names: set[str]) -> str:
    for child in element:
        if child.tag.rsplit("}", 1)[-1] in names:
            return "".join(child.itertext()).strip()
    return ""


def _article_url(element: ElementTree.Element) -> str:
    for child in element:
        if child.tag.rsplit("}", 1)[-1] == "link":
            return (child.get("href") or child.text or "").strip()
    return ""


def _published_at(value: str) -> str | None:
    if not value:
        return None
    try:
        published = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        try:
            published = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if published.tzinfo is None:
        published = published.replace(tzinfo=timezone.utc)
    return published.astimezone(timezone.utc).isoformat()


def parse_feed(feed: bytes) -> list[dict[str, str]]:
    root = ElementTree.fromstring(feed)
    entries = [element for element in root.iter() if element.tag.rsplit("}", 1)[-1] in {"item", "entry"}]
    articles = []

    for entry in entries:
        title = _plain_text(_child_text(entry, {"title"}))
        link = _article_url(entry)
        summary = _plain_text(_child_text(entry, {"description", "encoded", "summary", "content"}))
        published_at = _published_at(_child_text(entry, {"pubDate", "published", "updated", "date"}))
        parsed_link = urlparse(link)
        hostname = parsed_link.hostname or ""
        if (
            not title
            or not summary
            or not published_at
            or parsed_link.scheme != "https"
            or not (hostname == "cybernews.com" or hostname.endswith(".cybernews.com"))
        ):
            continue

        if len(summary) > MAX_SUMMARY_LENGTH:
            summary = summary[: MAX_SUMMARY_LENGTH - 1].rstrip() + "…"
        articles.append(
            {
                "title": title,
                "summary": summary,
                "source": "Cybernews",
                "url": link,
                "published_at": published_at,
            }
        )
        if len(articles) == MAX_ARTICLES:
            break

    if not articles:
        raise ValueError("Cybernews feed has no usable articles")
    return articles


def build_feed() -> None:
    request = Request(
        FEED_URL,
        headers={
            "Accept": "application/rss+xml, application/xml;q=0.9, text/xml;q=0.8, */*;q=0.7",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": "https://cybernews.com/",
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
        },
    )
    try:
        with urlopen(request, timeout=20) as response:
            if response.status != 200:
                raise RuntimeError(f"Cybernews feed returned HTTP {response.status}")
            feed = response.read(MAX_FEED_BYTES + 1)
    except HTTPError as error:
        raise RuntimeError(f"Cybernews feed returned HTTP {error.code}") from error
    except URLError as error:
        raise RuntimeError("Could not download the Cybernews feed") from error

    if len(feed) > MAX_FEED_BYTES:
        raise RuntimeError("Cybernews feed exceeded the 2 MB size limit")

    articles = parse_feed(feed)
    OUTPUT.write_text(json.dumps(articles, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(articles)} Cybernews articles to {OUTPUT}")


if __name__ == "__main__":
    build_feed()

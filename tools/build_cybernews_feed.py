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
POSTS_API_URL = (
    "https://cybernews.com/wp-json/wp/v2/posts"
    "?per_page=8&_fields=date,link,title,excerpt"
)
GOOGLE_NEWS_URL = (
    "https://news.google.com/rss/search"
    "?q=site%3Acybernews.com&hl=en-US&gl=US&ceid=US:en"
)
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

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"br", "div", "li", "ol", "p", "ul"}:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"br", "div", "li", "ol", "p", "ul"}:
            self.parts.append(" ")


def _plain_text(value: str) -> str:
    parser = _TextOnly()
    parser.feed(value)
    parser.close()
    return re.sub(r"\s+", " ", "".join(parser.parts)).strip()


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


def _article(
    title: str,
    link: str,
    summary: str,
    published_at: str,
    allow_google_news_link: bool = False,
) -> dict[str, str] | None:
    title = _plain_text(title)
    summary = _plain_text(summary)
    published = _published_at(published_at)
    parsed_link = urlparse(link)
    hostname = parsed_link.hostname or ""
    valid_cybernews_link = hostname == "cybernews.com" or hostname.endswith(".cybernews.com")
    valid_google_news_link = allow_google_news_link and hostname == "news.google.com"
    if (
        not title
        or not summary
        or not published
        or parsed_link.scheme != "https"
        or not (valid_cybernews_link or valid_google_news_link)
    ):
        return None

    if len(summary) > MAX_SUMMARY_LENGTH:
        summary = summary[: MAX_SUMMARY_LENGTH - 1].rstrip() + "…"
    return {
        "title": title,
        "summary": summary,
        "source": "Cybernews",
        "url": link,
        "published_at": published,
    }


def parse_feed(feed: bytes) -> list[dict[str, str]]:
    try:
        root = ElementTree.fromstring(feed)
    except ElementTree.ParseError as error:
        raise ValueError("Cybernews RSS is not valid XML") from error
    entries = [element for element in root.iter() if element.tag.rsplit("}", 1)[-1] in {"item", "entry"}]
    articles = []

    for entry in entries:
        article = _article(
            _child_text(entry, {"title"}),
            _article_url(entry),
            _child_text(entry, {"description", "encoded", "summary", "content"}),
            _child_text(entry, {"pubDate", "published", "updated", "date"}),
        )
        if article:
            articles.append(article)
        if len(articles) == MAX_ARTICLES:
            break

    if not articles:
        raise ValueError("Cybernews feed has no usable articles")
    return articles


def parse_posts_api(payload: bytes) -> list[dict[str, str]]:
    posts = json.loads(payload)
    if not isinstance(posts, list):
        raise ValueError("Cybernews posts API returned an invalid response")

    articles = []
    for post in posts:
        if not isinstance(post, dict):
            continue
        title = post.get("title")
        excerpt = post.get("excerpt")
        link = post.get("link")
        published_at = post.get("date")
        if (
            not isinstance(title, dict)
            or not isinstance(excerpt, dict)
            or not isinstance(title.get("rendered"), str)
            or not isinstance(excerpt.get("rendered"), str)
            or not isinstance(link, str)
            or not isinstance(published_at, str)
        ):
            continue
        article = _article(
            title["rendered"],
            link,
            excerpt["rendered"],
            published_at,
        )
        if article:
            articles.append(article)
        if len(articles) == MAX_ARTICLES:
            break

    if not articles:
        raise ValueError("Cybernews posts API has no usable articles")
    return articles


def parse_google_news_feed(feed: bytes) -> list[dict[str, str]]:
    try:
        root = ElementTree.fromstring(feed)
    except ElementTree.ParseError as error:
        raise ValueError("Google News RSS is not valid XML") from error
    entries = [element for element in root.iter() if element.tag.rsplit("}", 1)[-1] == "item"]
    articles = []

    for entry in entries:
        source = next(
            (child for child in entry if child.tag.rsplit("}", 1)[-1] == "source"),
            None,
        )
        source_url = urlparse(source.get("url", "") if source is not None else "")
        source_host = source_url.hostname or ""
        if source_url.scheme != "https" or not (
            source_host == "cybernews.com" or source_host.endswith(".cybernews.com")
        ):
            continue
        article = _article(
            _child_text(entry, {"title"}),
            _article_url(entry),
            _child_text(entry, {"description"}),
            _child_text(entry, {"pubDate"}),
            allow_google_news_link=True,
        )
        if article:
            articles.append(article)
        if len(articles) == MAX_ARTICLES:
            break

    if not articles:
        raise ValueError("Google News feed has no usable Cybernews articles")
    return articles


def _download(url: str) -> bytes:
    headers = {
        "Accept": "application/json, application/rss+xml, application/xml;q=0.9, text/xml;q=0.8, */*;q=0.7",
        "Accept-Language": "en-US,en;q=0.9",
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        ),
    }
    request = Request(url, headers=headers)
    try:
        with urlopen(request, timeout=20) as response:
            if response.status != 200:
                raise RuntimeError(f"Feed request to {url} returned HTTP {response.status}")
            feed = response.read(MAX_FEED_BYTES + 1)
    except HTTPError as error:
        raise RuntimeError(f"Feed request to {url} returned HTTP {error.code}") from error
    except (TimeoutError, URLError) as error:
        raise RuntimeError(f"Could not download {url}") from error

    if len(feed) > MAX_FEED_BYTES:
        raise RuntimeError(f"Cybernews response from {url} exceeded the 2 MB size limit")
    return feed


def build_feed() -> None:
    sources = (
        ("Cybernews RSS", FEED_URL, parse_feed),
        ("Cybernews posts API", POSTS_API_URL, parse_posts_api),
        ("Google News Cybernews search", GOOGLE_NEWS_URL, parse_google_news_feed),
    )
    errors = []
    for name, url, parser in sources:
        try:
            articles = parser(_download(url))
            break
        except (RuntimeError, ValueError) as error:
            errors.append(f"{name}: {error}")
            print(f"{name} unavailable ({error})")
    else:
        raise RuntimeError("Could not build Cybernews feed: " + "; ".join(errors))

    OUTPUT.write_text(json.dumps(articles, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(articles)} Cybernews articles to {OUTPUT}")


if __name__ == "__main__":
    build_feed()

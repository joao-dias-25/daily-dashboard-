import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

import build_cybernews_feed
from build_cybernews_feed import parse_feed, parse_google_news_feed, parse_posts_api


class ParseFeedTests(unittest.TestCase):
    def test_parses_and_cleans_cybernews_rss_items(self) -> None:
        feed = b"""<?xml version="1.0"?>
        <rss version="2.0"><channel>
          <item>
            <title>Cybernews headline</title>
            <link>https://cybernews.com/security/story/</link>
            <description><![CDATA[<p>A <strong>useful</strong> summary.</p>]]></description>
            <pubDate>Fri, 26 Dec 2025 10:00:00 GMT</pubDate>
          </item>
          <item>
            <title>Untrusted link</title>
            <link>https://example.com/story/</link>
            <description>Ignored</description>
            <pubDate>Fri, 26 Dec 2025 10:00:00 GMT</pubDate>
          </item>
        </channel></rss>"""

        articles = parse_feed(feed)

        self.assertEqual(len(articles), 1)
        self.assertEqual(articles[0]["title"], "Cybernews headline")
        self.assertEqual(articles[0]["summary"], "A useful summary.")
        self.assertEqual(articles[0]["source"], "Cybernews")
        self.assertEqual(articles[0]["url"], "https://cybernews.com/security/story/")
        self.assertEqual(articles[0]["published_at"], "2025-12-26T10:00:00+00:00")

    def test_parses_atom_feed_links_and_iso_dates(self) -> None:
        feed = b"""<?xml version="1.0"?>
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <title>Atom headline</title>
            <link href="https://www.cybernews.com/story/"/>
            <summary>Atom summary</summary>
            <updated>2025-12-26T10:00:00Z</updated>
          </entry>
        </feed>"""

        self.assertEqual(parse_feed(feed)[0]["title"], "Atom headline")

    def test_raises_when_feed_has_no_usable_articles(self) -> None:
        with self.assertRaisesRegex(ValueError, "no usable articles"):
            parse_feed(b"<rss><channel><item /></channel></rss>")

    def test_parses_wordpress_posts_api_response(self) -> None:
        payload = json.dumps(
            [
                {
                    "date": "2025-12-26T10:00:00",
                    "link": "https://cybernews.com/security/story/",
                    "title": {"rendered": "API headline"},
                    "excerpt": {"rendered": "<p>API <strong>summary</strong>.</p>"},
                }
            ]
        ).encode()

        articles = parse_posts_api(payload)

        self.assertEqual(articles[0]["title"], "API headline")
        self.assertEqual(articles[0]["summary"], "API summary.")
        self.assertEqual(articles[0]["published_at"], "2025-12-26T10:00:00+00:00")

    def test_parses_google_news_results_only_from_cybernews(self) -> None:
        feed = b"""<rss><channel>
          <item>
            <title>Cybernews via Google News</title>
            <link>https://news.google.com/rss/articles/cybernews-story</link>
            <description>Cybernews summary.</description>
            <pubDate>Fri, 26 Dec 2025 10:00:00 GMT</pubDate>
            <source url="https://cybernews.com/">Cybernews</source>
          </item>
          <item>
            <title>Other publisher</title>
            <link>https://news.google.com/rss/articles/other-story</link>
            <description>Ignored</description>
            <pubDate>Fri, 26 Dec 2025 10:00:00 GMT</pubDate>
            <source url="https://example.com/">Example</source>
          </item>
        </channel></rss>"""

        articles = parse_google_news_feed(feed)

        self.assertEqual(len(articles), 1)
        self.assertEqual(articles[0]["source"], "Cybernews")
        self.assertEqual(articles[0]["url"], "https://news.google.com/rss/articles/cybernews-story")

    def test_reports_http_errors_for_each_feed_source(self) -> None:
        rss_error = HTTPError(build_cybernews_feed.FEED_URL, 403, "Forbidden", {}, None)
        api_error = HTTPError(build_cybernews_feed.POSTS_API_URL, 403, "Forbidden", {}, None)
        with patch(
            "build_cybernews_feed.urlopen",
            side_effect=[rss_error, api_error, HTTPError(
                build_cybernews_feed.GOOGLE_NEWS_URL, 503, "Unavailable", {}, None
            )],
        ) as urlopen:
            with self.assertRaisesRegex(RuntimeError, "Google News Cybernews search.*HTTP 503"):
                build_cybernews_feed.build_feed()

        self.assertEqual(urlopen.call_count, 3)
        rss_request, api_request, google_request = (call.args[0] for call in urlopen.call_args_list)
        self.assertEqual(rss_request.full_url, build_cybernews_feed.FEED_URL)
        self.assertEqual(api_request.full_url, build_cybernews_feed.POSTS_API_URL)
        self.assertEqual(google_request.full_url, build_cybernews_feed.GOOGLE_NEWS_URL)
        self.assertIn("application/rss+xml", rss_request.get_header("Accept"))
        self.assertTrue(rss_request.get_header("User-agent").startswith("Mozilla/5.0"))

    def test_builds_feed_from_google_news_after_official_sources_fail(self) -> None:
        google_feed = b"""<rss><channel><item>
          <title>Google News headline</title>
          <link>https://news.google.com/rss/articles/cybernews-story</link>
          <description>Google News summary.</description>
          <pubDate>Fri, 26 Dec 2025 10:00:00 GMT</pubDate>
          <source url="https://cybernews.com/">Cybernews</source>
        </item></channel></rss>"""
        response = MagicMock()
        response.status = 200
        response.read.return_value = google_feed
        response.__enter__.return_value = response
        rss_error = HTTPError(build_cybernews_feed.FEED_URL, 403, "Forbidden", {}, None)
        api_error = HTTPError(build_cybernews_feed.POSTS_API_URL, 403, "Forbidden", {}, None)
        with (
            patch(
                "build_cybernews_feed.urlopen",
                side_effect=[rss_error, api_error, response],
            ) as urlopen,
            patch("build_cybernews_feed.OUTPUT") as output,
        ):
            build_cybernews_feed.build_feed()

        google_request = urlopen.call_args_list[2].args[0]
        self.assertEqual(google_request.full_url, build_cybernews_feed.GOOGLE_NEWS_URL)
        feed_output = json.loads(output.write_text.call_args.args[0])
        self.assertEqual(feed_output[0]["title"], "Google News headline")


if __name__ == "__main__":
    unittest.main()

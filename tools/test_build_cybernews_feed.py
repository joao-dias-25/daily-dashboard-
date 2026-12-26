import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import build_cybernews_feed
from build_cybernews_feed import parse_feed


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

    def test_request_uses_rss_headers_and_reports_http_errors(self) -> None:
        error = HTTPError(build_cybernews_feed.FEED_URL, 403, "Forbidden", {}, None)
        with patch("build_cybernews_feed.urlopen", side_effect=error) as urlopen:
            with self.assertRaisesRegex(RuntimeError, "HTTP 403"):
                build_cybernews_feed.build_feed()

        request = urlopen.call_args.args[0]
        self.assertIn("application/rss+xml", request.get_header("Accept"))
        self.assertTrue(request.get_header("User-agent").startswith("Mozilla/5.0"))


if __name__ == "__main__":
    unittest.main()

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import linkcheck  # noqa: E402


class CollectTest(unittest.TestCase):
    def test_collects_all_fields_once(self):
        e = {
            "request_url": "https://a.example/req",
            "docs_url": "https://a.example/docs",
            "sources": ["https://a.example/docs", "https://b.example/src"],
            "integrations": [{"name": "HA", "url": "https://c.example/ha"}],
            "community_reports": [{"summary": "x", "url": "https://d.example/r"}],
        }
        urls = [u for _, u in linkcheck.collect_urls(e)]
        self.assertEqual(urls, [
            "https://a.example/req", "https://a.example/docs",
            "https://b.example/src", "https://c.example/ha", "https://d.example/r",
        ])

    def test_skips_mailto_and_null(self):
        e = {"request_url": "mailto:x@example.com", "docs_url": None, "sources": ["https://s.example"]}
        self.assertEqual(linkcheck.collect_urls(e), [("sources", "https://s.example")])


class ClassifyTest(unittest.TestCase):
    def test_classes(self):
        self.assertEqual(linkcheck.classify(200), "ok")
        self.assertEqual(linkcheck.classify(301), "ok")
        self.assertEqual(linkcheck.classify(404), "gone")
        self.assertEqual(linkcheck.classify(410), "gone")
        self.assertEqual(linkcheck.classify(403), "unsure")
        self.assertEqual(linkcheck.classify(None), "unsure")

    def test_report_counts(self):
        md = linkcheck.report([
            ("a", "sources", "https://x", 200),
            ("b", "sources", "https://y", 404),
            ("c", "docs_url", "https://z", None),
        ])
        self.assertIn("3 links: 1 ok, 1 gone, 1 unsure", md)
        self.assertIn("| b | sources | 404 | https://y |", md)
        self.assertIn("| c | docs_url | error | https://z |", md)


class RealDataTest(unittest.TestCase):
    def test_every_entry_has_links(self):
        import json
        for p in (Path(linkcheck.ROOT) / "data").glob("*.json"):
            e = json.loads(p.read_text(encoding="utf-8"))
            self.assertTrue(linkcheck.collect_urls(e), p.name)


if __name__ == "__main__":
    unittest.main()

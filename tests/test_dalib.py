import json
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dalib import grade, is_stale, load_all, render_page, render_row, validate  # noqa: E402


def base(**kw):
    e = {
        "id": "acme", "maker": "Acme", "brands": ["Acme"], "category": "appliance",
        "channel": "api", "delivery": "realtime", "formats": ["JSON"], "cost": "free",
        "request_url": "https://example.com/data-act", "sources": ["https://example.com/data-act"],
        "last_checked": "2026-11-28",
    }
    e.update(kw)
    return e


class Validate(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(base()), [])

    def test_missing_and_unknown(self):
        e = base(extra=1)
        del e["maker"]
        errs = validate(e)
        self.assertTrue(any("missing field 'maker'" in x for x in errs))
        self.assertTrue(any("unknown field 'extra'" in x for x in errs))

    def test_enums(self):
        self.assertTrue(validate(base(channel="fax")))
        self.assertTrue(validate(base(cost="cheap")))
        self.assertTrue(validate(base(delivery="soon")))
        self.assertTrue(validate(base(category="toaster")))

    def test_email_requires_mailto(self):
        self.assertTrue(validate(base(channel="email")))
        self.assertEqual(validate(base(channel="email", request_url="mailto:a@b.c")), [])

    def test_https_only(self):
        self.assertTrue(validate(base(request_url="http://x.y")))
        self.assertTrue(validate(base(sources=["http://x.y"])))
        self.assertTrue(validate(base(sources=[])))

    def test_filename_and_id(self):
        self.assertTrue(validate(base(), "other.json"))
        self.assertTrue(validate(base(id="Bad Id")))

    def test_dates(self):
        self.assertTrue(validate(base(last_checked="28-11-2026")))
        self.assertTrue(validate(base(last_checked="2026-02-30")))

    def test_integrations_and_reports(self):
        self.assertTrue(validate(base(integrations=[{"name": "x"}])))
        self.assertTrue(validate(base(community_reports=[{"summary": "x", "url": "ftp://x"}])))
        self.assertEqual(validate(base(integrations=[{"name": "x", "url": "https://x.y"}])), [])


class Grade(unittest.TestCase):
    def test_grades(self):
        self.assertEqual(grade(base()), "A")
        self.assertEqual(grade(base(cost="free-with-limits")), "B")
        self.assertEqual(grade(base(channel="portal-download", delivery="delayed")), "B")
        self.assertEqual(grade(base(channel="email")), "C")
        self.assertEqual(grade(base(channel="installer", cost="unknown")), "C")
        self.assertEqual(grade(base(cost="paid")), "D")
        self.assertEqual(grade(base(channel="none")), "D")
        self.assertEqual(grade(base(channel="portal-download", cost="unknown")), "?")

    def test_stale(self):
        self.assertFalse(is_stale(base(), date(2027, 1, 1)))
        self.assertTrue(is_stale(base(), date(2027, 7, 1)))


class Render(unittest.TestCase):
    def test_escapes(self):
        row = render_row(base(maker="<b>x</b>", notes="a & b"), date(2026, 12, 1))
        self.assertIn("&lt;b&gt;x&lt;/b&gt;", row)
        self.assertIn("a &amp; b", row)
        self.assertNotIn("stale", row)

    def test_page(self):
        tpl = "{{COUNT}}|{{SUMMARY}}|{{LEGEND}}|{{ROWS}}"
        out = render_page([base(), base(id="b", maker="B", cost="paid")], tpl, date(2026, 12, 1))
        self.assertTrue(out.startswith("2|A: 1 · D: 1|"))
        self.assertLess(out.index('id="acme"'), out.index('id="b"'))


class RealData(unittest.TestCase):
    def test_all_entries_valid(self):
        entries, errors = load_all(ROOT / "data")
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(entries), 16)

    def test_every_entry_has_primary_or_report(self):
        for p in (ROOT / "data").glob("*.json"):
            e = json.loads(p.read_text(encoding="utf-8"))
            self.assertTrue(e["sources"], p.name)

    # Entries still waiting for a maker-owned source (tracked as a good first issue).
    NEEDS_PRIMARY = {"renault-group"}
    COMMUNITY_HOSTS = ("github.com", "reddit.com", "community.home-assistant.io", "tff-forum.de")

    def test_primary_source_unless_flagged(self):
        from urllib.parse import urlparse
        for p in (ROOT / "data").glob("*.json"):
            e = json.loads(p.read_text(encoding="utf-8"))
            primary = [s for s in e["sources"]
                       if not urlparse(s).hostname.endswith(self.COMMUNITY_HOSTS)]
            if e["id"] in self.NEEDS_PRIMARY:
                self.assertFalse(primary, f"{p.name} has a primary source now: drop it from NEEDS_PRIMARY")
            else:
                self.assertTrue(primary, f"{p.name} cites only community sources")


if __name__ == "__main__":
    unittest.main()

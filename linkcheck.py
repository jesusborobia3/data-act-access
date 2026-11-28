"""Check every link in data/*.json.

Usage:
    python3 linkcheck.py            # check all links, print a Markdown report
    python3 linkcheck.py --summary report.md

Exit code 1 only when a link is *gone* (404 or 410). Many maker sites block
bots with 403/429 or time out, so those are reported as "unsure", not broken.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
UA = "Mozilla/5.0 (compatible; data-act-access-linkcheck/1.0; +https://github.com/jesusborobia3/data-act-access)"
GONE = {404, 410}


def collect_urls(entry: dict) -> list[tuple[str, str]]:
    """Return (field, url) pairs for every https link in an entry, deduplicated."""
    out: list[tuple[str, str]] = []
    seen: set[str] = set()

    def add(field: str, url):
        if isinstance(url, str) and url.startswith("https://") and url not in seen:
            seen.add(url)
            out.append((field, url))

    add("request_url", entry.get("request_url"))
    add("docs_url", entry.get("docs_url"))
    for s in entry.get("sources") or []:
        add("sources", s)
    for i in entry.get("integrations") or []:
        add("integrations", i.get("url") if isinstance(i, dict) else None)
    for r in entry.get("community_reports") or []:
        add("community_reports", r.get("url") if isinstance(r, dict) else None)
    return out


def classify(status: int | None) -> str:
    """ok / gone / unsure. None means a network error or timeout."""
    if status is None:
        return "unsure"
    if 200 <= status < 400:
        return "ok"
    if status in GONE:
        return "gone"
    return "unsure"


def fetch_status(url: str, timeout: float = 20) -> int | None:
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status
        except urllib.error.HTTPError as e:
            # Some servers reject HEAD (405/403/404 on HEAD only): retry with GET.
            if method == "HEAD":
                continue
            return e.code
        except Exception:
            if method == "HEAD":
                continue
            return None
    return None


def report(results: list[tuple[str, str, str, int | None]]) -> str:
    """results: (entry_id, field, url, status). Returns Markdown."""
    gone = [r for r in results if classify(r[3]) == "gone"]
    unsure = [r for r in results if classify(r[3]) == "unsure"]
    lines = [
        "# Link check",
        "",
        f"{len(results)} links: {len(results) - len(gone) - len(unsure)} ok, "
        f"{len(gone)} gone, {len(unsure)} unsure (bot-blocked or timeout).",
    ]
    for title, rows in (("Gone (404/410): fix or replace", gone), ("Unsure: check by hand", unsure)):
        if rows:
            lines += ["", f"## {title}", "", "| Entry | Field | Status | URL |", "|---|---|---|---|"]
            lines += [f"| {e} | {f} | {s if s is not None else 'error'} | {u} |" for e, f, u, s in rows]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", help="also write the Markdown report to this file")
    args = ap.parse_args(argv)
    jobs = []
    for p in sorted((ROOT / "data").glob("*.json")):
        entry = json.loads(p.read_text(encoding="utf-8"))
        jobs += [(entry.get("id", p.stem), f, u) for f, u in collect_urls(entry)]
    with ThreadPoolExecutor(max_workers=6) as ex:
        statuses = list(ex.map(lambda j: fetch_status(j[2]), jobs))
    results = [(e, f, u, s) for (e, f, u), s in zip(jobs, statuses)]
    md = report(results)
    print(md)
    if args.summary:
        Path(args.summary).write_text(md, encoding="utf-8")
    return 1 if any(classify(s) == "gone" for *_, s in results) else 0


if __name__ == "__main__":
    sys.exit(main())

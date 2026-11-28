"""Validation, grading and rendering for the Data Act access directory.

Standard library only (Python 3.10+).
"""
from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path

CATEGORIES = {"appliance", "heating", "car", "ev-charging", "energy", "other"}
CHANNELS = {"api", "portal-download", "form", "email", "ticket", "installer", "none"}
DELIVERY = {"realtime", "delayed", "one-off", "unknown"}
COSTS = {"free", "free-with-limits", "paid", "unknown"}
REQUIRED = [
    "id", "maker", "brands", "category", "channel", "delivery", "formats",
    "cost", "request_url", "sources", "last_checked",
]
OPTIONAL = ["docs_url", "cost_notes", "integrations", "community_reports", "notes"]
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
STALE_DAYS = 180

GRADES = {
    "A": "Self-service API, real-time, free",
    "B": "Self-service API or download, but delayed, rate-limited or partly paid",
    "C": "Manual request (form, e-mail, ticket, installer)",
    "D": "Paid only, or no working channel",
    "?": "Not enough information yet",
}


def _is_url(v) -> bool:
    return isinstance(v, str) and v.startswith("https://")


def validate(entry: dict, filename: str | None = None) -> list[str]:
    """Return a list of human-readable problems (empty = valid)."""
    errs: list[str] = []
    for k in REQUIRED:
        if k not in entry:
            errs.append(f"missing field '{k}'")
    for k in entry:
        if k not in REQUIRED and k not in OPTIONAL:
            errs.append(f"unknown field '{k}'")
    if errs:
        return errs
    if not ID_RE.match(str(entry["id"])):
        errs.append("id must be lowercase-kebab-case")
    if filename and Path(filename).stem != entry["id"]:
        errs.append(f"file name must be {entry['id']}.json")
    if not isinstance(entry["maker"], str) or not entry["maker"].strip():
        errs.append("maker must be a non-empty string")
    if not isinstance(entry["brands"], list) or not entry["brands"] or not all(
        isinstance(b, str) and b.strip() for b in entry["brands"]
    ):
        errs.append("brands must be a non-empty list of strings")
    for field, allowed in (("category", CATEGORIES), ("channel", CHANNELS),
                           ("delivery", DELIVERY), ("cost", COSTS)):
        if entry[field] not in allowed:
            errs.append(f"{field} must be one of {sorted(allowed)}")
    if not isinstance(entry["formats"], list) or not all(isinstance(f, str) for f in entry["formats"]):
        errs.append("formats must be a list of strings (may be empty)")
    if entry["channel"] == "email":
        if not (isinstance(entry["request_url"], str) and entry["request_url"].startswith("mailto:")):
            errs.append("request_url must be a mailto: link when channel is email")
    elif entry["channel"] != "none" and not _is_url(entry["request_url"]):
        errs.append("request_url must be an https:// URL")
    if not isinstance(entry["sources"], list) or not entry["sources"]:
        errs.append("sources must list at least one https:// URL")
    elif not all(_is_url(s) for s in entry["sources"]):
        errs.append("every source must be an https:// URL")
    lc = entry["last_checked"]
    if not (isinstance(lc, str) and DATE_RE.match(lc)):
        errs.append("last_checked must be YYYY-MM-DD")
    else:
        try:
            date.fromisoformat(lc)
        except ValueError:
            errs.append("last_checked is not a real date")
    if "docs_url" in entry and entry["docs_url"] is not None and not _is_url(entry["docs_url"]):
        errs.append("docs_url must be https:// or null")
    for i, integ in enumerate(entry.get("integrations") or []):
        if not (isinstance(integ, dict) and integ.get("name") and _is_url(integ.get("url"))):
            errs.append(f"integrations[{i}] needs name and https:// url")
    for i, rep in enumerate(entry.get("community_reports") or []):
        if not (isinstance(rep, dict) and rep.get("summary") and _is_url(rep.get("url"))):
            errs.append(f"community_reports[{i}] needs summary and https:// url")
    return errs


def grade(entry: dict) -> str:
    """Openness grade A-D (or '?'). Purely mechanical, from the fields."""
    ch, dl, cost = entry["channel"], entry["delivery"], entry["cost"]
    if ch == "none" or cost == "paid":
        return "D"
    if ch in {"form", "email", "ticket", "installer"}:
        return "C"
    if dl == "unknown" or cost == "unknown":
        return "?"
    if ch == "api" and dl == "realtime" and cost == "free":
        return "A"
    return "B"


def is_stale(entry: dict, today: date | None = None) -> bool:
    today = today or date.today()
    return (today - date.fromisoformat(entry["last_checked"])).days > STALE_DAYS


def load_all(data_dir: Path) -> tuple[list[dict], list[str]]:
    entries, errors = [], []
    seen: set[str] = set()
    for p in sorted(data_dir.glob("*.json")):
        try:
            e = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{p.name}: invalid JSON ({exc})")
            continue
        for msg in validate(e, p.name):
            errors.append(f"{p.name}: {msg}")
        if e.get("id") in seen:
            errors.append(f"{p.name}: duplicate id")
        seen.add(e.get("id"))
        entries.append(e)
    return entries, errors


GRADE_ORDER = {"A": 0, "B": 1, "?": 2, "C": 3, "D": 4}


def sort_entries(entries: list[dict]) -> list[dict]:
    return sorted(entries, key=lambda e: (e["category"], GRADE_ORDER[grade(e)], e["maker"].lower()))


def _a(url: str, text: str) -> str:
    return f'<a href="{html.escape(url, quote=True)}" rel="noopener">{html.escape(text)}</a>'


def render_row(e: dict, today: date | None = None) -> str:
    g = grade(e)
    esc = html.escape
    req = _a(e["request_url"], "request") if e["request_url"] else "—"
    docs = (" · " + _a(e["docs_url"], "docs")) if e.get("docs_url") else ""
    integ = ", ".join(_a(i["url"], i["name"]) for i in e.get("integrations") or []) or "—"
    srcs = " ".join(_a(s, f"[{n}]") for n, s in enumerate(e["sources"], 1))
    reports = "".join(
        f"<li>{_a(r['url'], r['summary'])}</li>" for r in e.get("community_reports") or []
    )
    notes = esc(e.get("notes") or "")
    if reports:
        notes += f"<ul class=\"reports\">{reports}</ul>"
    stale = ' <span class="stale" title="not re-checked for 6+ months">stale</span>' if is_stale(e, today) else ""
    cost = esc(e["cost"]) + (f"<br><small>{esc(e['cost_notes'])}</small>" if e.get("cost_notes") else "")
    return (
        f'<tr id="{esc(e["id"])}" data-category="{esc(e["category"])}">'
        f'<td class="grade g{g if g != "?" else "u"}" title="{esc(GRADES[g])}">{g}</td>'
        f"<td><strong>{esc(e['maker'])}</strong><br><small>{esc(', '.join(e['brands']))}</small></td>"
        f"<td>{esc(e['channel'])}</td><td>{esc(e['delivery'])}</td>"
        f"<td>{esc(', '.join(e['formats']) or '—')}</td><td>{cost}</td>"
        f"<td>{req}{docs}</td><td>{integ}</td><td>{notes}</td>"
        f"<td>{srcs}<br><small>{esc(e['last_checked'])}{stale}</small></td></tr>"
    )


def render_page(entries: list[dict], template: str, today: date | None = None) -> str:
    rows = "\n".join(render_row(e, today) for e in sort_entries(entries))
    legend = "".join(f"<li><b>{g}</b>: {html.escape(t)}</li>" for g, t in GRADES.items())
    counts = {g: sum(1 for e in entries if grade(e) == g) for g in GRADES}
    summary = " · ".join(f"{g}: {n}" for g, n in counts.items() if n)
    return (template.replace("{{ROWS}}", rows)
            .replace("{{LEGEND}}", legend)
            .replace("{{COUNT}}", str(len(entries)))
            .replace("{{SUMMARY}}", html.escape(summary)))

# Data Act Access

> **Archived on 13 December 2026.** This repo is read-only and the entries are no longer checked. Each entry keeps its source and check date; confirm with the maker before relying on it. The Art. 4 request template still applies.

A sourced, community-maintained directory of **how each manufacturer lets you get the data from your connected product under the EU Data Act** (Regulation 2023/2854): appliances, heat pumps, cars, wallboxes.

Since 12 September 2025 the user of a connected product can ask the maker for the data it generates (Art. 4). Every maker does it differently: a real-time API, a portal that hands out yesterday's files, an e-mail address, "ask your installer", or nothing that works. The evcc and Home Assistant communities collect this in long threads. This repo puts it in one table with a source and a check date per maker.

Related: [evcc discussion #23684](https://github.com/evcc-io/evcc/discussions/23684) (cars, very detailed), [PaywalledDevices](https://github.com/jesusborobia3/paywalled-devices) (features locked behind subscriptions).

## Grades

Mechanical, computed from the fields (see `dalib.grade`):

| Grade | Meaning |
|---|---|
| A | Self-service API, real-time, free |
| B | Self-service API or download, but delayed, rate-limited or partly paid |
| C | Manual request (form, e-mail, ticket, installer) |
| D | Paid only, or no working channel |
| ? | Not enough information yet |

## How it works

- One JSON file per maker in `data/` (file name = `id`).
- `python3 build.py` validates and writes `site/index.html`, `site/makers.json` and `site/request.html` (the Art. 4 request template from `REQUEST_TEMPLATE.md`).
- `python3 build.py --check` only validates.
- No dependencies: Python 3.10+ standard library.

## Entry format

```json
{
  "id": "maker-name",
  "maker": "Legal or group name",
  "brands": ["Brand A", "Brand B"],
  "category": "appliance | heating | car | ev-charging | energy | other",
  "channel": "api | portal-download | form | email | ticket | installer | none",
  "delivery": "realtime | delayed | one-off | unknown",
  "formats": ["JSON", "CSV"],
  "cost": "free | free-with-limits | paid | unknown",
  "cost_notes": "optional",
  "request_url": "https://... (or mailto: when channel is email)",
  "docs_url": "optional https://...",
  "integrations": [{"name": "Home Assistant integration", "url": "https://..."}],
  "community_reports": [{"summary": "What users actually got", "url": "https://..."}],
  "notes": "optional",
  "sources": ["https://... the maker's own Data Act page first"],
  "last_checked": "YYYY-MM-DD"
}
```

Entries not re-checked for 180 days are flagged as stale on the site.

## Checks

- `check` workflow: `build.py --check` and the tests on every push and pull request.
- `pages` workflow: builds `site/` and publishes it to GitHub Pages on every push to `main`.
- `links` workflow: every Monday, `python3 linkcheck.py` checks all links in `data/`. It fails only on 404/410; bot-blocked links (403, timeouts) are listed as "unsure".

How to add or fix a maker: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Not legal advice

Entries describe what each maker documents publicly and what users report, with links. Data under CC BY 4.0, code under MIT.

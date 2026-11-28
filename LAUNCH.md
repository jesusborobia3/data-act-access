# Launch checklist

Target: public repo `data-act-access` on the project's GitHub account, site on GitHub Pages
(`https://<account>.github.io/data-act-access/`).

## Before the first push

- [x] `python3 build.py --check` passes (16 makers).
- [x] `python3 -m unittest discover -s tests` green.
- [x] `python3 linkcheck.py` has no 404/410 (4 links "unsure": Tesla and Volvo block bots, Mobilize/Renault times out).
- [x] Every entry cites a maker-owned source except Renault (`NEEDS_PRIMARY` in the tests, issue 1 below).
- [x] Not-legal-advice notice in README, site footer and `REQUEST_TEMPLATE.md`.

## Publish

1. Create the empty public repo, push `main`.
2. Settings → Pages → Source: **GitHub Actions**. Run the "pages" workflow once.
   If the push is rejected because the token lacks the *Workflows* permission, push without
   `.github/workflows/`, publish a `gh-pages` branch with the contents of `site/` and note it in
   the approvals file.
3. `curl -sI https://<account>.github.io/data-act-access/` returns 200; `request.html` and
   `makers.json` too.
4. Open the issues in `ISSUES.md` with the label `good first issue`.
5. Add a "Related" link from `paywalled-devices` README to this repo.

## Repo settings

- Description: "How to get your data from each manufacturer under the EU Data Act: API, portal, e-mail or nothing. Sourced, graded A-D, with an Art. 4 request template."
- Topics: `eu-data-act`, `data-portability`, `home-assistant`, `evcc`, `right-to-repair`, `open-data`, `eu`.
- Website: the Pages URL.

## Facts for posts (as of 2026-11-28)

- 16 makers: 10 car groups, 3 appliance makers, 3 heating makers.
- Grades: A 2 (BSH Home Connect, Ford), B 3 (BMW, Tesla, Viessmann), C 4 (BYD, Electrolux, Hyundai, iDM),
  D 1 (Renault, paid B2B only per users), ? 6 (Mercedes-Benz, Miele, Porsche, Vaillant, VW Group, Volvo).
- Only 2 of 16 offer a free, real-time self-service API.
- 6 of 16 don't publish format, delay or cost clearly enough to grade.
- iDM's channel is "contact your installer"; BYD's is e-mail or letter, and users report no answer.
- The Data Act applies to connected products since 12 September 2025 (Art. 4: right of the user
  to access the data, without undue delay, free of charge, and where relevant continuously and in real time).

Wording rule: "the maker documents X" or "users report X", with link. Never "maker X breaks the law".
Not legal advice.

# Contributing

Corrections and new makers are welcome. One maker per pull request is easiest to review.

## Add or fix a maker

1. Copy any file in `data/` to `data/<maker>.json` (kebab-case; the file name must equal `id`).
2. Fill every required field (see the format in `README.md`). If you don't know, write `unknown`. Don't guess.
3. **Sources rule:** `sources` must start with at least one page **owned by the maker** (its Data Act page, developer portal, terms or information notice). Forum threads, GitHub discussions and Reddit posts go in `community_reports`, with a one-line summary of what the user actually got. If the maker's page is gone, use a Wayback Machine copy (`https://web.archive.org/...`) and say so in `notes`.
4. Set `last_checked` to the day you read the sources.
5. Run the checks:

   ```bash
   python3 build.py --check
   python3 -m unittest discover -s tests
   ```

6. Open a pull request. CI runs the same checks.

## Reporting what you got

Did you send a request and get (or not get) your data? Open an issue with the maker, the date, the channel you used, what arrived and in what format, and how long it took. Remove personal data (VIN, serial numbers, e-mail addresses) first.

## Grades

The A-D grade is computed from the fields (`dalib.grade`); don't edit it by hand. If you think a grade is wrong, fix the fields or open an issue about the rule.

## Links

A weekly job (`linkcheck.py`) checks every link. Links that return 404/410 fail the job; 403 and timeouts are listed as "unsure" because many maker sites block bots.

## Tone

Stick to the facts: what the maker documents and what users report, with links. This is not legal advice.

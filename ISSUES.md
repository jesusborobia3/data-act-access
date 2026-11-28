# Good first issues

Open each one with the label `good first issue`.

## 1. Renault Group: find the maker's own Data Act page

The Renault entry is based only on user reports in evcc #23684 (paid B2B offers, Mobilize). The
sources rule needs a page owned by Renault, Mobilize or Ampere. Look for their Data Act notice, the
"connected services" terms or the My Renault privacy pages, and update `data/renault-group.json`.
When it has a primary source, remove `renault-group` from `NEEDS_PRIMARY` in `tests/test_dalib.py`.

## 2. Add Stellantis (Peugeot, Citroën, Opel, Fiat, Jeep…)

New file `data/stellantis.json`. Start from the brands' "EU Data Act" or "connected services data"
pages. Experiences from evcc or Home Assistant users go in `community_reports`.

## 3. Add a heat pump maker: Daikin, Panasonic or Mitsubishi Electric

One pull request per maker. All three have cloud apps (Onecta, Comfort Cloud, MELCloud) used by
Home Assistant integrations. Find the maker's Data Act page or the data access section of the app terms.

## 4. Add Mazda

`data/mazda.json`. Look for the MyMazda / connected services Data Act notice on a European Mazda site.

## 5. Link Home Assistant and evcc integrations

Only one entry (VW Group) lists `integrations`. For each maker with an official or well-known
integration (Home Connect, Miele, Viessmann, Tesla, BMW, Ford…), add `{"name": ..., "url": ...}`
pointing to the Home Assistant integration page or the evcc docs. No code changes needed.

## 6. Tell us what you got

Did you send an Art. 4 request to any maker? Open an issue: maker, date, channel, what arrived, in
which format and how long it took. Remove VINs, serial numbers and e-mail addresses first.

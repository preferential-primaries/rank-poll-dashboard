# Presidential Primary Polling Dashboard

Unified reporting dashboard for ranked-choice-voting polls of the 2028 GOP
presidential nomination (and related contests), built from JotForm exports.

**Live dashboard:** https://preferential-primaries.github.io/rank-poll-dashboard/

## What's here

- `index.html` — the dashboard (static page; no build step). The Instant
  runoff tab offers a Table / Sankey view toggle: the Sankey diagram shows
  ballot flows between rounds as candidates are eliminated (same toggle on
  the 2024 archive page). If a filtered view's final round is tied, the
  winner banner discloses the tie and the tie-break winner
- `data/` — the unified dataset
  - `respondents.json` — one record per respondent (1,439 as of Nov 20, 2026),
    including each respondent's top-3 candidates and worded ideology label
  - `gop_rankings.json`, `dem_rankings.json` — ranked ballots, by respondent
    (each entry carries a `top3` flag for ranks 1–3)
  - `meta.json` — poll inventory, candidates, tribes, model note, and the
    per-poll ballot (`gop_offered` / `dem_offered`)
  - `candidate_availability.json` — which candidates each poll offered;
    this drives the dashboard's per-candidate denominators
  - `unified_*.csv` — the same dataset in archival CSV form
- `scripts/build_unified.py` — builds the unified dataset from raw JotForm
  exports (tribe coding, ideology rescaling, ranking normalization)
- `scripts/build_dashboard_data.py` — compacts the unified dataset into the
  dashboard's JSON files
- `docs/APPEND.md` — how to add a future poll

## 2024 cycle archive

A separate archive page reports the **2024 GOP Presidential Candidate Poll**
(Aug 17 – Sep 18, 2023; 736 respondents) — a previous primary cycle with a
different candidate field. It is linked from the dashboard header ("2024
cycle") and its results are never merged into the 2028-cycle data.

**Archive:** https://preferential-primaries.github.io/rank-poll-dashboard/2024.html

- `2024.html` — the archive page (same tab structure: Overview, Cross-tab,
  Instant runoff, Candidate detail, Data & methods; no tribe coding — the
  2024 form asked no policy questions)
- `data/2024_respondents.json`, `data/2024_gop_rankings.json`,
  `data/2024_meta.json` — the 2024 dataset (rankings carry `top3`/`top5`
  flags; 65 ballots assigned duplicate ranks, split fractionally in the
  runoff — see the archive's Data & methods tab)
- `scripts/build_2024.py` — builds the 2024 dataset from the JotForm CSV

Headline 2024 results: Trump leads first choice (203 marks, 27.7% of ranked
ballots); DeSantis leads top-3 (391) and wins the instant runoff (307.0 vs
Trump 241.0 in the final round).

## Sharing a view

The address bar tracks the current view — tab, filters, and the Instant
runoff Table/Sankey choice — as URL parameters (e.g.
`?tab=irv&state=VA&irv=sankey`), so a copied link opens the same view.
The Instant runoff tab's "Copy link to this view" button copies that link,
and "Download Sankey PNG" saves the current Sankey diagram as a PNG with
its title, filters, and sample caveat attached, ready for slides or email.
Both work on the 2028 dashboard and the 2024 archive page.

## Polls included

| Poll | n | Dates | Notes |
|------|---|-------|-------|
| Feb 2026 | 1,093 | Jan 26 – Sep 25, 2026 | 12-candidate GOP ballot; 1–5 ideology; pick-up-to-4 priorities |
| Apr 2026 (TX) | 327 | Mar 26 – May 26, 2026 | TX Senate run-off + 5-candidate presidential ballot; Iran, tariffs, election statements |
| Aug 2026 | 19 | Jul 22 – Aug 6, 2026 | 9-candidate GOP ballot + 9-name Democratic ballot; ranked election concerns |

## About the sample

Respondents came from opt-in internet responses to JotForm surveys shared
online. This was **not a scientific sample**: respondents self-selected,
there was no probability sampling, and results are not weighted to any
population. Treat the numbers as a read on the people who chose to respond,
not as representative of any electorate.

## Tribe model

Tribe scores follow the live presidential model, applied uniformly to all
polls: 90% policy priorities + 9% ideology + 1% election signal (August
only), renormalized over the components present. Candidate rankings are never
used for tribe classification. See `docs/APPEND.md` and the dashboard's
Data & methods tab for recoding notes.

## Privacy

No names, emails, or IP addresses are in this repo — only opaque submission
IDs, states, and demographic bands.

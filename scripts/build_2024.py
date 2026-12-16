#!/usr/bin/env python3
"""Build dashboard data files for the 2024 GOP Presidential Candidate Poll
(archive page). Source: JotForm CSV export downloaded Dec 16, 2026
(2024_GOP_Presidential_Candidate.csv, 736 rows, Aug 17 - Sep 18, 2023).

The 2024 form asked only: gender, age, state, political views (1-5), and a
Top-5 GOP candidate ranking (matrix widget). No policy priorities were
asked, so no tribe scoring is possible; the archive page mirrors the main
dashboard minus the tribe/DEM views.

Data quirks handled explicitly:
- The matrix widget let respondents assign the same rank to multiple
  candidates: 65 of 736 ballots have duplicate ranks (757 first-choice
  marks across 732 ballots that ranked anyone). Marks are counted as
  marked; the IRV splits a tied top rank fractionally.
- 4 ballots ranked nobody; they count in respondent totals but not in
  candidate denominators.
- Ideology was 1-5 (1 Very Liberal, 5 Very Conservative); rescaled to
  1-7 with the same mapping as Feb 2026 (1->1, 2->2, 3->4, 4->6, 5->7).
- Gender blank/"N/A" -> "" (not reported). State "Name (XX)" -> code XX.
"""
import csv
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "poll2024", "2024_GOP_Presidential_Candidate.csv")
OUT = os.path.join(HERE, "..", "data")

RANK = {"1st Choice": 1, "2nd Choice": 2, "3rd Choice": 3,
        "4th Choice": 4, "5th Choice": 5}
IDEO_RESCALE = {"1": 1, "2": 2, "3": 4, "4": 6, "5": 7}
IDEO_LABEL = {1: "Very Liberal", 2: "Liberal", 3: "Somewhat Liberal",
              4: "Moderate", 5: "Somewhat Conservative", 6: "Conservative",
              7: "Very Conservative"}


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
    cand_cols = [c for c in rows[0] if ">>" in c]
    cand_names = [c.split(">> ")[1] for c in cand_cols]

    # Order candidates by first-choice marks, descending.
    first_marks = Counter()
    for r in rows:
        for c in cand_cols:
            if r[c] == "1st Choice":
                first_marks[c.split(">> ")[1]] += 1
    candidates = sorted(cand_names, key=lambda n: -first_marks[n])
    cidx = {n: i for i, n in enumerate(candidates)}

    respondents = []
    rankings = []
    n_dup = 0
    n_ranked_ballots = 0
    for r in rows:
        entries = []  # [candIdx, rank, top3, top5]
        for c in cand_cols:
            v = (r[c] or "").strip()
            if v in RANK:
                rank = RANK[v]
                entries.append([cidx[c.split(">> ")[1]], rank,
                                1 if rank <= 3 else 0, 1 if rank <= 5 else 0])
        entries.sort(key=lambda e: (e[1], e[0]))
        ranks = [e[1] for e in entries]
        if len(ranks) != len(set(ranks)):
            n_dup += 1
        if entries:
            n_ranked_ballots += 1
        firsts = [candidates[e[0]] for e in entries if e[1] == 1]
        top3 = [candidates[e[0]] for e in entries if e[1] <= 3]
        top5 = [candidates[e[0]] for e in entries if e[1] <= 5]

        m = re.search(r"\(([A-Z]{2})\)\s*$", r["In which US state are you registered to vote?"] or "")
        state = m.group(1) if m else ""
        state_name = re.sub(r"\s*\([A-Z]{2}\)\s*$", "",
                            r["In which US state are you registered to vote?"] or "").strip()
        gender = (r["Gender"] or "").strip()
        if gender == "N/A":
            gender = ""
        raw = (r["Which best describes your political views?"] or "").strip()
        ideo = IDEO_RESCALE.get(raw)
        respondents.append({
            "submission_id": r["Submission ID"],
            "submission_date": (r["Submission Date"] or "")[:10],
            "state": state,
            "state_name": state_name,
            "gender": gender,
            "age": (r["Age"] or "").strip(),
            "ideology_1_7": ideo,
            "ideology_raw": raw,
            "ideology_label": IDEO_LABEL.get(ideo, ""),
            "gop_first_choices": firsts,
            "gop_first_choice": firsts[0] if firsts else "",
            "gop_n_ranked": len(entries),
            "gop_top3": top3,
            "gop_top5": top5,
        })
        rankings.append(entries)

    dates = sorted(x["submission_date"] for x in respondents if x["submission_date"])
    meta = {
        "generated": "2026-12-16",
        "archive": True,
        "n_respondents": len(respondents),
        "n_ballots_ranked": n_ranked_ballots,
        "n_duplicate_rank_ballots": n_dup,
        "poll": {
            "name": "2024 GOP Presidential Candidate Poll",
            "n": len(respondents),
            "min_date": dates[0],
            "max_date": dates[-1],
            "form_url": "https://www.jotform.com/232286349081156",
        },
        "gop_candidates": candidates,
        "first_choice_marks": {n: first_marks[n] for n in candidates},
    }

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "2024_respondents.json"), "w") as f:
        json.dump(respondents, f, separators=(",", ":"))
    with open(os.path.join(OUT, "2024_gop_rankings.json"), "w") as f:
        json.dump({"candidates": candidates, "rankings": rankings}, f, separators=(",", ":"))
    with open(os.path.join(OUT, "2024_meta.json"), "w") as f:
        json.dump(meta, f, indent=1)

    # Verification against the raw CSV counts.
    assert len(respondents) == 736, len(respondents)
    assert n_ranked_ballots == 732, n_ranked_ballots
    assert n_dup == 65, n_dup
    assert first_marks == Counter({
        "Donald Trump": 203, "Ron DeSantis": 161, "Nikki Haley": 104,
        "Vivek Ramaswamy": 89, "Chris Christie": 58, "Glenn Youngkin": 47,
        "Tim Scott": 38, "Mike Pence": 31, "Doug Burgum": 26}), first_marks
    print("OK: 736 respondents,", n_ranked_ballots, "ranked ballots,",
          n_dup, "duplicate-rank ballots")
    print("candidates:", candidates)
    print("first-choice marks:", dict(first_marks))


if __name__ == "__main__":
    main()

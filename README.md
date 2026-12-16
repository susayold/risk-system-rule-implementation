# Credit Risk System & Policy Implementation

[Open Credit Policy Lab](https://susayold.github.io/risk-system-rule-implementation/) · [English](https://susayold.github.io/risk-system-rule-implementation/?lang=en) · [Decision memo](public/Policy.pdf) · [Workbook](public/Policy.xlsx) · [BRD, controls and interview guide](GUIDE.md)

**Hold full rollout.** Reducing the PD cutoff from 25% to 20% moves 391,570 of 1,291,521 matured accounts out of automatic approval. The auto bad rate falls from 17.64% to 14.64% while review volume rises 150.02%. The proposed 20% rule misses both the auto-volume and review limits. None of 371 distinct historical routes across 6,110 settings clears all four study constraints.

## Review in three minutes

1. [Route a synthetic case](https://susayold.github.io/risk-system-rule-implementation/?policy=3#simulator). See both DTI and FICO reasons.
2. [Compare alternatives](https://susayold.github.io/risk-system-rule-implementation/#optimize). Compare #231 with the zero-direct-decline #250.
3. [Raise staffing to 132](https://susayold.github.io/risk-system-rule-implementation/?staff=132#operations). Inspect the daily balance and combined shock.
4. [Review integration evidence](https://susayold.github.io/risk-system-rule-implementation/?filter=5#tests). The 141 V2 checks include nine executed SIT checks.

## Reproduce from repository root

Use Python 3.12 and Node 24. Install requirements with `pip install -r requirements.txt openpyxl`. Verify the distributed snapshot first with `python lab/verify.py`. For a fresh run in a scratch clone:

```sh
python lab/study.py
python lab/check.py
python lab/verify.py --replay
npm ci
npx playwright install chromium
node lab/build.mjs
python -m http.server 8491 --bind 127.0.0.1
```

Run `node lab/webtest.mjs` in a second shell. To run the synthetic API use `uvicorn engine:app --app-dir lab --host 127.0.0.1 --port 8080` or build the Dockerfile and bind 127.0.0.1:8080 to container port 8080. Interactive schema at /docs. The hosted page needs no server API.

The published spreadsheet and PDF are frozen review outputs. For a new release review the commentary against the new run, use `python lab/report.py` and `node lab/book.mjs` (requires the separate OpenAI artifact-tool runtime), then run `python lab/manifest.py`, `python lab/verify.py` and rebuild the web assets. Commit the generated index and its hashed files together. CI reruns the historical pipeline, browser suite and container.

## Evidence boundary

The [protocol](PROTOCOL.md) predates the extended search. [Data audit](public/audit.json), [reconciliation](public/reconcile.csv), [tests](public/tests.csv) and [asset hashes](public/manifest.json) document the release. Browser charts use bundled aggregates, with synthetic cases for decision replay. The frozen booked-account input and V1 sources predate this release. Score-decile PD used outcomes from the same pool. No rejected-applicant outcomes, actual bank policies or production implementation are represented. Auto-route EL is not a realized loss reduction.

V1 documents, the original reports, packaged HTML and 88 historical checks are retained for reproducibility. V1 SIT rows were prefilled design records. Use the executed V2 evidence in public/ for current results. The compatibility generator now runs the V2 integration suite. Original Project 3 / Project 6 references refer to upstream source-package numbering.

Nguyễn Phạm Khôi Nguyên · [Portfolio](https://susayold.github.io/financial-risk-analytics-portfolio/)


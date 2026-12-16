# Credit Policy Lab | Implementation dossier

[Open the lab](https://susayold.github.io/risk-system-rule-implementation/) · [Decision memo](public/Policy.pdf) · [Editable workbook](public/Policy.xlsx) · [Protocol](PROTOCOL.md)

## Decision record CR-02

Hold full rollout. Keep the 20% policy in shadow analysis. None of the 371 distinct routes satisfies every research constraint. Under the closest route, 130,594 previously booked cases move to direct decline, yet the auto bad rate still reaches 16.51%. Dropping the review load this way has a substantial customer impact. No approval by any lender is implied.

| Measure | Baseline 25 / 35 | Proposal 20 / 35 | Oversight |
|---|---:|---:|---|
| Auto share | 79.79% | 49.47% | Commercial limit of 15 pp loss breached |
| Auto bad rate | 17.64% | 14.64% | Within illustrative 16% cap |
| Review | 261,015 | 652,585 | Growth of 150.02% exceeds 50% |
| Auto EL | 1,021.72M | 511.29M | Reduction exceeds 10% |
| Capture outside auto | 30.20% | 64.07% | Review and decline both count |

For random rollout fraction t under constant composition, auto count is 1,030,506 − 391,570t, auto bad count is 181,773 − 88,217t and reviews are 261,015 + 391,570t. Solving the volume constraint gives t ≤ 0.15 × 1,291,521 / 391,570. Workload requires t ≤ 0.5 × 261,015 / 391,570. Quality requires t ≥ (181,773 − 0.16 × 1,030,506) / (88,217 − 0.16 × 391,570). The last two intervals do not intersect. These limits govern the blended book. They are distinct from the quality of the pilot arm.

## Business requirements and functional specification

Each role below is an illustrative control owner. No organizational sign-off was collected.

| Requirement | Owner | Acceptance | Implementation and evidence |
|---|---|---|---|
| BR1 | Policy | Match 21 locked business cases | engine.decide, UAT001–021 |
| BR2 | Risk | Route missing and invalid PD before all bands, verify both inclusive edges | CR000, CR001 and CR01–05, B0–B4 |
| BR3 | IT | Reject unsupported fields, labels, wrong types and invalid range | Example schema, NEG cases |
| BR4 | Policy | Overlay changes only eligible auto routes and lists both reasons | CR030, OV and GRID cases |
| BR5 | IT | Persist input and output, verify reports, missing feed and scale | simulate, SIT001–009 |
| BR6 | Release lead | Restore 100 of 100 synthetic decisions | RECOVERY |
| BR7 | Operations | Reconcile inflow, completed, overdue and closing queue each day | ops.queue, Q0–Q6 |

[Traceability](public/trace.csv) · [Actual inputs and outputs](public/tests.csv) · [JSON schema](public/schema.json) · [Versioned settings](lab/policies.json)

### Routing contract

POST /simulate accepts synthetic cases only. SQLite records UTC time, normalized input and output for each accepted request. The response includes a row ID. Invalid contract requests return 422 before insertion. UI PD is a percentage, API PD is a fraction or null. DTI is a percentage, FICO is a numeric score. Grid settings use integer percentages and score thresholds. Only synthetic values should be entered, including when sharing URLs.

| Order | Trigger | Result |
|---|---|---|
| 1 | PD outside [0,1] | CR000 / X exception |
| 1 | PD null | CR001 / M missing-score review |
| 2 | Overlay enabled, PD ≤ auto, DTI ≥ cutoff or FICO < cutoff | CR030 / M with DTI and/or FICO |
| 3 | PD ≤ auto | A |
| 4 | PD ≤ upper | M |
| 5 | Otherwise | D |

For band rules the prefix CR01 through CR05 follows preset order 0–4. Custom configurations use GRID-. CR010 and CR020 are inactive. Fraud integration and manual overrides require separate data and approval. Candidate changes only the lower cutoff. Overlay adds 35 / 660. Decline sensitivity lowers the upper limit to 30%. The browser replays the logic locally, transmits no case to the API and does not store an audit database.

## Data dictionary and reconstruction

| Field | Meaning and controls |
|---|---|
| loan_id | Unique frozen row key, excluded from the web bundle |
| matured_flag | Use only value 1. Exclude 56,160 other rows |
| application_month | Application cohort, not an operational arrival timestamp |
| predicted_pd | Ten score-decile event rates assigned on the same pool |
| bad_flag | Supplied binary adverse outcome, evaluation only. No new regulatory default definition |
| ead / lgd | Historical exposure proxy and assumed severity. Routed EL sums PD × EAD × LGD |
| dti / fico | Historical overlay inputs. Retain 373 DTI values ≥100 to reproduce baseline |
| purpose, risk_grade, dti_band, fico_band | Descriptive segment groups for the five original policies |

See [audit](public/audit.json), [reconciliation](public/reconcile.csv), [months](public/months.csv) and [segments](public/segments.csv). Counts use matured booked accounts. Approved bad rate divides adverse auto outcomes by auto approvals. Capture divides adverse outcomes outside auto by all adverse outcomes. No repayment data exist for rejected applications. Score decile mapping used outcomes from this pool, so even the 2017 slice is descriptive. Conditional intervals resample event counts under a fixed empirical binomial rate, ignoring vintage correlation and score estimation uncertainty. The underlying raw score rebuild still requires the original Data Core.

### Search and financial sensitivity

The search crosses 235 valid PD pairs with 26 overlay choices. Routing is evaluated over occupied score, DTI, FICO and vintage cells. Identical route masks share an ID. The simulator retains exact custom thresholds even when the ID matches a preset. A chart point selects the first representative. The two-axis frontier ignores other constraints. A feasible policy would maximize capture, then auto volume and then minimize direct declines. Infeasible policies are ordered by breach count and summed percentage-point gaps before those tie-breakers. A near miss is not an approved alternative.

[Grid](public/grid.csv) · [Study data](public/study.json) · [Economics](public/economics.csv)

For a manual decline assumption d, add (1−d) × reviewed EAD and EL to the auto amounts. Apply the LGD factor to the combined loss. Labor covers all reviews, even declined ones. Contribution uses the same-period yield less funding and other costs on final EAD, minus scaled EL and labor. Default yield, funding and other rates are 14%, 5% and 1%. Hourly labor is 12 source units. At d = 30% the illustrated contribution rises from 66.49M to 89.84M. This assumes random review outcomes, identical pricing and no time discounting. Credit performance, funding and selection after real review remain unidentified. Economic presets change rates, LGD multiplier and d. Time and wages stay editable.

## Operating plan and monitoring

Daily inflow is rounded to the nearest case. Capacity is rounded down after converting headcount into productive minutes. First-in first-out processing includes opening backlog before new arrivals. A case left at close of its SLA day counts as overdue. Opening backlog represents a previous-day batch. For shocks, change inputs on days 5–14, restore on day 15. The one-day closure applies only on day 7. A missing-score shock routes 5% of all traffic to review and keeps the remaining mix. Recovery shows first empty queue after stress. [210 daily observations](public/queue.csv) use 30 days, full 20% allocation, 100 staff and 10,000 daily cases. Daily arrivals are assumptions. These scenarios do not describe actual staffing.

| Stage | Evidence and decision |
|---|---|
| Shadow | Compare only. No operational release |
| 5%, 10%, 25%, 50%, 100% | Test blended rates and staff capacity at each step. Screen all integer rollout percentages |
| Days 1–7 | IT monitors exception causes, missing PD, version and route mix. Stop on feed incident |
| Days 8–30 | Operations monitors backlog, SLA, overrides and mix changes. Simulated overdue cases trigger rollback |
| Matured cohort | Risk reviews auto quality and EL by segment. Hold on a missed policy limit. Require independent review before any expansion |

### Incident register and root cause analysis

INC-01 is a controlled feed fault. A 100-case set with PD 22% routes to auto at baseline. At 20%, 95 complete cases route to the PD review band and five forced nulls route to CR001. The route count alone hides the defect, so compare reason codes. Stop expansion, quarantine the affected feed, restore clean inputs and the old policy ID, replay the same cases and compare rule IDs. All 100 match. SIT009 separately covers the scale error 20 instead of 0.20. The rollback is a version-selection rehearsal through FastAPI. No production LOS, external feed or deployment switch is connected.

### Interview prompts

- **Why not pick the lowest bad rate?** Restricting approvals can improve conditional quality while reducing access and shifting work. Show the migration and capacity tables.
- **Why not report 49.96% savings?** It describes only the auto route. Review can return exposure to the book.
- **Why does the site display HOLD when tests pass?** Technical conformance and policy feasibility answer different questions.
- **What would change the recommendation?** Independent score calibration, rejected-applicant evidence where available, review outcomes, costs, operational timestamps and independently agreed limits.


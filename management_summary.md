# Project 6 Management Summary

## Executive View

Project 6 translates the closed Project 3 credit scorecard output into a risk-system implementation pack: policy impact, rule matrix, UAT/SIT, release controls, rollback triggers and post-implementation monitoring.

This is a historical accepted/booked-account simulation. It is not a real Loan Origination System configuration and not a full applicant-level approval simulation.

## Baseline Current Policy

- Current policy cutoff: 25% PD.
- Approval rate: 79.79%.
- Approved bad rate: 17.64%.
- Auto-approved routed EL: 1.022B routed EL units.

## Recommendation

No tightened scenario is recommended for immediate full rollout because all risk-reducing scenarios breach approval-drop and manual-review capacity appetite.

Recommended implementation path: **Scenario 1 Recommended Candidate 20%** as a phased controlled pilot, subject to Operations capacity sign-off, UAT/SIT pass and close post-release monitoring.

- Approval rate: 49.47% (-30.32pp vs current).
- Approved bad rate: 14.64% (-3.00pp vs current).
- Bad capture in non-approved queue: 64.07% (+33.88pp vs current).
- Auto-approved routed EL: 511.3M routed EL units (49.96% lower auto-approved routed EL versus baseline).
- Manual review volume: 652,585 accounts.
- Manual review capacity status: BREACH.

### Important Population Note

The scenario impact is based on a historical accepted/booked-account backtest. Because rejected applicants are not included and the observed booked-account PD range does not exceed the original 35% decline threshold, the main scenarios show 0% direct decline under the original decline rule.

This should not be interpreted as the absence of decline logic in a live environment. In production, direct decline would depend on the full applicant population, while manual review outcomes would further split into approved and declined cases. Scenario 4 was added to validate the decline routing path through a 30% decline-threshold sensitivity.

### Manual Review Business Implication

Scenario 1 is not a pure approve/decline change. It shifts a large portion of the portfolio from automatic approval into manual review. Therefore, implementation requires Operations capacity sign-off, reviewer staffing planning, queue SLA monitoring and phased rollout.

A manual-review outcome sensitivity is included to show how different human-review decline rates could affect the effective final approval rate.

## Senior Interpretation

Scenario 2 at 15% is the most conservative risk-reduction scenario, with approved bad rate 12.13%, but it is not business-feasible for immediate rollout because approval rate drops to 29.44% and manual review volume rises to 911,344 accounts.

Scenario 1 at 20% is the more balanced controlled-pilot candidate. It still breaches capacity appetite, so the correct recommendation is not full rollout; it is phased pilot, capacity planning and close monitoring.

Scenario 3 overlay provides only marginal incremental benefit versus Scenario 1: it moves 4,014 additional accounts into manual review and produces lower auto-approved routed EL by about 3.5M routed EL units. It should not be prioritized unless the business specifically wants DTI/FICO overlay controls.

Scenario 4 adds a 30% decline threshold sensitivity. It creates an actual decline population in the historical backtest: decline rate 10.11%. This validates the decline path beyond synthetic UAT cases.

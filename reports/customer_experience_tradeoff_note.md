# Customer Experience Trade-Off Note

Customer experience impact is proxied because the public dataset does not include complaints, churn or real manual-review SLA data.

## Proxies Used

- Approval-rate drop: fewer accounts pass automatically.
- Manual-review increase: more applicants wait for manual decisioning.
- Decline-rate increase: more customers receive a negative decision.

## Scenario View

| scenario_name | approval_rate | approval_rate_change_pp_vs_current | manual_review_rate | manual_review_rate_change_pp_vs_current | decline_rate |
| --- | --- | --- | --- | --- | --- |
| Baseline Current Policy 25% | 0.7979 | 0.0000 | 0.2021 | 0.0000 | 0.0000 |
| Scenario 1 Recommended Candidate 20% | 0.4947 | -0.3032 | 0.5053 | 0.3032 | 0.0000 |
| Scenario 2 Conservative Sensitivity 15% | 0.2944 | -0.5035 | 0.7056 | 0.5035 | 0.0000 |
| Scenario 3 20% + High DTI / Low FICO Overlay | 0.4916 | -0.3063 | 0.5084 | 0.3063 | 0.0000 |
| Scenario 4 20% + 30% Decline Threshold Sensitivity | 0.4947 | -0.3032 | 0.4042 | 0.2021 | 0.1011 |

## Customer Experience Recommendation

Scenario 1 should not be launched as an immediate full-population cutoff change because it reduces approval rate by more than 30 percentage points and materially increases manual review volume.

To reduce customer friction, the recommended approach is:

1. Start with a phased pilot on new applicants only.
2. Exclude renewal or existing-good-customer segments from the first rollout unless separately tested.
3. Monitor manual review SLA daily during the first week.
4. Add customer communication templates for manual-review delays.
5. Expand rollout only if approval rate, queue volume, exception rate and early delinquency remain within appetite.

Customer experience impact should be interpreted using proxy metrics only: approval drop, decline increase, manual review increase and estimated queue workload.
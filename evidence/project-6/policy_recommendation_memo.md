# Policy Recommendation Memo

## Recommendation

Do **not** proceed with immediate full rollout for any tightened scenario.

Proceed with **Scenario 1 Recommended Candidate 20%** only as a phased controlled pilot, subject to UAT/SIT pass, Operations capacity sign-off, release throttling and post-release monitoring.

Treat **Scenario 2 Conservative Sensitivity 15%** as conservative sensitivity only, not the recommended rollout path.

Treat **Scenario 3 20% + High DTI / Low FICO Overlay** as optional overlay sensitivity. It adds 4,014 extra manual-review accounts and only about $3.5M incremental expected-loss reduction versus Scenario 1, so it should not be prioritized unless business policy requires DTI/FICO controls.

## Manual Review Outcome Sensitivity

The policy simulation routes accounts into Approve, Manual Review, Decline and Exception. Manual Review is not a final credit outcome; it is an operational queue requiring human assessment.

For this reason, a manual-review outcome sensitivity is added. The sensitivity estimates final approval and decline outcomes under assumed manual-review decline rates of 20%, 30% and 40%.

This sensitivity is not a production forecast. It is a business planning tool to estimate operations workload, customer experience impact and possible effective decline rate after manual review.

| scenario_name | manual_review_volume | assumed_manual_review_decline_rate | estimated_manual_review_declines | estimated_manual_review_approvals | estimated_effective_approval_rate |
| --- | --- | --- | --- | --- | --- |
| Scenario 1 Recommended Candidate 20% | 652585 | 0.2000 | 130517 | 522068 | 0.8989 |
| Scenario 1 Recommended Candidate 20% | 652585 | 0.3000 | 195776 | 456809 | 0.8484 |
| Scenario 1 Recommended Candidate 20% | 652585 | 0.4000 | 261034 | 391551 | 0.7979 |

## Final Recommendation

Scenario 1 — 20% cutoff remains the preferred controlled pilot candidate. It reduces approved bad rate below the 16% appetite and materially reduces expected loss, but it breaches approval-drop and manual-review capacity appetite. Therefore, it should not be rolled out immediately to the full population.

Recommended implementation approach:

1. Run as a phased pilot.
2. Start with a limited new-applicant segment.
3. Monitor approval rate, manual review SLA, exception rate and early delinquency.
4. Require Operations capacity sign-off before expansion.
5. Use rollback triggers if approval drop, queue volume or system exception rate exceeds appetite.

## Decision Logic

The recommended policy is selected using these criteria:

1. Reduce approved bad rate.
2. Reduce approved expected loss by at least 10% if possible.
3. Improve bad capture in manual review / decline / exception queues.
4. Avoid approval-rate reduction beyond risk appetite where possible.
5. Avoid manual-review overload unless mitigated by phased rollout or temporary staffing.
6. Pass UAT/SIT and release governance checks.
7. If risk-reducing scenarios breach business capacity, recommend phased pilot rather than full rollout.

## Risk Appetite Assessment

| scenario_name | approved_bad_rate_appetite_status | expected_loss_reduction_status | approval_drop_status | manual_review_capacity_status | bad_capture_improvement_status |
| --- | --- | --- | --- | --- | --- |
| Baseline Current Policy 25% | BREACH | WATCH | PASS | PASS | WATCH |
| Scenario 1 Recommended Candidate 20% | PASS | PASS | BREACH | BREACH | PASS |
| Scenario 2 Conservative Sensitivity 15% | PASS | PASS | BREACH | BREACH | PASS |
| Scenario 3 20% + High DTI / Low FICO Overlay | PASS | PASS | BREACH | BREACH | PASS |
| Scenario 4 20% + 30% Decline Threshold Sensitivity | PASS | PASS | BREACH | BREACH | PASS |

## Caveat

The current public dataset represents historical accepted/booked accounts. Rejected applicants do not have observed repayment outcomes, so this is a backtest-style policy simulation rather than a complete production approval-rate forecast.
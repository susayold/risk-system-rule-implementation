# Project 6 — Risk System Rule Implementation, UAT/SIT & Deployment Control

## Portfolio review path

- Start: `OPEN_THIS_FIRST.html`
- Decision summary: `EXECUTIVE_SUMMARY.md`
- Policy recommendation: `policy_recommendation_memo.md`
- Validation: `VALIDATION_SUMMARY.md`
- Limitations: `LIMITATIONS.md`
- Artifact map: `ARTIFACT_INDEX.md`

## One-Minute Summary

This project converts the closed Project 3 credit risk scorecard output into a controlled decision-rule implementation pack. It demonstrates policy impact assessment, BRD writing, rule configuration, UAT/SIT coverage, release control, rollback planning and post-implementation monitoring.

It does **not** claim access to a real Loan Origination System. It is a recruiter-facing simulation of how Risk turns PD/cutoff analytics into governed implementation.

## Business Question

If Project 3 produces PD scores and cutoff options, how should Risk translate those outputs into system rules, quantify policy impact, test the rules and control release risk?

## Policy Scenarios

| Scenario | Rule | Approval Rate | Approved Bad Rate | Auto-approved routed EL |
|---|---|---:|---:|---:|
| Current policy | PD <= 25% approve | 79.79% | 17.64% | 1.022B routed EL units |
| Controlled pilot candidate | PD <= 20% approve | 49.47% | 14.64% | 511.3M routed EL units |
| Conservative sensitivity | PD <= 15% approve | 29.44% | 12.13% | 252.3M routed EL units |
| Segment overlay | 20% policy plus high DTI / low FICO manual review | 49.16% | 14.61% | 507.8M routed EL units |
| Decline threshold sensitivity | 20% approve, 30% manual-review upper band | 49.47% | 14.64% | 511.3M routed EL units |

## Why Decline Rate Is 0% in Most Scenarios

The main policy scenarios are evaluated on a historical accepted/booked-account population. This means the data represents loans that had already passed the original lender approval process. Rejected applicants are not included and do not have observed repayment outcomes.

As a result, the observed PD range in this booked-account sample does not exceed the original 35% decline threshold. Therefore, Baseline, Scenario 1, Scenario 2 and Scenario 3 show 0% declined accounts under the original PD > 35% decline rule.

This does not mean the decline rule is invalid. It means the backtest population is not a full applicant-level production population. In a live applicant flow, some applicants above the decline threshold would be declined directly, and some manual review cases would ultimately be declined after human review.

Scenario 4 was added as a decline-threshold sensitivity using a 30% decline threshold to validate the actual decline routing path within the available booked-account population.

## Recommendation

No tightened scenario is recommended for immediate full rollout because all risk-reducing scenarios breach approval-drop and manual-review capacity appetite.

Scenario 1 at 20% is the preferred **controlled pilot candidate** because it brings approved bad rate below the 16% appetite target and materially reduces expected loss. It still requires phased rollout, Operations capacity sign-off and close monitoring.

Scenario 2 at 15% is conservative sensitivity only, not a recommended rollout path, because approval volume and manual-review workload impact are too severe.

Scenario 4 is added to validate an actual decline path in historical data because the original 35% decline threshold creates no declined accounts in the accepted/booked backtest.

## Rebuild Modes

- Quick validation: run `python scripts/05_validate_outputs.py` using included Project 6 outputs and `inputs/reference_project3/`.
- Full rebuild: run scripts `01` to `05`; this requires the local Project 0 Data Core because account-level source data is not fully duplicated in this project narrative.

## Key Files

- `business_requirement_document.md`
- `policy_recommendation_memo.md`
- `policy_scenario_impact_summary.csv`
- `reports/manual_review_outcome_sensitivity.csv`
- `excel/policy_change_impact_assessment.xlsx`
- `credit_decision_rule_matrix.csv`
- `uat_test_cases.csv`
- `sit_test_cases.csv`
- `rollback_plan.md`
- `post_implementation_monitoring.md`
- `validation/validation_report.md`

## Limitation

Policy impact is simulated on historical accepted/booked accounts. It is not a full applicant-level production approval simulation because rejected applicants do not have observed repayment outcomes.

This project should be interpreted as a booked-account policy backtest and rule-governance simulation, not a full applicant-level production approval simulation.

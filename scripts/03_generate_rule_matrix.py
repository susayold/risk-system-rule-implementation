from __future__ import annotations

import pandas as pd

from project6_common import (
    HIGH_DTI_THRESHOLD,
    LOW_FICO_THRESHOLD,
    MANUAL_REVIEW_MINUTES_PER_CASE,
    MANUAL_REVIEW_UPPER_PD,
    PROJECT,
    REPORTS_DIR,
    SCENARIOS,
    ensure_dirs,
    format_routed_el_units,
    pct,
)


def load_summary() -> pd.DataFrame:
    path = REPORTS_DIR / "policy_scenario_impact_summary.csv"
    if not path.exists():
        raise FileNotFoundError("Run 02_simulate_policy_scenarios.py before this script.")
    return pd.read_csv(path)


def write_assumption_register() -> None:
    rows = [
        ("A001", "LGD", "Loan-level LGD from Project 3", "Expected loss calculation", "Used as a portfolio proxy derived from available Project 3 data because bank-sourced recovery/default workout data is not available", "Not a validated production LGD model"),
        ("A002", "Manual review handling time", f"{MANUAL_REVIEW_MINUTES_PER_CASE} minutes per case", "Operations workload estimate", "Used as a simple planning assumption to translate queue volume into staffing workload", "Actual handling time depends on case complexity"),
        ("A003", "High DTI threshold", f"{HIGH_DTI_THRESHOLD:.0f}%", "Segment overlay", "35% is used as a practical affordability risk threshold for demonstration and can be tuned by policy appetite", "Not a regulatory cutoff"),
        ("A004", "Low FICO threshold", f"{LOW_FICO_THRESHOLD:.0f}", "Segment overlay", "660 approximates a lower-credit-quality borrower band for demonstration", "Actual lender thresholds may differ"),
        ("A005", "Manual review upper PD band", f"{MANUAL_REVIEW_UPPER_PD:.0%}", "Decision rule matrix", "Used to define the original manual review band before direct-decline routing", "Original threshold creates no direct decline in accepted/booked backtest"),
        ("A005B", "Decline threshold sensitivity", "PD > 30%", "Decline path sensitivity", "Added to validate actual direct decline routing in the available booked-account population", "Sensitivity only; not a recommended production threshold"),
        ("A006", "Approved bad rate appetite", "<= 16%", "Recommendation criteria", "Target used to illustrate policy governance and trade-off evaluation", "Internal risk appetite would be set by Risk Committee"),
        ("A007", "Expected loss reduction target", ">= 10% if possible", "Recommendation criteria", "Creates a measurable financial-risk improvement target for scenario comparison", "Illustrative appetite threshold"),
        ("A008", "Approval drop limit", "Not worse than -15pp", "Business guardrail", "Prevents a risk-only recommendation from damaging approval volume/customer experience excessively", "Actual tolerance depends on commercial strategy"),
        ("A009", "Manual review capacity limit", "<= +50% vs current policy unless justified", "Operations guardrail", "Controls queue workload and staffing risk before release", "Actual capacity depends on staffing and SLA"),
        ("A010", "Manual review decline rate", "20% / 30% / 40%", "Manual review sensitivity", "Used for sensitivity planning because manual review is not a final decision outcome in the backtest", "Not observed live reviewer outcome"),
        ("A011", "Customer experience proxy", "Approval drop, decline increase, manual review increase", "Customer experience note", "Used because public data has no complaints, churn or manual review SLA outcomes", "Proxy only"),
        ("A012", "Accepted/booked population", "Historical accepted/booked accounts only", "Population limitation", "Source data has observed repayment outcomes for booked accounts only", "Not full applicant-level production simulation"),
        ("A013", "Term field fallback", "Loan term unavailable in Project 3 base", "Input contract fallback", "Term is retained only as an optional descriptive placeholder", "Not used in Project 6 MVP impact rules"),
    ]
    pd.DataFrame(
        rows,
        columns=[
            "assumption_id",
            "assumption_name",
            "assumption_value",
            "used_in",
            "justification",
            "limitation",
        ],
    ).to_csv(PROJECT / "assumption_register.csv", index=False)


def write_rule_matrix() -> None:
    rows = [
        ("CR000", 0, "Invalid PD score", "predicted_pd < 0 OR predicted_pd > 1", "Exception Queue", "All scenarios", "Active", "System/data defect; block normal decisioning"),
        ("CR001", 0, "Missing PD score", "predicted_pd IS NULL", "Manual Review", "All scenarios", "Active", "Data exception routed to manual decisioning"),
        ("CR010", 1, "Hard policy override - low income/high risk", "annual_inc < 20000 AND predicted_pd > 0.15", "Manual Review", "Future scenario", "Documented only", "Governance example; not applied to MVP impact reconciliation"),
        ("CR020", 2, "Fraud/operational hold", "external_hold_flag = 1", "Manual Review", "Future scenario", "Documented only", "Reserved for future Fraud/OpRisk integration"),
        ("CR030", 3, "Segment overlay", "scenario = overlay AND predicted_pd <= 0.20 AND (dti >= 35 OR fico < 660)", "Manual Review", "Scenario 3", "Active", "Controls borderline approvals with high DTI or low FICO"),
    ]
    for idx, scenario in enumerate(SCENARIOS, start=1):
        label = scenario.scenario_name
        rows.extend(
            [
                (
                    f"CR{idx:02d}A",
                    4,
                    f"{label} approve band",
                    f"predicted_pd <= {scenario.approve_cutoff:.2f}",
                    "Approve",
                    scenario.scenario_id,
                    "Active",
                    "Normal PD cutoff approval rule",
                ),
                (
                    f"CR{idx:02d}M",
                    4,
                    f"{label} manual review band",
                    f"{scenario.approve_cutoff:.2f} < predicted_pd <= {scenario.manual_upper_cutoff:.2f}",
                    "Manual Review",
                    scenario.scenario_id,
                    "Active",
                    "Borderline risk routed to manual review",
                ),
                (
                    f"CR{idx:02d}D",
                    4,
                    f"{label} decline band",
                    f"predicted_pd > {scenario.manual_upper_cutoff:.2f}",
                    "Decline",
                    scenario.scenario_id,
                    "Active",
                    "High PD routed to decline",
                ),
            ]
        )
    pd.DataFrame(
        rows,
        columns=[
            "rule_id",
            "priority",
            "rule_name",
            "condition",
            "decision_output",
            "scenario_scope",
            "mvp_status",
            "business_rationale",
        ],
    ).to_csv(PROJECT / "credit_decision_rule_matrix.csv", index=False)


def write_core_docs(summary: pd.DataFrame) -> None:
    baseline = summary[summary["is_baseline"] == True].iloc[0]
    recommended = summary[summary["scenario_id"] == "scenario_1_recommended_20"].iloc[0]
    conservative = summary[summary["scenario_id"] == "scenario_2_conservative_15"].iloc[0]
    overlay = summary[summary["scenario_id"] == "scenario_3_overlay_20"].iloc[0]
    decline_sensitivity = summary[summary["scenario_id"] == "scenario_4_decline_threshold_30"].iloc[0]

    readme = f"""# Project 6 — Risk System Rule Implementation, UAT/SIT & Deployment Control

## One-Minute Summary

This project converts the closed Project 3 credit risk scorecard output into a controlled decision-rule implementation pack. It demonstrates policy impact assessment, BRD writing, rule configuration, UAT/SIT coverage, release control, rollback planning and post-implementation monitoring.

It does **not** claim access to a real Loan Origination System. It is a recruiter-facing simulation of how Risk turns PD/cutoff analytics into governed implementation.

## Business Question

If Project 3 produces PD scores and cutoff options, how should Risk translate those outputs into system rules, quantify policy impact, test the rules and control release risk?

## Policy Scenarios

| Scenario | Rule | Approval Rate | Approved Bad Rate | Auto-approved routed EL |
|---|---|---:|---:|---:|
| Current policy | PD <= 25% approve | {pct(baseline['approval_rate'])} | {pct(baseline['approved_bad_rate'])} | {format_routed_el_units(baseline['approved_expected_loss'])} |
| Controlled pilot candidate | PD <= 20% approve | {pct(recommended['approval_rate'])} | {pct(recommended['approved_bad_rate'])} | {format_routed_el_units(recommended['approved_expected_loss'])} |
| Conservative sensitivity | PD <= 15% approve | {pct(conservative['approval_rate'])} | {pct(conservative['approved_bad_rate'])} | {format_routed_el_units(conservative['approved_expected_loss'])} |
| Segment overlay | 20% policy plus high DTI / low FICO manual review | {pct(overlay['approval_rate'])} | {pct(overlay['approved_bad_rate'])} | {format_routed_el_units(overlay['approved_expected_loss'])} |
| Decline threshold sensitivity | 20% approve, 30% manual-review upper band | {pct(decline_sensitivity['approval_rate'])} | {pct(decline_sensitivity['approved_bad_rate'])} | {format_routed_el_units(decline_sensitivity['approved_expected_loss'])} |

## Why Decline Rate Is 0% in Most Scenarios

The main policy scenarios are evaluated on a historical accepted/booked-account population. This means the data represents loans that had already passed the original lender approval process. Rejected applicants are not included and do not have observed repayment outcomes.

As a result, the observed PD range in this booked-account sample does not exceed the original 35% decline threshold. Therefore, Baseline, Scenario 1, Scenario 2 and Scenario 3 show 0% declined accounts under the original PD > 35% decline rule.

This does not mean the decline rule is invalid. It means the backtest population is not a full applicant-level production population. In a live applicant flow, some applicants above the decline threshold would be declined directly, and some manual review cases would ultimately be declined after human review.

Scenario 4 was added as a decline-threshold sensitivity using a 30% decline threshold to validate the actual decline routing path within the available booked-account population.

## Recommendation

No tightened scenario is recommended for immediate full rollout because all risk-reducing scenarios breach approval-drop and manual-review capacity appetite.

Scenario 1 at 20% is the preferred **controlled pilot candidate** because it brings approved bad rate below the 16% appetite target and produces lower auto-approved routed EL. It still requires phased rollout, Operations capacity sign-off and close monitoring.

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
"""
    (PROJECT / "README.md").write_text(readme, encoding="utf-8")

    brd = f"""# Business Requirement Document

## Change Request

Implement a candidate credit decision rule change based on Project 3 PD scorecard output.

## Background

Project 3 produced a formula-first credit risk scorecard and cutoff analysis. Current policy simulation at a 25% PD approval cutoff produces an approved bad rate of {pct(baseline['approved_bad_rate'])}, above the draft appetite target of 16%.

## Proposed Rule Change

Current policy:

```text
PD <= 25%        -> Approve
25% < PD <= 35% -> Manual Review
PD > 35%         -> Decline
```

Recommended candidate:

```text
PD <= 20%        -> Approve
20% < PD <= 35% -> Manual Review
PD > 35%         -> Decline
```

Conservative sensitivity:

```text
PD <= 15%        -> Approve
15% < PD <= 35% -> Manual Review
PD > 35%         -> Decline
```

Segment overlay sensitivity:

```text
Start from 20% policy.
If PD <= 20% and (DTI >= 35% or FICO < 660), route to Manual Review instead of Approve.
```

Decline-threshold sensitivity:

```text
PD <= 20%        -> Approve
20% < PD <= 30% -> Manual Review
PD > 30%         -> Decline
```

## Business Impact

- Current approval rate: {pct(baseline['approval_rate'])}.
- Candidate approval rate: {pct(recommended['approval_rate'])}.
- Current approved bad rate: {pct(baseline['approved_bad_rate'])}.
- Candidate approved bad rate: {pct(recommended['approved_bad_rate'])}.
- Current auto-approved routed EL: {format_routed_el_units(baseline['approved_expected_loss'])}.
- Candidate auto-approved routed EL: {format_routed_el_units(recommended['approved_expected_loss'])}.

The 20% candidate is not approved for immediate full rollout because it breaches approval-drop and manual-review capacity appetite. It is a controlled pilot candidate.

## Acceptance Criteria

- Rule matrix reviewed by Risk.
- UAT boundary cases pass.
- SIT data mapping and reporting feed pass.
- Rollback trigger and post-implementation monitoring are approved.
- Operations signs off manual review capacity or phased rollout plan.

## Out Of Scope

- Real LOS configuration.
- Full applicant-level simulation including rejected applicants.
- Production model validation or model recalibration.
"""
    (PROJECT / "business_requirement_document.md").write_text(brd, encoding="utf-8")

    limitation = """# Limitation Note

Project 6 is a simulated risk-system implementation pack.

It does not claim:

- access to a real Loan Origination System;
- production rule deployment;
- independently validated production scorecard approval;
- full applicant-level approval simulation;
- real Operations SLA, complaint, churn or customer friction data.

The impact analysis uses historical accepted/booked accounts from Project 3. Rejected applicants do not have observed repayment outcomes, so approval-rate and bad-rate impacts should be interpreted as a booked-account backtest and policy simulation.

Customer experience impact is proxied by approval-rate drop, decline-rate increase and manual-review increase. Operations workload is proxied by manual-review volume and the configurable assumption of 10 minutes per case.

Loan term is retained only as an optional descriptive placeholder and is not used in the MVP policy impact simulation because reliable term values are not exposed in the current Project 3 account base.
"""
    (PROJECT / "limitation_note.md").write_text(limitation, encoding="utf-8")

    recruiter = """# Recruiter Summary

## Project

Risk System Rule Implementation, UAT/SIT & Deployment Control.

## What This Shows

I can translate a credit risk scorecard into business rules, quantify policy impact, write BRD-style requirements, design UAT/SIT test cases, define rollback triggers and set post-release monitoring.

## Business Value

The project shows how Risk changes approval routing, approved bad rate and auto-approved routed EL while controlling operational workload and release risk.

## Tools

Python, Excel, CSV control packs, risk governance documentation.

## Interview Story

Project 3 gives PD and cutoff logic. Project 6 takes that output and asks: if Risk wants to tighten policy, what happens to approval rate, bad rate, auto-approved routed EL, manual review volume and release risk? I then turn the chosen scenario into a rule matrix, UAT/SIT cases, rollback plan and post-release monitoring.
"""
    (PROJECT / "recruiter_summary.md").write_text(recruiter, encoding="utf-8")

    data_access = """# Data Access And Rebuild Modes

## Quick Validation Mode

This package includes the generated Project 6 outputs and Project 3 reference reports under:

```text
inputs/reference_project3/
```

To validate the package artifacts:

```text
python scripts/05_validate_outputs.py
```

Quick validation checks required files, scenario math, UAT/SIT results, traceability and reconciliation against the included Project 3 cutoff reference.

## Full Rebuild Mode

To rerun the full account-level rebuild from Project 0 and Project 3 source data, run:

```text
python scripts/01_load_project3_outputs.py
python scripts/02_simulate_policy_scenarios.py
python scripts/03_generate_rule_matrix.py
python scripts/04_generate_uat_sit_cases.py
python scripts/05_validate_outputs.py
```

Full rebuild requires the local Project 0 Data Core:

```text
D:\\data\\FinancialRiskDataCore
```

This dependency is intentional because raw/source data is managed centrally in Project 0, while Project 6 is the rule implementation and governance pack.

## Scope Note

Policy impact is simulated on historical accepted/booked accounts. It is not a full applicant-level production approval simulation because rejected applicants do not have observed repayment outcomes.

The `term` field is retained only as an optional descriptive placeholder. It is not used in the MVP policy impact simulation because the current Project 3 account base does not expose reliable term values.
"""
    (PROJECT / "DATA_ACCESS.md").write_text(data_access, encoding="utf-8")

    # Root copies of memos generated by script 02.
    for name in ["management_summary.md", "policy_recommendation_memo.md"]:
        src = REPORTS_DIR / name
        if src.exists():
            (PROJECT / name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")

    business_question = """# Business Question

How should a Risk team translate Project 3 PD/cutoff analytics into controlled decision rules, quantify the policy impact, test implementation logic and manage release risk?
"""
    (PROJECT / "business_question.md").write_text(business_question, encoding="utf-8")

    methodology = """# Methodology Note

1. Rebuild Project 3 formula-first account-level PD using the same WOE/IV score logic.
2. Simulate current and candidate decision policies on matured accepted/booked accounts.
3. Measure approval rate, approved bad rate, bad capture, expected loss and manual-review workload.
4. Compare scenarios against risk appetite and operational guardrails.
5. Convert recommended policy into rule matrix, UAT/SIT cases, release controls and monitoring.
"""
    (PROJECT / "methodology_note.md").write_text(methodology, encoding="utf-8")


def write_governance_docs() -> None:
    rollback = """# Rollback Plan

## Rollback Triggers

Rollback should be considered if any trigger occurs:

- Approval rate deviates more than 5pp from expected in the first 7 days.
- Manual review volume exceeds 150% of expected.
- System exception rate exceeds 1% of processed applications.
- Critical rule-mapping defect is found in production monitoring.
- Operations cannot meet manual review SLA.

## Rollback Steps

1. Risk owner notifies IT, Operations and Product.
2. Freeze new rule promotion.
3. Revert rule version to prior approved configuration.
4. Flag impacted applications processed under the new rule.
5. Reprocess or manually review impacted cases where required.
6. Open incident record and RCA.
7. Report issue and action plan to Risk Committee within 7 days.
"""
    (PROJECT / "rollback_plan.md").write_text(rollback, encoding="utf-8")

    monitoring = """# Post-Implementation Monitoring

## Day 1-7

- Approval rate vs simulation.
- Manual review volume vs expected.
- Exception queue count.
- Rule execution error count.

## Week 2-4

- Decision distribution by rule.
- Manual review SLA.
- Segment impact by FICO, DTI, purpose and risk grade.
- Override and exception trends.

## Month 2-3

- Early bad-rate proxy as performance emerges.
- Portfolio quality trend.
- Risk appetite breach review.
- Recommendation: keep, recalibrate, rollback or tune overlay.
"""
    (PROJECT / "post_implementation_monitoring.md").write_text(monitoring, encoding="utf-8")

    incident = """# Incident Management Playbook

## Incident Fields

- Incident ID
- Date detected
- Detected by
- Severity
- Affected rule
- Accounts affected
- Business impact
- Immediate action
- Owner
- Status

## Severity Guide

- Critical: wrong decision output or major customer/business impact.
- High: material volume deviation, SLA breach or exception spike.
- Medium: reporting mismatch or non-critical rule defect.
- Low: documentation or evidence issue.
"""
    (PROJECT / "incident_management_playbook.md").write_text(incident, encoding="utf-8")

    rca = """# RCA Template

## Incident Summary

Incident ID:
Date:
Severity:
Detected by:

## What Happened

Describe the exact rule, data or reporting issue.

## Impact

- Accounts affected:
- Decision impact:
- Financial impact:
- Customer impact:

## Root Cause

- People:
- Process:
- System:
- Data:

## Corrective Action

Action:
Owner:
Due date:

## Preventive Action

Action:
Owner:
Due date:

## Sample RCA 1 — Manual Review Capacity Breach

Issue: Manual review volume exceeded expected range after policy release.
Root cause: Operations capacity assumption did not include weekend backlog.
Corrective action: Add temporary reviewer capacity and throttle rollout.
Preventive action: Add release calendar and staffing capacity check to pre-release checklist.

## Sample RCA 2 — PD Boundary Rule Logic Error

Incident ID: INC-002
Date Detected: YYYY-MM-DD
Detected By: UAT boundary test
Severity: High

### Description

Applications with PD exactly equal to 20.00% were routed to Manual Review instead of Approve under the 20% cutoff rule.

### Expected Behavior

PD <= 20% should be routed to Approve.

### Actual Behavior

PD = 20.00% was routed to Manual Review.

### Impact

Boundary applicants were incorrectly moved from Approve to Manual Review, increasing queue volume and creating inconsistent treatment around the cutoff.

### Root Cause Analysis

Level 1 — What happened?

The rule engine used `PD < 20%` instead of `PD <= 20%`.

Level 2 — Why did it happen?

The rule matrix and implementation logic were not reconciled during test case design.

Level 3 — Root cause

Process control failure: boundary condition was not explicitly reviewed during rule configuration sign-off.

### Immediate Action

Correct rule operator from `<` to `<=`.

### Preventive Actions

- Add exact-boundary UAT cases for every cutoff.
- Require rule matrix vs code logic reconciliation before SIT sign-off.
- Add automated validation for boundary conditions.

### Status

Closed after UAT retest passed.

## Sample RCA 3 — PD Data Mapping Failure

Incident ID: INC-003
Date Detected: YYYY-MM-DD
Detected By: SIT input mapping test
Severity: Critical

### Description

The scoring feed sent PD values in percentage format, for example `20` instead of decimal format `0.20`.

### Expected Behavior

The decision engine expects PD in decimal scale between 0 and 1.

### Actual Behavior

PD values greater than 1 were detected and routed to Exception Queue.

### Impact

If not detected, the release could incorrectly classify a large number of valid applications as invalid or high risk. The issue could lead to mass exception routing and operational backlog.

### Root Cause Analysis

Level 1 — What happened?

PD scale mismatch between scoring output and decision engine input.

Level 2 — Why did it happen?

Input contract did not enforce scale validation during upstream feed generation.

Level 3 — Root cause

System integration control gap: missing data contract validation between scoring engine and rule engine.

### Immediate Action

Block release and route affected records to Exception Queue.

### Preventive Actions

- Add PD range validation before rule execution.
- Add input contract sign-off between Risk and IT.
- Add SIT case for PD scale mismatch.
- Add automated data quality check: PD must be between 0 and 1.

### Status

Closed after scoring feed validation was added.
"""
    (PROJECT / "rca_template.md").write_text(rca, encoding="utf-8")

    pd.DataFrame(
        [
            ("v0.1", "2026-07-10", "Draft", "Initial Project 6 MVP planning draft based on Project 3 scorecard outputs", "Risk Analytics", "Complete"),
            ("v1.1", "2026-07-10", "Design", "Added input contract, risk appetite, metric definitions, rule priority and boundary logic", "Risk Analytics", "Complete"),
            ("v1.3", "2026-07-10", "Enhancement", "Added Scenario 4 decline-threshold sensitivity and clarified no immediate full rollout recommendation", "Risk Analytics", "Complete"),
            ("v1.4", "2026-07-10", "Governance", "Improved traceability relative paths, UAT count, SIT wording and scenario overlay interpretation", "Risk Analytics", "Complete"),
            ("v1.5", "2026-07-10", "Packaging", "Created portable ZIP package and corrected term field as optional not used in MVP impact", "Risk Analytics", "Complete"),
            ("v1.6", "2026-07-10", "Final polish", "Added decline-path notes, manual-review outcome sensitivity, RCA samples, release evidence and negative SIT cases", "Risk Analytics", "Complete"),
        ],
        columns=["version", "date", "change_type", "description", "owner", "status"],
    ).to_csv(PROJECT / "change_log.csv", index=False)

    pd.DataFrame(
        [
            ("OVR001", 0.14, 18000, 0, "Standard", 28, 700, "Low income override", "Manual Review", "Low income requires affordability check even though PD is below 20%"),
            ("OVR002", 0.10, 55000, 1, "Standard", 22, 720, "Fraud/operational hold", "Manual Review", "External hold overrides normal approve"),
            ("OVR003", pd.NA, 60000, 0, "Standard", 30, 690, "Missing PD override", "Manual Review", "Missing score must route to manual review/data exception"),
            ("OVR004", 1.20, 60000, 0, "Standard", 30, 690, "Invalid PD override", "Exception Queue", "Invalid PD scale must be blocked before rule execution"),
            ("OVR005", 0.18, 75000, 0, "VIP", 25, 710, "Normal PD cutoff", "Approve", "No hard override triggered"),
        ],
        columns=[
            "case_id",
            "predicted_pd",
            "annual_inc",
            "external_hold_flag",
            "customer_tier",
            "dti",
            "fico",
            "expected_rule_triggered",
            "expected_decision",
            "reason",
        ],
    ).to_csv(REPORTS_DIR / "override_policy_demo_cases.csv", index=False)

    pd.DataFrame(
        [
            ("BRD", "business_requirement_document.md", "Policy scope and expected impact documented", "Complete"),
            ("Rule matrix", "credit_decision_rule_matrix.csv", "Priority and decision logic documented", "Complete"),
            ("UAT", "uat_test_cases.csv", "Boundary and exception cases documented", "Pending script 04"),
            ("SIT", "sit_test_cases.csv", "Integration and negative failure-path cases documented", "Pending script 04"),
            ("Rollback", "rollback_plan.md", "Rollback triggers and steps documented", "Complete"),
            ("Monitoring", "post_implementation_monitoring.md", "Day/week/month monitoring documented", "Complete"),
            ("Manual review sensitivity", "reports/manual_review_outcome_sensitivity.csv", "Manual review outcome planning sensitivities documented", "Complete"),
            ("Override demo", "reports/override_policy_demo_cases.csv", "Rule priority and override cases documented", "Complete"),
            ("RCA", "rca_template.md", "Boundary and PD mapping RCA examples documented", "Complete"),
            ("Validation", "validation/validation_report.md", "Automated validation evidence", "Pending script 05"),
        ],
        columns=["control_area", "evidence_file", "evidence_description", "status"],
    ).to_csv(PROJECT / "audit_evidence_checklist.csv", index=False)


def main() -> None:
    ensure_dirs()
    summary = load_summary()
    write_assumption_register()
    write_rule_matrix()
    write_core_docs(summary)
    write_governance_docs()
    print("Rule matrix, assumption register and governance docs generated.")


if __name__ == "__main__":
    main()

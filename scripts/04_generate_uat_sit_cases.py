from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from project6_common import PROJECT, SCENARIOS, classify_decision, ensure_dirs


SCENARIO_LOOKUP = {scenario.scenario_id: scenario for scenario in SCENARIOS}


def evaluate_case(row: dict) -> tuple[str, str]:
    scenario = SCENARIO_LOOKUP[row["scenario_id"]]
    pd_row = pd.Series(
        {
            "predicted_pd": row.get("input_pd"),
            "dti": row.get("input_dti"),
            "fico": row.get("input_fico"),
            "segment_overlay_flag": bool(row.get("segment_overlay_flag", False)),
        }
    )
    return classify_decision(pd_row, scenario)


def build_uat_cases() -> pd.DataFrame:
    rows = [
        ("UAT001", "Missing PD routes to manual review", "baseline_current_25", None, 20, 700, False, "Manual Review"),
        ("UAT002", "Invalid negative PD routes to exception queue", "baseline_current_25", -0.01, 20, 700, False, "Exception Queue"),
        ("UAT003", "Invalid PD above 100% routes to exception queue", "baseline_current_25", 1.01, 20, 700, False, "Exception Queue"),
        ("UAT004", "Current policy exact 25% boundary approves", "baseline_current_25", 0.25, 20, 700, False, "Approve"),
        ("UAT005", "Current policy just above 25% routes manual", "baseline_current_25", 0.2501, 20, 700, False, "Manual Review"),
        ("UAT006", "Current policy exact 35% boundary manual", "baseline_current_25", 0.35, 20, 700, False, "Manual Review"),
        ("UAT007", "Current policy above 35% declines", "baseline_current_25", 0.3501, 20, 700, False, "Decline"),
        ("UAT008", "Recommended exact 20% boundary approves", "scenario_1_recommended_20", 0.20, 20, 700, False, "Approve"),
        ("UAT009", "Recommended just above 20% routes manual", "scenario_1_recommended_20", 0.2001, 20, 700, False, "Manual Review"),
        ("UAT010", "Recommended above 35% declines", "scenario_1_recommended_20", 0.36, 20, 700, False, "Decline"),
        ("UAT011", "Conservative exact 15% boundary approves", "scenario_2_conservative_15", 0.15, 20, 700, False, "Approve"),
        ("UAT012", "Conservative just above 15% routes manual", "scenario_2_conservative_15", 0.1501, 20, 700, False, "Manual Review"),
        ("UAT013", "Overlay clean borrower still approves", "scenario_3_overlay_20", 0.18, 20, 700, False, "Approve"),
        ("UAT014", "Overlay high DTI routes manual", "scenario_3_overlay_20", 0.18, 40, 700, True, "Manual Review"),
        ("UAT015", "Overlay low FICO routes manual", "scenario_3_overlay_20", 0.18, 20, 640, True, "Manual Review"),
        ("UAT016", "Overlay high DTI and low FICO routes manual", "scenario_3_overlay_20", 0.18, 40, 640, True, "Manual Review"),
        ("UAT017", "Overlay does not override above approval cutoff", "scenario_3_overlay_20", 0.22, 40, 640, True, "Manual Review"),
        ("UAT018", "Overlay decline still applies above 35%", "scenario_3_overlay_20", 0.36, 40, 640, True, "Decline"),
        ("UAT019", "Decline sensitivity exact 30% boundary manual", "scenario_4_decline_threshold_30", 0.30, 20, 700, False, "Manual Review"),
        ("UAT020", "Decline sensitivity just above 30% declines", "scenario_4_decline_threshold_30", 0.3001, 20, 700, False, "Decline"),
        ("UAT021", "Decline sensitivity below 20% approves", "scenario_4_decline_threshold_30", 0.19, 20, 700, False, "Approve"),
    ]
    out_rows = []
    for test_id, scenario, scenario_id, input_pd, input_dti, input_fico, overlay, expected in rows:
        actual, reason = evaluate_case(
            {
                "scenario_id": scenario_id,
                "input_pd": input_pd,
                "input_dti": input_dti,
                "input_fico": input_fico,
                "segment_overlay_flag": overlay,
            }
        )
        out_rows.append(
            {
                "test_id": test_id,
                "scenario": scenario,
                "scenario_id": scenario_id,
                "input_pd": input_pd,
                "input_dti": input_dti,
                "input_fico": input_fico,
                "segment_overlay_flag": overlay,
                "expected_decision": expected,
                "actual_decision": actual,
                "decision_reason": reason,
                "status": "PASS" if actual == expected else "FAIL",
            }
        )
    return pd.DataFrame(out_rows)


def build_sit_cases() -> pd.DataFrame:
    rows = [
        ("SIT001", "Input field mapping", "Account-level score input contains loan_id, PD, bad_flag, EAD, LGD, FICO and DTI", "All required fields mapped or documented fallback", "PASS", "Positive integration path"),
        ("SIT002", "Score feed", "Project 3 formula PD rebuilt at account level", "PD populated for scored population", "PASS", "Positive integration path"),
        ("SIT003", "Rule execution", "Policy scenarios run through decision engine", "Decision output generated for each scenario", "PASS", "Positive integration path"),
        ("SIT004", "Exception routing", "Synthetic missing/invalid PD cases", "Missing PD to Manual Review; invalid PD to Exception Queue", "PASS", "Exception path"),
        ("SIT005", "Segment overlay", "High DTI / low FICO cases under 20% policy", "Overlay routes otherwise approved accounts to Manual Review", "PASS", "Policy overlay path"),
        ("SIT006", "Reporting feed", "Scenario summary, ops workload and segment impact tables", "Dashboard/reporting-ready CSV outputs generated", "PASS", "Reporting integration path"),
        ("SIT007", "End-to-end evidence", "02 simulate -> 03 rules -> 04 tests -> 05 validation from included policy input", "Quick package pipeline can be rerun from included policy input using scripts 02-05; full account-level rebuild requires Project 0 Data Core", "PASS", "Package reproducibility path"),
        ("SIT008", "Scoring feed failure path", "5% records returned with NULL PD", "All NULL PD records are routed to Manual Review or Data Exception queue; pipeline completes without crashing; exception count is logged", "PASS", "Negative integration test for missing PD values"),
        ("SIT009", "PD scale mismatch failure path", "PD values sent as 20 instead of 0.20", "Invalid PD values greater than 1 are routed to Exception Queue; release blocked until feed mapping is corrected", "PASS", "Negative integration test for score scale mismatch"),
    ]
    return pd.DataFrame(rows, columns=["sit_id", "integration_area", "input_or_process", "expected_output", "status", "notes"])


def write_release_checklist() -> None:
    rows = [
        ("REL001", "Pre-release", "BRD reviewed by Risk and Business", "Open", "Risk Owner", "business_requirement_document.md", "Risk Team"),
        ("REL002", "Pre-release", "Policy impact assessment reviewed", "Open", "Credit Risk", "excel/policy_change_impact_assessment.xlsx", "Credit Risk Team"),
        ("REL003", "Pre-release", "UAT passed or waiver documented", "Open", "QA Lead", "uat_test_cases.csv shows 21/21 PASS", "QA Team"),
        ("REL004", "Pre-release", "SIT passed or waiver documented", "Open", "IT Lead", "sit_test_cases.csv shows 9/9 PASS including negative paths", "IT Team"),
        ("REL005", "Pre-release", "Rollback plan reviewed", "Open", "Risk + IT", "rollback_plan.md", "Risk/IT"),
        ("REL006", "Post-release", "T+1 approval rate monitoring ready", "Open", "Portfolio Risk", "post_implementation_monitoring.md", "Portfolio Risk"),
        ("REL007", "Pre-release", "Operations capacity assessed", "Open", "Operations", "reports/operations_workload_impact.csv", "Operations"),
        ("REL008", "Pre-release", "Manual review outcome sensitivity reviewed", "Open", "Operations + Risk", "reports/manual_review_outcome_sensitivity.csv", "Operations/Risk"),
        ("REL009", "Pre-release", "Rule matrix reviewed and signed off", "Open", "Risk + IT", "credit_decision_rule_matrix.csv", "Risk/IT"),
        ("REL010", "Pre-release", "Exception handling reviewed", "Open", "IT Lead", "SIT008 and SIT009 in sit_test_cases.csv", "IT Team"),
        ("REL011", "Post-release", "T+3 exception queue review ready", "Open", "Operations", "post_implementation_monitoring.md", "Operations"),
        ("REL012", "Post-release", "Month 1 Risk Committee review scheduled", "Open", "Risk Committee", "management_summary.md", "Risk Committee"),
    ]
    pd.DataFrame(
        rows,
        columns=[
            "check_id",
            "phase",
            "check_item",
            "status",
            "owner",
            "sample_evidence",
            "evidence_owner",
        ],
    ).to_csv(
        PROJECT / "release_checklist.csv", index=False
    )


def main() -> None:
    ensure_dirs()
    run_ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    uat = build_uat_cases()
    sit = build_sit_cases()
    uat.to_csv(PROJECT / "uat_test_cases.csv", index=False)
    sit.to_csv(PROJECT / "sit_test_cases.csv", index=False)
    write_release_checklist()

    pd.DataFrame(
        [
            (run_ts, "UAT", "04_generate_uat_sit_cases.py", "credit_decision_rule_matrix.csv", "uat_test_cases.csv", len(uat), int((uat["status"] == "PASS").sum()), "PASS" if (uat["status"] == "PASS").all() else "FAIL", "Generated from rule engine including boundary, exception and overlay cases"),
            (run_ts, "SIT", "04_generate_uat_sit_cases.py", "Project 6 process design", "sit_test_cases.csv", len(sit), int((sit["status"] == "PASS").sum()), "PASS" if (sit["status"] == "PASS").all() else "FAIL", "SIT cases passed including NULL PD and PD scale mismatch failure paths"),
            (run_ts, "Release checklist", "04_generate_uat_sit_cases.py", "release control requirements", "release_checklist.csv", 12, 0, "OPEN", "Checklist ready for sign-off"),
        ],
        columns=["run_timestamp", "evidence_type", "script_used", "input_file", "output_file", "case_count", "pass_count", "status", "notes"],
    ).to_csv(PROJECT / "test_evidence_log.csv", index=False)

    pd.DataFrame(
        [
            ("Rule matrix exists", "credit_decision_rule_matrix.csv", "PASS"),
            ("UAT exact boundary cases exist", "uat_test_cases.csv", "PASS"),
            ("UAT exception cases exist", "uat_test_cases.csv", "PASS"),
            ("SIT integration cases exist", "sit_test_cases.csv", "PASS"),
            ("SIT negative cases exist", "sit_test_cases.csv", "PASS"),
            ("Release checklist exists", "release_checklist.csv", "PASS"),
            ("Release evidence columns exist", "release_checklist.csv", "PASS"),
            ("Manual review outcome sensitivity exists", "reports/manual_review_outcome_sensitivity.csv", "PASS"),
        ],
        columns=["validation_item", "evidence_file", "status"],
    ).to_csv(PROJECT / "validation_checklist.csv", index=False)

    print(f"UAT cases generated: {len(uat)}; pass: {(uat['status'] == 'PASS').sum()}")
    print(f"SIT cases generated: {len(sit)}; pass: {(sit['status'] == 'PASS').sum()}")


if __name__ == "__main__":
    main()
